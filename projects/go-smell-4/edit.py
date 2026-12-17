#!/usr/bin/env python3
"""Edit for the natural-based deodorant spray, GoSmell series video 4 (IMG_4845 + IMG_4851), "Diary notes" look.
Angle: TESTIMONIAL: when the stock runs out the armpit smell is right back; since using it the smell is less, rarely
there, fresh every day, lasts long; first-timers try one bottle, repeat buyers take two or three. The graphics layer
is a HyperFrames (HTML + GSAP) composition: kraft-paper sticky notes and a lined notebook-page checklist with
washi-tape corners, handwritten Caveat / Patrick Hand type, a highlighter swipe under the spoken word, a pencil-line
progress bar and edge-only washi-tape accents on shot changes.
User rules: keep the CENTRE (x 160-920, y 480-1340) free of text and animation, never cover a face (two people
here: the man's selfie and the woman in the face veil), no prices / promo / scarcity lines, no brand name in
graphics, few compact labels, no full-screen wipes.

Pipeline (all times in BLOCKS are source times of master1080/proxy = IMG_4845 (0-19.86) + IMG_4851 (19.86-43.67)):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, notes, checklist, tape accents, end card + head boxes for each of them (this script)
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
# Source = master1080 (IMG_4845 then IMG_4851, joined at 19.86s). IMG_4845: the man (selfie, cap backwards,
# glasses) "aku bila habis je produk ni, memang bau ketiak tu, ya Allah" while the camera swings to the woman (white
# hijab, face veil, glasses, two bottles): "betul ya hampa ... sejak pakai ni, ya Allah, masyaAllah. Dah kurang tau,
# dah jarang dah bau-bau tu, kekal fresh saja setiap hari, insyaAllah" + "sekarang tengah murah ni" (CUT).
# IMG_4851: the man's price / promo complaint (CUT, all of it), the woman with three bottles: promo end, low stock,
# "ramai yang grab" (CUT: promo / scarcity), "lepas tu tahan lama" (kept), "ambil laju-laju", "jangan ambil satu,
# ambil dua, tiga" (CUT: rush / upsell), "yang mana belum cuba boleh cuba satu dulu, yang mana dah nak repeat ambil
# dua, tiga" (kept).
# Also cut: her unclear words between "betul ya hampa" and "sejak pakai ni" (7.18-8.72, Whisper hears something
# different on every pass), the man's first words "pakai satu produk ni hampa" (start of the take is clipped).
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (man): "Aku bila habis je produk ni, memang bau ketiak tu, ya Allah."  One audio run; the picture punches
    # in on "memang bau ketiak tu", then cuts to her (b-roll 7.12-8.31 from the stretch whose words were unclear; her
    # face is veiled, so no lip mismatch) instead of the camera swing, where she sits low in the frame right on the
    # caption band.
    dict(name="hook", a=[(1.70, 6.06)], v=[(1.70, 3.20, 1, 1.0), (3.20, 4.87, 1, 1.07), (7.12, 8.31, 1, 1.0)]),
    # (woman) "Betul ya hampa."
    dict(name="betul", a="same", v=[(6.06, 7.10, 1, 1.0)]),
    # "Sejak pakai ni, ya Allah, masyaAllah."
    dict(name="sejak", a="same", v=[(8.76, 10.62, 1, 1.06)]),
    # "Dah kurang tau, dah jarang dah bau-bau tu, | kekal fresh saja setiap hari, insyaAllah."
    dict(name="kurang", a=[(10.80, 16.72)], v=[(10.80, 13.80, 1, 1.0), (13.80, 16.72, 1, 1.06)]),
    # IMG_4851 woman: "Lepas tu, tahan lama."
    dict(name="tahan", a="same", v=[(34.16, 35.12, 1, 1.0)]),
    # "Yang mana belum cuba, boleh cuba satu dulu. | Yang mana dah nak repeat, ambil dua, tiga."  (0.2s pause cut;
    # ends in the dip after "tiga", before the unclear "botol / try-try" tail)
    dict(name="cuba", a="same", v=[(38.40, 40.22, 1, 1.0), (40.44, 42.42, 1, 1.05)]),
    # end card over her three-bottle shot (muted: that stretch is promo talk; her face is veiled, no lip mismatch)
    dict(name="end", a=None, v=[(30.00, 32.60, 1, 1.0)]),
]

FIX = {"tahu": "tau"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (full-take + per-chunk re-transcription with medium, and the loudness envelope)
OVERRIDE = {
    1.70: _w(("Aku", 1.78, 1.90), ("bila", 1.90, 2.04), ("habis", 2.04, 2.48), ("je", 2.48, 2.62),
             ("produk", 2.62, 2.98), ("ni,", 2.98, 3.20), ("memang", 3.20, 3.98), ("bau", 3.98, 4.38),
             ("ketiak", 4.38, 4.82), ("tu,", 4.86, 5.06), ("ya", 5.06, 5.32), ("Allah.", 5.32, 5.90)),
    6.06: _w(("Betul", 6.08, 6.54), ("ya", 6.54, 6.76), ("hampa.", 6.76, 7.06)),
    8.76: _w(("Sejak", 8.80, 9.10), ("pakai", 9.10, 9.36), ("ni,", 9.36, 9.76), ("ya", 9.82, 10.04),
             ("Allah,", 10.04, 10.24), ("masyaAllah.", 10.26, 10.58)),
    10.80: _w(("Dah", 10.86, 11.12), ("kurang", 11.14, 11.52), ("tau,", 11.54, 11.70), ("dah", 11.76, 11.90),
              ("jarang", 11.90, 12.42), ("dah", 12.42, 12.70), ("bau-bau", 12.72, 13.20), ("tu,", 13.20, 13.60),
              ("kekal", 13.90, 14.30), ("fresh", 14.30, 14.68), ("saja", 14.68, 15.20), ("setiap", 15.20, 15.50),
              ("hari,", 15.50, 15.66), ("insyaAllah.", 15.66, 16.64)),
    34.16: _w(("Lepas", 34.22, 34.44), ("tu,", 34.44, 34.58), ("tahan", 34.58, 34.84), ("lama.", 34.84, 35.10)),
    38.40: _w(("Yang", 38.50, 38.66), ("mana", 38.66, 38.80), ("belum", 38.80, 38.96), ("cuba,", 38.96, 39.22),
              ("boleh", 39.22, 39.38), ("cuba", 39.38, 39.60), ("satu", 39.60, 39.86), ("dulu.", 39.86, 40.12)),
    40.44: _w(("Yang", 40.50, 40.76), ("mana", 40.76, 41.00), ("dah", 41.00, 41.26), ("nak", 41.26, 41.48),
              ("repeat,", 41.48, 41.72), ("ambil", 41.72, 42.06), ("dua,", 42.05, 42.18), ("tiga.", 42.20, 42.40)),
}
DROP = []
BREAK_BEFORE = {3.20, 5.06, 9.82, 11.76, 13.90, 15.20, 39.22}   # forced chunk starts (source)
KEYWORDS = {"HABIS", "BAU", "KETIAK", "SEJAK", "PAKAI", "KURANG", "JARANG", "BAU-BAU", "FRESH", "SETIAP", "HARI",
            "TAHAN", "LAMA", "BELUM", "CUBA", "SATU", "REPEAT", "DUA", "TIGA"}

# ---------------------------------------------------------------- heads (face avoidance, two people)
# Head box (cap / hijab + face + veil) from gridded proxy frames (fractions of the frame: x0, y0, x1, y1, master
# time): the man every 0.25s (he moves a lot and his head fills the left half), her every 0.5-1s. edit.py turns
# these into px boxes (zoom applied) for each graphic's time window; the composition keeps every graphic
# HEAD_MARGIN px clear of all of them. Checked by drawing them on the frames (work dir grid/, check.py).
HEADS = [
    # IMG_4845 man (selfie, head on the left; at 4.0-4.8 his head swings right to x 0.74)
    (1.5, (0.00, 0.06, 0.50, 0.62)), (1.75, (0.00, 0.05, 0.52, 0.58)), (2.0, (0.00, 0.06, 0.56, 0.62)),
    (2.25, (0.00, 0.05, 0.56, 0.57)), (2.5, (0.00, 0.06, 0.55, 0.66)), (2.75, (0.00, 0.05, 0.52, 0.59)),
    (3.0, (0.00, 0.02, 0.36, 0.60)), (3.25, (0.00, 0.02, 0.36, 0.56)), (3.5, (0.00, 0.03, 0.54, 0.60)),
    (3.75, (0.00, 0.04, 0.53, 0.58)), (4.0, (0.00, 0.00, 0.72, 0.62)), (4.25, (0.00, 0.00, 0.74, 0.62)),
    (4.5, (0.00, 0.00, 0.70, 0.62)), (4.75, (0.00, 0.00, 0.62, 0.60)),
    # swing over to her (4.9 is only grass and trees)
    (5.0, (0.85, 0.60, 1.00, 0.80)), (5.5, (0.30, 0.53, 0.68, 0.80)), (6.0, (0.33, 0.30, 0.83, 0.61)),
    (6.06, (0.43, 0.35, 0.89, 0.62)), (6.5, (0.21, 0.24, 0.83, 0.55)), (7.0, (0.25, 0.22, 0.82, 0.57)),
    (7.12, (0.21, 0.24, 0.81, 0.57)), (7.5, (0.23, 0.29, 0.85, 0.62)), (7.8, (0.36, 0.32, 0.91, 0.66)),
    (8.0, (0.42, 0.33, 0.95, 0.67)), (8.1, (0.45, 0.34, 0.96, 0.66)), (8.3, (0.49, 0.35, 0.97, 0.69)),
    (8.5, (0.47, 0.35, 0.99, 0.69)), (8.8, (0.51, 0.39, 1.00, 0.72)), (9.0, (0.50, 0.39, 1.00, 0.70)), (10.0, (0.48, 0.38, 1.00, 0.66)),
    (11.0, (0.47, 0.38, 0.96, 0.65)), (12.0, (0.37, 0.34, 0.86, 0.63)), (13.0, (0.33, 0.28, 0.84, 0.59)),
    (14.0, (0.37, 0.29, 0.88, 0.59)), (15.0, (0.34, 0.30, 0.85, 0.61)), (16.0, (0.31, 0.28, 0.83, 0.59)),
    (17.0, (0.17, 0.25, 0.75, 0.57)),
    # IMG_4851 woman, three bottles
    (29.5, (0.30, 0.32, 0.70, 0.56)), (30.0, (0.29, 0.25, 0.72, 0.53)), (30.5, (0.31, 0.28, 0.77, 0.57)),
    (31.0, (0.33, 0.28, 0.78, 0.57)), (31.5, (0.37, 0.27, 0.78, 0.56)), (32.0, (0.39, 0.26, 0.82, 0.57)),
    (32.5, (0.43, 0.25, 0.84, 0.54)), (33.0, (0.40, 0.25, 0.80, 0.56)), (33.5, (0.28, 0.25, 0.69, 0.55)),
    (34.0, (0.27, 0.27, 0.71, 0.56)), (34.5, (0.29, 0.29, 0.72, 0.58)), (35.0, (0.29, 0.31, 0.72, 0.59)),
    (35.5, (0.30, 0.29, 0.76, 0.59)),
    (38.0, (0.28, 0.30, 0.67, 0.55)), (38.5, (0.21, 0.31, 0.64, 0.56)), (39.0, (0.23, 0.34, 0.66, 0.59)),
    (40.0, (0.20, 0.28, 0.66, 0.56)), (41.0, (0.38, 0.30, 0.84, 0.60)), (42.0, (0.38, 0.28, 0.81, 0.58)),
    (42.5, (0.39, 0.28, 0.80, 0.57)), (43.0, (0.35, 0.26, 0.76, 0.52)),
]
FACES = []


def head_pad(st):
    """samples are 0.25s apart on the man (pad 0.3), 0.5-1s on her (pad 0.6)"""
    return 0.3 if st < 4.9 else 0.6


# camera shot changes inside the sources: a head sample is only used for footage of the same shot
SHOT_CUTS = [4.88, 5.95, 19.86, 28.60]   # 4.88-5.95 = camera swing (not used)
# preferred centres (px): notes in the top band, slim lines just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 300, 1368, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.06   # music.wav gain alone / under the voices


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
    """Head boxes (px, 1080x1920 composition space) for timeline window [t0, t1]: every 1s sample whose source
    time falls in (or within HEAD_PAD of) the source range shown in that window, with the clip's zoom applied."""
    boxes = []
    for c in VCLIPS:
        a, b = max(t0, c["t"]), min(t1, c["t"] + c["d"])
        if a >= b:
            continue
        s0 = c["s"] + (a - c["t"]) * c["sp"]
        s1 = c["s"] + (b - c["t"]) * c["sp"]
        z = c["z"]
        shots = {sum(st >= x for x in SHOT_CUTS) for st in (s0, s1)}
        for st, (x0, y0, x1, y1) in HEADS:
            if s0 - head_pad(st) <= st <= s1 + head_pad(st) and sum(st >= x for x in SHOT_CUTS) in shots:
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
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"], block=block_at(s + 0.01)))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) for x in cur) + len(w["w"])
        if cur and (((len(cur) >= 5 or chars > 28) and not tail) or len(cur) >= 7 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35
                    or w["block"] != cur[-1]["block"] or cur[-1]["w"][-1] in ".?!"):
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
        blk = BT[ch[0]["block"]]
        end = min(end, blk["t0"] + blk["dur"])  # never past its own block (the next shot has other head boxes)
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end), faces=faces_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(",."), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
# diary palette: kraft paper, notebook paper, terracotta, ink navy, sage (washi tape), mustard (highlighter)
TONE = dict(kraft="#E3C9A0", paper="#FBF4E6", terra="#C0563B", ink="#22304A", sage="#8FA37E", mustard="#E9B949")


