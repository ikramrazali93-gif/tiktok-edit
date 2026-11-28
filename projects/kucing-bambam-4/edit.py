#!/usr/bin/env python3
"""Edit for the white standing cat plush ("kucing bambam"), take 4 of 5 (IMG_3074), "Bento kawaii" look.
Hook: her own opening line "Bilik tidur anak korang kosong sangat." Angle: brighten up a child's bedroom with a
cat they love, and one pillow for every stage (minum susu, baring, tidur, peluk, alas belakang; "tak kira umur").
The graphics layer is a HyperFrames (HTML + GSAP) composition: rounded bento-box compartment tags (rice-cream box,
peach / mint / sakura dividers, soy-brown outline), small onigiri / sakura / star doodles that pop at the label
edges, a rice-white caption pill where a peach "tamagoyaki" block squishes in behind the spoken word, a chopstick
progress bar with an onigiri riding it, edge-only sakura-petal + soft peach corner flashes for section changes,
and a compact two-compartment bento end card.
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
# One 43.4s handheld shot on a road. 0-1 she walks up holding the long white cat plush (calico patches), then she
# hugs it in a character hoodie (never named) the whole time; 37-43 close-ups of the cat's face. Her face is covered
# by the niqab, so J-cuts never show a lip mismatch. Cut: the "Ah," after the hook (3.18-3.54), "Korang belilah buat
# hadiah untuk anak korang, comel macam ni. Kan?" (6.78-11.66, the gift line: this take's angle is the bedroom and
# its many uses), a hesitation + "apa tu" inside the surprise line (13.74-14.76, 15.48-16.32), "sandar-sandar"
# (24.28-25.68, unclear), the price line (35.10-39.48 "Harga tengok promo. Saya tak sangka harga dia ... murah macam
# ni."), the closing "okey?" and pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening, kept first): "Bilik tidur anak korang kosong sangat." (she walks up to the camera)
    dict(name="hook", a="same", v=[(0.88, 3.18, 1, 1.0)]),
    # "Lepas tu anak pula minat meow-meow kucing macam ni."
    dict(name="minat", a="same", v=[(3.54, 6.78, 1, 1.0)]),
    # "Gebu macam ni, mami-mami | mesti buat | surprise lah. | Dekat birthday anak ke kan."
    dict(name="surprise", a="same", v=[(11.66, 13.74, 1, 1.0), (14.76, 15.48, 1, 1.06), (16.32, 17.42, 1, 1.0),
                                       (17.52, 19.05, 1, 1.06)]),
    # "Comel lembut macam ni, buat bantal tidur, | bantal peluk, alas belakang."
    dict(name="guna", a="same", v=[(19.32, 22.04, 1, 1.0), (22.04, 24.28, 1, 1.05)]),
    # "Macam-macam kegunaan, anak korang nak minum susu, nak baring atas ni pun boleh. | Tak kira umur apa-apa pun
    # boleh."
    dict(name="umur", a="same", v=[(25.68, 29.38, 1, 1.0), (29.68, 32.00, 1, 1.06)]),
    # "Comel, lembut, fluffy."
    dict(name="fluffy", a="same", v=[(33.62, 35.08, 1, 1.0)]),
    # CTA: "Hampa tengok dekat beg kuning ni." (close-up of the cat's face)
    dict(name="cta", a="same", v=[(39.55, 40.82, 1, 1.0)]),
    # bento end card over her holding the cat on the left (muted: the price line is under it)
    dict(name="end", a=None, v=[(35.10, 37.50, 1, 1.0)]),
]

FIX = {"bantai": "bantal", "Kebun": "Gebu", "umut": "umur"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-sentence re-transcription + the loudness envelope)
OVERRIDE = {
    0.88: _w(("Bilik", 0.95, 1.36), ("tidur", 1.36, 1.72), ("anak", 1.72, 1.90), ("korang", 1.90, 2.16),
             ("kosong", 2.16, 2.66), ("sangat.", 2.66, 3.10)),
    3.54: _w(("Lepas", 3.58, 3.82), ("tu", 3.82, 3.98), ("anak", 3.98, 4.26), ("pula", 4.26, 4.50),
             ("minat", 4.50, 4.92), ("meow-meow", 4.92, 5.38), ("kucing", 5.38, 5.68), ("macam", 5.68, 5.96),
             ("ni.", 5.96, 6.66)),
    11.66: _w(("Gebu", 11.70, 11.98), ("macam", 11.98, 12.26), ("ni,", 12.26, 12.70), ("mami-mami", 12.96, 13.72)),
    14.76: _w(("mesti", 14.80, 15.18), ("buat", 15.18, 15.46)),
    16.32: _w(("surprise", 16.33, 16.86), ("lah.", 16.86, 17.38)),
    17.52: _w(("Dekat", 17.62, 18.00), ("birthday", 18.00, 18.36), ("anak", 18.36, 18.76), ("ke", 18.76, 18.92),
              ("kan.", 18.92, 19.02)),
    19.32: _w(("Comel", 19.38, 19.84), ("lembut", 19.84, 20.06), ("macam", 20.06, 20.30), ("ni,", 20.30, 20.44),
              ("buat", 20.44, 20.96), ("bantal", 20.96, 21.46), ("tidur,", 21.46, 21.98)),
    22.04: _w(("bantal", 22.08, 22.48), ("peluk,", 22.48, 23.26), ("alas", 23.44, 23.60), ("belakang.", 23.60, 24.26)),
    25.68: _w(("Macam-macam", 25.74, 26.14), ("kegunaan,", 26.14, 26.76), ("anak", 26.76, 26.96),
              ("korang", 26.96, 27.18), ("nak", 27.18, 27.32), ("minum", 27.32, 27.56), ("susu,", 27.56, 28.00),
              ("nak", 28.06, 28.16), ("baring", 28.16, 28.48), ("atas", 28.48, 28.72), ("ni", 28.72, 28.84),
              ("pun", 28.84, 29.00), ("boleh.", 29.00, 29.34)),
    29.68: _w(("Tak", 29.75, 30.10), ("kira", 30.10, 30.42), ("umur", 30.42, 30.74), ("apa-apa", 30.74, 31.06),
              ("pun", 31.06, 31.24), ("boleh.", 31.24, 31.88)),
    33.62: _w(("Comel,", 33.66, 34.00), ("lembut,", 34.00, 34.30), ("fluffy.", 34.30, 34.95)),
    39.55: _w(("Hampa", 39.58, 40.00), ("tengok", 40.00, 40.24), ("dekat", 40.24, 40.48), ("beg", 40.48, 40.60),
              ("kuning", 40.60, 40.70), ("ni.", 40.70, 40.80)),
}
DROP = []
BREAK_BEFORE = {1.72, 12.96, 20.44, 23.44, 26.76, 28.06, 28.84, 30.74, 40.24}   # forced caption chunk starts (source times)
KEYWORDS = {"BILIK", "TIDUR", "KOSONG", "MINAT", "MEOW-MEOW", "KUCING", "GEBU", "MAMI-MAMI", "SURPRISE", "BIRTHDAY",
            "COMEL", "LEMBUT", "BANTAL", "PELUK", "ALAS", "BELAKANG", "MACAM-MACAM", "KEGUNAAN", "MINUM", "SUSU",
            "BARING", "UMUR", "FLUFFY", "BEG", "KUNING"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood + niqab box from gridded proxy frames every 1s (fractions of the source frame: x0, y0, x1, y1).
HEADS = [
    (0, (0.15, 0.22, 0.60, 0.42)), (1, (0.08, 0.30, 0.52, 0.52)), (2, (0.28, 0.06, 0.80, 0.33)),
    (3, (0.28, 0.00, 0.88, 0.30)), (4, (0.26, 0.08, 0.76, 0.33)), (5, (0.24, 0.19, 0.72, 0.41)),
    (6, (0.13, 0.17, 0.60, 0.38)), (7, (0.12, 0.14, 0.53, 0.35)), (8, (0.25, 0.06, 0.74, 0.33)),
    (9, (0.13, 0.03, 0.62, 0.31)), (10, (0.09, 0.05, 0.58, 0.35)), (11, (0.27, 0.06, 0.82, 0.36)),
    (12, (0.26, 0.00, 0.84, 0.25)), (13, (0.28, 0.00, 0.80, 0.21)), (14, (0.13, 0.00, 0.66, 0.21)),
    (15, (0.03, 0.03, 0.45, 0.33)), (16, (0.11, 0.11, 0.52, 0.36)), (17, (0.12, 0.16, 0.57, 0.38)),
    (18, (0.14, 0.20, 0.56, 0.42)), (19, (0.10, 0.14, 0.52, 0.38)), (20, (0.17, 0.09, 0.65, 0.33)),
    (21, (0.30, 0.02, 0.80, 0.40)), (22, (0.46, 0.12, 0.91, 0.47)), (23, (0.51, 0.19, 0.93, 0.48)),
    (24, (0.28, 0.20, 0.72, 0.45)), (25, (0.27, 0.17, 0.71, 0.42)), (26, (0.28, 0.16, 0.73, 0.41)),
    (27, (0.30, 0.12, 0.74, 0.38)), (28, (0.40, 0.11, 0.87, 0.40)), (29, (0.47, 0.06, 1.00, 0.39)),
    (30, (0.43, 0.11, 0.88, 0.37)), (31, (0.48, 0.14, 0.92, 0.38)), (32, (0.55, 0.16, 0.99, 0.43)),
    (33, (0.44, 0.19, 0.85, 0.48)), (34, (0.43, 0.19, 0.84, 0.52)), (35, (0.42, 0.16, 0.86, 0.55)),
    (36, (0.49, 0.20, 0.88, 0.53)), (37, (0.53, 0.10, 1.00, 0.48)), (38, (0.55, 0.00, 1.00, 0.46)),
    (39, (0.56, 0.00, 1.00, 0.37)), (40, (0.66, 0.00, 1.00, 0.30)), (41, (0.76, 0.00, 1.00, 0.22)),
    (42, (0.95, 0.00, 1.00, 0.02)), (43, (0.95, 0.00, 1.00, 0.02)),
]
# the cat's printed face (eyes + mouth) where it is big on screen: steer labels off it
FACES = [(2.0, [(0.45, 0.37)]), (3.0, [(0.46, 0.33)]), (35.0, [(0.25, 0.30)]), (36.0, [(0.22, 0.33)]),
         (37.0, [(0.37, 0.27)]), (39.0, [(0.57, 0.29), (0.42, 0.27), (0.72, 0.27)]),
         (40.0, [(0.50, 0.30), (0.33, 0.27), (0.67, 0.27)])]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): bento tags in the top band, small signs just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 320, 1372, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.32, 0.05   # music.wav gain alone / under her voice (she talks almost all the time)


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
def graphics():
    """Few, compact labels (user rule): rounded bento-compartment tags ('tag', top band) and small rice-ball signs
    ('sign', top band first, lower band above the captions as the fallback). Nothing is drawn in the centre KEEP_OUT
    box; section changes are edge-only sakura petals + a soft peach corner glow."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, style="tag", emoji="", tone="peach", sound="mochi", vol=0.30):
        labels.append(dict(t0=t0, t1=t1, html=text, emoji=emoji, style=style, tone=tone,
                           py=TOP_Y,          # both prefer the top band (beside her head); lower band is the fallback
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="sakura", vol=0.22):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.06, vol))

    # hook: "Bilik tidur anak korang kosong sangat."
    lab(tl(0.95) - 0.05, tl(3.10), "Bilik anak <b>kosong</b>?", emoji="🛏️", tone="peach", vol=0.34)
    # "Lepas tu anak pula minat meow-meow kucing macam ni."
    lab(tl(4.50) - 0.06, tl(6.66), "Minat <b>kucing</b>", style="sign", emoji="🐱", tone="mint", sound="pop", vol=0.24)
    turn("surprise")
    # "... mami-mami mesti buat surprise lah. Dekat birthday anak ke kan."
    lab(tl(16.33) - 0.06, tl(19.02), "<b>Surprise</b> birthday", emoji="🎂", tone="sakura")
    turn("guna")
    # "Comel lembut macam ni, buat bantal tidur, bantal peluk, alas belakang."
    lab(tl(20.96) - 0.08, tl(24.26), "Bantal <b>tidur</b> + <b>peluk</b>", emoji="😴", tone="mint")
    # "Macam-macam kegunaan, anak korang nak minum susu, nak baring atas ni pun boleh."
    lab(tl(27.32) - 0.08, tl(29.34), "<b>Minum susu</b> • <b>baring</b>", emoji="🍼", tone="peach")
    # "Tak kira umur apa-apa pun boleh."
    lab(tl(29.75) - 0.06, tl(31.88), "Tak kira <b>umur</b>", style="sign", emoji="👶", tone="sakura", sound="pop",
        vol=0.24)
    # CTA: "Hampa tengok dekat beg kuning ni."
    lab(tl(40.00) - 0.08, BT["end"]["t0"] + 0.1, "Tengok <b>beg kuning</b>", style="sign", emoji="👇", tone="peach",
        sound="pop", vol=0.26)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing Bambam", sub="ceriakan bilik tidur si kecil 🌸",
               chips=["tidur", "peluk", "alas belakang"], cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("mochi", e0 - 0.02, 0.3))
    sfx.append(("sakura", e0 + 0.35, 0.22))
    sfx.append(("pop", e0 + 0.7, 0.22))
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
