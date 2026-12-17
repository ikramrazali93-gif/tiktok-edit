#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 5 (IMG_4870),
"Comic pop-art" look. Angle: SANGAT BERGUNA for homes with many geckos AND cockroaches: "Sangat-sangat berguna tau!
Sebab apa dia, bila rumah kita banyak lipas, banyak cicak kan, kita perangkap kat depan ni lah. Ada gam kat tengah
dia, ada sekali dengan umpan dia bagi. Guna, guna, guna ni." The graphics layer is a HyperFrames (HTML + GSAP)
composition: yellow comic narration-box captions with a cyan highlight chip, a jagged shout bubble for the hook
(her words pop in as she says them), red POW-style starburst stickers on "LIPAS!" / "CICAK!", white speech bubbles
for the gam / umpan points, a cyan halftone title panel, halftone corner flashes on cuts, a comic progress bar in
the left strip. Bangers + Comic Neue (OFL, bundled), thick black outlines, primary yellow / red / cyan.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no voucher / price / promo / "ambil laju"
lines; generic product name only; no claims beyond what she says (nothing about health/hygiene); few compact
labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, corner marks, end card + her head boxes for each (this script)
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
# One 25.9s take: she sits on a chair on the grass with the red paper-house trap, the strip of bait sachets and the
# green box. Her lav mic carries all speech. Speech (Whisper medium + one large-v3 pass on the unclear ranges):
#   0.00-2.56  "Voucher, voucher. Siapa ada voucher sebab tekan."   -> CUT (voucher)
#   3.20-7.72  "Murah-murah. Harga promo, harga promo. Okey ni last day promo."  -> CUT (price/promo); its picture
#              (she holds up the trap + the green box) is reused MUTED as the reveal / show footage
#   7.88-9.10  "Ambil laju-laju."                                   -> CUT (urgency)
#   9.50-11.66 "Sangat-sangat berguna tau."                         HOOK (kept as the opening)
#   12.00-15.80 "Sebab apa dia, bila rumah kita banyak lipas, banyak cicak kan."   (dialect "kelipas/cicok")
#   15.95-17.55 "Kita perangkap kat depan ni lah."                  (Whisper "berangkat/berperangkat": UNCERTAIN)
#   18.38-18.54 "Nah, okey"                                         -> CUT (fillers)
#   18.54-19.80 "Ada gam kat tengah dia."
#   20.20-21.70 "Ada sekali dengan umpan dia bagi."  (+0.9s natural hold of her showing the bait, room tone only)
#   22.75-24.05 "(Ha) guna, guna, guna ni."                         (first word "Ha"/"guna" uncertain)
#   24.15-25.88 no speech: she shows the trap, then the box         -> end card picture, slowed, music only
# Her face is behind the veil, so moving an audio line onto nearby picture shows no lip mismatch.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Sangat-sangat berguna tau." (small punch-in on "berguna")
    dict(name="hook", a="same", v=[(9.42, 10.66, 1, 1.0), (10.66, 11.70, 1, 1.07)]),
    # "Sebab apa dia, bila rumah kita | banyak lipas, banyak cicak kan." (punch-in on "banyak lipas")
    dict(name="why", a="same", v=[(11.96, 13.84, 1, 1.0), (13.84, 15.86, 1, 1.07)]),
    # "Kita perangkap kat depan ni lah." over her holding up the trap + box (picture from the cut promo line, muted)
    dict(name="reveal", a=[(15.92, 17.55)], v=[(3.40, 5.03, 1, 1.0)]),
    # show beat: same shot continues, music only, title panel in the bottom band (no captions here)
    dict(name="show", a=None, v=[(5.03, 6.70, 1, 1.04)]),
    # "Ada gam kat tengah dia."
    dict(name="gam", a="same", v=[(18.52, 19.95, 1, 1.0)]),
    # "Ada sekali dengan umpan dia bagi." + natural hold showing the bait
    dict(name="umpan", a="same", v=[(20.15, 22.60, 1, 1.0)]),
    # "Guna, guna, guna ni."
    dict(name="guna", a="same", v=[(22.72, 24.15, 1, 1.05)]),
    # end card: she shows the trap and the box, slowed a little, music only
    dict(name="cta", a=None, v=[(24.15, 25.85, 0.6, 1.0)]),
]


