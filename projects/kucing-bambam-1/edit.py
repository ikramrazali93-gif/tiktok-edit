#!/usr/bin/env python3
"""Edit for the white standing cat plush ("kucing bambam"), take 1 of 5 (IMG_3071), "Sketchbook pensel warna"
look. Hook: her own opening question "Anak korang peluk apa malam-malam?". The graphics layer is a HyperFrames
(HTML + GSAP) composition: coloured-pencil sketchbook cards (paper grain, double pencil outline that draws itself,
coloured-pencil hatching behind the key words), small pencil notes, doodled paws / whiskers / moon, a pencil
progress line and edge-only pencil scribbles for section changes.
User rules: never cover her face; keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation;
few compact labels (top band / lower band above the captions / sides); no full-screen wipes; no prices.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, scribble accents, end card + her head boxes for each of them (this script)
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
# One 44.3s handheld shot on a road: she hugs the long white cat plush (calico patches) and talks the whole time.
# Her face is covered by the niqab, so J-cuts never show a lip mismatch. Price lines (35.5-37.0 "Harga pun
# sangat-sangat murah", 40.6-42.0 "Harganya sangat-sangat murah tau") are cut; the unclear "bolehlah anak korang
# buat bantal tidang" (31.3-34.7) and the mumbled "ini ... semua material" (15.8-17.6) are cut too.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening question, kept first): "Anak korang peluk apa malam-malam?"  punch-in on "malam-malam"
    dict(name="hook", a="same", v=[(0.00, 1.10, 1, 1.0), (1.10, 1.98, 1, 1.08)]),
    # "Kalau bantal peluk yang dah lama tu dah busuk-busuk tu, | korang tukarlah dengan bantal yang comel ni."
    dict(name="lama", a=[(2.72, 8.70)], v=[(2.72, 5.70, 1, 1.0), (5.70, 8.70, 1, 1.06)]),
    # "Kalau anak peminat meow-meow, beli yang macam ni."  (ends on the close-up of the cat's face)
    dict(name="meow", a="same", v=[(9.12, 12.20, 1, 1.0)]),
    # "Saiz dia dalam 75cm, 70cm macam tu."  (close-up, she pats the cat)
    dict(name="saiz", a="same", v=[(12.22, 15.34, 1, 1.0)]),
    # "Bulu-bulu fluffy lembut je. | Dalam dia pun material yang sangat-sangat lembut, kapas."
    dict(name="lembut", a="same", v=[(17.66, 19.86, 1, 1.0), (19.86, 22.58, 1, 1.05)]),
    # "Dan dia lebar, elok, besar macam ni kan? | Memang selesa sangat."
    dict(name="lebar", a="same", v=[(22.94, 25.78, 1, 1.0), (25.78, 27.12, 1, 1.06)]),
    # "Ini kalau kita nak buat bantal kepala pun sangat-sangat selesa."  (she rests her head on it)
    dict(name="kepala", a="same", v=[(27.22, 31.26, 1, 1.0)]),
    # "Saya tak sangka yang besar macam ni dengan comel macam ni."
    dict(name="sangka", a="same", v=[(37.12, 40.32, 1, 1.0)]),
    # CTA: "Tengok dekat bawah sekarang."  ("Harganya sangat-sangat murah tau," before it is cut)
    dict(name="cta", a="same", v=[(42.06, 44.12, 1, 1.0)]),
    # sketchbook end card over her hugging the cat, thumbs up (muted)
    dict(name="end", a=None, v=[(32.20, 34.90, 1, 1.0)]),
]

FIX = {"bantai": "bantal", "Saiz": "Saiz", "tukarlah": "tukarlah"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-sentence re-transcription + the loudness envelope)
OVERRIDE = {
    2.72: _w(("Kalau", 2.80, 3.12), ("bantal", 3.12, 3.54), ("peluk", 3.54, 3.92), ("yang", 3.92, 4.24),
             ("dah", 4.24, 4.42), ("lama", 4.42, 4.74), ("tu,", 4.74, 4.90), ("dah", 4.90, 5.02), ("busuk-busuk", 5.02, 5.68),
             ("tu,", 5.70, 6.28), ("korang", 6.30, 6.70), ("tukarlah", 6.70, 7.18), ("dengan", 7.18, 7.38),
             ("bantal", 7.38, 7.74), ("yang", 7.74, 7.90), ("comel", 7.90, 8.18), ("ni.", 8.18, 8.66)),
    17.66: _w(("Bulu-bulu", 17.70, 18.12), ("fluffy,", 18.12, 18.80), ("lembut", 18.92, 19.36), ("je.", 19.36, 19.80)),
    22.94: _w(("Dan", 22.96, 23.22), ("dia", 23.22, 23.90), ("lebar,", 23.94, 24.34), ("elok,", 24.48, 24.66),
              ("besar", 24.68, 24.96), ("macam", 24.96, 25.22), ("ni", 25.22, 25.46), ("kan?", 25.46, 25.74)),
    27.22: _w(("Ini", 27.24, 27.78), ("kalau", 27.78, 28.00), ("kita", 28.00, 28.24), ("nak", 28.24, 28.46),
              ("buat", 28.46, 28.66), ("bantal", 28.66, 28.96), ("kepala", 28.96, 29.38), ("pun", 29.38, 29.62),
              ("sangat-sangat", 29.62, 30.20), ("selesa.", 30.48, 31.20)),
    42.06: _w(("Tengok", 42.08, 42.32), ("dekat", 42.32, 42.72), ("bawah", 42.72, 43.06), ("sekarang.", 43.06, 43.60)),
}
DROP = []
BREAK_BEFORE = {3.92, 4.90, 6.30, 7.18, 11.26, 19.86, 20.82, 25.98, 28.66, 29.62, 38.54, 39.18}   # forced caption chunk starts (source times)
KEYWORDS = {"PELUK", "MALAM-MALAM", "BUSUK-BUSUK", "COMEL", "MEOW-MEOW", "75CM", "70CM", "FLUFFY", "LEMBUT",
            "KAPAS", "LEBAR", "BESAR", "SELESA", "KEPALA", "SANGKA", "BAWAH", "TUKARLAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame: x0, y0, x1, y1).
# In the close-ups (11-15s, 22-25s) the cat fills the frame and only the edge of her head shows at the top right.
HEADS = [
    (0, (0.53, 0.11, 0.88, 0.43)), (1, (0.52, 0.09, 0.87, 0.41)), (2, (0.49, 0.09, 0.85, 0.41)),
    (3, (0.54, 0.12, 0.87, 0.43)), (4, (0.51, 0.12, 0.85, 0.42)), (5, (0.50, 0.11, 0.86, 0.42)),
    (6, (0.55, 0.11, 0.90, 0.42)), (7, (0.58, 0.11, 0.99, 0.44)), (8, (0.53, 0.14, 0.88, 0.46)),
    (9, (0.51, 0.13, 0.86, 0.45)), (10, (0.55, 0.04, 0.99, 0.40)), (11, (0.76, 0.00, 1.00, 0.36)),
    (12, (0.83, 0.00, 1.00, 0.28)), (13, (0.83, 0.00, 1.00, 0.30)), (14, (0.76, 0.00, 1.00, 0.36)),
    (15, (0.70, 0.08, 1.00, 0.42)), (16, (0.53, 0.05, 0.99, 0.46)), (17, (0.58, 0.12, 0.96, 0.45)),
    (18, (0.45, 0.13, 0.80, 0.44)), (19, (0.42, 0.11, 0.85, 0.44)), (20, (0.66, 0.08, 1.00, 0.42)),
    (21, (0.53, 0.04, 0.94, 0.42)), (22, (0.83, 0.00, 1.00, 0.22)), (23, (0.83, 0.00, 1.00, 0.22)),
    (24, (0.83, 0.00, 1.00, 0.22)), (25, (0.83, 0.00, 1.00, 0.32)), (26, (0.58, 0.00, 1.00, 0.36)),
    (27, (0.53, 0.03, 0.99, 0.36)), (28, (0.58, 0.03, 0.96, 0.40)), (29, (0.48, 0.10, 0.91, 0.42)),
    (30, (0.51, 0.13, 0.91, 0.44)), (31, (0.48, 0.13, 0.91, 0.44)), (32, (0.51, 0.13, 0.91, 0.47)),
    (33, (0.51, 0.11, 0.94, 0.47)), (34, (0.59, 0.11, 0.96, 0.44)), (35, (0.62, 0.13, 0.99, 0.44)),
    (36, (0.53, 0.13, 0.88, 0.44)), (37, (0.53, 0.14, 0.91, 0.44)), (38, (0.67, 0.08, 1.00, 0.40)),
    (39, (0.65, 0.06, 1.00, 0.40)), (40, (0.70, 0.08, 1.00, 0.42)), (41, (0.65, 0.11, 1.00, 0.45)),
    (42, (0.65, 0.13, 1.00, 0.45)), (43, (0.65, 0.13, 1.00, 0.45)), (44, (0.65, 0.13, 1.00, 0.45)),
]
FACES = []              # the cat's face is printed on the plush; she is the one we must never cover
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): sketch cards in the top band, pencil notes just above the captions, captions low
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
    """Few, compact labels (user rule): sketchbook cards ('card', top band) and small pencil notes ('note', lower
    band above the captions). Nothing is drawn in the centre KEEP_OUT box; section changes are edge-only pencil
    scribbles + a light paper flash."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, style="card", emoji="", doodle="", sound="pencil", vol=0.30):
        labels.append(dict(t0=t0, t1=t1, html=text, emoji=emoji, style=style, doodle=doodle,
                           py=TOP_Y,          # both prefer the top band (beside her head); lower band is the fallback
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="scribble", vol=0.26):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.12, vol))

    # hook: "Anak korang peluk apa malam-malam?"
    lab(0.05, BT["lama"]["t0"] + 0.35, "Anak peluk apa <b>malam-malam?</b>", emoji="🌙", doodle="moon",
        sound="pencil", vol=0.34)
    sfx.append(("ding", 0.02, 0.16))
    # "Kalau bantal peluk yang dah lama tu dah busuk-busuk tu"
    lab(tl(4.24) - 0.05, tl(6.28), "Bantal lama dah <b>busuk?</b>", style="note", emoji="🙅‍♀️")
    turn("meow")
    lab(tl(9.84) - 0.05, tl(12.10) + 0.1, "Peminat <b>meow-meow</b>", emoji="🐱", doodle="paw")
    lab(tl(13.06) - 0.05, tl(15.30), "± 70–75 cm", style="note", emoji="📏")
    lab(tl(18.12) - 0.1, tl(21.08), "Bulu <b>fluffy</b>, isi kapas", emoji="☁️", doodle="whisker")
    turn("kepala")
    lab(tl(28.66) - 0.1, tl(31.20), "<b>Bantal kepala</b> pun boleh", emoji="😴", style="note")
    lab(tl(42.08) - 0.08, BT["cta"]["t0"] + BT["cta"]["dur"] - 0.04, "Tengok <b>beg kuning</b>", style="note",
        emoji="👇", sound="ding", vol=0.18)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing Bambam", sub="bantal peluk ± 70–75 cm · bulu fluffy",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("page", e0 - 0.02, 0.28))
    sfx.append(("pencil", e0 + 0.25, 0.24))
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
