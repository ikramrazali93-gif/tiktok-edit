#!/usr/bin/env python3
"""Edit for the purple & pink character bolster pillows, take 2 of 3 (IMG_3083), "Candy pop gula-gula" look.
Hook: her own opening line ("Tak sangka bantal ni boleh buat orang senyum tau."), shot while she walks up to the
camera. Caption angle: "hadiah senyum untuk budak-budak yang kita sayang" - not only your own child: anak buah,
anak murid (take 1 was "hadiah birthday anak", two colours to pick from).
The two bolsters resemble well-known licensed characters: their names are never written or said anywhere
(labels, captions, cover, CAPTION.md, hashtags); they are "bolster karakter ungu & pink".
The graphics layer is a HyperFrames (HTML + GSAP) composition: lollipop cards (bubblegum-to-lilac candy body, thick
white sugar rim, a swirl lollipop badge) that squish in, jelly-bean tags that pop in like a gummy, sugar sprinkles
beside the labels only, captions on a white pill with a candy-cane striped rim where the spoken word turns bubblegum
pink under a tiny round candy, edge-only accents (candy-cane sticks sliding down the left margin + sprinkles
raining there), a candy-cane progress bar with a lollipop riding it, and a compact sweet-shop end card.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + bouncy candy-shop music bed + SFX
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
# One 40.4s handheld shot on a road with trees behind: she walks up to the camera (0-2s), then holds the pink and the
# lilac character bolsters in front of her, her head between/above them; close-ups at 24-29s. Her face is covered by
# the niqab, so cuts inside a line never show a lip mismatch.
# Cut: "ampun/hampir" (unclear, 12.75-13.45), the pause in "pula, | anak murid", the drawn-out "kan" (22.1-23.0),
# the "ha" + pause in "sangat-sangat | lembut", the pause after "80cm", the hummed "tantantan" (30.1-32.4), the
# price line "Harga pula tengah promo, tak mahal pun, jimat-jimat je harga ni" (34.1-39.2), the tail.
# (the end card reuses the cut "kan" moment 22.1-23.0 as silent slow-mo)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening, walking up to the camera): "Tak sangka bantal ni boleh buat orang senyum tau."
    dict(name="hook", a="same", v=[(0.42, 1.50, 1, 1.45), (1.50, 2.80, 1, 1.15), (2.80, 5.12, 1, 1.0)]),
    # "Anak korang mesti tersenyum gembira lah | kalau dapat bantal yang comel macam ni."
    dict(name="anak", a="same", v=[(5.18, 8.36, 1, 1.0), (8.36, 10.22, 1, 1.06)]),
    # "Tambah-tambah dia pun pulak minat macam ni."  ("ampun" after it cut)
    dict(name="minat", a="same", v=[(10.55, 12.75, 1, 1.0)]),
    # "Belilah buat apa tu hadiah ke, | anak buah ke, anak sendiri ke."
    dict(name="gift", a="same", v=[(13.46, 16.30, 1, 1.0), (16.30, 18.02, 1, 1.06)]),
    # "Tak ada anak lagi, beli dah untuk anak buah pula, | anak murid ke."  (pause + "kan" cut)
    dict(name="murid", a="same", v=[(18.08, 20.82, 1, 1.0), (21.16, 22.10, 1, 1.06)]),
    # "Comel sangat-sangat, | lembut macam ni."  (pause cut)
    dict(name="comel", a="same", v=[(23.02, 24.36, 1, 1.0), (24.54, 25.20, 1, 1.06)]),
    # "Ni yang size 80cm, | yang sebelah ni size 60cm."  (pause cut)
    dict(name="size", a="same", v=[(25.20, 27.10, 1, 1.0), (27.58, 30.10, 1, 1.0)]),
    # "Fluffy, gebu-gebas!"  (humming before it cut; price line after it cut)
    dict(name="fluffy", a="same", v=[(32.45, 34.08, 1, 1.0)]),
    # end card over her holding both bolsters, gentle slow-mo (silent): the unused "kan" moment (22.1-23.0), where her
    # head sits lower than at the very end of the clip, so the sweet-shop sign fits in the sky above her
    dict(name="end", a=None, v=[(22.10, 23.00, 0.5, 1.0)]),
]

FIX = {"ini": "ni", "tahu": "tau", "bantai": "bantal"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    # "...macam ni. Ha, ni yang size 80cm" - the "ha" (heard as "Anak") is left out of the caption
    25.20: _w(("Ni", 25.34, 25.50), ("yang", 25.50, 25.72), ("size", 25.72, 25.88), ("80cm,", 25.88, 27.08)),
    32.45: _w(("Fluffy,", 32.60, 32.96), ("gebu-gebas!", 33.16, 33.90)),
}
DROP = []
BREAK_BEFORE = {8.36, 16.38, 21.28, 24.74, 27.60}   # forced caption chunk starts
KEYWORDS = {"SANGKA", "SENYUM", "TERSENYUM", "GEMBIRA", "COMEL", "MINAT", "HADIAH", "BUAH", "MURID", "LEMBUT",
            "80CM", "60CM", "FLUFFY", "GEBU-GEBAS!"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1, y1).
# edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them (check.py sheet).
HEADS = [
    (0, (0.41, 0.31, 0.52, 0.40)), (1, (0.48, 0.30, 0.64, 0.44)), (2, (0.40, 0.28, 0.62, 0.46)),
    (3, (0.47, 0.26, 0.70, 0.47)), (4, (0.42, 0.30, 0.66, 0.50)), (5, (0.39, 0.30, 0.63, 0.52)),
    (6, (0.43, 0.29, 0.70, 0.51)), (7, (0.44, 0.27, 0.71, 0.49)), (8, (0.28, 0.28, 0.54, 0.49)),
    (9, (0.21, 0.26, 0.53, 0.48)), (10, (0.25, 0.18, 0.62, 0.43)), (11, (0.19, 0.19, 0.54, 0.42)),
    (12, (0.18, 0.22, 0.47, 0.43)), (13, (0.23, 0.22, 0.53, 0.44)), (14, (0.33, 0.21, 0.62, 0.43)),
    (15, (0.30, 0.19, 0.63, 0.43)), (16, (0.33, 0.20, 0.63, 0.42)), (17, (0.31, 0.21, 0.59, 0.43)),
    (18, (0.33, 0.21, 0.66, 0.43)), (19, (0.27, 0.21, 0.60, 0.43)), (20, (0.33, 0.22, 0.61, 0.43)),
    (21, (0.26, 0.24, 0.54, 0.45)), (22, (0.27, 0.25, 0.55, 0.45)), (23, (0.37, 0.24, 0.67, 0.45)),
    (24, (0.18, 0.16, 0.52, 0.41)), (25, (0.00, 0.02, 0.32, 0.32)), (26, (0.00, 0.00, 0.25, 0.24)),
    (27, (0.05, 0.00, 0.48, 0.27)), (28, (0.56, 0.00, 0.98, 0.32)), (29, (0.58, 0.00, 1.00, 0.32)),
    (30, (0.56, 0.14, 0.91, 0.37)), (31, (0.40, 0.14, 0.71, 0.37)), (32, (0.41, 0.17, 0.73, 0.39)),
    (33, (0.32, 0.15, 0.69, 0.39)), (34, (0.35, 0.14, 0.67, 0.38)), (35, (0.35, 0.18, 0.72, 0.40)),
    (36, (0.30, 0.18, 0.72, 0.40)), (37, (0.35, 0.14, 0.76, 0.40)), (38, (0.30, 0.13, 0.72, 0.38)),
    (39, (0.27, 0.18, 0.67, 0.39)), (40, (0.12, 0.14, 0.47, 0.36)),
]
# the two characters' faces (centre points, fractions): labels try to stay off them (a soft cost, below her head)
_F = {0: [(0.45, 0.42), (0.52, 0.42)], 2: [(0.40, 0.48), (0.62, 0.48)], 6: [(0.38, 0.53), (0.70, 0.52)],
      10: [(0.22, 0.55), (0.65, 0.47)], 14: [(0.30, 0.52), (0.65, 0.45)], 23: [(0.30, 0.55), (0.62, 0.55)],
      25: [(0.50, 0.52), (0.62, 0.60)], 28: [(0.42, 0.42), (0.95, 0.45)], 30: [(0.40, 0.42), (0.70, 0.40)],
      35: [(0.30, 0.55), (0.65, 0.52)]}
FACES = [(s, _F[max(k for k in _F if k <= s)]) for s in range(41)]
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): cards and tags in the top band (sky/trees above her head), captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.06   # candy-shop bed alone / under her voice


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
    """Few, compact labels (user rule): 2 lollipop cards ("head") and 5 jelly-bean tags ("line"), preferring the top
    band (sky/trees above her head; they drop to the slim gap just above the captions when her head fills the top
    band). Nothing is drawn in the centre KEEP_OUT box; section changes are an edge-only accent (candy-cane sticks
    sliding down the left margin + sprinkles raining there), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound=None, vol=0.30, block=None):
        """style 'head': lollipop card (small kicker + Sniglet headline), prefers the top band.
        style 'line': jelly-bean tag with a candy badge, prefers the top band too."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 10,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        sfx.append((sound or ("squish" if style == "head" else "gummy"), t0 - 0.03, vol))

    def turn(block, sound="sprinkle", vol=0.26):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.1, vol))
        sfx.append(("twinkle", t + 0.05, 0.14))

    # hook: "Tak sangka bantal ni boleh buat orang senyum tau."
    lab(0.10, BT["hook"]["dur"] - 0.05, "Tak <b>sangka!</b>", "bantal pun buat senyum", emoji="😆", block="hook",
        sound="candy", vol=0.30)
    # "Anak korang mesti tersenyum gembira lah kalau dapat bantal yang comel macam ni."
    lab(tl(6.98) - 0.05, tl(10.20), "Senyum <b>sampai telinga</b>", emoji="😁", style="line", vol=0.28)
    # "Tambah-tambah dia pun pulak minat macam ni."
    lab(0.05, BT["minat"]["dur"] - 0.04, "Minat <b>karakter comel?</b>", emoji="💜", style="line", block="minat", vol=0.26)
    turn("gift")
    # "Belilah buat apa tu hadiah ke, anak buah ke, anak sendiri ke."
    lab(0.06, BT["gift"]["dur"] - 0.04, "Buat <b>hadiah!</b>", "anak sendiri · anak buah", emoji="🎁", block="gift",
        vol=0.30)
    # "Tak ada anak lagi, beli dah untuk anak buah pula, anak murid ke."
    lab(tl(19.26) - 0.05, BT["murid"]["t0"] + BT["murid"]["dur"] - 0.04, "Anak buah · <b>anak murid</b>",
        emoji="📚", style="line", vol=0.26)
    turn("size")
    # "Ni yang size 80cm, yang sebelah ni size 60cm."
    lab(0.05, BT["size"]["dur"] - 0.04, "2 saiz · <b>80cm · 60cm</b>", emoji="📏", style="line", block="size", vol=0.28)
    # "Fluffy, gebu-gebas!"
    lab(0.04, BT["fluffy"]["dur"] - 0.03, "Fluffy, <b>gebu!</b>", emoji="☁️", style="line", block="fluffy", vol=0.26)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bolster <b>Comel</b>", script="ungu &amp; pink · teman peluk",
               lines="2 saiz · 80cm · 60cm", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("candy", e0 - 0.02, 0.26))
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
