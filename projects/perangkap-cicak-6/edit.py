#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 4 (IMG_4869),
"Detective case file" look. Angle: SPOT THE SIGNS: the clip opens on gecko droppings along a wall ledge ("Ni tahi
cicak, tu tahi cicak"), then "what can we do?" -> the trap, bait included, it goes in to eat and gets stuck, one box
has many, "rumah kita memang tak lari daripada cicak dengan lipas". The graphics layer is a HyperFrames (HTML +
GSAP) composition: manila case-file tabs and evidence tags, black ink type (Oswald + Archivo Narrow), red-pen
accents (underline under the spoken word, ink stamps), a small magnifier icon, caution-tape trim on the caption
strip / hook tag / CTA, evidence-photo corner brackets in the top corners on cuts, a red-pen case timeline
(progress) in the left strip.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo / "ambil laju" lines; generic
product name only; no claims beyond what she says (no "hapus terus", nothing about health/hygiene); few compact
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
# One 34.3s take. 0.0-3.4: handheld close-up of a white wall ledge with gecko droppings; 3.4-4.2: the camera swings
# away (past a car); 4.2-7.0: wide shot walking in on her seated on a chair on the grass; 7.0-34.3: medium shots of
# her with the red paper-house trap, the strip of bait sachets and the green box. Her lav mic carries all speech.
# Speech (checked with Whisper medium + large-v3 per chunk, prompted and unprompted, + the loudness envelope):
#   0.00-3.10  "(Ni) tahi cicak. Ni tahi cicak. Tu tahi cicak."   (dialect "tai cicok"; the first "Ni" is cut off
#              by the start of the recording)
#   3.43-4.70  "Lepas tu kita nak buat apa sekarang ni?"            (Whisper: "dah buat pok/pot": dialect "gapo")
#   4.90-5.02  "Ha?"                                               -> CUT
#   5.58-6.88  "Apa kita boleh buat?"
#   7.00-8.36  "Ada ni... (held sound)"                            -> CUT (the held vowel runs to 8.36)
#   8.41-10.34 "Perangkap cicak dengan perangkap lipas ni."
#   10.36-11.30 "Ya Allah."                                        -> CUT
#   12.13-14.84 "Yang ni dah dapat sekali dengan umpan dia."
#   15.17-18.20 "Letak ni, buka gam, dia akan masuk dekat dalam sini."
#   19.08-21.30 "Dia nak makan. Lepas tu tiba-tiba dia lekat."
#   21.70-24.15 "Okey. Oh. Jadi tekan dekat beg kuning."           -> CUT (fillers; the CTA is said again below)
#   24.17-25.30 "Tekan tu dekat beg kuning."                       -> used as the closing CTA (the "T" burst starts at 24.20)
#   25.41-26.84 "Satu kotak ni ada banyak tau."
#   27.94-28.20 "Ha"                                               -> CUT
#   28.21-29.03 "Boleh guna kat rumah."
#   29.12-29.40 "apa"                                              -> CUT (particle)
#   29.69-32.30 "Rumah kita memang tak lari daripada cicak dengan lipas ni."
#   32.41-32.62 "kita kan"                                         -> CUT
#   33.55-34.11 "Ambil laju-laju."                                 -> CUT (urgency line); its picture is reused
#              muted under the end card
# Her face is behind the veil, so moving an audio line onto nearby picture shows no lip mismatch.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: the droppings. Punch in a little on each "ni" / "tu" as she points the camera along the ledge.
    dict(name="hook", a="same", v=[(0.00, 0.95, 1, 1.0), (0.95, 1.90, 1, 1.07), (1.90, 3.40, 1, 1.14)]),
    # "Lepas tu kita nak buat apa sekarang ni? | Apa kita boleh buat?" over the wide shot walking in on her
    # (the swing past the car is dropped; picture starts at 4.29 once the wide shot has settled)
    dict(name="bridge", a=[(3.43, 4.72), (5.58, 6.88)], v=[(4.29, 6.88, 1, 1.0)]),
    # "Perangkap cicak dengan perangkap lipas ni."
    dict(name="reveal", a="same", v=[(8.41, 10.34, 1, 1.12)]),
    # "Yang ni dah dapat sekali dengan umpan dia. | Letak ni, buka gam, dia akan masuk dekat dalam sini."
    dict(name="umpan", a="same", v=[(12.13, 15.10, 1, 1.0), (15.10, 18.20, 1, 1.06)]),
    # "Dia nak makan. Lepas tu tiba-tiba dia lekat."
    dict(name="lekat", a="same", v=[(19.08, 21.30, 1, 1.0)]),
    # "Satu kotak ni ada banyak tau."
    dict(name="kotak", a="same", v=[(25.41, 26.84, 1, 1.05)]),
    # "Boleh guna kat rumah."
    dict(name="guna", a="same", v=[(28.21, 29.03, 1, 1.0)]),
    # "Rumah kita memang tak lari daripada cicak dengan lipas ni."
    dict(name="rumah", a="same", v=[(29.69, 32.30, 1, 1.0)]),
    # CTA "Tekan tu dekat beg kuning." (said at 24.20) over the picture that follows "rumah" (she lowers the trap)
    dict(name="cta", a=[(24.17, 25.30)], v=[(32.30, 33.43, 1, 1.0)]),
    # end card: her putting the box down, slowed a little, "ambil laju-laju" muted
    dict(name="end", a=None, v=[(33.43, 34.30, 0.62, 1.0)]),
]


