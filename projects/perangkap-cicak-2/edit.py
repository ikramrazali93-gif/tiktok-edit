#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 2 (IMG_4867),
"Blueprint" look. Angle: HOW IT WORKS: there is glue inside the paper house, the bait comes with it, you put the
bait on the glue, the gecko / cockroach comes to it and gets stuck. The graphics layer is a HyperFrames (HTML +
GSAP) composition: navy/cobalt blueprint-grid cards, white technical line work (dimension lines, arrows, numbered
steps 01-02-03), JetBrains Mono type, the trap's red as the only warm accent, registration crosshairs at the frame
corners on cuts, a dimension-line progress bar.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo / "ambil laju" lines; generic
product name only; no claims beyond what she says; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, step panel, corner accents, end card + her head boxes for each (this script)
  3. hf.mp4        - comp/index.html rendered by HyperFrames with base.mp4 as its muted video layer; the
                     composition places every graphic itself, scanning the safe area for the spot nearest its
                     preferred position that keeps a margin clear of every head box in its time window
  4. preview.mp4 / final.mp4 - hf.mp4 video + base.mp4 audio (preview is scaled to 720x1280)

Usage: python3 edit.py <proxy.mp4|master1080.mp4> <transcript.json> <sfx_dir> <out_dir> [--final]
         [--no-render | --graphics-only]
Needs: ffmpeg, Node 18+, `npm install` inside comp/ (pins hyperframes), Chrome/Chromium for HyperFrames
(set HYPERFRAMES_BROWSER_PATH to use a preinstalled one).
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, "comp")
PROXY, TRANSCRIPT, SFX, OUT = map(os.path.abspath, sys.argv[1:5])
FINAL = "--final" in sys.argv
FPS = 30
CW, CH = 1080, 1920                     # composition canvas (always 1080x1920; preview is scaled down after)
RW, RH = (1080, 1920) if FINAL else (720, 1280)   # base.mp4 size
VOICE_LUFS = -11.5
# TikTok UI safe zone in 1080x1920 px: right column (profile/like/comment/share), bottom caption, top tabs
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 60, 165, 165, 435

