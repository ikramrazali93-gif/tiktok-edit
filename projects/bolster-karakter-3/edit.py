#!/usr/bin/env python3
"""Edit for the purple & pink character bolster pillows, take 3 of 3 (IMG_3084), "Konsert lightstick" look.
Hook: her line "Bukan anak-anak aje, best peluk ni. Mama pun rasa nak peluk juga bantal macam ni." moved to the
front as a J-cut over the opening close-up of the two character heads. Caption angle: "bukan untuk anak je - mama
pun nak peluk" + a size guide by age (60cm for under-5s, 80cm for bigger kids). Take 1 was "hadiah birthday anak,
pilih ungu/pink", take 2 "hadiah senyum untuk anak / anak buah / anak murid": this one avoids the gift angle.
The two bolsters resemble well-known licensed characters: their names are never written or said anywhere
(labels, captions, cover, CAPTION.md, hashtags); they are "bolster karakter ungu & pink".
The graphics layer is a HyperFrames (HTML + GSAP) composition in a K-pop concert look: fan-banner cards (dark stage
glass with a neon lilac-to-pink rim and a glowing lightstick badge) that bounce up, lightstick tags that swing in
like a waved lightstick, captions on a dark stage pill where the spoken word lights up pink with a glowing orb
under it, edge-only accents (a stage-light flash along the top edge + confetti in the left margin), a gradient
progress bar with a little lightstick riding it, and a compact fan-banner end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + upbeat concert-style bed + SFX
  2. comp/data.js  - captions, labels, edge accents, end card + her head boxes for each of them (this script)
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
# One 46.0s handheld shot under a porch: it opens on a close-up of the two character heads (0-4s), pulls back, then
# she holds the pink and the lilac bolster in front of her with her head between/above them; from 36s she raises an
# arm (thumbs up / pointing). Her face is covered by the niqab, so cuts inside a line never show a lip mismatch.
# Cut: her opening "Stop scroll, tengok ni, muka ni yang kiut-kiut, comel-comel ni" (this series already has two
# "Stop scroll" hooks: kucing-bambam-3, kucing-tidur-3), the pause in "Dia ada macam size tau. | Yang ni...", the
# pause/hum in "masih kecil lagi, | 5 tahun", the pause in "darjah satu, | darjah dua", "Eh," before "lembut",
# the generic "Okey korang, belikan untuk anak korang, mesti anak best, happy, excited lah" (35.7-41.5), the price
# line "Harga tengah promo, jimat-jimat-jimat" (41.9-43.8), the tail.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (J-cut, from 31.2s): "Bukan anak-anak aje, best peluk ni. | Mama pun rasa nak peluk juga bantal macam ni."
    # over the opening close-up of the two character heads pulling back
    dict(name="hook", a=[(31.19, 32.90), (33.02, 35.64)], v=[(0.25, 2.30, 1, 1.0), (2.30, 4.58, 1, 1.0)]),
    # "Ada-ada ke belum anak korang punya ni, | bantal peluk gini-gini, | comel-comel macam ni."
    dict(name="ada", a="same", v=[(5.22, 7.40, 1, 1.0), (7.40, 9.58, 1, 1.06)]),
    # "Kalau minat pink, ambil yang ni. | Kalau minat purple, ambil yang ni."
    dict(name="warna", a="same", v=[(9.60, 11.32, 1, 1.0), (11.32, 13.16, 1, 1.06)]),
    # "Dia ada macam size tau. | Yang ni size 80cm, yang ni size 60cm."  (pause cut)
    dict(name="size", a="same", v=[(13.18, 14.42, 1, 1.0), (14.68, 17.98, 1, 1.0)]),
    # "Ikut umur anak korang. Kalau anak korang masih kecil lagi, | 5 tahun ke bawah boleh ambil yang kecil ni 60cm."
    dict(name="umur", a="same", v=[(18.28, 21.60, 1, 1.0), (22.12, 24.84, 1, 1.06)]),
    # "Kalau anak korang darjah satu, | darjah dua, ambil yang ni 80cm."  (pause cut)
    dict(name="darjah", a="same", v=[(25.04, 26.96, 1, 1.0), (27.42, 29.72, 1, 1.0)]),
    # "Lembut macam ni."  ("Eh," before it cut)
    dict(name="lembut", a="same", v=[(29.94, 30.88, 1, 1.06)]),
    # CTA: "Tengok dekat bawah sekarang."  (price line before it cut)
    dict(name="cta", a="same", v=[(44.29, 45.34, 1, 1.0)]),
    # end card over her holding both bolsters with her arm raised, gentle slow-mo (silent)
    dict(name="end", a=None, v=[(38.60, 39.80, 0.6, 1.0)]),
]

FIX = {"ini": "ni", "tahu": "tau", "bantai": "bantal", "bawakah": "bawah"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    31.19: _w(("Bukan", 31.22, 31.40), ("anak-anak", 31.40, 31.92), ("aje,", 31.92, 32.12), ("best", 32.14, 32.34),
              ("peluk", 32.34, 32.56), ("ni.", 32.56, 32.88)),
    33.02: _w(("Mama", 33.12, 33.44), ("pun", 33.44, 33.64), ("rasa", 33.64, 33.82), ("nak", 33.82, 33.98),
              ("peluk", 33.98, 34.34), ("juga", 34.34, 34.54), ("bantal", 34.54, 34.84), ("macam", 34.84, 35.08),
              ("ni.", 35.08, 35.60)),
    # "dah je satu / dah je dua" (Whisper) heard as "darjah satu / darjah dua" (school years 1-2)
    25.04: _w(("Kalau", 25.08, 25.26), ("anak", 25.26, 25.44), ("korang", 25.44, 25.94), ("darjah", 25.96, 26.26),
              ("satu,", 26.26, 26.80)),
    27.42: _w(("darjah", 27.48, 27.72), ("dua,", 27.72, 27.92), ("ambil", 28.04, 28.18), ("yang", 28.18, 28.38),
              ("ni", 28.38, 28.84), ("80cm.", 28.95, 29.66)),
    29.94: _w(("Lembut", 29.96, 30.36), ("macam", 30.36, 30.70), ("ni.", 30.70, 30.86)),
    44.29: _w(("Tengok", 44.33, 44.66), ("dekat", 44.66, 44.86), ("bawah", 44.86, 45.02), ("sekarang.", 45.02, 45.28)),
}
DROP = []
BREAK_BEFORE = {7.14, 8.52, 11.40, 16.20, 19.60, 20.48, 23.48, 28.04, 32.14}   # forced caption chunk starts
KEYWORDS = {"MAMA", "PELUK", "BEST", "PINK", "PURPLE", "SIZE", "80CM", "60CM", "UMUR", "KECIL", "DARJAH", "LEMBUT",
            "COMEL-COMEL", "BAWAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# 0s: her head is hidden behind the close-up character heads (a small box at the left edge, to be safe).
# edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them (check.py sheet).
HEADS = [
    (0, (0.00, 0.28, 0.14, 0.46)), (1, (0.22, 0.33, 0.40, 0.52)), (2, (0.36, 0.30, 0.55, 0.50)),
    (3, (0.40, 0.30, 0.60, 0.50)), (4, (0.42, 0.30, 0.62, 0.50)), (5, (0.35, 0.30, 0.55, 0.50)),
    (6, (0.22, 0.33, 0.42, 0.55)), (7, (0.33, 0.30, 0.55, 0.50)), (8, (0.40, 0.30, 0.64, 0.50)),
    (9, (0.27, 0.28, 0.52, 0.49)), (10, (0.43, 0.24, 0.70, 0.45)), (11, (0.48, 0.24, 0.74, 0.45)),
    (12, (0.28, 0.20, 0.50, 0.40)), (13, (0.27, 0.23, 0.50, 0.42)), (14, (0.36, 0.28, 0.60, 0.48)),
    (15, (0.33, 0.26, 0.60, 0.46)), (16, (0.28, 0.24, 0.53, 0.44)), (17, (0.28, 0.24, 0.55, 0.45)),
    (18, (0.32, 0.26, 0.58, 0.46)), (19, (0.22, 0.26, 0.48, 0.46)), (20, (0.32, 0.27, 0.58, 0.47)),
    (21, (0.29, 0.28, 0.55, 0.48)), (22, (0.36, 0.27, 0.60, 0.47)), (23, (0.36, 0.26, 0.62, 0.46)),
    (24, (0.36, 0.26, 0.60, 0.46)), (25, (0.28, 0.24, 0.53, 0.45)), (26, (0.20, 0.22, 0.47, 0.44)),
    (27, (0.25, 0.24, 0.52, 0.45)), (28, (0.36, 0.26, 0.60, 0.46)), (29, (0.42, 0.27, 0.67, 0.47)),
    (30, (0.41, 0.26, 0.66, 0.46)), (31, (0.40, 0.26, 0.65, 0.46)), (32, (0.27, 0.21, 0.53, 0.43)),
    (33, (0.22, 0.20, 0.49, 0.42)), (34, (0.22, 0.21, 0.48, 0.42)), (35, (0.20, 0.24, 0.44, 0.45)),
    (36, (0.31, 0.24, 0.56, 0.44)), (37, (0.30, 0.24, 0.56, 0.45)), (38, (0.28, 0.24, 0.55, 0.46)),
    (39, (0.35, 0.25, 0.62, 0.47)), (40, (0.34, 0.25, 0.62, 0.46)), (41, (0.36, 0.26, 0.64, 0.47)),
    (42, (0.33, 0.25, 0.60, 0.46)), (43, (0.30, 0.20, 0.56, 0.41)), (44, (0.31, 0.17, 0.59, 0.38)),
    (45, (0.47, 0.17, 0.74, 0.38)),
]
# the two characters' faces (centre points, fractions): labels try to stay off them (a soft cost, below her head)
_F = {0: [(0.05, 0.50), (0.55, 0.40)], 2: [(0.33, 0.45), (0.78, 0.42)], 4: [(0.40, 0.47), (0.70, 0.42)],
      6: [(0.05, 0.50), (0.60, 0.47)], 8: [(0.28, 0.47), (0.70, 0.47)], 10: [(0.37, 0.22), (0.70, 0.50)],
      12: [(0.12, 0.38), (0.58, 0.28)], 14: [(0.25, 0.44), (0.75, 0.43)], 16: [(0.13, 0.40), (0.66, 0.37)],
      18: [(0.20, 0.44), (0.67, 0.40)], 22: [(0.20, 0.38), (0.68, 0.45)], 24: [(0.20, 0.42), (0.68, 0.38)],
      26: [(0.02, 0.45), (0.60, 0.35)], 28: [(0.18, 0.45), (0.70, 0.42)], 30: [(0.20, 0.48), (0.70, 0.52)],
      32: [(0.18, 0.50), (0.62, 0.45)], 34: [(0.25, 0.50), (0.62, 0.42)], 36: [(0.22, 0.45), (0.65, 0.42)],
      38: [(0.35, 0.45), (0.70, 0.40)], 40: [(0.42, 0.45), (0.68, 0.40)], 42: [(0.33, 0.48), (0.68, 0.48)],
      44: [(0.43, 0.45), (0.70, 0.45)]}
FACES = [(s, _F[max(k for k in _F if k <= s)]) for s in range(47)]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): banners and tags in the top band (porch roof / sky above her head), captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.26, 0.055   # concert bed alone / under her voice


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
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah", "ke") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) for x in cur) + len(w["w"])
        if cur and (((len(cur) >= 5 or chars > 26) and not tail) or w.get("src") in BREAK_BEFORE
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
    """Few, compact labels (user rule): 2 fan-banner cards ("head") and 5 lightstick tags ("line"), preferring the
    top band (porch roof / sky above her head; they drop to the slim gap just above the captions when her head fills
    the top band). Nothing is drawn in the centre KEEP_OUT box; section changes are an edge-only accent (a stage-light
    flash along the top edge + confetti in the left margin), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound=None, vol=0.30, block=None):
        """style 'head': fan-banner card (small kicker + Bungee headline), prefers the top band.
        style 'line': lightstick tag with a glowing orb, prefers the top band too."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 10,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        sfx.append((sound or ("glow" if style == "head" else "wave"), t0 - 0.03, vol))

    def turn(block, vol=0.22):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append(("cheer", t - 0.15, vol))
        sfx.append(("clap", t + 0.02, 0.20))

    # hook: "Bukan anak-anak saja, best peluk ni. Mama pun rasa nak peluk juga bantal macam ni."
    lab(0.10, BT["hook"]["dur"] - 0.05, "Mama pun|<b>nak peluk!</b>", "bukan anak-anak je", emoji="🤗", block="hook",
        sound="glow", vol=0.30)
    sfx.append(("cheer", BT["hook"]["t0"] + 0.05, 0.16))
    # "Kalau minat pink, ambil yang ni. Kalau minat purple, ambil yang ni."
    lab(0.05, BT["warna"]["dur"] - 0.04, "Pink · <b>Purple</b>", emoji="🎀", style="line", block="warna", vol=0.26)
    turn("size")
    # "Dia ada macam size tau. Yang ni size 80cm, yang ni size 60cm."
    lab(0.06, BT["size"]["dur"] - 0.04, "2 saiz · <b>80 &amp; 60cm</b>", "pilih ikut umur", emoji="📏", block="size",
        vol=0.30)
    # "... masih kecil lagi, 5 tahun ke bawah boleh ambil yang kecil ni 60cm."
    lab(tl(19.60) - 0.05, BT["umur"]["t0"] + BT["umur"]["dur"] - 0.04, "Bawah 5 tahun: <b>60cm</b>", emoji="🧸",
        style="line", vol=0.26)
    turn("darjah")
    # "Kalau anak korang darjah satu, darjah dua, ambil yang ni 80cm."
    lab(0.06, BT["darjah"]["dur"] - 0.04, "Anak lebih besar: <b>80cm</b>", emoji="🎒", style="line", block="darjah",
        vol=0.26)
    # "Lembut macam ni."
    lab(0.04, BT["lembut"]["dur"] - 0.03, "Lembut <b>dipeluk</b>", emoji="☁️", style="line", block="lembut",
        sound="twinkle", vol=0.12)
    # "Tengok dekat bawah sekarang."
    lab(0.04, BT["cta"]["dur"] - 0.03, "Tengok <b>beg kuning</b> 👇", emoji="🛒", style="line", block="cta",
        sound="twinkle", vol=0.12)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bolster <b>Peluk</b>", script="anak &amp; mama · ungu &amp; pink",
               lines="2 saiz · 60cm · 80cm", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("glow", e0 - 0.02, 0.24))
    sfx.append(("cheer", e0 + 0.05, 0.18))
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
