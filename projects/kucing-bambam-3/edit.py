#!/usr/bin/env python3
"""Edit for the white standing cat plush ("kucing bambam"), take 3 of 5 (IMG_3073), "Scrapbook kertas & selotip" look.
Hook: her own opening line "Stop scroll, cuba korang tengok muka ni, kiut-miut kan?" (the camera pushes in to the
cat's face on it). Angle: for the grown-up cat lovers themselves ("geng pencinta kucing"), a cat you can hug.
The graphics layer is a HyperFrames (HTML + GSAP) composition: torn-paper scrapbook cards held on with washi tape
(typewriter text, handwritten keywords), small red ink stamps on cream paper, a torn kraft caption strip where a
strip of pink washi tape sticks behind the spoken word, a washi-tape progress strip with a paperclip, edge-only
tape strips + paper scraps fluttering in the margin for section changes, and a compact taped scrapbook end card.
User rules: never cover her face; keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation;
few compact labels (top band / lower band above the captions / sides); no full-screen wipes; no prices.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, tape accents, end card + her head boxes for each of them (this script)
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
# One 42.5s handheld shot on a road. 0-1.2 she waves with the long white cat plush (calico patches); 1.5-6.5 the
# camera pushes in to a close-up of the cat's face; 7-42 she hugs it in a character hoodie (never named). Her face is
# covered by the niqab, so J-cuts never show a lip mismatch. Cut: both price lines (12.14-16.10 "Harga dia tengok
# promo ... harga sekarang dekat bawah" and 34.44-38.80 "Harga tengok promo, jangan tak grab, rugi tau sayang"),
# "Ya Allah," (16.10-16.47, it runs straight on from the price line), "Ha tu," (19.90-20.44 and 26.40-27.82),
# the repeated "tengok-tengok-tengok" (38.80-41.37) and pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening, kept first): "Stop scroll, cuba korang tengok muka ni, kiut-miut kan?"
    # she waves, then the camera pushes in to the cat's face
    dict(name="hook", a="same", v=[(0.02, 4.32, 1, 1.0)]),
    # "Comel macam ni, takkan tak minat dengan meow yang comel-comel ni." (close-up, then she comes back in)
    dict(name="comel", a="same", v=[(4.55, 8.30, 1, 1.0)]),
    # "Peminat-peminat kucing semua, korang tengoklah ni."
    dict(name="peminat", a="same", v=[(8.62, 11.80, 1, 1.0)]),
    # "Gebu-gebas macam ni, sukanya-sukanya."  ("Ya Allah," dropped: it is glued to the cut price line)
    dict(name="gebu", a="same", v=[(16.47, 19.52, 1, 1.0)]),
    # "Saiz dia lebih kurang 70cm ataupun 75cm. | Gebu macam ni, lembut, fluffy."
    dict(name="saiz", a="same", v=[(20.72, 23.98, 1, 1.0), (23.98, 26.34, 1, 1.06)]),
    # "Tebal tau, ni sangat-sangat selesa buat bantal peluk boleh. | Nak buat bantal tidur, alas kepala pun
    # sangatlah sesuai."
    dict(name="selesa", a="same", v=[(27.84, 30.84, 1, 1.0), (30.84, 34.43, 1, 1.05)]),
    # CTA: "Tengok dekat bawah sekarang."
    dict(name="cta", a="same", v=[(41.37, 42.26, 1, 1.0)]),
    # scrapbook end card over her peace-sign shot (muted: "sayang / tengok-tengok-tengok" there)
    dict(name="end", a=None, v=[(38.50, 41.30, 1, 1.0)]),
]

FIX = {"bantai": "bantal", "pantai": "bantal", "terbay": "Tebal", "Scrooge": "scroll", "grek": "grab"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-sentence re-transcription + the loudness envelope)
OVERRIDE = {
    0.02: _w(("Stop", 0.18, 0.40), ("scroll,", 0.60, 1.12), ("cuba", 1.26, 1.48), ("korang", 1.50, 1.66),
             ("tengok", 1.66, 1.88), ("muka", 1.90, 2.44), ("ni,", 2.44, 2.94), ("kiut-miut", 3.16, 3.86),
             ("kan?", 3.86, 4.28)),
    4.55: _w(("Comel", 4.74, 5.00), ("macam", 5.00, 5.36), ("ni,", 5.36, 5.52), ("takkan", 5.90, 6.24),
             ("tak", 6.24, 6.70), ("minat", 6.70, 7.02), ("dengan", 7.02, 7.32), ("meow", 7.32, 7.56),
             ("yang", 7.56, 7.72), ("comel-comel", 7.72, 8.14), ("ni.", 8.14, 8.28)),
    8.62: _w(("Peminat-peminat", 8.64, 9.60), ("kucing", 9.60, 9.94), ("semua,", 9.94, 10.38),
             ("korang", 10.48, 10.88), ("tengoklah", 10.88, 11.62), ("ni.", 11.62, 11.78)),
    16.47: _w(("Gebu-gebas", 16.54, 17.12), ("macam", 17.12, 17.68), ("ni,", 17.68, 18.50),
              ("sukanya-sukanya.", 18.74, 19.50)),
    20.72: _w(("Saiz", 20.76, 20.94), ("dia", 20.94, 21.04), ("lebih", 21.04, 21.16), ("kurang", 21.16, 21.56),
              ("70cm", 21.56, 22.48), ("ataupun", 22.48, 23.04), ("75cm.", 23.04, 23.96)),
    23.98: _w(("Gebu", 24.00, 24.36), ("macam", 24.36, 24.66), ("ni,", 24.66, 25.00), ("lembut,", 25.20, 25.62),
              ("fluffy.", 25.72, 26.30)),
    27.84: _w(("Tebal", 27.88, 28.26), ("tau,", 28.26, 28.58), ("ni", 28.98, 29.12), ("sangat-sangat", 29.12, 29.56),
              ("selesa", 29.56, 29.92), ("buat", 29.92, 30.08), ("bantal", 30.08, 30.32), ("peluk", 30.32, 30.58),
              ("boleh.", 30.58, 30.82)),
    30.84: _w(("Nak", 30.88, 31.20), ("buat", 31.20, 31.32), ("bantal", 31.32, 31.62), ("tidur,", 31.62, 32.20),
              ("alas", 32.20, 32.50), ("kepala", 32.50, 32.94), ("pun", 32.94, 33.14), ("sangatlah", 33.14, 33.66),
              ("sesuai.", 33.66, 34.30)),
    41.37: _w(("Tengok", 41.40, 41.64), ("dekat", 41.64, 41.82), ("bawah", 41.82, 41.98), ("sekarang.", 41.98, 42.22)),
}
DROP = []
BREAK_BEFORE = {1.26, 3.16, 5.90, 18.74, 22.48, 28.98, 30.08, 32.20, 33.14}   # forced caption chunk starts (source times)
KEYWORDS = {"STOP", "SCROLL", "MUKA", "KIUT-MIUT", "COMEL", "COMEL-COMEL", "MEOW", "PEMINAT-PEMINAT", "KUCING",
            "GEBU-GEBAS", "SUKANYA-SUKANYA", "70CM", "75CM", "GEBU", "LEMBUT", "FLUFFY", "TEBAL", "SELESA",
            "PELUK", "TIDUR", "KEPALA", "SESUAI", "BAWAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood + niqab box from gridded proxy frames every 1s (fractions of the source frame: x0, y0, x1, y1).
# 2-5s: close-up of the cat's face, only a sliver of her hood at the top-right edge (3-5s: she is out of frame).
HEADS = [
    (0, (0.32, 0.02, 0.95, 0.46)), (1, (0.40, 0.00, 1.00, 0.42)), (2, (0.70, 0.00, 0.98, 0.07)),
    (3, (0.95, 0.00, 1.00, 0.02)), (4, (0.95, 0.00, 1.00, 0.02)), (5, (0.90, 0.00, 1.00, 0.04)),
    (6, (0.55, 0.00, 1.00, 0.28)), (7, (0.40, 0.08, 0.98, 0.48)), (8, (0.38, 0.13, 0.95, 0.50)),
    (9, (0.35, 0.14, 0.95, 0.50)), (10, (0.38, 0.14, 0.98, 0.50)), (11, (0.42, 0.15, 0.98, 0.52)),
    (12, (0.45, 0.12, 0.98, 0.50)), (13, (0.45, 0.15, 0.98, 0.52)), (14, (0.45, 0.17, 0.95, 0.50)),
    (15, (0.42, 0.18, 0.95, 0.52)), (16, (0.42, 0.18, 0.95, 0.52)), (17, (0.45, 0.17, 0.92, 0.48)),
    (18, (0.42, 0.17, 0.95, 0.50)), (19, (0.42, 0.15, 0.98, 0.50)), (20, (0.15, 0.00, 0.98, 0.32)),
    (21, (0.25, 0.00, 1.00, 0.30)), (22, (0.28, 0.00, 0.98, 0.36)), (23, (0.33, 0.06, 0.98, 0.42)),
    (24, (0.38, 0.10, 0.95, 0.46)), (25, (0.35, 0.10, 0.92, 0.46)), (26, (0.33, 0.05, 0.85, 0.42)),
    (27, (0.40, 0.06, 0.98, 0.42)), (28, (0.45, 0.08, 0.98, 0.48)), (29, (0.52, 0.00, 1.00, 0.48)),
    (30, (0.55, 0.00, 1.00, 0.42)), (31, (0.40, 0.05, 0.98, 0.42)), (32, (0.30, 0.13, 0.80, 0.48)),
    (33, (0.30, 0.15, 0.75, 0.52)), (34, (0.48, 0.15, 1.00, 0.52)), (35, (0.50, 0.08, 1.00, 0.50)),
    (36, (0.45, 0.08, 0.95, 0.48)), (37, (0.52, 0.08, 1.00, 0.48)), (38, (0.55, 0.08, 1.00, 0.48)),
    (39, (0.58, 0.08, 1.00, 0.50)), (40, (0.65, 0.08, 1.00, 0.50)), (41, (0.70, 0.15, 1.00, 0.52)),
    (42, (0.78, 0.18, 1.00, 0.52)),
]
# the cat's printed face in the close-up (2-6s): steer labels off it
FACES = [(2.0, [(0.48, 0.33), (0.30, 0.30), (0.66, 0.30)]), (3.0, [(0.50, 0.31), (0.33, 0.28), (0.70, 0.28)]),
         (4.0, [(0.55, 0.31), (0.38, 0.29), (0.76, 0.29)]), (5.0, [(0.55, 0.30), (0.38, 0.27), (0.74, 0.27)]),
         (6.0, [(0.42, 0.33), (0.26, 0.31), (0.60, 0.31)])]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): scrapbook cards in the top band, small stamps just above the captions, captions low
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
    """Few, compact labels (user rule): torn-paper scrapbook cards held on with washi tape ('tag', top band) and
    small red ink stamps on a cream paper scrap ('sign', top band first, lower band above the captions as the
    fallback). Nothing is drawn in the centre KEEP_OUT box; section changes are edge-only washi-tape strips + paper
    scraps fluttering down the left margin."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, style="tag", emoji="", tone="pink", paper="cream", sound="flutter", vol=0.30):
        labels.append(dict(t0=t0, t1=t1, html=text, emoji=emoji, style=style, tone=tone, paper=paper,
                           py=TOP_Y,          # both prefer the top band (beside her head); lower band is the fallback
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))
            if style == "tag":
                sfx.append(("tape", t0 + 0.16, vol * 0.8))

    def turn(block, sound="tape", vol=0.22):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.06, vol))
        sfx.append(("flutter", t + 0.08, vol * 0.8))

    # hook: "Stop scroll, cuba korang tengok muka ni, kiut-miut kan?"
    lab(0.04, tl(1.20), "<b>Stop</b> scroll!", emoji="✋", tone="pink", paper="cream", vol=0.34)
    sfx.append(("stamp", 0.06, 0.26))
    lab(tl(1.66) - 0.06, tl(4.26), "Tengok <b>muka ni</b>", emoji="🥹", tone="mint", paper="kraft")
    # "Comel macam ni, takkan tak minat dengan meow yang comel-comel ni."
    lab(tl(7.32) - 0.08, tl(8.28), "<b>Meow</b> comel-comel", style="sign", emoji="🐾", sound="stamp", vol=0.24)
    # "Peminat-peminat kucing semua, korang tengoklah ni."
    lab(tl(8.64) - 0.05, tl(11.70), "Peminat <b>kucing</b>", emoji="😻", tone="pink", paper="kraft")
    turn("gebu")
    # "Gebu-gebas macam ni, sukanya-sukanya."
    lab(tl(16.54) - 0.05, tl(19.48), "<b>Gebu-gebas</b>", style="sign", emoji="☁️", sound="stamp", vol=0.24)
    # "Saiz dia lebih kurang 70cm ataupun 75cm."
    lab(tl(21.04) - 0.08, tl(23.96), "± <b>70–75 cm</b>", emoji="📏", tone="mint", paper="cream")
    turn("selesa")
    # "... selesa buat bantal peluk boleh. Nak buat bantal tidur, alas kepala pun sangatlah sesuai."
    lab(tl(29.56) - 0.08, tl(34.28), "Bantal <b>peluk</b> + <b>tidur</b>", emoji="😴", tone="pink", paper="cream")
    # CTA: "Tengok dekat bawah sekarang."
    lab(tl(41.40) - 0.08, BT["end"]["t0"] + 0.1, "Tengok <b>beg kuning</b>", style="sign", emoji="👇",
        sound="stamp", vol=0.26)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing Bambam", sub="khas untuk geng pencinta kucing 🐾",
               stamp="No. 03", cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("flutter", e0 - 0.02, 0.3))
    sfx.append(("tape", e0 + 0.3, 0.24))
    sfx.append(("stamp", e0 + 0.75, 0.24))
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