# ---------------------------------------------------------------- EDL
# One 25.6s shot: she sits on a chair on the grass holding the red paper-house trap, later the strip of bait
# sachets. Speech (checked with Whisper large-v3 per chunk + the loudness envelope):
#   0.00-3.58  "(Dah) terkena FOMO, memandangkan kita, cicak kat rumah memang banyak."  ("Dah" is cut off by the
#              start of the recording, so the clip starts at 0.12 on "terkena")
#   4.80-6.20  "Grab sekarang."                                  -> CUT (urgency line)
#   6.56-11.62 "Perangkap lipas dan cicak. Dalam ni ada gam dan dia bagi sekali umpan dia."
#   11.88-12.21 "Haa,"                                           -> CUT (filler)
#   12.22-14.40 "Makanan dia untuk umpan, kita tabur atas gam tu."  ("tabur": Whisper hears "tabung")
#   14.98-16.10 "Nanti dia (p')main lah kat situ."
#   16.10-17.42 "Okey, ada gam kat situ."                        -> CUT (filler + repeat of "ada gam"; the
#              "-key" runs straight into "ada", so it can't be trimmed cleanly)
#   17.68-24.66 "Eh, cepat-cepat-cepat, harga, harga ya Allah, tak masuk akal lah harga dia. Discount kau-kau,
#              ambil cepat"                                      -> CUT (price / promo). Its picture (she holds the
#              bait strip and the trap up to the camera) is reused muted for the recap and the end card.
# Clean speech is ~12.3s, so a short music-only recap (2.2s) and the end card (2.9s) take it to ~17.4s (user rule:
# more than 15s).
# Her face is behind the veil, so no lip mismatch is visible anywhere.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Terkena FOMO, memandangkan kita, | cicak kat rumah memang banyak." (punch-in on "cicak")
    dict(name="hook", a="same", v=[(0.12, 1.88, 1, 1.0), (1.88, 3.62, 1, 1.07)]),
    # "Perangkap lipas dan cicak. | Dalam ni ada gam dan dia bagi sekali umpan dia."
    dict(name="intro", a="same", v=[(6.46, 8.74, 1, 1.0), (8.74, 11.74, 1, 1.05)]),
    # "Makanan dia untuk umpan, kita tabur atas gam tu."  (she lifts the bait strip; "ma-" starts at 12.22 right
    # after the "Haa", found with the zero-crossing dip + Whisper from several start points)
    dict(name="umpan", a="same", v=[(12.22, 14.44, 1, 1.08)]),
    # "Nanti dia main lah kat situ."
    dict(name="main", a="same", v=[(14.94, 16.28, 1, 1.0)]),
    # recap: music only over her holding the bait strip + the trap to the camera (price talk muted)
    dict(name="recap", a=None, v=[(18.62, 20.82, 1, 1.0)]),
    # end card: same, a little later
    dict(name="end", a=None, v=[(22.30, 25.20, 1, 1.0)]),
]


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (Whisper large-v3 per chunk + the loudness envelope); standard spelling for the product words
# (she says "lipah" / "cicok" in dialect)
OVERRIDE = {
    0.12: _w(("Terkena", 0.16, 0.40), ("FOMO,", 0.40, 0.88), ("memandangkan", 0.90, 1.50), ("kita,", 1.52, 1.82)),
    1.88: _w(("cicak", 1.94, 2.40), ("kat", 2.40, 2.52), ("rumah", 2.52, 2.68), ("memang", 2.68, 2.92),
             ("banyak.", 2.92, 3.50)),
    6.46: _w(("Perangkap", 6.58, 7.16), ("lipas", 7.16, 7.74), ("dan", 7.74, 7.90), ("cicak.", 7.90, 8.60)),
    8.74: _w(("Dalam", 8.78, 9.20), ("ni", 9.20, 9.26), ("ada", 9.26, 9.40), ("gam", 9.40, 9.68), ("dan", 9.68, 9.94),
             ("dia", 9.94, 10.18), ("bagi", 10.18, 10.44), ("sekali", 10.44, 10.60), ("umpan", 10.60, 11.28),
             ("dia.", 11.28, 11.62)),
    12.22: _w(("Makanan", 12.24, 12.70), ("dia", 12.70, 12.88), ("untuk", 12.88, 13.08), ("umpan,", 13.08, 13.42),
              ("kita", 13.42, 13.52), ("tabur", 13.52, 13.84), ("atas", 13.84, 13.98), ("gam", 13.98, 14.18),
              ("tu.", 14.18, 14.40)),
    14.94: _w(("Nanti", 14.98, 15.28), ("dia", 15.28, 15.38), ("main", 15.38, 15.72), ("lah", 15.72, 15.80),
              ("kat", 15.80, 15.94), ("situ.", 15.94, 16.10)),
}
FIX = {}
DROP = []
BREAK_BEFORE = {0.90, 1.94, 9.68, 13.42}          # forced caption chunk starts (source times)
KEYWORDS = {"FOMO", "CICAK", "RUMAH", "BANYAK", "PERANGKAP", "LIPAS", "GAM", "UMPAN", "MAKANAN", "TABUR"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (incl. the face veil and glasses) read from gridded proxy frames every 1s (fractions of the
# frame: x0, y0, x1, y1), padded 0.04 left/right, 0.02 above, to 0.26 below the hood top. Checked by drawing them
# on the frames (work dir headcheck.jpg). The composition keeps every graphic HEAD_MARGIN px clear of them.
HEADS = [
    (0, (0.37, 0.08, 0.76, 0.36)), (1, (0.27, 0.07, 0.67, 0.35)), (2, (0.29, 0.08, 0.69, 0.36)),
    (3, (0.31, 0.09, 0.71, 0.37)), (4, (0.26, 0.15, 0.65, 0.43)), (5, (0.39, 0.18, 0.78, 0.46)),
    (6, (0.37, 0.18, 0.78, 0.46)), (7, (0.27, 0.19, 0.65, 0.47)), (8, (0.33, 0.18, 0.73, 0.46)),
    (9, (0.37, 0.17, 0.78, 0.45)), (10, (0.37, 0.16, 0.78, 0.44)), (11, (0.33, 0.16, 0.74, 0.44)),
    (12, (0.35, 0.15, 0.76, 0.43)), (13, (0.39, 0.14, 0.80, 0.42)), (14, (0.39, 0.13, 0.78, 0.41)),
    (15, (0.31, 0.13, 0.71, 0.41)), (16, (0.33, 0.13, 0.73, 0.41)), (17, (0.35, 0.13, 0.74, 0.41)),
    (18, (0.35, 0.14, 0.74, 0.42)), (19, (0.29, 0.13, 0.82, 0.41)), (20, (0.29, 0.16, 0.67, 0.44)),
    (21, (0.31, 0.16, 0.71, 0.44)), (22, (0.31, 0.16, 0.71, 0.44)), (23, (0.33, 0.15, 0.73, 0.43)),
    (24, (0.35, 0.16, 0.74, 0.44)), (25, (0.37, 0.16, 0.74, 0.44)),
]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): title blocks in the top band, slim lines just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 236, 1368, 1444
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.34, 0.07   # music.wav gain alone / under her voice


# ---------------------------------------------------------------- timeline
def build_timeline():
    vclips, aclips, t = [], [], 0.0
    src_map = []
    for b in BLOCKS:
        b["t0"] = t
        dur = 0.0
        for (s, e, sp, z) in b["v"]:
            d = (e - s) / sp
            vclips.append(dict(s=s, e=e, sp=sp, z=z, t=t + dur, d=d, block=b["name"]))
            dur += d
        al = [(s, e) for (s, e, sp, z) in b["v"]] if b["a"] == "same" else b["a"]
        if al is None:
            aclips.append(dict(silence=dur, t=t))
        else:
            at = t
            for (s, e) in al:
                aclips.append(dict(s=s, e=e, t=at))
                src_map.append((s, e, at))
                at += e - s
            assert abs(at - t - dur) < 0.02, (b["name"], at - t, dur)
        b["dur"] = dur
        t += dur
    return vclips, aclips, src_map, t


VCLIPS, ACLIPS, SRC_MAP, TOTAL = build_timeline()
BT = {b["name"]: b for b in BLOCKS}


def tl(src):
    """Map a source time (inside a kept 1x audio clip) to the timeline."""
    for s, e, at in SRC_MAP:
        if s - 0.05 <= src <= e + 0.05:
            return at + (min(max(src, s), e) - s)
    raise ValueError(f"source time {src} was cut")


def bend(name):
    return BT[name]["t0"] + BT[name]["dur"]


def heads_for(t0, t1):
    """Her head boxes (px, 1080x1920 composition space) for timeline window [t0, t1]: every 1s sample whose source
    time falls in (or within HEAD_PAD of) the source range shown in that window, with the clip's zoom applied."""
    boxes = []
    for c in VCLIPS:
        a, b = max(t0, c["t"]), min(t1, c["t"] + c["d"])
        if a >= b:
            continue
        s0 = c["s"] + (a - c["t"]) * c["sp"]
        s1 = c["s"] + (b - c["t"]) * c["sp"]
        z = c["z"]
        for st, (x0, y0, x1, y1) in HEADS:
            if s0 - HEAD_PAD <= st <= s1 + HEAD_PAD:
                # same crop as render_base: centred in x, 60% of the excess cut from the top
                fx = lambda x: (x * z - (z - 1) * 0.5) * CW
                fy = lambda y: (y * z - (z - 1) * 0.3) * CH
                boxes.append([round(fx(x0)), round(fy(y0)), round(fx(x1)), round(fy(y1))])
    return boxes


def timeline_words():
    segs = json.load(open(TRANSCRIPT))
    words = [w for s in segs for w in s["words"]]
    out, seen = [], set()
    for c in ACLIPS:
        if "silence" in c:
            continue
        src = OVERRIDE.get(c["s"], words)
        for w in src:
            inside = c["s"] - 0.08 <= w["s"] <= c["e"] - 0.04
            straddle = c["s"] - 0.6 <= w["s"] < c["s"] and w["e"] > c["s"] + 0.15
            key = (round(w["s"], 2), w["w"])
            if key in seen:
                continue
            if (inside or straddle) and not any(d0 <= w["s"] < d1 for d0, d1 in DROP):
                seen.add(key)
                txt = w["w"].strip()
                core = txt.strip(",.?!")
                txt = txt.replace(core, FIX.get(core, core))
                s = c["t"] + max(w["s"], c["s"]) - c["s"]
                e = c["t"] + min(w["e"], c["e"]) - c["s"]
                if txt.strip(",.?!"):
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"]))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (len(cur) >= 6 or chars > 30 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    for i, ch in enumerate(chunks):
        end = ch[-1]["e"] + 0.22
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["recap"]["t0"])        # never under the recap / end card
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule):
      - hook: a slim blueprint "FIG. 01" tag just above the captions (her hood is too high for the top band here)
      - title block (top band): PERANGKAP GAM | CICAK + LIPAS
      - step panel (top-left corner, beside her head): 01 GAM / 02 UMPAN / 03 LEKAT, lit as she says each part
      - recap line (above the captions, music-only stretch): GAM + UMPAN = CICAK & LIPAS LEKAT
      - end card: title block (top band) + CTA plate (above the captions)
    Nothing is drawn in the centre KEEP_OUT box; cuts get edge-only registration crosshairs at the corners."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="tick", vol=0.30, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, sound="click", vol=0.22):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.02, vol))

    # HOOK  "Terkena FOMO, memandangkan kita, cicak kat rumah memang banyak."
    lab("tag", 0.25, bend("hook") - 0.06, fig="FIG. 01", html="Rumah banyak <b>cicak?</b>", py=LOW_Y,
        sound="draw", vol=0.30)
    # "Perangkap lipas dan cicak."
    lab("title", tl(6.58) - 0.06, tl(8.60) + 0.35, main="Perangkap gam", sub="Cicak + lipas", fig="FIG. 02",
        py=TOP_Y, sound="draw", vol=0.30)
    mark(BT["intro"]["t0"])
    # step panel: lit on "gam" (9.40), "umpan" (10.60), "atas gam" (13.84 re-pulses 02), "main ... kat situ" (15.38)
    p0, p1 = tl(9.40) - 0.10, bend("recap") - 0.05
    steps = [dict(n="01", text="Gam", sub="di dalam", t=tl(9.40) - 0.04),
             dict(n="02", text="Umpan", sub="atas gam", t=tl(10.60) - 0.04),
             dict(n="03", text="Lekat!", sub="dia datang", t=tl(15.38) - 0.04)]
    lab("panel", p0, p1, title="Cara kerja", steps=steps, pulse=[tl(13.84) - 0.04], sound="draw", vol=0.26)
    for s in steps:
        sfx += [("tick", s["t"], 0.30), ("pop", s["t"] + 0.08, 0.14)]
    sfx.append(("tick", tl(13.84) - 0.04, 0.20))
    mark(BT["umpan"]["t0"])
    # recap (music only): one formula line above the caption band
    r0 = BT["recap"]["t0"]
    lab("formula", r0 + 0.10, bend("recap") - 0.05, parts=["Gam", "+", "Umpan", "=", "Lekat ✓"], py=CAP_Y,
        sound="draw", vol=0.28)
    sfx += [("ding", r0 + 1.05, 0.20)]
    mark(r0)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, main="Perangkap cicak & lipas", sub="Gam + umpan sekali",
               fig="DWG. 02", cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL))
    sfx += [("draw", e0 - 0.02, 0.26), ("ding", e0 + 0.55, 0.16)]
    mark(e0)
    return labels, marks, end, sfx


