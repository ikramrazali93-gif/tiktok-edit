#!/usr/bin/env python3
"""Edit for the sleeping calico-cat plush pillow (floral-print body), take 1 of 3 (IMG_3079), "Lullaby bulan bintang"
look. Hook: her own opening question to parents ("Anak korang tak ada bantal peluk lagi? Lepas tu dia minat kucing
pula."), played over a close-up of the cat's sleepy face. The graphics layer is a HyperFrames (HTML + GSAP)
composition: bedtime-lullaby night-light cards (navy glass, warm amber glow, crescent moon), soft twinkling stars,
sleepy "zzz", a moon riding a starry progress line, edge-only "lampu tidur" dim accents and a compact end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft lullaby music bed + SFX (ffmpeg)
  2. comp/data.js  - captions, labels, dim accents, end card + her head boxes for each of them (this script)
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
# One 35.9s handheld shot outdoors: she holds the sleeping calico-cat pillow (floral body, little tail), pats its
# head, turns it side-on to show the thickness, then pushes it up to the camera for close-ups of the sleepy face.
# Her face is covered by the niqab, so J-cuts never show a lip mismatch. Price talk at the end is cut
# ("... harga dia tengok promo ..."); the unclear "dan lebak tau, lebak macam ni" and "tutup mata kucing ni (?)"
# are cut too.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her opening line, kept first): "Anak korang tak ada bantal peluk lagi? | Dia minat kucing pula."
    # (the pause and the unclear "haa, lepas tu" between them cut) J-cut: the first 1.3s show the close-up of the sleepy face, then her with the cat.
    dict(name="hook", a=[(0.32, 1.72), (3.01, 4.20)], v=[(24.62, 25.92, 1, 1.0), (2.94, 4.23, 1, 1.0)]),
    # "Tengok kucing yang comel ni, | daripada kepala sampai ke badan dia semua lembut."  (she pats its head)
    dict(name="tengok", a="same", v=[(4.30, 5.80, 1, 1.0), (5.80, 9.40, 1, 1.07)]),
    # "Gebu macam tu,"  (very close, her hand on its head)
    dict(name="gebu", a="same", v=[(9.52, 10.30, 1, 1.0)]),
    # "Saiz dia lebih kurang dalam 56cm macam tu lah."
    dict(name="saiz", a="same", v=[(11.15, 14.46, 1, 1.0), (14.46, 15.30, 1, 1.06)]),
    # "Tapi dia memang betul-betul lembut. | Besar macam ni. Tu ketebalan dia."  (side-on: the thickness)
    dict(name="lembut", a="same", v=[(15.34, 17.00, 1, 1.0), (19.46, 21.42, 1, 1.0)]),
    # "Close up material dia pun best tau."  ("Kita" before it is unclear and cut)
    dict(name="close", a="same", v=[(22.72, 24.62, 1, 1.0)]),
    # she hums "tain tain tain" over the sleepy face close-up, then "comel!"
    dict(name="hum", a="same", v=[(26.22, 27.44, 1, 1.0), (27.90, 29.08, 1, 1.0)]),
    # CTA: "Cepat-cepat tengok | sekarang."  (she points down; "lah harga dia tengok promo" cut)
    dict(name="cta", a="same", v=[(32.22, 33.11, 1, 1.0), (34.35, 35.06, 1, 1.0)]),
    # end card over her hugging the cat, gentle slow-mo (silent)
    dict(name="end", a=None, v=[(34.95, 35.88, 0.5, 1.0)]),
]

FIX = {"bantai": "bantal", "tahu": "tau", "kocing": "kucing", "size": "saiz"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    0.32: _w(("Anak", 0.35, 0.58), ("korang", 0.58, 0.82), ("tak", 0.82, 1.00), ("ada", 1.00, 1.14),
             ("bantal", 1.14, 1.32), ("peluk", 1.32, 1.60), ("lagi?", 1.60, 1.70)),
    3.01: _w(("Dia", 3.02, 3.18), ("minat", 3.18, 3.40),
             ("kucing", 3.40, 3.76), ("pula.", 3.76, 4.18)),
    4.30: _w(("Tengok", 4.31, 4.58), ("kucing", 4.58, 4.80), ("yang", 4.80, 4.98), ("comel", 4.98, 5.22),
             ("ni,", 5.22, 5.74)),
    5.80: _w(("daripada", 5.84, 6.22), ("kepala", 6.22, 7.08), ("sampai", 7.08, 7.48), ("ke", 7.48, 7.72),
             ("badan", 7.72, 8.02), ("dia", 8.02, 8.34), ("semua", 8.34, 8.78), ("lembut.", 8.78, 9.36)),
    9.52: _w(("Gebu", 9.55, 9.93), ("macam", 10.00, 10.12), ("tu,", 10.14, 10.28)),
    11.15: _w(("Saiz", 11.18, 11.46), ("dia", 11.46, 11.58), ("lebih", 11.58, 11.80), ("kurang", 11.80, 12.02),
              ("dalam", 12.02, 12.70), ("56cm", 12.78, 14.44)),
    14.46: _w(("macam", 14.48, 14.86), ("tu", 14.86, 14.98), ("lah.", 14.98, 15.28)),
    15.34: _w(("Tapi", 15.36, 15.56), ("dia", 15.56, 15.76), ("memang", 15.76, 16.02), ("betul-betul", 16.02, 16.52),
              ("lembut.", 16.52, 16.96)),
    19.46: _w(("Besar", 19.53, 19.72), ("macam", 19.78, 19.95), ("ni.", 19.95, 20.08),
              ("Tu", 20.45, 20.56), ("ketebalan", 20.56, 21.14), ("dia.", 21.14, 21.40)),
    22.72: _w(("Close", 22.81, 23.06), ("up", 23.06, 23.26), ("material", 23.28, 23.66), ("dia", 23.66, 23.84),
              ("pun", 23.84, 24.08), ("best", 24.08, 24.26), ("tau.", 24.26, 24.58)),
    26.22: _w(("🎶 tain", 26.25, 26.50), ("tain", 26.58, 26.80), ("tain 🎶", 26.85, 27.40)),
    27.90: _w(("Comel!", 27.95, 29.04)),
    32.22: _w(("Cepat-cepat", 32.25, 32.88), ("tengok", 32.93, 33.10)),
    34.35: _w(("sekarang!", 34.40, 35.00)),
}
DROP = []
BREAK_BEFORE = {1.14, 3.02, 7.08, 16.02, 5.84, 8.34, 12.02, 14.48, 19.53, 20.45, 23.28, 27.95, 34.40}   # forced caption chunk starts (source times)
KEYWORDS = {"BANTAL", "PELUK", "KUCING", "COMEL", "KEPALA", "BADAN", "LEMBUT.", "LEMBUT", "GEBU", "SAIZ", "55CM",
            "BESAR", "KETEBALAN", "BEST", "56CM", "SEKARANG!", "COMEL!", "MINAT"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them. Checked by drawing them on the frames (check.py sheet).
HEADS = [
    (0, (0.53, 0.26, 0.84, 0.48)), (1, (0.58, 0.24, 0.90, 0.48)), (2, (0.56, 0.25, 0.87, 0.49)),
    (3, (0.50, 0.26, 0.82, 0.48)), (4, (0.56, 0.27, 0.88, 0.49)), (5, (0.55, 0.28, 0.87, 0.49)),
    (6, (0.70, 0.23, 0.99, 0.48)), (7, (0.64, 0.20, 0.99, 0.48)), (8, (0.68, 0.21, 1.00, 0.48)),
    (9, (0.83, 0.19, 1.00, 0.50)), (10, (0.86, 0.19, 1.00, 0.50)), (11, (0.68, 0.19, 1.00, 0.48)),
    (12, (0.53, 0.24, 0.85, 0.48)), (13, (0.46, 0.26, 0.81, 0.48)), (14, (0.44, 0.27, 0.76, 0.50)),
    (15, (0.38, 0.23, 0.65, 0.40)), (16, (0.23, 0.21, 0.52, 0.45)), (17, (0.25, 0.19, 0.56, 0.45)),
    (18, (0.15, 0.21, 0.47, 0.48)), (19, (0.15, 0.20, 0.47, 0.48)), (20, (0.12, 0.19, 0.38, 0.42)),
    (21, (0.24, 0.17, 0.48, 0.42)), (22, (0.20, 0.17, 0.40, 0.42)), (23, (0.05, 0.15, 0.32, 0.42)),
    (24, (0.30, 0.20, 0.58, 0.38)), (25, (0.10, 0.12, 0.45, 0.30)), (26, (0.05, 0.12, 0.45, 0.30)),
    (27, (0.08, 0.16, 0.48, 0.33)), (28, (0.00, 0.22, 0.50, 0.52)), (29, (0.00, 0.40, 0.38, 0.70)),
    (30, (0.00, 0.33, 0.40, 0.64)), (31, (0.38, 0.26, 0.72, 0.50)), (32, (0.37, 0.26, 0.67, 0.50)),
    (33, (0.33, 0.24, 0.68, 0.50)), (34, (0.23, 0.26, 0.58, 0.51)), (35, (0.20, 0.26, 0.57, 0.51)),
]
# the cat's sleepy face (centre point, fractions): labels try to stay off it (a soft cost, below her head)
FACES = [
    (0, [(0.37, 0.42)]), (1, [(0.43, 0.40)]), (2, [(0.42, 0.40)]), (3, [(0.40, 0.41)]), (4, [(0.44, 0.40)]),
    (5, [(0.43, 0.41)]), (6, [(0.42, 0.37)]), (7, [(0.43, 0.36)]), (8, [(0.47, 0.37)]), (9, [(0.48, 0.37)]),
    (10, [(0.45, 0.38)]), (11, [(0.50, 0.38)]), (12, [(0.33, 0.42)]), (13, [(0.33, 0.42)]), (14, [(0.33, 0.42)]),
    (15, [(0.52, 0.40)]), (16, [(0.60, 0.38)]), (17, [(0.78, 0.38)]), (18, [(0.63, 0.38)]), (19, [(0.73, 0.38)]),
    (20, [(0.54, 0.36)]), (22, [(0.62, 0.35)]), (23, [(0.60, 0.40)]), (24, [(0.70, 0.44)]), (25, [(0.60, 0.45)]),
    (26, [(0.55, 0.55)]), (27, [(0.60, 0.62)]), (28, [(0.62, 0.45)]), (29, [(0.72, 0.55)]), (30, [(0.73, 0.50)]),
    (31, [(0.68, 0.42)]), (32, [(0.68, 0.44)]), (33, [(0.72, 0.45)]), (34, [(0.73, 0.45)]), (35, [(0.70, 0.45)]),
]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): big cards in the top band, slim cards just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1372, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.40, 0.07   # lullaby bed alone / under her voice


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
    """Few, compact labels (user rule): 3 night-light cards ("head") preferring the top band and 4 slim cards
    ("line") just above the captions. Nothing is drawn in the centre KEEP_OUT box; section changes are an
    edge-only "lampu tidur" dim (vignette at the edges + stars twinkling along the top edge), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound="twinkle", vol=0.30, block=None):
        """style 'head': night-light card (script kicker + rounded headline), prefers the top band.
        style 'line': slim moon pill, prefers the lower band above the captions."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else LOW_Y,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="hush", vol=0.32):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.15, vol))

    # hook: "Anak korang tak ada bantal peluk lagi? | Lepas tu dia minat kucing pula."
    # one card per hook shot (the head is top-left in the close-up, right in the second shot)
    v0 = BT["hook"]["v"][0]
    lab(0.05, v0[1] - v0[0] - 0.04, "Belum ada | <b>bantal peluk?</b>", "untuk si kecil", emoji="🌙", vol=0.26)
    lab(v0[1] - v0[0] + 0.06, BT["hook"]["t0"] + BT["hook"]["dur"] - 0.02, "Si kecil | minat <b>kucing?</b>",
        emoji="🐱", sound="chime", vol=0.24)
    # "... daripada kepala sampai ke badan dia semua lembut."
    lab(tl(6.22) - 0.05, tl(9.36) + 0.15, "Lembut <b>kepala sampai badan</b>", emoji="☁️", style="line",
        sound="chime", vol=0.22)
    turn("saiz")
    lab(tl(12.78) - 0.05, tl(15.28) + 0.05, "Saiz <b>± 56 cm</b>", emoji="📏", style="line", sound="chime", vol=0.22)
    lab(tl(20.45) - 0.05, BT["lembut"]["t0"] + BT["lembut"]["dur"] - 0.02, "Tebal &amp; <b>gebu</b>", emoji="☁️",
        style="line", sound="chime", vol=0.22)
    turn("close")
    # she hums "tain tain tain" over the sleepy face, then "comel!"
    lab(0.10, BT["hum"]["dur"] - 0.05, "Muka tidur, | <b>comel!</b>", "shh... dia tidur", emoji="😴", block="hum", vol=0.26)
    lab(BT["cta"]["t0"] + 0.04, BT["cta"]["t0"] + BT["cta"]["dur"] - 0.03, "Tengok <b>beg kuning</b>", emoji="👇",
        style="line", sound="chime", vol=0.22)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bantal <b>Kucing Tidur</b>", script="selamat tidur, si comel",
               lines="± 56 cm · gebu · lembut", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("shimmer", e0 - 0.02, 0.22))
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