# hand-checked words (source times); standard spelling for dialect words ("kelipas" = lipas, "cicok" = cicak)
WORDS = [
    ("Sangat-sangat", 9.52, 10.62), ("berguna", 10.70, 11.38), ("tau!", 11.40, 11.66),
    ("Sebab", 12.00, 12.24), ("apa", 12.26, 12.40), ("dia,", 12.42, 12.80),
    ("bila", 12.86, 13.36), ("rumah", 13.40, 13.66), ("kita", 13.68, 13.86), ("banyak", 13.88, 14.26),
    ("lipas,", 14.28, 14.90), ("banyak", 14.94, 15.10), ("cicak", 15.12, 15.50), ("kan.", 15.52, 15.80),
    ("Kita", 15.98, 16.26), ("perangkap", 16.28, 16.92), ("kat", 16.94, 17.08), ("depan", 17.10, 17.30),
    ("ni", 17.32, 17.40), ("lah.", 17.42, 17.54),
    ("Ada", 18.56, 18.80), ("gam", 18.82, 19.00), ("kat", 19.02, 19.20), ("tengah", 19.22, 19.42),
    ("dia.", 19.44, 19.78),
    ("Ada", 20.22, 20.40), ("sekali", 20.42, 20.64), ("dengan", 20.66, 20.80), ("umpan", 20.82, 21.26),
    ("dia", 21.28, 21.42), ("bagi.", 21.44, 21.70),
    ("Guna,", 22.86, 23.22), ("guna,", 23.22, 23.44), ("guna", 23.46, 23.74), ("ni.", 23.76, 24.02),
]
BREAK_BEFORE = {12.86, 14.94, 20.82}   # forced caption chunk starts (source times)
KEYWORDS = {"BERGUNA", "LIPAS", "CICAK", "PERANGKAP", "GAM", "UMPAN", "GUNA"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses) read once from a gridded proxy sheet
# (work dir headgrid.jpg, 1 frame/s), fractions of the frame (x0, y0, x1, y1), padded HP each side below.
_RAW = [
    (0.3, (0.47, 0.11, 0.80, 0.32)), (1.5, (0.40, 0.15, 0.75, 0.36)), (3.4, (0.27, 0.17, 0.69, 0.38)),
    (4.2, (0.30, 0.19, 0.70, 0.39)), (5.0, (0.27, 0.21, 0.70, 0.41)), (5.8, (0.20, 0.22, 0.60, 0.42)),
    (6.6, (0.24, 0.22, 0.65, 0.42)), (9.5, (0.30, 0.15, 0.76, 0.38)), (10.5, (0.32, 0.17, 0.76, 0.41)),
    (11.5, (0.17, 0.21, 0.66, 0.42)), (12.5, (0.24, 0.25, 0.66, 0.45)), (13.5, (0.27, 0.31, 0.69, 0.52)),
    (14.5, (0.24, 0.32, 0.69, 0.53)), (15.5, (0.29, 0.29, 0.71, 0.51)), (16.5, (0.24, 0.22, 0.66, 0.44)),
    (18.5, (0.34, 0.14, 0.81, 0.38)), (19.5, (0.24, 0.15, 0.71, 0.39)), (20.5, (0.32, 0.21, 0.76, 0.42)),
    (21.5, (0.34, 0.21, 0.81, 0.42)), (22.5, (0.24, 0.15, 0.71, 0.38)), (23.5, (0.17, 0.18, 0.64, 0.39)),
    (24.5, (0.27, 0.15, 0.74, 0.38)), (25.2, (0.29, 0.13, 0.76, 0.35)), (25.8, (0.34, 0.13, 0.81, 0.34)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): bursts in the top-left band, bubbles just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 300, 1372, 1446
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
    out = []
    for c in ACLIPS:
        if "silence" in c:
            continue
        for w, s0, e0 in WORDS:
            if c["s"] - 0.06 <= s0 <= c["e"] - 0.03:
                s = c["t"] + max(s0, c["s"]) - c["s"]
                e = c["t"] + min(e0, c["e"]) - c["s"]
                out.append(dict(w=w, s=s, e=e, src=s0))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (len(cur) >= 6 or chars > 32 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    chunks = [ch for ch in chunks if bend("hook") - 0.1 <= ch[0]["s"] < BT["cta"]["t0"] - 0.1]   # hook = shout bubble
    for i, ch in enumerate(chunks):
        end = ch[-1]["e"] + 0.22
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])          # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), comic pop-art language, all her words or the generic product name:
      - hook: jagged yellow shout bubble (top-left band) "SANGAT-SANGAT / BERGUNA / TAU!", each line popping in as
        she says it
      - "banyak lipas, banyak cicak": two red POW-style starbursts "LIPAS!" / "CICAK!" on the words (top-left band)
      - show beat (no speech): cyan halftone title panel "PERANGKAP CICAK & LIPAS" (bottom band, no captions then)
      - "ada gam kat tengah": white speech bubble "ADA GAM KAT TENGAH!" (above the captions)
      - "umpan dia bagi": white speech bubble "UMPAN ADA SEKALI ✓" (above the captions)
      - end card: title panel + yellow "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get a small halftone flash in the top-left corner only."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.30, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, sound="whoosh", vol=0.20):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Sangat-sangat berguna tau!"  lines pop in on the words
    beats = [0.06, tl(10.70) - 0.03, tl(11.40) - 0.03]
    lab("shout", 0.06, bend("hook") - 0.04, lines=["Sangat-sangat", "berguna", "tau!"], beats=beats,
        py=TOP_Y + 40, sound="boing", vol=0.30)
    sfx += [("pop", t, 0.26) for t in beats[1:]]
    mark(BT["why"]["t0"])
    # "... banyak lipas, banyak cicak kan."
    lab("burst", tl(14.28) - 0.04, bend("why") - 0.04, main="Lipas!", rot=-8, fill="#E8222E", py=TOP_Y - 40,
        sound="pow", vol=0.32)
    lab("burst", tl(15.12) - 0.04, bend("why") - 0.04, main="Cicak!", rot=7, fill="#19B5E8", py=TOP_Y + 120,
        sound="pow", vol=0.32)
    mark(BT["reveal"]["t0"])
    # show beat (music only): title panel where the captions usually sit
    lab("panel", BT["show"]["t0"] + 0.22, bend("show") - 0.06, main="Perangkap cicak &amp; lipas",
        main2="Perangkap cicak<br>&amp; lipas", py=CAP_Y - 30, sound="whoosh", vol=0.26)
    mark(BT["gam"]["t0"])
    # "Ada gam kat tengah dia."
    lab("bubble", tl(18.82) - 0.05, bend("gam") - 0.04, main="Ada gam kat tengah!", py=LOW_Y,
        sound="pop", vol=0.30)
    mark(BT["umpan"]["t0"])
    # "Ada sekali dengan umpan dia bagi."
    lab("bubble", tl(20.82) - 0.05, bend("umpan") - 0.06, main="Umpan ada sekali ✓", py=LOW_Y,
        sound="pop", vol=0.30)
    mark(BT["guna"]["t0"])
    e0 = BT["cta"]["t0"]
    end = dict(t0=e0, t1=TOTAL, main="Perangkap cicak &amp; lipas", main2="Perangkap cicak<br>&amp; lipas",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), pulse=e0 + 0.9, pulse2=e0 + 1.7)
    sfx += [("whoosh", e0 - 0.04, 0.24), ("pow", e0 + 0.02, 0.22), ("ding", e0 + 0.9, 0.18)]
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
