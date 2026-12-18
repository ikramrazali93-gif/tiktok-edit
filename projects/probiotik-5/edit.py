#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 5 ("Ramai dah repeat"), "polaroid scrapbook"
look. Combined from three takes (IMG_4857 + IMG_4858 + IMG_4862, same outfit and day; see build_comb.py):
"Ramai dah repeat order, hampa takkan, hampa tak pernah try lagi? | Ini dia probiotik, ni dia. | [jar close-up, music]
Banyak kali dah, kan, tekan check out kan. | Korang yang memang dah pernah guna, buat stok, boleh makan." The
graphics layer is a HyperFrames (HTML + GSAP) composition: cream paper-strip captions held by two kraft-tape pieces,
a peach marker swipe behind the spoken word; a hook polaroid note (doodled jar + repeat arrows in the photo square,
"Ramai dah…" -> "repeat order!" with a marker circle -> "tak pernah try lagi?" with a marker underline); a product
polaroid "Ini dia / Probiotik" with a doodled capsule that flips to hand-drawn tick boxes "Banyak kali" / "Check out"
ticking on her words; mini polaroid stickers (shutter flash) on cuts; a kraft-tape progress strip in the left
margin; and an end card (polaroid title card "Ramai dah repeat / Probiotik" + brown "TEKAN BEG KUNING 🛒" pill).
Kalam 400/700 (marker) + Nunito 800/900 (OFL, bundled); warm peach + brown + cream, kraft tape, marker doodles.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; generic product name only; NO health or
efficacy claims (berkesan / berbaloi / voucher / diskaun / promo / harga lines all cut; only her repeat-order,
"dah pernah guna", "buat stok, boleh makan" words); few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are times of the combined master, same timeline as the combined proxy):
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
# Source = <work>/master1080.mp4 built by build_comb.py (hard cuts between takes). Combined times, source in []:
#    0.00- 2.77  IMG_4857 [ 4.44- 7.21]  "(Ya,) Ramai dah repeat order, hampa takkan, hampa tak pernah try lagi. (Ambil…)"
#    2.77- 5.21  IMG_4858 [12.58-15.02]  "Ini dia probiotik, ni dia. (haa… Jadi kalau usus…)"
#    5.21- 8.91  IMG_4858 [32.90-36.60]  jar close-up (her hand holds it to the lens); spoken price line -> picture only
#    8.91-11.17  IMG_4857 [ 0.00- 2.26]  "Banyak kali dah, kan, tekan check out kan. (Nampak voucher…)"  (shaky picture:
#                                          its audio is laid over the jar close-up instead)
#   11.17-14.30  IMG_4862 [ 2.20- 5.33]  "(…je.) Korang yang memang dah pernah guna, (yang memang guna berkesan…)"
#   14.30-16.14  IMG_4862 [19.82-21.66]  "Buat stok, boleh makan. (InsyaAllah memang berkesan…)"
#   16.14-18.74  IMG_4857 [13.45-16.05]  "(…harga diskaun.)" price talk -> picture only (thumbs up), MUTED, end card
# Cut tests (large-v3 on each exact range): 4.44 drops "Ya"; 7.21 keeps "lagi." without "Ambil"; 15.02 drops the
# "haa" tail; 2.26 sits in the silence before "Nampak voucher"; 5.33 keeps "guna." without "yang memang guna
# berkesan" (claim -> CUT); 21.66 sits in the silence before "InsyaAllah memang berkesan" (claim -> CUT).
# 4858 "Ni, ramai dah repeat order" (22.24-23.74) repeats the hook word for word -> dropped (user rule: no repeats).
# Her face is behind the veil, so laying a line's audio over another shot has no lip-sync issue.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Ramai dah | repeat order, hampa takkan, hampa tak pernah try lagi?"  (punch-in on "repeat")
    dict(name="hook", a="same", v=[(0.06, 0.76, 1, 1.0), (0.76, 2.77, 1, 1.06)]),
    # "Ini dia probiotik, ni dia."  (she holds the jar up)
    dict(name="probiotik", a="same", v=[(2.79, 5.21, 1, 1.0)]),
    # jar close-up, music only (product polaroid)
    dict(name="showcase", a=None, v=[(5.25, 6.65, 1, 1.0)]),
    # "Banyak kali dah, kan, tekan check out kan."  (her audio over the same close-up; the card ticks on her words)
    dict(name="checkout", a=[(8.91, 11.17)], v=[(6.65, 8.91, 1, 1.0)]),
    # "Korang yang memang dah pernah guna,"  (she points at the jar on her palm)
    dict(name="korang", a="same", v=[(11.21, 14.30, 1, 1.0)]),
    # "Buat stok, boleh makan."  (a crew hand holds the jar to the lens)
    dict(name="stok", a="same", v=[(14.30, 16.14, 1, 1.0)]),
    # end card: her with the jar and a thumbs up (picture of the cut price line), music only
    dict(name="cta", a=None, v=[(16.16, 18.72, 1, 1.0)]),
]