# hand-checked words (source times); standard spelling for dialect words (she says "tai cicok", "lipah", "gapo")
WORDS = [
    ("Tahi", 0.02, 0.10), ("cicak.", 0.10, 0.54), ("Ni", 0.56, 1.04), ("tahi", 1.04, 1.36), ("cicak.", 1.36, 1.84),
    ("Tu", 1.90, 2.38), ("tahi", 2.38, 2.68), ("cicak.", 2.68, 3.10),
    ("Lepas", 3.45, 3.54), ("tu", 3.54, 3.58), ("kita", 3.58, 3.76), ("nak", 3.76, 3.92), ("buat", 3.92, 4.04),
    ("apa", 4.04, 4.18), ("sekarang", 4.18, 4.42), ("ni?", 4.42, 4.64),
    ("Apa", 5.62, 6.06), ("kita", 6.06, 6.20), ("boleh", 6.20, 6.50), ("buat?", 6.50, 6.74),
    ("Perangkap", 8.44, 8.78), ("cicak", 8.78, 9.14), ("dengan", 9.14, 9.22), ("perangkap", 9.22, 9.66),
    ("lipas", 9.66, 10.14), ("ni.", 10.14, 10.30),
    ("Yang", 12.16, 12.26), ("ni", 12.26, 12.44), ("dah", 12.44, 12.76), ("dapat", 12.76, 13.22),
    ("sekali", 13.22, 13.52), ("dengan", 13.52, 13.80), ("umpan", 13.80, 14.52), ("dia.", 14.52, 14.74),
    ("Letak", 15.20, 15.48), ("ni,", 15.48, 15.58), ("buka", 15.58, 15.96), ("gam,", 15.96, 16.16),
    ("dia", 16.16, 16.36), ("akan", 16.36, 16.50), ("masuk", 16.50, 16.82), ("dekat", 16.82, 17.06),
    ("dalam", 17.06, 17.30), ("sini.", 17.30, 17.90),
    ("Dia", 19.13, 19.22), ("nak", 19.22, 19.30), ("makan.", 19.30, 19.60), ("Lepas", 19.63, 19.87),
    ("tu", 19.87, 19.95), ("tiba-tiba", 19.95, 20.25), ("dia", 20.25, 20.48), ("lekat.", 20.74, 21.24),
    ("Tekan", 24.20, 24.48), ("tu", 24.48, 24.55), ("dekat", 24.55, 24.73), ("beg", 24.73, 24.87),
    ("kuning.", 24.87, 25.17),
    ("Satu", 25.44, 25.64), ("kotak", 25.64, 25.88), ("ni", 25.88, 25.96), ("ada", 25.96, 26.24),
    ("banyak", 26.24, 26.58), ("tau.", 26.58, 26.76),
    ("Boleh", 28.22, 28.34), ("guna", 28.34, 28.52), ("kat", 28.52, 28.60), ("rumah.", 28.60, 28.96),
    ("Rumah", 29.72, 29.86), ("kita", 29.86, 30.00), ("memang", 30.00, 30.18), ("tak", 30.18, 30.38),
    ("lari", 30.38, 30.72), ("daripada", 30.72, 31.08), ("cicak", 31.08, 31.48), ("dengan", 31.48, 31.60),
    ("lipas", 31.60, 32.06), ("ni.", 32.06, 32.22),
]
BREAK_BEFORE = {0.56, 1.90, 4.04, 5.62, 9.14, 15.20, 16.16, 16.82, 19.63, 30.72}   # forced caption chunk starts (source times)
KEYWORDS = {"TAHI", "CICAK", "LIPAS", "PERANGKAP", "UMPAN", "GAM", "LEKAT", "KOTAK", "BANYAK", "RUMAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (incl. the face veil and glasses) read from gridded proxy frames (fractions of the frame: x0, y0,
# x1, y1), padded ~0.04 each side. 0-3.4s is the wall close-up (nobody in frame), so no boxes there. Checked by
# drawing them on the frames (work dir headcheck.jpg). The composition keeps every graphic HEAD_MARGIN px clear.
HEADS = [
    (4.2, (0.27, 0.15, 0.50, 0.33)), (4.4, (0.38, 0.27, 0.60, 0.44)), (4.5, (0.38, 0.30, 0.62, 0.48)),
    (5.0, (0.45, 0.33, 0.67, 0.48)), (5.5, (0.31, 0.28, 0.64, 0.48)), (6.0, (0.25, 0.25, 0.63, 0.49)),
    (6.5, (0.27, 0.27, 0.71, 0.53)), (7.0, (0.29, 0.36, 0.67, 0.63)), (7.5, (0.38, 0.43, 0.66, 0.62)),
    (8.0, (0.39, 0.42, 0.67, 0.61)), (8.5, (0.40, 0.40, 0.68, 0.60)), (9.0, (0.40, 0.37, 0.70, 0.58)),
    (9.5, (0.44, 0.30, 0.76, 0.53)), (10.0, (0.42, 0.26, 0.79, 0.51)), (10.5, (0.40, 0.21, 0.79, 0.48)),
    (11.0, (0.42, 0.19, 0.80, 0.46)), (11.5, (0.45, 0.18, 0.84, 0.48)), (12.0, (0.50, 0.15, 0.87, 0.42)),
    (12.5, (0.40, 0.12, 0.79, 0.42)), (13.5, (0.29, 0.13, 0.67, 0.42)), (14.5, (0.38, 0.14, 0.75, 0.43)),
    (15.5, (0.38, 0.14, 0.73, 0.43)), (16.5, (0.25, 0.12, 0.64, 0.42)), (17.5, (0.31, 0.09, 0.75, 0.40)),
    (18.5, (0.34, 0.07, 0.75, 0.40)), (19.5, (0.25, 0.12, 0.64, 0.41)), (20.5, (0.29, 0.13, 0.67, 0.41)),
    (21.5, (0.27, 0.13, 0.67, 0.41)), (22.5, (0.21, 0.14, 0.58, 0.44)), (23.5, (0.23, 0.15, 0.60, 0.44)),
    (24.5, (0.27, 0.15, 0.67, 0.45)), (25.5, (0.34, 0.15, 0.71, 0.46)), (26.5, (0.29, 0.14, 0.71, 0.44)),
    (27.0, (0.39, 0.13, 0.79, 0.45)), (27.5, (0.36, 0.17, 0.75, 0.46)), (28.0, (0.42, 0.18, 0.84, 0.46)),
    (28.5, (0.31, 0.20, 0.73, 0.50)), (29.0, (0.36, 0.21, 0.77, 0.50)), (29.5, (0.40, 0.20, 0.83, 0.50)),
    (30.0, (0.42, 0.20, 0.83, 0.49)), (30.5, (0.44, 0.18, 0.87, 0.47)), (31.0, (0.48, 0.15, 0.89, 0.46)),
    (31.5, (0.44, 0.13, 0.85, 0.44)), (32.0, (0.42, 0.11, 0.84, 0.41)), (32.5, (0.38, 0.09, 0.81, 0.40)),
    (33.0, (0.40, 0.08, 0.85, 0.40)), (33.5, (0.34, 0.06, 0.79, 0.41)), (34.0, (0.25, 0.08, 0.71, 0.41)),
]
HEAD_PAD = 0.75         # samples are 0.5-1s apart: look a little further either side
# preferred centres (px): tabs in the top band, slim tags just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 250, 1366, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.32, 0.07   # music.wav gain alone / under her voice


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
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1]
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
    """Few, compact labels (user rule), case-file language:
      - hook: an evidence tag "BUKTI #1 -> #2 -> #3 | Tahi cicak" (top band; the wall shot has nobody in it), the
        number ticking up on each "tahi cicak"
      - reveal: a manila folder tab "TINDAKAN | Perangkap cicak & lipas" (top band)
      - "umpan": a red ink stamp "Umpan ✓ ada sekali"
      - "lekat": a small red ink stamp "LEKAT!"
      - "Satu kotak ni ada banyak": an evidence tag "1 kotak | banyak keping"
      - "Rumah kita memang tak lari...": a case note with a magnifier "Nampak tahi? Letak perangkap situ"
      - end card: folder tab (top band) + yellow caution-tape CTA plate
    Nothing is drawn in the centre KEEP_OUT box; cuts get evidence-photo corner brackets in the top corners."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="paper", vol=0.30, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, sound="shutter", vol=0.22):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.02, vol))

    # HOOK  "(Ni) tahi cicak. Ni tahi cicak. Tu tahi cicak."  number ticks on each "tahi"
    ticks = [tl(1.04) - 0.03, tl(2.38) - 0.03]
    lab("evid", 0.12, bend("hook") - 0.05, no=["#1", "#2", "#3"], ticks=ticks, kicker="Bukti",
        main="Tahi cicak", py=TOP_Y, sound="paper", vol=0.32)
    sfx += [("pen", t, 0.26) for t in ticks]
    mark(BT["bridge"]["t0"])
    # "Perangkap cicak dengan perangkap lipas ni."
    lab("tab", tl(8.44) - 0.05, bend("reveal") + 0.05, tabtx="Tindakan", main="Perangkap cicak & lipas",
        main2="Perangkap cicak<br>&amp; lipas",
        py=TOP_Y, sound="paper", vol=0.30)
    mark(BT["reveal"]["t0"])
    # "... dapat sekali dengan umpan dia."
    lab("stamp", tl(13.80) - 0.04, tl(15.20) - 0.05, main="Umpan ✓", sub="ada sekali", rot=-5, py=LOW_Y,
        sound="stamp", vol=0.34)
    # "... tiba-tiba dia lekat."
    lab("stamp", tl(20.74) - 0.04, bend("lekat") - 0.04, main="Lekat!", sub=None, rot=4, py=LOW_Y,
        sound="stamp", vol=0.34)
    mark(BT["lekat"]["t0"])
    # "Satu kotak ni ada banyak tau."
    lab("tag", tl(25.64) - 0.05, bend("guna") - 0.05, kicker="1 kotak", main="Banyak keping", py=LOW_Y,
        sound="paper", vol=0.30)
    mark(BT["kotak"]["t0"])
    # "Rumah kita memang tak lari daripada cicak dengan lipas ni."  -> the angle tip (case note)
    lab("note", tl(29.86), bend("rumah") - 0.05, kicker="Tip siasatan", main="Nampak tahi?",
        sub="Letak perangkap situ 📍", py=TOP_Y, sound="pen", vol=0.30)
    mark(BT["rumah"]["t0"])
    e0 = BT["cta"]["t0"]
    end = dict(t0=e0, t1=TOTAL, tabtx="Fail kes", main="Perangkap cicak & lipas",
               main2="Perangkap cicak<br>&amp; lipas", cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL),
               pulse=tl(24.22) - 0.04, pulse2=tl(24.87) - 0.04)
    sfx += [("paper", e0 - 0.02, 0.26), ("stamp", e0 + 0.45, 0.20), ("ding", tl(24.87), 0.16)]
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
