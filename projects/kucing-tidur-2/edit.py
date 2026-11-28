#!/usr/bin/env python3
"""Edit for the sleeping calico-cat plush pillow (floral-print body), take 2 of 3 (IMG_3080), "Teh petang bunga
vintaj" look. Hook: her gift line ("Bagi ada dekat anak buah kan, confirm anak buah senyum.") J-cut over the cat
pushed up to the camera, then "Sayang mak su, dia cakap kan." Caption angle: a gift for nieces and nephews
(different from take 1, "teman tidur anak", and from the older video). The graphics layer is a HyperFrames
(HTML + GSAP) composition: cream lace-doily cards with a teacup badge, sage tea-bag tags on a string, ditsy
five-petal flowers like the print on the cat's body, a vine progress line with a teacup riding it, edge-only
"garland" accents (corner flower sprigs + soft cream vignette) and a compact doily end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft tea-time music bed + SFX (ffmpeg)
  2. comp/data.js  - captions, labels, garland accents, end card + her head boxes for each of them (this script)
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
# One 42.1s handheld shot outdoors: she hugs the sleeping calico-cat pillow (floral body, little tail), talks about
# giving it to her nieces and nephews, lists the other animals in the range, pushes the cat up to the camera, then
# shows it as a back rest. Her face is covered by the niqab, so J-cuts never show a lip mismatch.
# Cut: "Confirm anak buah pun happy" (repeat), "Comel macam ni, siapa dia tak happy" (repeat), "Ok", the 0.6s pause
# after "kucing ke", "Ada comel macam ni" (repeat), the hummed "tu taing taing taing", the filler "Kan?", pauses.
# No price talk in this clip.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (gift line, moved first): "Bagi ada dekat anak buah | kan, confirm anak buah senyum."  (the 0.3s pause
    # inside cut) J-cut: the first 1.7s show the cat pushed up to the camera (src 22.3s), then her with the cat.
    dict(name="hook", a=[(6.42, 8.10), (8.42, 9.97)], v=[(22.30, 23.98, 1, 1.0), (8.42, 9.97, 1, 1.0)]),
    # "Sayang mak su, dia cakap kan."  (what the niece says)
    dict(name="maksu", a="same", v=[(12.42, 14.66, 1, 1.06)]),
    # "Saya tak sangka bantal yang comel macam ni | boleh buat orang senyum dan happy."  (her opening line)
    dict(name="sangka", a="same", v=[(0.00, 4.30, 1, 1.0), (4.30, 6.02, 1, 1.05)]),
    # "Korang boleh tengok, dia ada macam-macam haiwan. Nak kucing ke, | nak domba macam kambing tu ke, ataupun nak
    # gajah ke, musang ke semua."  ("Ok" before it and the 0.6s pause after "kucing ke" cut)
    dict(name="haiwan", a=[(17.41, 21.88), (21.98, 26.27)], v=[(17.41, 21.88, 1, 1.0), (21.98, 26.27, 1, 1.05)]),
    # "Besar, lebar macam ni."
    dict(name="besar", a="same", v=[(27.60, 28.58, 1, 1.0)]),
    # "Badan pun lembut, kepala pun lembut."
    dict(name="lembut", a="same", v=[(30.37, 32.74, 1, 1.0)]),
    # "Boleh buat bantal tidur, boleh buat bantal peluk."
    dict(name="guna", a="same", v=[(32.74, 35.02, 1, 1.05)]),
    # "Alas belakang pun boleh juga ni, selesa."  (the cat right up at the camera)
    dict(name="alas", a="same", v=[(36.31, 38.98, 1, 1.0)]),
    # CTA: "Korang tengok dekat bawah sekarang tau."
    dict(name="cta", a="same", v=[(39.02, 41.44, 1, 1.0)]),
    # end card over her holding the cat, gentle slow-mo (silent)
    dict(name="end", a=None, v=[(41.44, 42.04, 0.5, 1.0)]),
]

FIX = {"bantai": "bantal", "tahu": "tau", "kocing": "kucing", "size": "saiz"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    6.42: _w(("Bagi", 6.45, 7.06), ("ada", 7.06, 7.26), ("dekat", 7.26, 7.46), ("anak", 7.46, 7.74), ("buah", 7.74, 8.06)),
    8.42: _w(("kan,", 8.44, 8.66), ("confirm", 8.72, 8.98), ("anak", 8.98, 9.20), ("buah", 9.20, 9.38),
             ("senyum.", 9.38, 9.95)),
    12.42: _w(("\u201cSayang", 12.45, 13.10), ("mak", 13.10, 13.34), ("su!\u201d", 13.34, 13.54), ("dia", 13.58, 13.72),
              ("cakap", 13.72, 14.20), ("kan.", 14.24, 14.62)),
    0.00: _w(("Saya", 0.02, 0.68), ("tak", 0.68, 0.86), ("sangka", 0.86, 1.22), ("bantal", 1.22, 1.64), ("yang", 1.64, 1.80),
             ("comel", 1.80, 2.02), ("macam", 2.02, 2.26), ("ni", 2.26, 2.56), ("boleh", 2.56, 2.82),
             ("buat", 2.82, 2.98), ("orang", 3.00, 3.36), ("senyum", 3.36, 4.24)),
    4.30: _w(("dan happy.", 4.34, 5.95)),
    17.41: _w(("Korang", 17.45, 17.70), ("boleh", 17.70, 17.90), ("tengok,", 17.90, 18.24), ("dia", 18.24, 18.38),
              ("ada", 18.38, 18.58), ("macam-macam", 18.58, 19.56), ("haiwan.", 19.56, 20.26), ("Nak", 20.30, 20.84),
              ("kucing", 20.84, 21.30), ("ke,", 21.30, 21.84)),
    21.98: _w(("nak", 22.00, 22.22), ("domba", 22.22, 22.74), ("macam", 22.74, 22.96), ("kambing", 22.96, 23.40),
              ("tu ke,", 23.40, 23.68), ("ataupun", 23.68, 23.92), ("nak", 23.92, 24.16),
              ("gajah", 24.16, 24.68), ("ke,", 24.68, 25.22), ("musang", 25.38, 25.68), ("ke", 25.68, 25.94),
              ("semua.", 25.94, 26.26)),
    27.60: _w(("Besar,", 27.68, 27.92), ("lebar", 28.00, 28.20), ("macam", 28.20, 28.38), ("ni.", 28.38, 28.56)),
    30.37: _w(("Badan", 30.40, 31.10), ("pun", 31.10, 31.30), ("lembut,", 31.30, 31.56), ("kepala", 31.64, 31.90),
              ("pun", 31.90, 32.20), ("lembut.", 32.20, 32.70)),
    32.74: _w(("Boleh", 32.82, 33.20), ("buat", 33.20, 33.32), ("bantal", 33.32, 33.58), ("tidur,", 33.58, 34.02),
              ("boleh", 34.12, 34.22), ("buat", 34.22, 34.34), ("bantal", 34.34, 34.60), ("peluk.", 34.60, 34.98)),
    36.31: _w(("Alas", 36.35, 36.62), ("belakang", 36.62, 36.94), ("pun", 36.94, 37.08), ("boleh", 37.08, 37.26),
              ("juga", 37.26, 37.44), ("ni,", 37.44, 38.08), ("selesa.", 38.22, 38.95)),
    39.02: _w(("Korang", 39.06, 39.64), ("tengok", 39.66, 39.94), ("dekat", 39.98, 40.84), ("bawah", 40.84, 41.06),
              ("sekarang", 41.06, 41.30), ("tau.", 41.30, 41.42)),
}
DROP = []
BREAK_BEFORE = {8.44, 13.58, 1.80, 2.56, 18.24, 20.30, 23.68, 25.38, 31.64, 34.12, 37.44, 39.98}   # forced caption chunk starts
KEYWORDS = {"ANAK", "BUAH", "SENYUM.", "SENYUM", "DAN HAPPY.", "COMEL", "HAIWAN.", "KUCING", "DOMBA", "KAMBING", "GAJAH",
            "MUSANG", "LEMBUT,", "LEMBUT.", "TIDUR,", "PELUK.", "SELESA.", "BESAR,", "LEBAR", "\u201cSAYANG", "SU!\u201d",
            "ALAS", "BAWAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them. Checked by drawing them on the frames (check.py sheet).
HEADS = [
    (0, (0.56, 0.26, 0.98, 0.51)), (1, (0.60, 0.28, 1.00, 0.53)), (2, (0.60, 0.27, 1.00, 0.53)),
    (3, (0.60, 0.27, 1.00, 0.51)), (4, (0.60, 0.27, 1.00, 0.51)), (5, (0.60, 0.27, 1.00, 0.51)),
    (6, (0.60, 0.28, 1.00, 0.51)), (7, (0.60, 0.28, 1.00, 0.51)), (8, (0.62, 0.28, 1.00, 0.52)),
    (9, (0.60, 0.28, 1.00, 0.52)), (10, (0.62, 0.27, 1.00, 0.53)), (11, (0.62, 0.27, 1.00, 0.53)),
    (12, (0.68, 0.25, 1.00, 0.53)), (13, (0.64, 0.25, 1.00, 0.56)), (14, (0.68, 0.24, 1.00, 0.56)),
    (15, (0.70, 0.24, 1.00, 0.56)), (16, (0.74, 0.23, 1.00, 0.51)), (17, (0.72, 0.23, 1.00, 0.51)),
    (18, (0.72, 0.23, 1.00, 0.49)), (19, (0.60, 0.24, 1.00, 0.51)), (20, (0.62, 0.25, 1.00, 0.51)),
    (21, (0.68, 0.25, 1.00, 0.51)), (22, (0.86, 0.23, 1.00, 0.46)), (23, (0.92, 0.23, 1.00, 0.46)),
    (24, (0.90, 0.12, 1.00, 0.42)), (25, (0.68, 0.18, 1.00, 0.41)), (26, (0.58, 0.26, 0.94, 0.45)),
    (27, (0.54, 0.28, 0.86, 0.45)), (28, (0.38, 0.28, 0.72, 0.45)), (29, (0.34, 0.26, 0.68, 0.49)),
    (30, (0.12, 0.20, 0.52, 0.49)), (31, (0.12, 0.16, 0.52, 0.41)), (32, (0.20, 0.18, 0.64, 0.46)),
    (33, (0.20, 0.18, 0.64, 0.46)), (34, (0.20, 0.18, 0.64, 0.46)), (35, (0.16, 0.14, 0.50, 0.43)),
    (36, (0.00, 0.08, 0.32, 0.43)), (37, (0.00, 0.04, 0.32, 0.41)), (38, (0.00, 0.00, 0.22, 0.41)),
    (39, (0.10, 0.16, 0.50, 0.45)), (40, (0.00, 0.22, 0.42, 0.51)), (41, (0.00, 0.22, 0.42, 0.51)),
    (42, (0.42, 0.24, 0.82, 0.51)),
]
# the cat's sleepy face (centre point, fractions): labels try to stay off it (a soft cost, below her head)
FACES = [
    (0, [(0.38, 0.40)]), (2, [(0.40, 0.40)]), (4, [(0.40, 0.40)]), (6, [(0.40, 0.40)]), (8, [(0.42, 0.42)]),
    (10, [(0.42, 0.42)]), (12, [(0.40, 0.43)]), (14, [(0.42, 0.43)]), (16, [(0.42, 0.38)]), (18, [(0.42, 0.38)]),
    (19, [(0.36, 0.40)]), (21, [(0.38, 0.40)]), (22, [(0.48, 0.32)]), (23, [(0.48, 0.32)]), (24, [(0.48, 0.34)]),
    (25, [(0.50, 0.42)]), (27, [(0.50, 0.43)]), (29, [(0.56, 0.47)]), (30, [(0.58, 0.48)]), (31, [(0.80, 0.47)]),
    (32, [(0.80, 0.42)]), (34, [(0.80, 0.42)]), (35, [(0.72, 0.40)]), (36, [(0.55, 0.36)]), (37, [(0.55, 0.34)]),
    (38, [(0.55, 0.36)]), (39, [(0.75, 0.40)]), (40, [(0.55, 0.44)]), (41, [(0.55, 0.44)]), (42, [(0.80, 0.46)]),
]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): cards and tags in the top band, captions low
TOP_Y, LOW_Y, CAP_Y = 280, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.34, 0.06   # tea-time bed alone / under her voice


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
                    or w["s"] - cur[-1]["e"] > 0.35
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
                        words=[dict(w=x["w"].strip(",."), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule): 3 lace-doily cards ("head") and 4 sage tea-bag tags ("line"), all preferring
    the top band (the tags hang on a string from it; the gap between the centre box and the captions is too small for
    them here). Nothing is drawn in the centre KEEP_OUT box; section changes are an
    edge-only "garland" accent (flower sprigs in the four corners + soft cream edge vignette), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound="tink", vol=0.30, block=None):
        """style 'head': lace-doily card (script kicker + Playfair headline), prefers the top band.
        style 'line': sage tea-bag tag on a string, also prefers the top band (beside her head when it is high)."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 20,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="bloom", vol=0.30):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.15, vol))

    # hook: "Bagi ada dekat anak buah kan, confirm anak buah senyum." -> "Sayang mak su, dia cakap kan."
    lab(0.05, BT["hook"]["dur"] - 0.04, "Hadiah untuk | <b>anak buah</b>", "dari mak su, mak ngah, pak long...",
        emoji="🎁", block="hook", vol=0.28)
    lab(0.06, BT["maksu"]["dur"] - 0.04, "\u201cSayang | <b>mak su!</b>\u201d", "confirm dia cakap", emoji="🥰",
        block="maksu", sound="chime", vol=0.24)
    turn("sangka")
    # "... dia ada macam-macam haiwan. Nak kucing ke, nak domba ... gajah ke, musang ke semua."
    lab(tl(18.38) - 0.05, tl(24.68) + 0.05, "Ada | <b>macam-macam haiwan</b>", "kucing · domba · gajah · musang",
        emoji="🐾", vol=0.28)
    turn("lembut")
    lab(tl(30.40) - 0.05, tl(32.70) + 0.05, "Lembut <b>satu badan</b>", emoji="☁️", style="line", sound="chime", vol=0.22)
    lab(tl(32.82) - 0.05, tl(34.98) + 0.03, "Bantal tidur + <b>bantal peluk</b>", emoji="🛏️", style="line",
        sound="chime", vol=0.22)
    lab(tl(36.35) - 0.05, tl(38.95) + 0.03, "Alas belakang, <b>selesa</b>", emoji="🪑", style="line", sound="chime",
        vol=0.22)
    lab(BT["cta"]["t0"] + 0.04, BT["cta"]["t0"] + BT["cta"]["dur"] - 0.03, "Tengok <b>beg kuning</b>", emoji="👇",
        style="line", sound="chime", vol=0.22)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bantal <b>Kucing Tidur</b>", script="hadiah comel untuk anak buah",
               lines="gebu · lembut · banyak haiwan", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("tink", e0 - 0.02, 0.24))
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
