#!/usr/bin/env python3
"""Edit for the natural-based deodorant spray, GoSmell series video 5 (IMG_4850 + IMG_4853), "Stopwatch sporty" look.
Angle: STOP OVERTHINKING / just try it. Hook: the man's "Produk ni yang untuk ketiak kita ni tak berbau kan, yang
mana bau bangkai tu kan?", then his second take (rubbing his face): "Fikir panjang sahaja, survey lama-lama. Hampa
try sahaja produk ni ... Tak payah fikir panjang, terus ambil je." and her answer ("yang mana tak pernah try, try
satu dulu", "semua bau dia best-best, fresh-fresh", "kurangkan bau badan", CTA). Graphics layer is a HyperFrames
(HTML + GSAP) composition: safety yellow + charcoal, Anton sticker tags with a slight tilt, Rubik captions on a
charcoal strip with a yellow block under the spoken word, a stopwatch progress track, hazard-tape edge accents.
User rules: centre of the frame (x 160-920, y 480-1340) stays clean; never cover a face (TWO people here: the man's
selfie close-ups and her face + veil); no prices / promo lines; no brand name in graphics (generic "deodoran spray").

Source: ONE master timeline made by concatenating both clips (see EDIT_PLAN.md):
  0.00-19.37  IMG_4850 (dl110)        19.37-47.23  IMG_4853 (dl113)
All times in BLOCKS / OVERRIDE / HEADS are times on that master (= proxy) timeline.

Pipeline:
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + generated music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, edge accents, end card + head boxes for each of them (this script)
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
# Cut (all price / promo lines removed): IMG_4850 troli story "yang mana hari tu aku dah masuk dalam troli tapi lupa,
# hampa macam tu juga ke?" (sibling video 3 already ends on the troli CTA) and her "Tu lah jangan simpan kat troli je,
# nanti promo ni habis, hampa check out sekarang" (promo); IMG_4853 "Produk ni harga dia memang berpatutan, mampu milik,
# nak cuba" and "harganya tengah diskaun" (price). Also cut: his unclear first second (0.0-1.0, "...riki-riki": not
# reliable), the clipped first word of IMG_4853 ("Dok ...", recording starts mid-word), the "kan?" before "Tak payah",
# the drawn-out "...nya kan" after "bau badan", the "Ya" filler stays in the audio but is not captioned, and pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (man, selfie): "Produk ni yang untuk ketiak kita ni tak berbau kan, yang mana bau bangkai tu kan?"
    dict(name="hook", a="same", v=[(1.03, 6.40, 1, 1.0)]),
    # man, 2nd take (rubs his face): "Fikir panjang sahaja, survey lama-lama. Hampa try sahaja produk ni."
    dict(name="fikir", a="same", v=[(19.86, 23.58, 1, 1.0)]),
    # "Try yang vanilla dulu kan."  (brief: the scent guide is sibling video 2's angle)
    dict(name="vanilla", a="same", v=[(27.20, 28.74, 1, 1.0)]),
    # "Tak payah fikir panjang, terus ambil je."  (camera swings to her at the end)
    dict(name="tak", a="same", v=[(29.58, 31.06, 1, 1.0)]),
    # her: "(Ya,) yang mana tak pernah try, try satu dulu."
    dict(name="satu", a="same", v=[(31.40, 33.34, 1, 1.0)]),
    # "Semua bau dia best-best, fresh-fresh kan."
    dict(name="fresh", a="same", v=[(33.72, 37.30, 1, 1.0)]),
    # "Dia boleh macam kurangkan kita punya bau badan."  (she sprays at 38.0-39.0)
    dict(name="badan", a="same", v=[(37.70, 40.38, 1, 1.0)]),
    # CTA: "Siapa nak, tengok dekat beg kuning bawah sekarang."
    dict(name="cta", a="same", v=[(41.12, 43.26, 1, 1.0)]),
    # end card: she keeps holding the three bottles (muted: the price line "harganya tengah diskaun" is under it)
    dict(name="end", a=None, v=[(43.30, 45.75, 1, 1.0)]),
]

FIX = {}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (large-v3 + medium re-transcription of each piece and of the assembled cut, 40 ms envelope)
OVERRIDE = {
    1.03: _w(("Produk", 1.10, 1.42), ("ni", 1.44, 1.80), ("yang", 1.80, 2.22), ("untuk", 2.22, 2.66),
             ("ketiak", 2.66, 3.16), ("kita", 3.16, 3.36), ("ni", 3.36, 3.70), ("tak", 3.70, 3.92),
             ("berbau", 3.92, 4.38), ("kan,", 4.38, 4.62), ("yang", 4.68, 4.82), ("mana", 4.82, 5.02),
             ("bau", 5.02, 5.36), ("bangkai", 5.36, 5.86), ("tu", 5.86, 6.00), ("kan?", 6.00, 6.30)),
    19.86: _w(("Fikir", 19.90, 20.16), ("panjang", 20.30, 20.84), ("sahaja,", 20.84, 21.04), ("survey", 21.08, 21.54),
              ("lama-lama.", 21.56, 22.12), ("Hampa", 22.16, 22.40), ("try", 22.42, 22.60), ("sahaja", 22.62, 22.92),
              ("produk", 22.96, 23.24), ("ni.", 23.26, 23.54)),
    27.20: _w(("Try", 27.22, 27.42), ("yang", 27.50, 27.68), ("vanilla", 27.68, 27.94), ("dulu", 27.94, 28.34),
              ("kan.", 28.36, 28.70)),
    29.58: _w(("Tak", 29.60, 29.69), ("payah", 29.69, 29.79), ("fikir", 29.79, 30.01), ("panjang,", 30.01, 30.35),
              ("terus", 30.36, 30.57), ("ambil", 30.57, 30.90), ("je.", 30.90, 31.02)),
    31.40: _w(("Yang", 31.56, 31.76), ("mana", 31.76, 31.94), ("tak", 31.94, 32.04), ("pernah", 32.04, 32.16),
              ("try,", 32.16, 32.34), ("try", 32.36, 32.58), ("satu", 32.58, 32.94), ("dulu.", 32.94, 33.24)),
    33.72: _w(("Semua", 33.76, 34.22), ("bau", 34.22, 34.50), ("dia", 34.50, 34.62), ("best-best,", 34.62, 35.34),
              ("fresh-fresh", 35.86, 36.78), ("kan.", 36.78, 37.20)),
    37.70: _w(("Dia", 37.74, 38.14), ("boleh", 38.14, 38.42), ("macam", 38.42, 38.70), ("kurangkan", 38.70, 39.52),
              ("kita", 39.52, 39.64), ("punya", 39.64, 39.82), ("bau", 39.82, 40.10), ("badan.", 40.10, 40.36)),
    41.12: _w(("Siapa", 41.14, 41.48), ("nak,", 41.48, 41.66), ("tengok", 41.66, 42.04), ("dekat", 42.04, 42.20),
              ("beg", 42.20, 42.30), ("kuning", 42.30, 42.52), ("bawah", 42.52, 42.76), ("sekarang.", 42.84, 43.22)),
}
DROP = []
BREAK_BEFORE = {2.66, 4.68, 21.08, 22.16, 30.36, 32.36, 35.86, 39.52, 42.20}   # forced caption chunk starts (source)
KEYWORDS = {"KETIAK", "BERBAU", "BANGKAI", "FIKIR", "PANJANG", "SURVEY", "LAMA-LAMA", "TRY", "TAK", "PAYAH",
            "AMBIL", "SATU", "BEST-BEST", "FRESH-FRESH", "KURANGKAN", "BADAN", "KUNING", "SEKARANG"}

# ---------------------------------------------------------------- head boxes (face avoidance, TWO people)
# (source time, (x0, y0, x1, y1) as fractions of the frame) read off gridded proxy frames (work dir hc/*.jpg).
# Man (selfie, cap + glasses): cap top to the bottom of the beard/chin (his hand over his face at 19.4-20.9 is
# included). Her: hood top to the chin under the veil. No box while the camera swings over the grass (30.3-30.9).
HEADS = [
    # man, clip 1 (hook)
    (0.5, (0.00, 0.06, 0.42, 0.62)), (1.0, (0.00, 0.06, 0.50, 0.62)), (1.5, (0.00, 0.08, 0.40, 0.62)),
    (2.0, (0.00, 0.04, 0.46, 0.63)), (2.5, (0.00, 0.06, 0.46, 0.63)), (3.0, (0.00, 0.08, 0.46, 0.65)),
    (3.5, (0.00, 0.03, 0.52, 0.60)), (4.0, (0.00, 0.03, 0.44, 0.66)), (4.5, (0.00, 0.03, 0.50, 0.66)),
    (5.0, (0.00, 0.01, 0.58, 0.68)), (5.5, (0.00, 0.00, 0.58, 0.65)), (6.0, (0.00, 0.03, 0.46, 0.63)),
    (6.5, (0.00, 0.08, 0.30, 0.62)),
    # man, clip 2
    (19.9, (0.00, 0.00, 0.86, 0.70)), (20.4, (0.00, 0.00, 0.78, 0.68)), (20.9, (0.00, 0.00, 0.80, 0.62)),
    (21.4, (0.00, 0.02, 0.64, 0.62)), (21.9, (0.00, 0.00, 0.56, 0.52)), (22.4, (0.00, 0.00, 0.44, 0.50)),
    (22.9, (0.00, 0.00, 0.52, 0.52)), (23.4, (0.00, 0.00, 0.56, 0.54)),
    (27.0, (0.00, 0.03, 0.28, 0.52)), (27.5, (0.00, 0.03, 0.18, 0.47)), (28.0, (0.00, 0.00, 0.32, 0.47)),
    (28.5, (0.00, 0.00, 0.62, 0.54)), (29.0, (0.00, 0.00, 0.66, 0.54)), (29.5, (0.00, 0.00, 0.66, 0.54)),
    (30.0, (0.00, 0.03, 0.42, 0.62)),
    # her (clip 2)
    (31.0, (0.56, 0.39, 1.00, 0.66)), (31.5, (0.36, 0.30, 0.82, 0.58)), (32.0, (0.30, 0.30, 0.78, 0.56)),
    (32.5, (0.50, 0.30, 0.96, 0.56)), (33.0, (0.45, 0.30, 0.92, 0.56)), (33.5, (0.38, 0.30, 0.86, 0.56)),
    (34.0, (0.30, 0.27, 0.80, 0.56)), (34.5, (0.30, 0.28, 0.80, 0.56)), (35.0, (0.40, 0.25, 0.88, 0.56)),
    (35.5, (0.50, 0.27, 0.98, 0.58)), (36.0, (0.50, 0.27, 0.98, 0.58)), (36.5, (0.55, 0.27, 1.00, 0.58)),
    (37.0, (0.62, 0.25, 1.00, 0.56)), (37.5, (0.70, 0.27, 1.00, 0.56)), (38.0, (0.62, 0.28, 1.00, 0.60)),
    (38.5, (0.62, 0.28, 1.00, 0.60)), (39.0, (0.62, 0.25, 1.00, 0.58)), (39.5, (0.65, 0.25, 1.00, 0.56)),
    (40.0, (0.58, 0.24, 1.00, 0.56)), (40.5, (0.55, 0.25, 0.96, 0.56)), (41.0, (0.55, 0.27, 0.96, 0.56)),
    (41.5, (0.60, 0.25, 1.00, 0.56)), (42.0, (0.64, 0.27, 1.00, 0.58)), (42.5, (0.55, 0.29, 1.00, 0.57)),
    (43.0, (0.48, 0.31, 0.96, 0.58)), (43.5, (0.48, 0.31, 0.96, 0.58)), (44.0, (0.15, 0.31, 0.66, 0.58)),
    (44.5, (0.20, 0.32, 0.70, 0.58)), (45.0, (0.40, 0.30, 0.90, 0.58)), (45.5, (0.45, 0.30, 0.95, 0.58)),
    (45.9, (0.45, 0.28, 0.95, 0.58)),
]
FACES = []
HEAD_PAD = 0.55         # samples are ~0.5 s apart
TOP_Y, LOW_Y, CAP_Y = 300, 1368, 1446
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.06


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
        if cur and ((len(cur) >= 6 or (chars > 26 and not tail)) or w.get("src") in BREAK_BEFORE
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
    """7 compact labels (user rule) + compact end card. On the man's selfie shots his head fills the top band, so his
    labels go to the lower band above the captions (or the small free corner beside his head); on her shots her head
    starts at y~0.27, so her labels go to the top band. Nothing goes in the centre KEEP_OUT box.
    label styles: 'tag' = tilted safety-yellow sticker (kicker + big Anton lines), 'chip' = charcoal pill tag.
    icons: 'watch' (stopwatch hand spinning), 'stop' (hand snaps to 12), 'meter' (gauge drops), 'check', ''."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="chip", icon="", emoji="", sound="slap", vol=0.26, px=None, py=None,
            tilt=-3, size=""):
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style, icon=icon, tilt=tilt, size=size,
                           px=px if px is not None else (CW - SAFE_R - 150 if style == "tag" else SAFE_L + 260),
                           py=py if py is not None else (TOP_Y if style == "tag" else LOW_Y),
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="whoosh", vol=0.2, t=None):
        t = BT[block]["t0"] if t is None else t
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.18, vol))

    hk = BT["hook"]
    # HOOK sticker: "KETIAK KITA / BAU BANGKAI?!" in the free top corner right of his head
    lab(0.08, hk["dur"] - 0.08, "Bau<br>bangkai?!", "Ketiak kita", style="tag", emoji="😵", sound="slap", vol=0.3,
        px=CW - SAFE_R - 120, py=TOP_Y + 20, tilt=-4)
    turn("fikir")
    # "Fikir panjang sahaja, survey lama-lama." -> stopwatch ticking; "Hampa try sahaja produk ni." -> TRY JE!
    # (his head fills the top band here: compact untilted chip in the thin strip between the centre box and captions)
    lab(tl(21.08) - 0.05, tl(22.12), "Survey lama-lama?", style="chip", icon="watch", sound="tick", vol=0.22,
        tilt=0, size="s", px=CW / 2, py=1372)
    lab(tl(22.42) - 0.05, BT["vanilla"]["t0"] + 0.6, "Try je!", style="chip", icon="check", sound="pop", vol=0.24,
        tilt=2)
    # "Tak payah fikir panjang, terus ambil je." -> STOP! sticker in the top band (free once his head moves left)
    lab(tl(30.10), BT["satu"]["t0"] + 0.85, "Tak payah<br>fikir panjang", "Stop!", style="tag", icon="stop",
        sound="stop", vol=0.26, px=CW - SAFE_R - 200, py=TOP_Y, tilt=3)
    turn("satu", sound="swish", vol=0.18)
    # her lines: labels in the top band (her head starts at y~0.27)
    lab(tl(32.36) - 0.05, BT["satu"]["t0"] + BT["satu"]["dur"] + 0.35, "Belum cuba? Ambil satu", style="chip",
        emoji="☝️", sound="pop", vol=0.22, px=SAFE_L + 330, py=TOP_Y, tilt=-2)
    lab(tl(35.86) - 0.05, BT["fresh"]["t0"] + BT["fresh"]["dur"] - 0.05, "Semua bau fresh", style="chip",
        emoji="🍃", sound="swish", vol=0.2, px=SAFE_L + 300, py=TOP_Y, tilt=2)
    lab(tl(38.70) - 0.05, BT["badan"]["t0"] + BT["badan"]["dur"] - 0.05, "Bau badan", style="chip", icon="meter",
        sound="meter", vol=0.18, px=SAFE_L + 260, py=TOP_Y, tilt=-2)
    sfx.append(("spray", tl(38.05), 0.12))         # she sprays at her underarm (38.0-39.0)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, kick="Spray deodoran", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL), py=TOP_Y)
    sfx.append(("bell", e0 + 0.05, 0.2))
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
