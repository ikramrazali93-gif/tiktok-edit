#!/usr/bin/env python3
"""Edit for the sunflower cushions, take 2 of 3 (IMG_3087), "Poster vintaj 70an" look.
Hook: her line "Bayangkan kalau korang bagi hadiah dekat mak korang, bantal bunga yang comel macam ni. Mesti mak
korang happy." (it already opens the clip after a 5s intro line, so the intro line moves to the end as a wrap).
Caption angle: "idea hadiah" - for mak, kawan ofis, adik-beradik - plus "cantik dalam kereta" and the two sizes
(47cm / 37cm). Take 1 (bunga-matahari-1) is the sofa / living-room decor angle with a "sofa kosong" hook: this one
avoids the sofa angle.
The graphics layer is a HyperFrames (HTML + GSAP) composition in a 1970s retro poster look: cream poster cards with
a halftone texture, a brown outline and a hard rust offset shadow, a turning sunburst badge holding the emoji and a
groovy Shrikhand headline, stripe-capped tags (mustard / burnt orange / rust) that roll in with a smooth groovy
ease, captions on a cream pill where a mustard marker slides under the spoken word, edge-only accents (a rainbow arc
that blooms from the left edge + a three-stripe ribbon along the top edge), a striped progress bar with a little
rolling sun, thin 70s stripes down the left edge, and a compact poster end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + generated 70s soul/funk bed + SFX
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
# One 35.9s handheld shot outdoors: she holds the big and the small yellow sunflower cushion (brown waffle centre)
# in front of her, her head (hijab + niqab) above them; 25-29s are close-ups of the flowers (her head rises out of
# frame / hides behind the big flower); 31.5-32.5 she hugs both cushions together; at 34s she waves. Her face is
# covered by the niqab, so cuts inside a line never show a lip mismatch.
# Cut: nothing before the hook except her intro line "Tak sangka bantal yang cantik macam ni boleh buat orang
# tersenyum" (0-5s), which moves to the end as the wrap before the CTA (the series already has several "Tak
# sangka ... senyum" openers); the pause in "Besar macam ni size 47cm, | yang kecil sikit ni"; the price line
# "Okey, tengok harga dia dekat beg ku ni" (31.5-34.4; its first second of picture, her hugging both cushions,
# is reused silently under the end card).
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Bayangkan kalau korang bagi hadiah dekat mak korang, | bantal bunga yang comel macam ni. Mesti mak korang happy."
    dict(name="hook", a="same", v=[(5.05, 7.45, 1, 1.0), (7.45, 10.32, 1, 1.06)]),
    # "Bagi dekat kawan ofis ke, | bagi dekat adik-adik, kakak korang, adik korang ke. Mesti dia orang happy,"
    dict(name="kawan", a="same", v=[(10.32, 12.55, 1, 1.0), (12.55, 17.12, 1, 1.06)]),
    # "Letak dalam kereta pun cantik kan? Comel je."  (follows "happy," with no gap: the "Le" starts at 17.14)
    dict(name="kereta", a="same", v=[(17.12, 20.05, 1, 1.0)]),
    # "Besar macam ni size 47cm, | yang kecil sikit ni size 37cm."  (pause cut)
    dict(name="size", a="same", v=[(20.05, 22.18, 1, 1.0), (22.48, 24.80, 1, 1.06)]),
    # "Lawa, lawa weh, comel gini."  (close-ups of the flowers)
    dict(name="lawa", a="same", v=[(24.85, 28.10, 1, 1.0)]),
    # "Jahitan pun tip-top, | material pun best."
    dict(name="jahitan", a="same", v=[(28.10, 30.20, 1, 1.0), (30.20, 31.45, 1, 1.06)]),
    # wrap (from the opening): "Tak sangka bantal yang cantik macam ni boleh buat orang tersenyum."
    dict(name="senyum", a="same", v=[(0.00, 4.95, 1, 1.0)]),
    # CTA: "Tengok dekat bawah sekarang."  (price line before it cut)
    dict(name="cta", a="same", v=[(34.36, 35.60, 1, 1.06)]),
    # end card over her hugging both cushions together (unused footage from the cut price line), gentle slow-mo (silent)
    dict(name="end", a=None, v=[(31.60, 32.60, 0.6, 1.0)]),
]

FIX = {"ini": "ni", "tahu": "tau", "bantai": "bantal", "rata": "kereta", "hari": "hadiah"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    # "bagi hari dekat mak" (Whisper) heard as "bagi hadiah dekat mak" (the gift angle she goes on with)
    5.05: _w(("Bayangkan", 5.06, 5.74), ("kalau", 5.74, 5.88), ("korang", 5.88, 6.08), ("bagi", 6.08, 6.44),
             ("hadiah", 6.44, 6.72), ("dekat", 6.72, 6.84), ("mak", 6.84, 7.04), ("korang,", 7.04, 7.40)),
    7.45: _w(("bantal", 7.54, 7.76), ("bunga", 7.76, 8.02), ("yang", 8.02, 8.18), ("comel", 8.18, 8.36),
             ("macam", 8.36, 8.56), ("ni.", 8.56, 8.92), ("Mesti", 9.12, 9.42), ("mak", 9.42, 9.58),
             ("korang", 9.58, 9.80), ("happy.", 9.80, 10.26)),
    # "letak dalam rata" (Whisper) heard as "letak dalam kereta"
    17.12: _w(("Letak", 17.14, 17.38), ("dalam", 17.38, 17.56), ("kereta", 17.56, 17.90), ("pun", 17.90, 18.08),
              ("cantik", 18.08, 18.80), ("kan?", 18.80, 19.12), ("Comel", 19.32, 19.74), ("je.", 19.74, 20.00)),
    # full pass "comel macam ni"; the source re-run with context and the preview both hear "comel gini"
    24.85: _w(("Lawa,", 24.92, 25.90), ("lawa", 26.00, 26.42), ("weh,", 26.42, 26.86), ("comel", 26.92, 27.34),
              ("gini.", 27.34, 27.90)),
    # "Macam hitam pun tip top" (Whisper) heard as "Jahitan pun tip-top"
    28.10: _w(("Jahitan", 28.12, 28.90), ("pun", 28.90, 29.18), ("tip-top,", 29.18, 30.14)),
    30.20: _w(("material", 30.28, 30.58), ("pun", 30.58, 30.92), ("best.", 30.92, 31.40)),
    34.36: _w(("Tengok", 34.38, 34.66), ("dekat", 34.66, 35.02), ("bawah", 35.02, 35.38), ("sekarang.", 35.38, 35.56)),
}
DROP = []
BREAK_BEFORE = {6.08, 14.52, 15.92, 23.30, 26.92, 1.84, 2.88}   # forced caption chunk starts (source times)
KEYWORDS = {"HADIAH", "MAK", "HAPPY", "OFIS", "KERETA", "CANTIK", "47CM", "37CM", "LAWA", "TIP-TOP", "BEST",
            "TERSENYUM", "BAWAH", "BUNGA"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# 28s: her head is hidden behind the big flower (a small box where it peeks out, to be safe); 34s: + her waving hand.
# edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them (check.py sheet).
HEADS = [
    (0, (0.27, 0.23, 0.53, 0.49)), (1, (0.24, 0.22, 0.51, 0.48)), (2, (0.26, 0.23, 0.51, 0.48)),
    (3, (0.27, 0.24, 0.52, 0.49)), (4, (0.25, 0.23, 0.51, 0.49)), (5, (0.26, 0.23, 0.53, 0.49)),
    (6, (0.25, 0.22, 0.50, 0.48)), (7, (0.17, 0.22, 0.48, 0.48)), (8, (0.14, 0.22, 0.42, 0.48)),
    (9, (0.20, 0.22, 0.47, 0.48)), (10, (0.26, 0.22, 0.55, 0.48)), (11, (0.30, 0.22, 0.60, 0.48)),
    (12, (0.27, 0.23, 0.56, 0.48)), (13, (0.25, 0.23, 0.55, 0.48)), (14, (0.28, 0.23, 0.57, 0.48)),
    (15, (0.26, 0.22, 0.56, 0.48)), (16, (0.30, 0.22, 0.61, 0.48)), (17, (0.34, 0.22, 0.65, 0.48)),
    (18, (0.30, 0.22, 0.61, 0.48)), (19, (0.30, 0.23, 0.58, 0.48)), (20, (0.32, 0.24, 0.60, 0.47)),
    (21, (0.37, 0.25, 0.66, 0.46)), (22, (0.37, 0.25, 0.66, 0.46)), (23, (0.35, 0.23, 0.67, 0.48)),
    (24, (0.42, 0.25, 0.71, 0.48)), (25, (0.33, 0.24, 0.56, 0.47)), (26, (0.40, 0.20, 0.61, 0.33)),
    (27, (0.53, 0.16, 0.80, 0.25)), (28, (0.45, 0.10, 0.60, 0.15)), (29, (0.37, 0.17, 0.64, 0.40)),
    (30, (0.30, 0.22, 0.56, 0.47)), (31, (0.37, 0.23, 0.62, 0.48)), (32, (0.46, 0.24, 0.70, 0.48)),
    (33, (0.37, 0.22, 0.63, 0.48)), (34, (0.33, 0.18, 0.58, 0.47)), (34, (0.60, 0.20, 0.75, 0.40)),
    (35, (0.41, 0.21, 0.70, 0.47)),
]
FACES = []              # no printed faces on these cushions
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): poster cards and tags in the top band (sky / trees above her head), captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.24, 0.05    # 70s soul bed alone / under her voice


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
    """Few, compact labels (user rule): 2 poster cards ("head") and 5 stripe tags ("line"), preferring the top band
    (sky / trees above her head; they drop to the slim gap just above the captions when her head fills the top
    band). Nothing is drawn in the centre KEEP_OUT box; section changes are an edge-only accent (a rainbow arc
    blooming from the left edge + a three-stripe ribbon along the top edge), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound=None, vol=0.30, block=None):
        """style 'head': poster card (small kicker + Shrikhand headline), prefers the top band.
        style 'line': stripe-capped tag with a sun badge, prefers the top band too."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 10,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        sfx.append((sound or ("wah" if style == "head" else "clav"), t0 - 0.03, vol))

    def turn(block, vol=0.20):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append(("swirl", t - 0.22, vol))
        sfx.append(("tom", t - 0.02, 0.16))

    # hook: "Bayangkan kalau korang bagi hadiah dekat mak korang ..."
    lab(0.10, BT["hook"]["dur"] - 0.05, "Hadiah <b>untuk mak</b>", "idea hadiah comel", emoji="🌻", block="hook",
        vol=0.28)
    # "Bagi dekat kawan ofis ke, bagi dekat adik-adik, kakak korang ..."
    lab(0.05, BT["kawan"]["dur"] - 0.04, "Kawan ofis · <b>adik-beradik</b>", emoji="🎁", style="line", block="kawan",
        vol=0.24)
    # "Letak dalam kereta pun cantik kan? Comel je."
    lab(0.05, BT["kereta"]["dur"] - 0.04, "Cantik dalam <b>kereta</b>", emoji="🚗", style="line", block="kereta",
        vol=0.24)
    turn("size")
    # "Besar macam ni size 47cm, yang kecil sikit ni size 37cm."
    lab(0.06, BT["size"]["dur"] - 0.04, "2 saiz · <b>47 &amp; 37cm</b>", "besar &amp; kecil", emoji="📏", block="size",
        vol=0.28)
    turn("lawa")
    # "Jahitan pun tip-top, material pun best."
    lab(0.05, BT["jahitan"]["dur"] - 0.04, "Jahitan <b>tip-top</b>", emoji="🧵", style="line", block="jahitan",
        vol=0.24)
    turn("senyum")
    # "Tak sangka bantal yang cantik macam ni boleh buat orang tersenyum."
    lab(tl(1.84) - 0.05, BT["senyum"]["t0"] + BT["senyum"]["dur"] - 0.04, "Hadiah yang buat <b>senyum</b>",
        emoji="😊", style="line", sound="vibe", vol=0.12)
    # "Tengok dekat bawah sekarang."
    lab(0.04, BT["cta"]["dur"] - 0.03, "Tengok <b>beg kuning</b> 👇", emoji="🛒", style="line", block="cta",
        sound="vibe", vol=0.12)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bantal <b>Bunga</b>", script="idea hadiah · mak · kawan · adik",
               lines="2 saiz · 47cm · 37cm", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("wah", e0 - 0.02, 0.24))
    sfx.append(("vibe", e0 + 0.25, 0.14))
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