# hand-checked words (combined times) from the 20 ms voice-band energy dips + large-v3 / medium word times
WORDS = [
    ("Ramai", 0.10, 0.48), ("dah", 0.50, 0.72), ("repeat", 0.78, 1.02), ("order,", 1.02, 1.28), ("hampa", 1.30, 1.46),
    ("takkan,", 1.48, 1.80), ("hampa", 1.84, 1.98), ("tak", 2.00, 2.10), ("pernah", 2.10, 2.24), ("try", 2.24, 2.46),
    ("lagi?", 2.48, 2.74),
    ("Ini", 2.83, 3.06), ("dia", 3.08, 3.32), ("probiotik,", 3.40, 4.05), ("ni", 4.10, 4.36), ("dia.", 4.44, 4.95),
    ("Banyak", 8.93, 9.25), ("kali", 9.29, 9.50), ("dah,", 9.50, 9.72), ("kan,", 9.74, 9.90), ("tekan", 9.92, 10.20),
    ("check", 10.22, 10.36), ("out", 10.38, 10.62), ("kan.", 10.70, 10.98),
    ("Korang", 11.27, 11.77), ("yang", 11.79, 12.37), ("memang", 12.41, 12.75), ("dah", 12.77, 13.33),
    ("pernah", 13.37, 13.69), ("guna,", 13.71, 14.25),
    ("Buat", 14.34, 14.56), ("stok,", 14.60, 14.80), ("boleh", 15.30, 15.72), ("makan.", 15.84, 16.12),
]
BREAK_BEFORE = {12.77, 14.34}  # forced caption chunk starts (combined times)
SKIP_CHUNKS = {8.93}           # "Banyak kali dah, kan, tekan check out kan." is shown by the product polaroid's ticks
KEYWORDS = {"PROBIOTIK", "STOK", "GUNA"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses and the jar when it is at her face) read once
# from a gridded combined-proxy sheet (work dir headgrid.jpg), fractions of the frame (x0, y0, x1, y1), padded HP.
# Close-up / crew-hand shots: the jar (cap + label) is its own box, her blurred head another.
_RAW = [
    (0.1, (0.36, 0.21, 0.80, 0.58)), (0.5, (0.36, 0.21, 0.82, 0.58)), (0.9, (0.32, 0.20, 0.84, 0.58)),
    (1.3, (0.29, 0.18, 0.85, 0.57)), (1.7, (0.30, 0.17, 0.83, 0.56)), (2.1, (0.30, 0.17, 0.80, 0.55)),
    (2.5, (0.30, 0.17, 0.83, 0.56)),
    (2.9, (0.20, 0.23, 0.77, 0.56)), (3.3, (0.17, 0.23, 0.70, 0.56)), (3.7, (0.20, 0.23, 0.77, 0.56)),
    (4.1, (0.27, 0.23, 0.77, 0.56)), (4.5, (0.27, 0.22, 0.78, 0.56)), (4.9, (0.30, 0.21, 0.80, 0.56)),
    (5.3, (0.28, 0.00, 0.82, 0.62)), (5.7, (0.30, 0.04, 0.83, 0.62)), (6.1, (0.26, 0.00, 0.82, 0.62)),
    (6.5, (0.20, 0.00, 0.82, 0.62)), (6.9, (0.22, 0.04, 0.82, 0.62)), (7.3, (0.22, 0.02, 0.82, 0.62)),
    (7.7, (0.28, 0.02, 0.85, 0.62)), (8.1, (0.31, 0.06, 0.88, 0.62)), (8.5, (0.29, 0.02, 0.88, 0.62)),
    (8.9, (0.29, 0.02, 0.88, 0.62)),
    (11.3, (0.14, 0.20, 0.62, 0.58)), (11.3, (0.62, 0.42, 0.94, 0.61)), (11.7, (0.16, 0.20, 0.62, 0.58)),
    (11.7, (0.64, 0.43, 0.90, 0.61)), (12.1, (0.12, 0.20, 0.68, 0.60)), (12.1, (0.65, 0.46, 0.86, 0.62)),
    (12.5, (0.26, 0.19, 0.78, 0.58)), (12.5, (0.68, 0.44, 0.92, 0.61)), (12.9, (0.29, 0.18, 0.84, 0.56)),
    (12.9, (0.86, 0.44, 1.00, 0.62)), (13.3, (0.26, 0.16, 0.78, 0.55)), (13.3, (0.86, 0.44, 1.00, 0.62)),
    (13.7, (0.26, 0.16, 0.81, 0.56)), (13.7, (0.84, 0.44, 1.00, 0.62)), (14.1, (0.22, 0.19, 0.74, 0.58)),
    (14.1, (0.82, 0.44, 1.00, 0.62)),
    (14.5, (0.02, 0.03, 0.70, 0.40)), (14.5, (0.21, 0.25, 0.59, 0.62)), (14.9, (0.16, 0.04, 0.61, 0.51)),
    (14.9, (0.46, 0.03, 0.98, 0.40)), (15.3, (0.14, 0.04, 0.58, 0.53)), (15.3, (0.52, 0.02, 1.00, 0.39)),
    (15.7, (0.22, 0.12, 0.71, 0.64)), (15.7, (0.59, 0.04, 1.00, 0.39)), (16.1, (0.32, 0.17, 0.74, 0.64)),
    (16.1, (0.69, 0.09, 1.00, 0.46)),
    (16.3, (0.13, 0.20, 0.80, 0.58)), (16.9, (0.15, 0.20, 0.80, 0.58)), (17.5, (0.20, 0.20, 0.80, 0.58)),
    (18.1, (0.22, 0.20, 0.80, 0.58)), (18.6, (0.24, 0.20, 0.80, 0.58)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4-0.8s apart: look a little further either side
# preferred centres (px): title card in the top band above her head, hook / product card + captions low
TOP_Y, LOW_Y, CAP_Y = 250, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under her voice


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
    chunks = [ch for ch in chunks if bend("hook") - 0.1 <= ch[0]["s"] < BT["cta"]["t0"] - 0.1
              and ch[0]["src"] not in SKIP_CHUNKS]   # hook = polaroid note, checkout line = product polaroid ticks
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        end = ch[-1]["e"] + (0.55 if last else 0.22)   # last line ends at the file end: hold it into the end card
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"] + (0.5 if last else 0))   # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), polaroid-scrapbook language, her words or the generic product name only:
      - hook: polaroid note in the bottom band (no captions then): "Ramai dah…" header, the marker line flips
        "repeat order!" (marker circle drawn round "repeat", repeat arrows drawn round the doodled jar) ->
        "tak pernah try lagi?" (peach marker underline swipes in on "try")
      - jar close-up (music only) + "Banyak kali dah, kan, tekan check out kan.": product polaroid "Ini dia /
        Probiotik" with a doodled capsule; it flips to tick boxes "Banyak kali" / "Check out" that tick exactly on
        her words "kali" and "out" (that card is the caption for that line)
      - end card: polaroid title card "Ramai dah repeat / Probiotik" (top band) + brown "TEKAN BEG KUNING 🛒" pill
    Nothing is drawn in the centre KEEP_OUT box; cuts get mini polaroid stickers (top-left, kept off her head)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="shutter", vol=0.16):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.04, vol))

    # HOOK "Ramai dah repeat order, hampa takkan, hampa tak pernah try lagi?"
    beats = [0.06, tl(0.78) - 0.03, tl(1.84) - 0.03]
    circ = tl(0.80)
    swipe = tl(2.24) - 0.02
    lab("note", 0.06, bend("hook") - 0.04, head="Ramai dah…", words=["repeat order!", "tak pernah try lagi?"],
        beats=beats, circ=circ, swipe=swipe, py=CAP_Y - 30, sound="shutter", vol=0.24)
    sfx += [("tick", beats[1], 0.24), ("tick", beats[2], 0.24), ("pop", swipe, 0.18)]
    mark(BT["probiotik"]["t0"], "heart")
    # jar close-up + "Banyak kali dah, kan, tekan check out kan.": product polaroid, tick boxes on her words
    s0 = BT["showcase"]["t0"]
    ticks = [tl(9.29) - 0.02, tl(10.38) - 0.02]
    lab("polaroid", s0 + 0.16, tl(10.98) + 0.14, head="Ini dia", main="Probiotik", items=["Banyak kali", "Check out"],
        rows_at=tl(8.93) - 0.12, ticks=ticks, py=CAP_Y - 24, sound="shutter", vol=0.26)
    sfx += [("pop", s0 + 0.2, 0.22), ("tick", tl(8.93) - 0.1, 0.22)] + [("stamp", t, 0.30) for t in ticks]
    mark(BT["korang"]["t0"], "star")
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...boleh makan.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Probiotik", head="Ramai dah repeat",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("ding", c0 + 0.3, 0.18)]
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