# ---------------------------------------------------------------- render
def run(cmd, **kw):
    print("+", " ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True, **kw)


def render_base(sfx):
    cdir = os.path.join(OUT, "clips")
    os.makedirs(cdir, exist_ok=True)
    lst = []
    for i, c in enumerate(VCLIPS):
        z = c["z"]
        n = round((c["t"] + c["d"]) * FPS) - round(c["t"] * FPS)
        path = os.path.join(cdir, f"{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{c['s']}", "-to", f"{c['e']}", "-i", PROXY, "-an",
             "-vf", f"setpts=(PTS-STARTPTS)/{c['sp']},"
                    f"scale={int(RW * z) // 2 * 2}:{int(RH * z) // 2 * 2},crop={RW}:{RH}:(iw-{RW})/2:(ih-{RH})/2*0.6,"
                    f"fps={FPS},setsar=1,tpad=stop_mode=clone:stop=3,trim=end_frame={n}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "12" if FINAL else "16", "-pix_fmt", "yuv420p",
             path])
        lst.append(f"file '{os.path.abspath(path)}'")
    with open(os.path.join(cdir, "list.txt"), "w") as f:
        f.write("\n".join(lst) + "\n")
    render_audio(sfx, ["-f", "concat", "-safe", "0", "-i", os.path.join(cdir, "list.txt")],
                 os.path.join(OUT, "base.mp4"))


