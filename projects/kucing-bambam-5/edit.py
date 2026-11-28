#!/usr/bin/env python3
"""Edit for the white standing cat plush ("kucing bambam"), take 5 of 5 (IMG_3075), "Retro TV / VHS" look.
Hook: her own rhythmic list "Gebu macam ni, tinggi macam ni, lebar macam ni, fluffy macam ni." Angle: a big soft
"me-time" buddy for lazy nights (movie / drama night, leaning back on the bed with the phone, hugging to sleep).
The graphics layer is a HyperFrames (HTML + GSAP) composition: CRT "screen" tags (cream bezel, rounded teal screen
with scanlines, cream text with a slight red/cyan RGB split, orange channel-number badge) that switch on like an
old TV, small VT323 on-screen-display signs, a REC dot + running timecode in the top-right corner (hidden whenever
her head is there), cream caption bar where the spoken word turns orange, a tape-counter progress line, quick
edge-only "channel switch" glitches for section changes, and a compact cassette-label end card.
User rules: never cover her face; keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation;
few compact labels (top band / lower band above the captions / sides); no full-screen wipes; no prices.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, section accents, end card + her head boxes for each of them (this script)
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
# One 26.8s handheld shot under a porch: she (in a character hoodie, never named) holds the long white standing
# cat plush with calico patches; 17-21s she pushes the cat up to the lens. Her face is covered by the niqab, so the
# J-cuts never show a lip mismatch. About half of the clip is price talk ("tapi harga dia semurah ini", "Korang
# tengok dekat bawah sekarang dapat harga berapa?", 4.08-9.64) and is cut. Also cut: "Ya Allah tahu ada saiz dia
# apa?" (9.78-10.92, unclear), the "Tuh," at 19.04, the "okey?"s (22.02, 24.50) and pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (moved first): "Gebu macam ni, tinggi macam ni, | lebar macam ni, fluffy macam ni." (pause 16.02-16.30
    # cut, punch-in on the second half while she brings the cat up)
    dict(name="hook", a="same", v=[(13.66, 16.02, 1, 1.0), (16.30, 19.02, 1, 1.06)]),
    # her opening line, minus the price half: "Tak sangka bantal segebu macam ni, besar macam ni,"
    dict(name="sangka", a="same", v=[(0.02, 3.96, 1, 1.0)]),
    # "Saiz dia 70 ataupun 75cm"
    dict(name="saiz", a="same", v=[(10.92, 13.42, 1, 1.04)]),
    # "(Ah,) gebu sangat-sangat korang" (the cat pushed up to the lens)
    dict(name="gebu", a="same", v=[(20.33, 21.98, 1, 1.0)]),
    # CTA: "Cepat-cepat tengok dekat bawah, | check out satu."
    dict(name="cta", a="same", v=[(22.52, 24.47, 1, 1.0), (25.36, 26.30, 1, 1.05)]),
    # cassette-label end card over her holding the cat (muted: the price line is under it)
    dict(name="end", a=None, v=[(4.10, 6.60, 1, 1.0)]),
]

FIX = {"bantai": "bantal", "lebak": "lebar", "Say": "Saiz"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-sentence re-transcription + the loudness envelope)
OVERRIDE = {
    13.66: _w(("Gebu", 13.68, 14.08), ("macam", 14.08, 14.46), ("ni,", 14.46, 14.82), ("tinggi", 15.00, 15.32),
              ("macam", 15.32, 15.62), ("ni,", 15.62, 16.00)),
    16.30: _w(("lebar", 16.32, 17.12), ("macam", 17.12, 17.50), ("ni,", 17.50, 17.82), ("fluffy", 18.04, 18.26),
              ("macam", 18.26, 18.60), ("ni.", 18.60, 19.00)),
    0.02: _w(("Tak", 0.03, 0.52), ("sangka", 0.52, 1.06), ("bantal", 1.06, 1.66), ("segebu", 1.66, 2.24),
             ("macam", 2.24, 2.66), ("ni,", 2.66, 3.02), ("besar", 3.15, 3.34), ("macam", 3.34, 3.70),
             ("ni.", 3.70, 3.94)),
    10.92: _w(("Saiz", 11.00, 11.26), ("dia", 11.26, 11.54), ("70", 11.54, 12.16), ("ataupun", 12.16, 12.78),
              ("75cm.", 12.78, 13.40)),
    20.33: _w(("Gebu", 20.44, 20.74), ("sangat-sangat", 20.74, 21.26), ("korang.", 21.26, 21.96)),
    22.52: _w(("Cepat-cepat", 22.55, 23.32), ("tengok", 23.32, 23.74), ("dekat", 23.74, 23.92), ("bawah,", 23.92, 24.46)),
    25.36: _w(("Check", 25.40, 25.62), ("out", 25.62, 25.74), ("satu.", 25.74, 26.10)),
}
DROP = []
BREAK_BEFORE = {15.00, 16.32, 18.04, 1.66, 3.15, 12.16, 23.74}   # forced caption chunk starts (source times)
KEYWORDS = {"GEBU", "TINGGI", "LEBAR", "FLUFFY", "SEGEBU", "BESAR", "SAIZ", "70", "75CM", "SANGAT-SANGAT", "BAWAH",
            "CHECK", "OUT"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood + niqab box from gridded proxy frames every 1s (fractions of the source frame: x0, y0, x1, y1).
HEADS = [
    (0, (0.22, 0.14, 0.70, 0.38)), (1, (0.28, 0.15, 0.68, 0.42)), (2, (0.20, 0.15, 0.64, 0.40)),
    (3, (0.06, 0.08, 0.58, 0.36)), (4, (0.10, 0.12, 0.58, 0.36)), (5, (0.15, 0.18, 0.62, 0.44)),
    (6, (0.18, 0.19, 0.64, 0.45)), (7, (0.06, 0.18, 0.56, 0.46)), (8, (0.08, 0.17, 0.58, 0.43)),
    (9, (0.17, 0.19, 0.64, 0.46)), (10, (0.32, 0.19, 0.76, 0.42)), (11, (0.18, 0.13, 0.69, 0.42)),
    (12, (0.08, 0.14, 0.59, 0.42)), (13, (0.16, 0.17, 0.62, 0.45)), (14, (0.15, 0.17, 0.62, 0.45)),
    (15, (0.02, 0.18, 0.52, 0.45)), (16, (0.01, 0.13, 0.46, 0.36)), (17, (0.00, 0.06, 0.54, 0.30)),
    (18, (0.05, 0.04, 0.70, 0.34)), (19, (0.30, 0.00, 0.90, 0.36)), (20, (0.40, 0.00, 1.00, 0.42)),
    (21, (0.46, 0.00, 0.99, 0.44)), (22, (0.25, 0.13, 0.69, 0.45)), (23, (0.24, 0.15, 0.71, 0.44)),
    (24, (0.28, 0.14, 0.74, 0.45)), (25, (0.45, 0.17, 0.87, 0.48)), (26, (0.66, 0.17, 1.00, 0.48)),
    (27, (0.66, 0.17, 1.00, 0.48)),
]
# the cat's printed face (eyes + mouth) where it is big on screen: steer labels off it
FACES = [(18.0, [(0.38, 0.34)]), (19.0, [(0.22, 0.25)]), (20.0, [(0.35, 0.19)]), (21.0, [(0.30, 0.25)])]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): screen tags in the top band, OSD signs just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 320, 1372, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.05   # music.wav gain alone / under her voice (she talks almost all the time)
# REC dot + timecode chrome (top-right corner, left of the UI column): hidden whenever her head box (plus margin) reaches it
REC_RECT = (CW - SAFE_R - 230, SAFE_T + 30, CW - SAFE_R, SAFE_T + 30 + 48)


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


def block_at(t):
    for b in BLOCKS:
        if b["t0"] - 1e-6 <= t < b["t0"] + b["dur"]:
            return b["name"]
    return BLOCKS[-1]["name"]


def _windows(t0, t1):
    for c in VCLIPS:
        a, b = max(t0, c["t"]), min(t1, c["t"] + c["d"])
        if a < b:
            yield c, c["s"] + (a - c["t"]) * c["sp"], c["s"] + (b - c["t"]) * c["sp"]


def faces_for(t0, t1):
    """Pillow-smiley points (px) shown in timeline window [t0, t1] (close-ups only, see FACES)."""
    pts = []
    for c, s0, s1 in _windows(t0, t1):
        z = c["z"]
        for st, ps in FACES:
            if s0 - 0.5 <= st <= s1 + 0.5:
                pts += [[round((x * z - (z - 1) * 0.5) * CW), round((y * z - (z - 1) * 0.3) * CH)] for x, y in ps]
    return pts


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
                if txt.startswith("-") and out and out[-1]["clip"] == id(c):   # "gebu" + "-gebas"
                    out[-1]["w"] = out[-1]["w"].rstrip(",.") + txt
                    out[-1]["e"] = e
                elif txt.strip(",.?!"):
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"]))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) for x in cur) + len(w["w"])
        if cur and ((len(cur) >= 5 or (chars > 26 and not tail)) or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.45
                    or w["clip"] != cur[-1]["clip"] or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    for i, ch in enumerate(chunks):
        end = ch[-1]["e"] + 0.18
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["end"]["t0"])        # never under the end card
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end), faces=faces_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].rstrip("."), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def rec_hidden(rect=None):
    """Timeline intervals where her head box (with a 40px margin) touches the REC corner chrome (or `rect`)."""
    x0, y0, x1, y1 = rect or REC_RECT
    hid, step, t = [], 0.1, 0.0
    while t < TOTAL:
        hit = any(not (b[2] < x0 - 40 or b[0] > x1 + 40 or b[3] < y0 - 40 or b[1] > y1 + 40)
                  for b in heads_for(t, t + step))
        if hit:
            if hid and abs(hid[-1][1] - t) < 1e-6:
                hid[-1][1] = round(t + step, 2)
            else:
                hid.append([round(t, 2), round(t + step, 2)])
        t = round(t + step, 2)
    return hid


def graphics():
    """Few, compact labels (user rule): CRT 'screen' tags (top band first) and small VT323 OSD signs (top band first,
    lower band above the captions as the fallback). Nothing is drawn in the centre KEEP_OUT box; section changes are
    edge-only channel-switch glitches (margin noise bars + a channel number in a free corner)."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, style="screen", ch="", sound="crt", vol=0.30):
        labels.append(dict(t0=t0, t1=t1, html=text, ch=ch, style=style, py=TOP_Y,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, ch, sound="chan", vol=0.26):
        t = BT[block]["t0"]
        turns.append(dict(t=t, ch=ch, heads=heads_for(t - 0.1, t + 0.7)))
        sfx.append((sound, t - 0.05, vol))

    # hook: "Gebu macam ni, tinggi macam ni, lebar macam ni, fluffy macam ni."
    lab(0.0, tl(19.00), "Gebu • tinggi • <b>fluffy</b>", ch="01", vol=0.34)
    # "Tak sangka bantal segebu macam ni, besar macam ni,"
    lab(tl(0.52) - 0.05, tl(3.94), "Tak sangka <b>segebu</b> ni", style="osd", ch="▶", sound="osd", vol=0.20)
    turn("saiz", "02")
    # "Saiz dia 70 ataupun 75cm"
    lab(tl(11.54) - 0.06, tl(13.40), "± <b>70–75 cm</b>", ch="02", vol=0.30)
    turn("gebu", "03")
    # "Gebu sangat-sangat korang."
    lab(tl(20.44) - 0.06, tl(21.96), "<b>Gebu</b> sangat-sangat", style="osd", ch="★", sound="osd", vol=0.20)
    # CTA: "Cepat-cepat tengok dekat bawah, check out satu."
    lab(tl(23.74) - 0.06, BT["end"]["t0"] + 0.1, "Tengok <b>beg kuning</b> 👇", style="osd", ch="▶", sound="osd", vol=0.22)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing Bambam", sub="teman me-time atas katil 📺",
               chips=["± 70–75 cm", "gebu", "fluffy"], cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("crt", e0 - 0.02, 0.3))
    sfx.append(("osd", e0 + 0.6, 0.2))
    return labels, turns, end, sfx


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
    labels, turns, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, turns=turns, end=end,
                rec=dict(rect=REC_RECT, hidden=rec_hidden()),
                prog_hidden=rec_hidden((SAFE_L, SAFE_T, CW - SAFE_R, SAFE_T + 16)),
                blocks=[dict(name=b["name"], t0=b["t0"], dur=b["dur"]) for b in BLOCKS])
    with open(os.path.join(OUT, "edl.json"), "w") as f:
        json.dump(dict(data, sfx=sfx, heads_tl=[(round(i * 0.25, 2), heads_for(i * 0.25, i * 0.25 + 0.01))
                                                for i in range(int(TOTAL / 0.25) + 1)],
                       faces_tl=[(round(i * 0.25, 2), faces_for(i * 0.25, i * 0.25 + 0.01))
                                 for i in range(int(TOTAL / 0.25) + 1)],
                       keep_out=KEEP_OUT,
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
