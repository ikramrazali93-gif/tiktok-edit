#!/usr/bin/env python3
"""Edit for the white standing cat plush ("kucing bambam"), take 2 of 5 (IMG_3072), "Neon malam Tokyo" look.
Hook: her own opening line "Tak sangka bantal ni boleh buat anak buah korang tersenyum, happy." (she pops out from
behind the cat on it). Angle: a birthday present for the niece/nephew who loves cats. The graphics layer is a
HyperFrames (HTML + GSAP) composition: dark glass tags with glowing neon-tube text (pink / cyan) that flicker on,
small neon line icons (cat ears, heart, cake), a neon caption strip, a neon progress line, rain-streak + neon-line
accents on the frame edges for section changes, and a compact neon-sign end card.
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
# One 33.5s handheld shot on a road: she holds the long white cat plush (calico patches) and talks the whole time;
# 30.7-33.4 is a silent close-up of the cat's face. Her face is covered by the niqab, so J-cuts never show a lip
# mismatch. No price talk in this clip. Cut: the silent lead-in (0-0.85), small pauses, "Okey," before "gebu"
# (17.0-17.27), the pause and a false-start syllable before "tebal" (19.28-19.93), "Nah," before "korang buatlah" (24.38-24.72) and the trailing "Okey.".
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (her own opening, kept first): "Tak sangka bantal ni boleh buat anak buah korang tersenyum, | happy."
    # she pops out from behind the cat; the pause before "happy" is cut and hidden by a punch-in
    dict(name="hook", a="same", v=[(0.85, 4.48, 1, 1.0), (4.72, 5.68, 1, 1.08)]),
    # "Cuba bayangkan korang bagi waktu birthday dia, | dah lah dia minat sangat dengan meow-meow kucing-kucing itu."
    dict(name="bday", a="same", v=[(5.93, 8.24, 1, 1.0), (8.46, 11.27, 1, 1.05)]),
    # "Kalau orang bagi ni, tengok kucing yang | bam-bam gini, mesti dia lagi happy kan."
    dict(name="bambam", a="same", v=[(11.28, 14.15, 1, 1.0), (14.15, 16.88, 1, 1.07)]),
    # "Gebu macam ni, fluffy. | Tebal macam ni, sedap."
    dict(name="gebu", a="same", v=[(17.27, 19.28, 1, 1.0), (19.93, 21.03, 1, 1.05)]),
    # "Boleh buat bantal kepala, bantal peluk, macam-macam kegunaan lah."
    dict(name="guna", a="same", v=[(21.33, 24.33, 1, 1.0)]),
    # "Korang buatlah anak korang ataupun anak buah korang | tersenyum, happy, gembira."
    dict(name="senyum", a="same", v=[(24.73, 27.62, 1, 1.0), (27.62, 30.66, 1, 1.06)]),
    # neon end card over the close-up of the cat's face (muted; she never says a beg-kuning CTA here)
    dict(name="end", a=None, v=[(30.75, 33.45, 1, 1.0)]),
]

FIX = {"bantai": "bantal", "bam": "bam", "Gubu": "Gebu"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-sentence re-transcription + the loudness envelope)
OVERRIDE = {
    0.85: _w(("Tak", 0.90, 1.12), ("sangka", 1.12, 1.48), ("bantal", 1.48, 1.90), ("ni", 1.90, 2.20),
             ("boleh", 2.20, 2.46), ("buat", 2.46, 2.68), ("anak", 2.68, 2.98), ("buah", 2.98, 3.20),
             ("korang", 3.20, 3.64), ("tersenyum,", 3.64, 4.40)),
    4.72: _w(("happy.", 4.76, 5.60)),
    14.15: _w(("bam-bam", 14.18, 14.64), ("gini,", 14.64, 14.92), ("mesti", 15.24, 15.36), ("dia", 15.36, 15.92),
              ("lagi", 15.92, 16.22), ("happy", 16.22, 16.66), ("kan?", 16.66, 16.86)),
    17.27: _w(("Gebu", 17.30, 17.54), ("macam", 17.54, 17.74), ("ni,", 17.74, 18.18), ("fluffy.", 18.20, 19.14)),
    19.93: _w(("Tebal", 19.97, 20.30), ("macam", 20.30, 20.50), ("ni,", 20.50, 20.66), ("sedap.", 20.66, 21.00)),
    21.33: _w(("Boleh", 21.36, 21.56), ("buat", 21.56, 21.68), ("bantal", 21.68, 21.92), ("kepala,", 21.92, 22.36),
              ("bantal", 22.54, 22.76), ("peluk,", 22.76, 23.18), ("macam-macam", 23.34, 23.64),
              ("kegunaan", 23.64, 24.06), ("lah.", 24.06, 24.30)),
    24.73: _w(("Korang", 24.76, 24.98), ("buatlah", 24.98, 25.56), ("anak", 25.56, 25.86), ("korang", 25.86, 26.14),
              ("ataupun", 26.14, 26.42), ("anak", 26.42, 26.62), ("buah", 26.62, 26.80), ("korang", 26.80, 27.60)),
    27.62: _w(("tersenyum,", 27.64, 28.72), ("happy,", 28.90, 29.30), ("gembira.", 29.50, 30.60)),
}
DROP = []
BREAK_BEFORE = {2.20, 3.20, 7.04, 8.52, 9.56, 12.56, 15.24, 22.54, 23.34, 26.14}   # forced caption chunk starts (source times)
KEYWORDS = {"SANGKA", "TERSENYUM", "HAPPY", "BIRTHDAY", "MEOW-MEOW", "KUCING-KUCING", "BAM-BAM", "GEBU", "FLUFFY",
            "TEBAL", "SEDAP", "KEPALA", "PELUK", "MACAM-MACAM", "GEMBIRA", "ANAK", "BUAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab box from gridded proxy frames every 1s (fractions of the source frame: x0, y0, x1, y1).
# 0s: she is hidden behind the cat; 30-33s: close-up of the cat, she is only at the left edge.
HEADS = [
    (0, (0.15, 0.22, 0.40, 0.50)), (1, (0.16, 0.13, 0.43, 0.38)), (2, (0.13, 0.15, 0.42, 0.40)),
    (3, (0.32, 0.19, 0.62, 0.44)), (4, (0.29, 0.21, 0.62, 0.46)), (5, (0.20, 0.19, 0.50, 0.44)),
    (6, (0.23, 0.15, 0.54, 0.40)), (7, (0.24, 0.17, 0.55, 0.42)), (8, (0.25, 0.17, 0.59, 0.42)),
    (9, (0.19, 0.13, 0.55, 0.40)), (10, (0.19, 0.13, 0.52, 0.40)), (11, (0.13, 0.15, 0.46, 0.42)),
    (12, (0.18, 0.20, 0.50, 0.47)), (13, (0.04, 0.20, 0.38, 0.47)), (14, (0.00, 0.25, 0.28, 0.54)),
    (15, (0.00, 0.22, 0.20, 0.51)), (16, (0.01, 0.22, 0.33, 0.49)), (17, (0.00, 0.22, 0.14, 0.50)),
    (18, (0.02, 0.21, 0.38, 0.47)), (19, (0.25, 0.22, 0.55, 0.50)), (20, (0.26, 0.25, 0.52, 0.47)),
    (21, (0.00, 0.20, 0.33, 0.47)), (22, (0.00, 0.19, 0.32, 0.47)), (23, (0.12, 0.17, 0.45, 0.44)),
    (24, (0.06, 0.07, 0.46, 0.37)), (25, (0.00, 0.07, 0.50, 0.37)), (26, (0.19, 0.13, 0.62, 0.41)),
    (27, (0.18, 0.15, 0.54, 0.42)), (28, (0.20, 0.10, 0.60, 0.37)), (29, (0.18, 0.01, 0.63, 0.32)),
    (30, (0.00, 0.02, 0.30, 0.37)), (31, (0.00, 0.00, 0.14, 0.30)), (32, (0.00, 0.55, 0.14, 0.85)),
]
FACES = []              # the cat's face is printed on the plush; she is the one we must never cover
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): neon tags in the top band, small signs just above the captions, captions low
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
    """Few, compact labels (user rule): neon glass tags ('tag', top band) and small neon signs ('sign', lower band
    above the captions). Nothing is drawn in the centre KEEP_OUT box; section changes are edge-only neon-line
    flickers + rain streaks on the frame edges."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, style="tag", emoji="", icon="", tone="pink", sound="neon", vol=0.30):
        labels.append(dict(t0=t0, t1=t1, html=text, emoji=emoji, style=style, icon=icon, tone=tone,
                           py=TOP_Y,          # both prefer the top band (beside her head); lower band is the fallback
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def turn(block, sound="zap", vol=0.24):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append((sound, t - 0.1, vol))

    # hook: "Tak sangka bantal ni boleh buat anak buah korang tersenyum, happy."
    lab(0.05, tl(2.62), "Tak <b>sangka!</b>", emoji="😮", icon="spark", tone="pink", vol=0.34)
    sfx.append(("ding", 0.02, 0.14))
    lab(tl(2.68) - 0.05, BT["bday"]["t0"] + 0.15, "Anak buah <b>tersenyum</b>", style="sign", emoji="😊", tone="cyan",
        sound="blip", vol=0.26)
    # "Cuba bayangkan korang bagi waktu birthday dia"
    lab(tl(7.04) - 0.08, tl(8.24) + 0.1, "Hadiah <b>birthday</b>", style="sign", emoji="🎂", tone="cyan",
        sound="blip", vol=0.26)
    # "dah lah dia minat sangat dengan meow-meow kucing-kucing itu"
    lab(tl(9.56) - 0.05, tl(11.24), "Geng <b>pencinta kucing</b>", style="sign", emoji="🐾", tone="pink",
        sound="blip", vol=0.26)
    lab(tl(14.18) - 0.06, tl(16.86), "<b>Bam-bam</b> comel!", emoji="😻", icon="ears", tone="pink")
    turn("gebu")
    lab(tl(17.30) - 0.05, tl(21.00), "Gebu · <b>fluffy</b> · tebal", style="sign", emoji="☁️", tone="cyan",
        sound="blip", vol=0.26)
    lab(tl(21.68) - 0.08, tl(24.30), "Bantal <b>kepala</b> + <b>peluk</b>", emoji="😴", icon="heart", tone="cyan")
    turn("senyum")
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Kucing Bambam", sub="hadiah anak buah peminat kucing 🎁",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("neon", e0 - 0.02, 0.3))
    sfx.append(("sparkle", e0 + 0.45, 0.2))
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
