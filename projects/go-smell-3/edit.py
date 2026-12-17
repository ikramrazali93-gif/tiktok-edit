#!/usr/bin/env python3
"""Edit for the natural-based deodorant spray, GoSmell series video 3 (IMG_4843 + IMG_4849), "Cool mist" look.
Angle: HOW-TO / quick routine: berpeluh? spray je, mudah; sebotol lama habis. Hook: her "Spray je dekat sini tau.
Spray je, mudah." over the shot where she presses the spray (real spray hiss kept), then the man's "nak cari stok, tak
ada" and her answer. Graphics layer is a HyperFrames (HTML + GSAP) composition: ice-blue + mint on white, frosted
chips in Barlow Condensed, a mint droplet progress bar, airy mist puffs only at the frame edges.
User rules: centre of the frame (x 160-920, y 480-1340) stays clean; never cover a face (TWO people here: the man's
selfie close-ups and her face + veil); no prices / promo lines; no brand name in graphics (generic "deodoran spray").

Source: ONE master timeline made by concatenating both clips (see EDIT_PLAN.md):
  0.00-28.40  IMG_4843 (dl105)        28.40-47.27  IMG_4849 (dl109)
All times in BLOCKS / OVERRIDE / HEADS are times on that master (= proxy) timeline.

Pipeline:
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + generated music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, mist puffs, edge accents, end card + head boxes for each of them (this script)
  3. hf.mp4        - comp/index.html rendered by HyperFrames with base.mp4 as its muted video layer
  4. preview.mp4 / final.mp4 - hf.mp4 video + base.mp4 audio (preview is scaled to 720x1280)

Usage: python3 edit.py <proxy.mp4|master1080.mp4> <transcript.json> <sfx_dir> <out_dir> [--final]
         [--no-render | --graphics-only]
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.join(HERE, "comp")
PROXY, TRANSCRIPT, SFX, OUT = map(os.path.abspath, sys.argv[1:5])
FINAL = "--final" in sys.argv
FPS = 30
CW, CH = 1080, 1920
RW, RH = (1080, 1920) if FINAL else (720, 1280)
VOICE_LUFS = -11.5
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 60, 165, 165, 435

# ---------------------------------------------------------------- EDL
# Cut (all price / promo / scarcity lines removed): IMG_4843 "Yang penting harga tengah murah sekarang. Promo. Stok tak
# banyak dah, laju-laju" (23.3-28.0) and IMG_4849 "harga pula mampu milik", "Memang sangat-sangatlah" (unfinished),
# "Ha ni hampa", "Tengah harga promo. Last day promo. Ambil laju-laju." Also cut: his unclear opener (0.0-2.6,
# "...bau busuk ... ni weh": first and third words not reliable), "masyaAllah" after "GoSmell ni", "Kalau dia",
# the clipped first word of IMG_4849 and pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Spray je dekat sini tau. | Spray je, mudah." + the real spray hiss (20.10-20.74)
    dict(name="hook", a="same", v=[(16.86, 18.26, 1, 1.0), (19.04, 20.80, 1, 1.04)]),
    # man (selfie): "Nak cari stok, tak ada. Mari kita tanya tuan yang jual ni." (camera swings to her)
    dict(name="stok", a="same", v=[(2.66, 5.86, 1, 1.0)]),
    # her: "Ya Allah, ya Rabbi. | Ni hampa, tu dia. Dah ada ke belum?"  (she lifts two bottles)
    dict(name="reaksi", a="same", v=[(6.88, 7.94, 1, 1.0), (8.20, 11.28, 1, 1.0)]),
    # "Kita punya GoSmell ni, | kurangkan bau badan hampa bila hampa berpeluh."
    dict(name="produk", a="same", v=[(11.62, 12.89, 1, 1.0), (14.33, 16.66, 1, 1.05)]),
    # "Haa, ada macam-macam jenis bau."
    dict(name="bau", a="same", v=[(20.86, 22.90, 1, 1.0)]),
    # man (selfie, 2nd clip): "Dia yang terbaik. | Pakai sebulan pun tak habis lagi."
    dict(name="lama", a="same", v=[(28.50, 29.62, 1, 1.0), (31.43, 33.22, 1, 1.0)]),
    # her close-up: "Tahan lama tau, banyak ni."
    dict(name="tahan", a="same", v=[(45.20, 46.40, 1, 1.0)]),
    # CTA: "Jangan simpan kat troli dah. Check out sekarang."
    dict(name="cta", a="same", v=[(37.32, 39.94, 1, 1.0)]),
    # end card: the same close-up continues after the CTA, both bottles held high (muted: promo talk)
    dict(name="end", a=None, v=[(39.96, 42.56, 1, 1.0)]),
]

FIX = {}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (chunk re-transcription with 2-3 settings + the 10 ms loudness envelope)
OVERRIDE = {
    16.86: _w(("Spray", 16.92, 17.16), ("je", 17.16, 17.26), ("dekat", 17.26, 17.50), ("sini", 17.50, 17.76),
              ("tau.", 17.76, 18.20)),
    19.04: _w(("Spray", 19.08, 19.40), ("je,", 19.40, 19.56), ("mudah.", 19.56, 19.86)),
    2.66: _w(("Nak", 2.70, 2.90), ("cari", 2.96, 3.32), ("stok,", 3.38, 3.60), ("tak", 3.64, 3.98), ("ada.", 3.98, 4.42),
             ("Mari", 4.48, 4.62), ("kita", 4.62, 4.78), ("tanya", 4.78, 5.04), ("tuan", 5.14, 5.30),
             ("yang", 5.30, 5.42), ("jual", 5.42, 5.62), ("ni.", 5.62, 5.80)),
    6.88: _w(("Ya", 6.90, 7.14), ("Allah,", 7.14, 7.40), ("ya", 7.40, 7.50), ("Rabbi.", 7.50, 7.90)),
    8.20: _w(("Ni", 8.24, 8.72), ("hampa,", 8.74, 9.28), ("tu", 9.30, 9.54), ("dia.", 9.54, 9.82),
             ("Dah", 10.48, 10.76), ("ada", 10.76, 10.94), ("ke", 10.94, 11.06), ("belum?", 11.06, 11.26)),
    11.62: _w(("Kita", 11.64, 11.84), ("punya", 11.84, 12.06), ("GoSmell", 12.06, 12.70), ("ni,", 12.70, 12.88)),
    14.33: _w(("kurangkan", 14.36, 15.24), ("bau", 15.28, 15.48), ("badan", 15.48, 15.74), ("hampa", 15.76, 15.96),
              ("bila", 15.96, 16.10), ("hampa", 16.10, 16.26), ("berpeluh.", 16.26, 16.62)),
    20.86: _w(("Haa,", 20.88, 21.44), ("ada", 21.50, 21.70), ("macam-macam", 21.70, 22.08), ("jenis", 22.08, 22.42),
              ("bau.", 22.44, 22.86)),
    28.50: _w(("Dia", 28.52, 28.70), ("yang", 28.76, 29.04), ("terbaik.", 29.14, 29.58)),
    31.43: _w(("Pakai", 31.45, 31.76), ("sebulan", 31.84, 32.36), ("pun", 32.36, 32.50), ("tak", 32.50, 32.66),
              ("habis", 32.66, 32.90), ("lagi.", 32.90, 33.18)),
    45.20: _w(("Tahan", 45.22, 45.48), ("lama", 45.48, 45.68), ("tau,", 45.68, 45.88), ("banyak", 45.88, 46.20),
              ("ni.", 46.20, 46.36)),
    37.32: _w(("Jangan", 37.34, 37.62), ("simpan", 37.62, 37.94), ("kat", 37.94, 38.10), ("troli", 38.10, 38.46),
              ("dah.", 38.46, 38.60), ("Check", 38.66, 38.88), ("out", 38.96, 39.12), ("sekarang.", 39.18, 39.90)),
}
DROP = []
BREAK_BEFORE = {5.14, 15.96, 22.08, 32.50}     # forced caption chunk starts (source times)
KEYWORDS = {"SPRAY", "MUDAH", "STOK", "KURANGKAN", "BAU", "BADAN", "BERPELUH", "MACAM-MACAM", "TERBAIK", "SEBULAN",
            "HABIS", "TAHAN", "LAMA", "SEKARANG", "GOSMELL"}

# ---------------------------------------------------------------- head boxes (face avoidance, TWO people)
# (source time, (x0, y0, x1, y1) as fractions of the frame) read off gridded proxy frames (work dir hc/*.jpg).
# Man (selfie, cap + glasses): cap top to the bottom of the beard. Her: hood top to the chin under the veil.
# No box while the camera swings over the grass (4.55-5.75).
HEADS = [
    # man, clip 1
    (2.7, (0.00, 0.04, 0.76, 0.62)), (3.2, (0.20, 0.00, 1.00, 0.62)), (3.7, (0.00, 0.00, 1.00, 0.66)),
    (4.2, (0.04, 0.00, 1.00, 0.67)), (4.4, (0.10, 0.00, 1.00, 0.66)),
    # her, far then closer (clip 1)
    (5.9, (0.50, 0.30, 1.00, 0.60)), (6.2, (0.38, 0.27, 0.92, 0.56)), (6.5, (0.35, 0.19, 0.90, 0.50)),
    (7.0, (0.40, 0.10, 0.92, 0.48)), (7.5, (0.38, 0.14, 0.92, 0.48)), (8.0, (0.45, 0.18, 1.00, 0.50)),
    (8.5, (0.38, 0.20, 0.80, 0.46)), (9.0, (0.38, 0.22, 0.80, 0.46)), (9.5, (0.32, 0.20, 0.76, 0.45)),
    (10.0, (0.35, 0.18, 0.78, 0.44)), (10.5, (0.40, 0.14, 0.85, 0.42)), (11.0, (0.38, 0.13, 0.84, 0.42)),
    (11.5, (0.36, 0.13, 0.80, 0.42)), (12.0, (0.28, 0.14, 0.72, 0.42)), (12.5, (0.28, 0.14, 0.72, 0.42)),
    (13.0, (0.26, 0.14, 0.72, 0.42)), (14.3, (0.26, 0.15, 0.72, 0.42)), (15.0, (0.26, 0.13, 0.72, 0.42)),
    (15.5, (0.26, 0.17, 0.72, 0.42)), (16.0, (0.22, 0.16, 0.68, 0.42)), (16.5, (0.15, 0.19, 0.62, 0.44)),
    (17.0, (0.10, 0.20, 0.56, 0.45)), (17.5, (0.10, 0.20, 0.56, 0.45)), (18.0, (0.08, 0.20, 0.54, 0.45)),
    (18.5, (0.12, 0.20, 0.58, 0.45)), (19.0, (0.10, 0.20, 0.56, 0.45)), (19.5, (0.06, 0.20, 0.52, 0.45)),
    (20.0, (0.08, 0.20, 0.54, 0.45)), (20.5, (0.08, 0.20, 0.54, 0.45)), (21.0, (0.14, 0.20, 0.58, 0.45)),
    (21.5, (0.24, 0.19, 0.68, 0.45)), (22.0, (0.22, 0.18, 0.68, 0.45)), (22.5, (0.22, 0.14, 0.66, 0.42)),
    (23.0, (0.24, 0.15, 0.68, 0.42)),
    # man, clip 2 (beard bottom = chin)
    (28.6, (0.08, 0.15, 0.78, 0.70)), (29.2, (0.00, 0.15, 0.58, 0.70)), (29.6, (0.00, 0.18, 0.35, 0.70)),
    (31.7, (0.00, 0.17, 0.60, 0.71)), (32.2, (0.00, 0.07, 0.60, 0.69)), (32.7, (0.00, 0.03, 0.95, 0.66)),
    (33.1, (0.03, 0.02, 0.97, 0.65)),
    # her close-ups (clip 2)
    (37.3, (0.25, 0.13, 0.85, 0.46)), (37.8, (0.30, 0.15, 0.88, 0.46)), (38.3, (0.35, 0.18, 0.92, 0.46)),
    (38.8, (0.28, 0.19, 0.82, 0.46)), (39.3, (0.26, 0.19, 0.80, 0.46)), (39.9, (0.30, 0.19, 0.82, 0.46)),
    (40.4, (0.28, 0.15, 0.88, 0.48)), (41.0, (0.28, 0.15, 0.88, 0.48)), (41.6, (0.28, 0.15, 0.88, 0.48)),
    (42.2, (0.30, 0.15, 0.88, 0.48)), (42.6, (0.28, 0.13, 0.85, 0.46)), (43.3, (0.25, 0.13, 0.85, 0.46)), (43.8, (0.25, 0.16, 0.85, 0.48)),
    (44.3, (0.30, 0.18, 0.88, 0.48)), (44.8, (0.28, 0.18, 0.84, 0.48)), (45.2, (0.26, 0.23, 0.78, 0.48)),
    (45.6, (0.30, 0.20, 0.80, 0.46)), (46.0, (0.36, 0.25, 0.82, 0.48)), (46.4, (0.34, 0.25, 0.82, 0.48)),
]
FACES = []
HEAD_PAD = 0.55         # samples are ~0.5 s apart
TOP_Y, LOW_Y, CAP_Y = 290, 1368, 1442
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.34, 0.07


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
    """6 compact labels (user rule), edge-only mist puffs and accents, compact end card. Labels sit in the
    lower band above the captions (her head fills the top band most of the time); the hook card and the product
    card try the free strip beside her head in the top band. Nothing goes in the centre KEEP_OUT box."""
    labels, turns, puffs, sfx = [], [], [], []

    def lab(t0, t1, text, kick="", style="chip", emoji="", sound="swish", vol=0.28, px=None, py=None):
        """style 'stack': kicker + 2 big condensed lines on a frosted ice card (top band, beside her head).
        style 'chip': one frosted pill with a mint droplet (lower band above the captions)."""
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           px=px if px is not None else (CW - SAFE_R - 150 if style == "stack" else SAFE_L + 260),
                           py=py if py is not None else (TOP_Y if style == "stack" else LOW_Y),
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def puff(t, side="left", py=None, n=12, sound=None, vol=0.2, dur=1.4):
        """airy mist puff at the frame edge (left strip x<160 or the top band), placed clear of the head boxes"""
        puffs.append(dict(t=t, side=side, py=py if py is not None else (LOW_Y - 120 if side == "left" else TOP_Y),
                          n=n, dur=dur, heads=heads_for(t, t + dur)))
        if sound:
            sfx.append((sound, t - 0.02, vol))

    def turn(block, sound="whoosh", vol=0.22):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.18, vol))

    hk = BT["hook"]
    # HOOK card: "CARA GUNA / Spray je! ✨"
    # (one line, centred in the band above her head: her head is low and to the left in this shot)
    lab(0.06, hk["dur"] - 0.06, "Spray je!", "Cara guna", style="stack", emoji="✨", sound="drop", vol=0.3,
        px=(SAFE_L + CW - SAFE_R) / 2, py=258)
    # the real spray (hiss at 20.10 on the master): mist puff on the left edge + soft spray layer
    t_spray = tl(20.10)
    puff(t_spray - 0.02, "left", py=1080, n=16, sound="mist", vol=0.16, dur=hk["dur"] - t_spray - 0.02)
    turn("stok")
    lab(tl(3.64) - 0.05, BT["stok"]["t0"] + BT["stok"]["dur"] - 0.05, "Cari stok, tak ada?", emoji="😩", sound="pop",
        vol=0.24)
    turn("reaksi")
    # she lifts the two bottles: generic product name (no brand in graphics)
    lab(tl(8.74) - 0.05, tl(11.26) + 0.1, "Deodoran<br>spray", "Ni dia", style="stack", emoji="🧴",
        px=SAFE_L + 120, py=TOP_Y, sound="drop", vol=0.28)
    puff(tl(8.74) - 0.1, "left", py=1100, n=10, dur=1.3)
    # "... kurangkan bau badan hampa bila hampa berpeluh."  -> the how-to tip
    lab(tl(15.28) - 0.05, BT["produk"]["t0"] + BT["produk"]["dur"] + 0.25, "Berpeluh? Spray je", emoji="💦",
        sound="swish", vol=0.26)
    # "Haa, ada macam-macam jenis bau."
    lab(tl(21.50) - 0.05, BT["bau"]["t0"] + BT["bau"]["dur"] - 0.05, "Banyak pilihan bau", emoji="🌸",
        sound="pop", vol=0.22)
    turn("lama")
    # his "Pakai sebulan pun tak habis lagi" is shown over her close-up right after (his beard fills the low band)
    t0 = BT["tahan"]["t0"]
    lab(t0 + 0.05, BT["cta"]["t0"] + 0.85, "Sebulan pun tak habis", emoji="✔️", sound="drop", vol=0.26)
    puff(t0 + 0.02, "left", py=1180, n=10, dur=1.2)
    turn("cta", sound="swish", vol=0.2)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, kick="Deodoran spray natural", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    puff(e0 + 0.05, "left", py=1150, n=14, dur=1.8)
    sfx.append(("chime", e0 + 0.02, 0.26))
    return labels, turns, puffs, end, sfx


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
    labels, turns, puffs, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, turns=turns, puffs=puffs, end=end,
                blocks=[dict(name=b["name"], t0=b["t0"], dur=b["dur"]) for b in BLOCKS])
    with open(os.path.join(OUT, "edl.json"), "w") as f:
        json.dump(dict(data, sfx=sfx, heads_tl=[(round(i * 0.25, 2), heads_for(i * 0.25, i * 0.25 + 0.01))
                                                for i in range(int(TOTAL / 0.25) + 1)],
                       faces_tl=[], keep_out=KEEP_OUT,
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
