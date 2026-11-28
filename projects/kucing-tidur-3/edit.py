#!/usr/bin/env python3
"""Edit for the sleeping calico-cat plush pillow (floral-print body), take 3 of 3 (IMG_3081), "Gelembung sabun" look.
Hook: her own stop-scroll opening over the cat's sleepy-face close-up ("Stop scroll! Cuba tengok muka dia ni. Comel
kan? Siapa je tak excited tengok comel macam ni."). Caption angle: "geng yang tak tahan benda comel" (a cute hug
buddy for yourself / grown-ups, kids love it too), different from take 1 ("teman tidur anak"), take 2 ("hadiah
anak buah") and the older video. The graphics layer is a HyperFrames (HTML + GSAP) composition: iridescent
soap-bubble cards and round bubble tags with a pearl fill and a shimmering rim, captions on a pearl pill where the
spoken word turns calico-orange under a little bubble, small bubbles that float up only at the frame edges, a
pearl progress line with a bubble riding it, and a compact bubble end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft bubbly music bed + SFX (ffmpeg)
  2. comp/data.js  - captions, labels, edge-bubble accents, end card + her head boxes for each of them (this script)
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
# One 33.6s handheld shot under a porch: it opens on a close-up of the cat's sleepy face (0-6s, her head hidden
# behind the cat), then she hugs the cat (her face peeks out on the left, then on the right), and ends pushing the
# cat up to the camera. Her face is covered by the niqab, so J-cuts never show a lip mismatch.
# Cut: the hummed "tain tain tain" (13.3-14.9), "Ha," before "dah ada ke belum", the drawn-out "kan?" after "teman
# tidur", the "okey?" after "excited lah", the price line "Harga tengah promo memang berbaloi" (27.4-30.3), pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening, over the sleepy-face close-up): "Stop scroll! Cuba tengok muka dia ni."
    dict(name="hook", a="same", v=[(0.42, 3.98, 1, 1.0)]),
    # "Comel kan?"
    dict(name="comel", a="same", v=[(4.40, 5.92, 1, 1.06)]),
    # "Siapa je tak excited tengok comel macam ni."  (she pulls the cat back and points at it)
    dict(name="excited", a="same", v=[(5.97, 8.84, 1, 1.0)]),
    # "Dah lah bulu lembut, | sedap peluk, fluffy."  (she hugs the cat)
    dict(name="lembut", a="same", v=[(9.12, 10.98, 1, 1.0), (10.98, 12.86, 1, 1.06)]),
    # "Dah ada ke belum bantal yang comel macam ni?"  (hummed "tain tain tain" and "Ha," before it cut)
    dict(name="belum", a="same", v=[(15.32, 17.68, 1, 1.0)]),
    # "Belilah anak korang yang suka sangat dengan meow-meow. | Buat bantal peluk, teman tidur."  ("kan?" cut)
    dict(name="anak", a="same", v=[(17.68, 20.32, 1, 1.0), (20.32, 22.40, 1, 1.05)]),
    # "Comel, mesti dia bahagia dan excited lah."  ("okey?" after it cut)
    dict(name="bahagia", a="same", v=[(23.68, 26.50, 1, 1.0)]),
    # "Besar pun besar juga ni."  (price line before it cut; the cat pushed up to the camera)
    dict(name="besar", a="same", v=[(30.40, 31.60, 1, 1.0)]),
    # end card over the cat close-up and her holding it, gentle slow-mo (silent)
    dict(name="end", a=None, v=[(31.60, 33.55, 0.8, 1.0)]),
]

FIX = {"bantai": "bantal", "bantian": "bantal", "tahu": "tau", "kocing": "kucing"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    0.42: _w(("Stop", 0.54, 0.70), ("scroll!", 0.84, 1.84), ("Cuba", 1.98, 2.28), ("tengok", 2.28, 2.58),
             ("muka", 2.58, 2.96), ("dia", 2.96, 3.28), ("ni.", 3.28, 3.94)),
    4.40: _w(("Comel", 4.42, 4.84), ("kan?", 4.84, 5.88)),
    5.97: _w(("Siapa", 6.00, 6.46), ("je", 6.46, 6.60), ("tak", 6.60, 6.74), ("excited", 6.74, 7.18),
             ("tengok", 7.18, 7.52), ("comel", 7.52, 7.86), ("macam", 7.86, 8.32), ("ni.", 8.32, 8.80)),
    9.12: _w(("Dah", 9.15, 9.40), ("lah", 9.40, 9.92), ("bulu", 9.96, 10.28), ("lembut,", 10.40, 10.94)),
    10.98: _w(("Sedap", 11.10, 11.42), ("peluk,", 11.42, 12.10), ("fluffy.", 12.40, 12.84)),
    15.32: _w(("Dah", 15.34, 15.50), ("ada", 15.50, 15.64), ("ke", 15.64, 15.80), ("belum,", 15.80, 16.50),
              ("bantal", 16.60, 16.92), ("yang", 16.92, 17.04), ("comel", 17.04, 17.20), ("macam", 17.20, 17.42),
              ("ni?", 17.42, 17.64)),
    17.68: _w(("Belilah", 17.72, 18.16), ("anak", 18.16, 18.40), ("korang", 18.40, 18.82), ("yang", 18.82, 18.96),
              ("suka", 18.96, 19.24), ("sangat", 19.24, 19.38), ("dengan", 19.38, 19.60), ("meow-meow.", 19.60, 20.30)),
    20.32: _w(("Buat", 20.36, 20.52), ("bantal", 20.52, 20.84), ("peluk,", 20.84, 21.24), ("teman", 21.40, 21.60),
              ("tidur.", 21.60, 22.30)),
    23.68: _w(("Comel,", 23.72, 24.28), ("mesti", 24.30, 24.92), ("dia", 24.92, 25.12), ("bahagia", 25.12, 25.58),
              ("dan", 25.58, 25.70), ("excited", 25.70, 26.32), ("lah.", 26.32, 26.44)),
    30.40: _w(("Besar", 30.46, 30.82), ("pun", 30.82, 30.92), ("besar", 30.92, 31.26), ("juga", 31.26, 31.44),
              ("ni.", 31.44, 31.58)),
}
DROP = []
BREAK_BEFORE = {1.98, 7.18, 11.10, 16.60, 19.24, 21.40, 25.58}   # forced caption chunk starts
KEYWORDS = {"SCROLL", "MUKA", "COMEL", "EXCITED", "BULU", "LEMBUT", "FLUFFY", "PELUK", "MEOW-MEOW",
            "TEMAN", "TIDUR", "BAHAGIA", "BESAR"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# 0-7s her head is hidden behind the cat (close-up, then the cat held in front of her face); 8-10s it is behind the
# cat's head (conservative boxes there anyway). edit.py turns these into px boxes (zoom applied) for each graphic's
# time window; the composition keeps every graphic HEAD_MARGIN px clear of all of them (check.py sheet).
HEADS = [
    (7, (0.40, 0.30, 0.75, 0.50)), (8, (0.38, 0.30, 0.75, 0.52)), (9, (0.38, 0.30, 0.78, 0.52)),
    (10, (0.35, 0.28, 0.82, 0.52)), (11, (0.08, 0.26, 0.44, 0.51)), (12, (0.00, 0.25, 0.40, 0.51)),
    (13, (0.04, 0.26, 0.42, 0.51)), (14, (0.06, 0.26, 0.42, 0.53)), (15, (0.06, 0.26, 0.42, 0.51)),
    (16, (0.00, 0.26, 0.34, 0.51)), (17, (0.35, 0.18, 0.80, 0.46)), (18, (0.40, 0.18, 0.85, 0.46)),
    (19, (0.58, 0.24, 0.92, 0.53)), (20, (0.62, 0.27, 0.96, 0.53)), (21, (0.62, 0.24, 0.98, 0.50)),
    (22, (0.60, 0.21, 0.98, 0.49)), (23, (0.60, 0.21, 0.98, 0.49)), (24, (0.60, 0.23, 1.00, 0.51)),
    (25, (0.60, 0.28, 1.00, 0.54)), (26, (0.60, 0.31, 1.00, 0.55)), (27, (0.60, 0.29, 1.00, 0.53)),
    (28, (0.54, 0.26, 1.00, 0.51)), (29, (0.60, 0.13, 1.00, 0.41)), (30, (0.60, 0.03, 1.00, 0.33)),
    (31, (0.70, 0.04, 1.00, 0.36)), (32, (0.80, 0.06, 1.00, 0.38)), (33, (0.54, 0.16, 1.00, 0.46)),
]
# the cat's sleepy face (centre point, fractions): labels try to stay off it (a soft cost, below her head)
FACES = [
    (0, [(0.48, 0.34)]), (1, [(0.50, 0.34)]), (2, [(0.58, 0.33)]), (3, [(0.52, 0.34)]), (4, [(0.48, 0.34)]),
    (5, [(0.46, 0.33)]), (6, [(0.50, 0.33)]), (7, [(0.56, 0.42)]), (8, [(0.55, 0.43)]), (9, [(0.55, 0.42)]),
    (10, [(0.55, 0.37)]), (11, [(0.55, 0.45)]), (12, [(0.60, 0.45)]), (13, [(0.60, 0.42)]), (14, [(0.50, 0.42)]),
    (15, [(0.50, 0.42)]), (16, [(0.55, 0.38)]), (17, [(0.40, 0.36)]), (18, [(0.45, 0.38)]), (19, [(0.50, 0.32)]),
    (20, [(0.55, 0.38)]), (21, [(0.42, 0.35)]), (22, [(0.40, 0.26)]), (23, [(0.40, 0.27)]), (24, [(0.42, 0.30)]),
    (25, [(0.40, 0.35)]), (26, [(0.40, 0.42)]), (27, [(0.45, 0.42)]), (28, [(0.40, 0.38)]), (29, [(0.35, 0.30)]),
    (30, [(0.45, 0.30)]), (31, [(0.45, 0.38)]), (32, [(0.45, 0.38)]), (33, [(0.35, 0.33)]),
]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): cards and tags in the top band, captions low
TOP_Y, LOW_Y, CAP_Y = 290, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.32, 0.06   # bubbly bed alone / under her voice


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
    """Few, compact labels (user rule): 2 soap-bubble cards ("head") and 4 round bubble tags ("line"), preferring
    the top band (tags drop to the slim gap just above the captions when her head fills the top band). Nothing is
    drawn in the centre KEEP_OUT box; section changes are an edge-only "bubble drift" accent (small bubbles rising
    in the left margin and popping in the top-band corners + a soft pearl edge vignette), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound="bubpop", vol=0.30, block=None):
        """style 'head': soap-bubble card (small kicker + Fredoka headline), prefers the top band.
        style 'line': round bubble tag, prefers the top band too (beside her head when it is high)."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 10,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="blub", vol=0.28):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.12, vol))

    # hook: "Stop scroll! Cuba tengok muka dia ni." -> "Comel kan?"
    lab(0.04, BT["hook"]["dur"] - 0.04, "<b>Stop scroll!</b>", "cuba tengok muka dia ni", emoji="✋",
        block="hook", sound="glint", vol=0.30)
    lab(0.05, BT["comel"]["dur"] - 0.04, "Comel <b>kan?</b>", emoji="🥺", style="line", block="comel", vol=0.30)
    turn("lembut")
    # "Dah lah bulu lembut, sedap peluk, fluffy."
    lab(tl(9.96) - 0.05, tl(12.84) + 0.05, "Bulu lembut · <b>fluffy</b>", emoji="☁️", style="line", vol=0.28)
    turn("belum")
    # "Dah ada ke belum bantal yang comel macam ni?"
    lab(0.05, BT["belum"]["dur"] - 0.04, "Dah ada <b>ke belum?</b>", "kucing tidur bulu gebu", emoji="🫧",
        block="belum", sound="glint", vol=0.28)
    # "Buat bantal peluk, teman tidur."
    lab(tl(20.36) - 0.05, tl(22.30) + 0.05, "Bantal peluk + <b>teman tidur</b>", emoji="😴", style="line", vol=0.26)
    # "Besar pun besar juga ni."
    lab(0.04, BT["besar"]["dur"] - 0.03, "Besar pun <b>besar!</b>", emoji="🤗", style="line", block="besar", vol=0.26)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing <b>Tidur</b> 😴", script="teman peluk paling comel",
               lines="bulu lembut · fluffy · besar", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("glint", e0 - 0.02, 0.26))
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