def render_audio(sfx, video_input, out_path):
    """Voice + SFX mix, muxed with input 0's video stream (stream copy)."""
    fc, al = [], []
    for i, c in enumerate(ACLIPS):
        if "silence" in c:
            fc.append(f"anullsrc=r=48000:cl=mono,atrim=0:{c['silence']:.3f}[a{i}]")
        else:
            d = c["e"] - c["s"]
            fc.append(f"[1:a]atrim={c['s']}:{c['e']},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=mono,"
                      f"afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.3f}:d=0.03[a{i}]")
        al.append(f"[a{i}]")
    fc.append("".join(al) + f"concat=n={len(al)}:v=0:a=1,"
              "highpass=f=100,afftdn=nf=-25:tn=1,"
              "equalizer=f=250:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=4,"
              "treble=g=2.5:f=9000,deesser=i=0.35,"
              "acompressor=threshold=-26dB:ratio=4:attack=4:release=90:makeup=2")
    probe = subprocess.run(["ffmpeg", "-nostats", "-vn", "-i", PROXY, "-filter_complex",
                            ";".join(fc).replace("[1:a]", "[0:a]") + ",ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    measured = float(probe.split("Summary:")[1].split("I:")[1].split("LUFS")[0])
    gain = VOICE_LUFS - measured
    print(f"  voice {measured:.1f} LUFS -> {VOICE_LUFS} (gain {gain:+.1f} dB)", flush=True)
    fc[-1] += (f",volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false,"
               "aformat=channel_layouts=stereo[voice]")
    inputs = [*video_input, "-vn", "-i", PROXY]
    mix = ["[voice]"]
    speech = [(c["t"], c["t"] + c["e"] - c["s"]) for c in ACLIPS if "silence" not in c]
    duck = "+".join(f"between(t,{a - 0.25:.2f},{b + 0.25:.2f})" for a, b in speech) or "0"
    inputs += ["-i", os.path.join(SFX, "music.wav")]
    fc.append(f"[2:a]atrim=0:{TOTAL:.3f},volume='if(gt({duck},0),{MUSIC_DUCK},{MUSIC_VOL})':eval=frame,"
              f"afade=t=out:st={TOTAL - 1.2:.3f}:d=1.2[mus]")
    mix.append("[mus]")
    for j, (name, t, vol) in enumerate(sfx):
        inputs += ["-i", os.path.join(SFX, name + ".wav")]
        ms = max(0, int(t * 1000))
        fc.append(f"[{j + 3}:a]volume={vol},adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
         "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out_path])


def write_comp(data):
    """comp/data.js + root duration + base video for the HyperFrames composition."""
    with open(os.path.join(COMP, "data.js"), "w") as f:
        f.write("// generated by edit.py - do not edit by hand\nwindow.EDIT = " +
                json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    idx = os.path.join(COMP, "index.html")
    html = open(idx).read()
    html = re.sub(r'(data-composition-id="main"[^>]*?data-duration=")[0-9.]+', rf"\g<1>{TOTAL:.3f}", html)
    html = re.sub(r'(id="bg"[^>]*?data-duration=")[0-9.]+', rf"\g<1>{TOTAL:.3f}", html)
    open(idx, "w").write(html)
    shutil.copyfile(os.path.join(OUT, "base.mp4"), os.path.join(COMP, "base.mp4"))


def render_hyperframes():
    hf = os.path.join(OUT, "hf.mp4")
    env = dict(os.environ)
    run(["npx", "--no-install", "hyperframes", "render", ".", "-o", hf, "--fps", str(FPS), "--workers", "3",
         "--quality", "delivery" if FINAL else "looks"], cwd=COMP, env=env)
    name = "final.mp4" if FINAL else "preview.mp4"
    scale = [] if FINAL else ["-vf", "scale=720:1280:flags=lanczos"]
    run(["ffmpeg", "-v", "error", "-y", "-i", hf, "-i", os.path.join(OUT, "base.mp4"), "-map", "0:v", "-map", "1:a",
         *scale, "-c:v", "libx264", "-preset", "slow" if FINAL else "medium", "-crf", "18" if FINAL else "20",
         "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "copy", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", os.path.join(OUT, name)])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    words = timeline_words()
    labels, marks, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, marks=marks, end=end,
                blocks=[dict(name=b["name"], t0=b["t0"], dur=b["dur"]) for b in BLOCKS])
    with open(os.path.join(OUT, "edl.json"), "w") as f:
        json.dump(dict(data, sfx=sfx, heads_tl=[(round(i * 0.25, 2), heads_for(i * 0.25, i * 0.25 + 0.01))
                                                for i in range(int(TOTAL / 0.25) + 1)],
                       keep_out=KEEP_OUT, turns=[],
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