def graphics():
    """Few, compact labels (user rule): two hook notes, one notebook checklist that ticks as she talks, two tip
    notes and the end card. Nothing is drawn in the centre KEEP_OUT box; shot changes get an edge-only washi-tape
    accent in the left strip."""
    labels, tapes, sfx = [], [], []

    def note(t0, t1, html, kick="", tone="kraft", tilt=-2.0, emoji="", sound="tape", vol=0.30, px=None, py=None):
        """sticky note: optional kicker line + handwritten headline (may hold a <br>), a washi-tape strip on top."""
        labels.append(dict(style="note", t0=t0, t1=t1, html=html, kick=kick, emoji=emoji, tone=tone, tilt=tilt,
                           px=px, py=py or TOP_Y, heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.04, vol))
            sfx.append(("pop", t0 + 0.06, 0.16))

    def tape(t, sound="page", vol=0.22):
        tapes.append(dict(t=t, heads=heads_for(t, t + 0.9)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK (man, head fills the left half): a small kraft note on the right, gone before his head swings right
    note(0.06, tl(3.60) - 0.02, "Bila stok<br>habis…", tone="kraft", tilt=3.0, sound="thump", vol=0.32,
         px=800, py=330)
    # cut to her: "... terus bau ketiak" (his "memang bau ketiak tu, ya Allah")
    cut = BT["hook"]["t0"] + (3.20 - 1.70) + (4.87 - 3.20)          # timeline of the cut from him to her
    note(cut + 0.04, BT["betul"]["t0"] + BT["betul"]["dur"] - 0.04, "Terus bau ketiak 😩", kick="Stok habis =",
         tone="paper", tilt=-2.0, sound="tape", vol=0.28, px=540, py=290)
    # notebook checklist: "sejak pakai ni" ... items are written + ticked as she says them
    c0 = tl(8.80) - 0.04
    items = [dict(text="Bau dah kurang", t=tl(11.14) - 0.04), dict(text="Jarang ada bau", t=tl(11.90) - 0.04),
             dict(text="Fresh setiap hari", t=tl(14.30) - 0.04), dict(text="Tahan lama", t=tl(34.58) - 0.04)]
    c1 = BT["tahan"]["t0"] + BT["tahan"]["dur"] - 0.04
    labels.append(dict(style="list", t0=c0, t1=c1, title="Sejak pakai", emoji="✍️", items=items, px=540,
                       py=TOP_Y, heads=heads_for(c0, c1), faces=faces_for(c0, c1)))
    sfx += [("page", c0 - 0.05, 0.26), ("scribble", c0 + 0.05, 0.20)]
    for it in items:
        sfx += [("scribble", it["t"], 0.16), ("tick", it["t"] + 0.30, 0.30)]
    # tips: "yang mana belum cuba, boleh cuba satu dulu" | "yang mana dah nak repeat, ambil dua, tiga"
    cb = BT["cuba"]
    cend = cb["t0"] + cb["dur"] - 0.04
    note(tl(38.50) - 0.04, cend, "Cuba 1 dulu ☝️", kick="Belum cuba?", tone="kraft", tilt=-3.0,
         px=330, py=300)
    note(tl(41.48) - 0.08, cend, "Ambil 2–3 botol", kick="Nak repeat?", tone="paper", tilt=2.5, sound="tape",
         vol=0.26, px=740, py=320)
    # edge-only washi-tape accents on the shot changes
    tape(cut)
    tape(BT["tahan"]["t0"])
    tape(cb["t0"], sound="page", vol=0.18)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, head="Rutin fresh setiap hari", emoji="✍️", line="Spray deodoran · natural based",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx += [("page", e0 - 0.06, 0.22), ("chime", e0 + 0.10, 0.20)]
    return labels, tapes, end, sfx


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
    labels, tapes, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, tapes=tapes, end=end, tone=TONE,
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
        if "--data" in sys.argv:            # refresh comp/data.js only (quick placement checks in a browser)
            with open(os.path.join(COMP, "data.js"), "w") as f:
                f.write("// generated by edit.py - do not edit by hand\nwindow.EDIT = " +
                        json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
