#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 2 (IMG_4865), "doodle thought-bubbles" look.
Angle: JANGAN DUK FIKIR BANYAK: "Hai, duk fikir apa tu? Jangan duk fikir banyak-banyak. Tulah, duk fikir banyak,
tak bolehlah macam tu. Apa tengok ni? [she pushes the jar to the camera] Probiotik ni adalah bakteria yang baik.
Tekan beg kuning ni sekarang, jangan fikir banyak-banyak dah." The graphics layer is a HyperFrames (HTML + GSAP)
composition: cream doodle captions with a wobbly plum outline and a mint marker stroke on the spoken word, a
thought-bubble hook card ("Hai!": "Duk fikir apa tu?" with a tangled scribble that gets crossed out as the line flips
to "Jangan duk fikir banyak-banyak!"), a doodle meter "Fikir: Banyak -> Sikit" (marker dragged back on "Tak
bolehlah"), a "Ni dia! Probiotik" sticker on the jar push-in, a definition card "Probiotik = bakteria yang baik" with
three smiley microbe doodles, thought-dot marks on cuts, a dotted pencil progress line in the left strip, and an
end card (cloud title card + mint "TEKAN BEG KUNING 🛒" button).
Mali 500/600/700 + Gochi Hand (OFL, bundled); pastel lilac + mint on cream, plum ink, hand-drawn wobble filter.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / "check out laju-laju" lines; generic product name only;
NO health claims (usus / sihat / kulit / cantik / membantu lines all cut; only her definition "bakteria yang baik");
few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, corner marks, end card + her head boxes for each (this script)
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
# One 36.0s take: she sits on the grass in a white hijab + face veil + glasses and a brown batik dress, holding the
# amber probiotic jar. Lav mic carries all speech (Whisper medium + one large-v3 pass on the kept ranges; energy
# envelope checked at every cut):
#   0.58-3.98   "Hai, duk fikir apa tu? Jangan duk fikir banyak-banyak."  HOOK (kept at the front)
#   4.60-5.66   "Tulah, duk fikir banyak,"   (cut in the 5.65 dip, before "ish")
#   5.69-12.82  "ish macamana la nak usus sihat, badan sihat, kulit sihat, nak cantik-cantik raya ni."  -> CUT (health)
#   13.34-17.32 "Baju dah boleh cantik dah. Nanti tiba-tiba kulit tak cantik sayangnya."  -> CUT (skin claim)
#   18.45-19.76 "Tak bolehlah macam tu."   19.85-20.13 "Okay," -> CUT (filler)   20.27-21.25 "Apa tengok ni?"
#               (large-v3 hears "Abang tengok ni", medium "apa tengok ni")
#   21.38-22.74 "Tekan beg kuning ni sekarang,"  (whisper "bagku ni"; cut in the 22.75 dip before "kalau"); this
#               first CTA's audio is laid over the picture of her second CTA (29.56-30.96, same words + gesture)
#   22.80-27.64 "kalau apa nak raya ni, apa segat-segat insyaAllah ni membantu." -> CUT (claim); picture 10.72-13.74
#               (jar beside her face) reused MUTED as the end card
#   27.70-27.96 false start before "Probiotik" ("Per-"/"Tunggu" in ASR) -> CUT; cut tests from 27.665 / 27.865 still
#               re-transcribed an extra syllable, from 27.985 (in the p closure) both models say "Probiotik ni"
#   28.00-29.47 "Probiotik ni adalah bakteria yang baik."  (whisper "Perpro biot"; her definition, kept)
#   29.94-31.86 "Tekan beg kuning ni sekarang, harga tengok promo." -> CUT (price/promo; first CTA used instead)
#   31.90-32.86 "Jangan fikir banyak-banyak dah."  (cut in the J closure dip after "promo")
#   33.48-34.14 "Check out laju-laju." -> CUT (urgency); its picture 33.0-35.0 (jar pushed to the lens) is the
#               muted "Ni dia!" beat after "Apa tengok ni?"
# Her face is behind the veil, so moving an audio line onto nearby picture shows no lip mismatch.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Hai, duk fikir apa tu? | Jangan duk fikir banyak-banyak."  (punch-in on "Jangan")
    dict(name="hook", a="same", v=[(0.52, 2.52, 1, 1.0), (2.52, 4.22, 1, 1.06)]),
    # "Tulah, duk fikir banyak,"
    dict(name="tulah", a="same", v=[(4.56, 5.665, 1, 1.0)]),
    # "Tak bolehlah macam tu. | Apa tengok ni?"  ("Okay" cut)
    dict(name="takboleh", a="same", v=[(18.40, 19.78, 1, 1.0), (20.25, 21.28, 1, 1.05)]),
    # jar pushed to the lens, music only ("Ni dia!" beat)
    dict(name="showcase", a=None, v=[(33.00, 35.00, 1, 1.0)]),
    # "Probiotik ni adalah bakteria yang baik."
    dict(name="definisi", a="same", v=[(27.985, 29.52, 1, 1.04)]),
    # "Tekan beg kuning ni sekarang,"  (audio of the first CTA over the picture of the second one)
    dict(name="tekan", a=[(21.36, 22.76)], v=[(29.56, 30.96, 1, 1.0)]),
    # "Jangan fikir banyak-banyak dah."
    dict(name="jangan", a="same", v=[(31.89, 32.88, 1, 1.05)]),
    # end card: jar beside her face (picture from the cut claim line), music only
    dict(name="cta", a=None, v=[(10.72, 13.74, 1, 1.0)]),
]


# hand-checked words (source times) from the energy envelope + large-v3; standard spelling ("pikir" = fikir,
# "bagku ni" = beg kuning ni, "Perpro biot" = Probiotik)
WORDS = [
    ("Hai,", 0.60, 1.00), ("duk", 1.14, 1.30), ("fikir", 1.34, 1.62), ("apa", 1.65, 1.88), ("tu?", 1.90, 2.30),
    ("Jangan", 2.56, 2.92), ("duk", 2.94, 3.16), ("fikir", 3.22, 3.36), ("banyak-banyak.", 3.38, 3.98),
    ("Tulah,", 4.60, 5.12), ("duk", 5.14, 5.32), ("fikir", 5.34, 5.48), ("banyak,", 5.48, 5.66),
    ("Tak", 18.45, 18.60), ("bolehlah", 18.60, 18.92), ("macam", 18.95, 19.08), ("tu.", 19.14, 19.70),
    ("Apa", 20.27, 20.44), ("tengok", 20.46, 20.94), ("ni?", 21.08, 21.24),
    ("Probiotik", 28.00, 28.46), ("ni", 28.48, 28.60), ("adalah", 28.60, 28.88), ("bakteria", 28.90, 29.18),
    ("yang", 29.18, 29.30), ("baik.", 29.31, 29.48),
    ("Tekan", 21.38, 21.88), ("beg", 21.88, 22.06), ("kuning", 22.08, 22.20), ("ni", 22.20, 22.30),
    ("sekarang,", 22.32, 22.74),
    ("Jangan", 31.92, 32.08), ("fikir", 32.12, 32.30), ("banyak-banyak", 32.32, 32.72), ("dah.", 32.72, 32.86),
]
BREAK_BEFORE = {18.45, 28.90, 31.92}   # forced caption chunk starts (source times)
KEYWORDS = {"FIKIR", "PROBIOTIK", "BAKTERIA", "BAIK", "BEG", "KUNING"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses and the jar when it is at her face) read once
# from gridded proxy sheets (work dir headgrid*.jpg), fractions of the frame (x0, y0, x1, y1), padded HP below.
_RAW = [
    (0.5, (0.33, 0.19, 0.67, 0.42)), (1.5, (0.31, 0.15, 0.65, 0.41)), (2.5, (0.36, 0.15, 0.66, 0.39)),
    (3.5, (0.40, 0.17, 0.75, 0.42)), (4.6, (0.39, 0.18, 0.76, 0.45)), (5.5, (0.33, 0.17, 0.77, 0.46)),
    (10.5, (0.29, 0.20, 0.67, 0.45)), (11.5, (0.37, 0.22, 0.73, 0.44)), (12.5, (0.34, 0.22, 0.71, 0.44)),
    (13.5, (0.32, 0.22, 0.70, 0.44)), (14.5, (0.36, 0.19, 0.72, 0.42)),
    (18.5, (0.40, 0.19, 0.79, 0.44)), (19.5, (0.36, 0.23, 0.71, 0.46)), (20.5, (0.44, 0.22, 0.81, 0.44)),
    (21.4, (0.35, 0.16, 0.72, 0.41)), (22.2, (0.35, 0.14, 0.71, 0.41)),
    (27.8, (0.30, 0.23, 0.66, 0.43)), (28.6, (0.34, 0.27, 0.70, 0.46)), (29.4, (0.34, 0.30, 0.70, 0.50)),
    (29.8, (0.32, 0.30, 0.69, 0.50)), (30.4, (0.34, 0.29, 0.74, 0.48)), (31.0, (0.36, 0.25, 0.75, 0.45)),
    (31.5, (0.35, 0.21, 0.72, 0.45)), (32.0, (0.34, 0.14, 0.71, 0.40)), (32.9, (0.29, 0.12, 0.79, 0.38)),
    (33.8, (0.11, 0.09, 0.64, 0.37)), (34.8, (0.16, 0.06, 0.60, 0.36)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): meter / definition / title cards in the top band above her head, captions low
TOP_Y, LOW_Y, CAP_Y = 250, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under her voice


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


def bend(name):
    return BT[name]["t0"] + BT[name]["dur"]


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
    out = []
    for c in ACLIPS:
        if "silence" in c:
            continue
        for w, s0, e0 in WORDS:
            if c["s"] - 0.06 <= s0 <= c["e"] - 0.03:
                s = c["t"] + max(s0, c["s"]) - c["s"]
                e = c["t"] + min(e0, c["e"]) - c["s"]
                out.append(dict(w=w, s=s, e=e, src=s0))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (len(cur) >= 6 or chars > 32 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    chunks = [ch for ch in chunks if bend("hook") - 0.1 <= ch[0]["s"] < BT["cta"]["t0"] - 0.1]   # hook = shout bubble
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        end = ch[-1]["e"] + (0.55 if last else 0.22)   # last line ends at the file end: hold it into the end card
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"] + (0.5 if last else 0))   # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), doodle thought-bubble language, her words or the generic product name:
      - hook: cream thought-bubble card in the bottom band (no captions then): "Hai!" + "Duk fikir apa tu?" with a
        tangled scribble drawing itself; on "Jangan" the scribble is crossed out and the line flips to
        "Jangan duk fikir banyak-banyak!"
      - "Tak bolehlah macam tu": doodle meter "Fikir: Banyak -> Sikit" in the top band, the marker is dragged back
      - jar push-in (music only): sticker "Ni dia! Probiotik" with sparkles in the bottom band
      - "Probiotik ni adalah bakteria yang baik": definition card "Probiotik =" / "bakteria yang baik" + three smiley
        microbe doodles (her own definition; no benefit claim)
      - end card: cloud title card "Probiotik" (top band) + mint "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small thought-dot marks in the top-left corner."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Hai, duk fikir apa tu? Jangan duk fikir banyak-banyak."
    beats = [0.06, tl(1.14) - 0.03, tl(2.56) - 0.03]
    lab("thought", 0.06, bend("hook") - 0.04, head="Hai!", words=["Duk fikir apa tu?", "Jangan duk fikir banyak-banyak!"],
        beats=beats, scrib=[tl(1.14), tl(2.30)], py=CAP_Y - 30, sound="ding", vol=0.20)
    sfx += [("tick", beats[1], 0.30), ("pop", beats[2], 0.34)]
    mark(BT["takboleh"]["t0"], "02")
    # "Tak bolehlah macam tu."  doodle meter, marker dragged from BANYAK back to SIKIT
    t0 = BT["takboleh"]["t0"] + 0.04
    lab("meter", t0, tl(19.78) - 0.06, head="Fikir:", lo="Banyak", hi="Sikit", at=tl(18.95), py=TOP_Y - 40)
    sfx.append(("tick", tl(19.14), 0.28))
    # jar pushed to the lens: "Ni dia! Probiotik" sticker (bottom band, no captions in this beat)
    s0 = BT["showcase"]["t0"]
    lab("tag", s0 + 0.26, bend("showcase") - 0.06, head="Ni dia!", main="Probiotik", py=CAP_Y - 20,
        sound="pop", vol=0.32)
    sfx += [("whoosh", s0 - 0.05, 0.18), ("ding", s0 + 0.45, 0.16)]
    mark(BT["definisi"]["t0"], "03")
    # "Probiotik ni adalah bakteria yang baik."  definition card + smiley microbes on "baik"
    lab("define", tl(28.48) - 0.03, BT["tekan"]["t0"] + 0.70, head="Probiotik =", main="bakteria yang baik",
        main_at=tl(28.90) - 0.05, bugs_at=[tl(29.31) - 0.05, tl(29.31) + 0.07, tl(29.31) + 0.19], py=TOP_Y)
    sfx += [("tick", tl(28.90) - 0.05, 0.28)] + [("pop", tl(29.31) - 0.05 + 0.12 * i, 0.20) for i in range(3)]
    mark(BT["tekan"]["t0"], "04")
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...dah.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Probiotik", head="bakteria yang baik", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.18), ("pop", c0 + 0.02, 0.30), ("ding", c0 + 0.3, 0.18)]
    return labels, marks, end, sfx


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
    labels, marks, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, marks=marks, end=end,
                blocks=[dict(name=b["name"], t0=b["t0"], dur=b["dur"]) for b in BLOCKS])
    with open(os.path.join(OUT, "edl.json"), "w") as f:
        json.dump(dict(data, sfx=sfx, heads_tl=[(round(i * 0.25, 2), heads_for(i * 0.25, i * 0.25 + 0.01))
                                                for i in range(int(TOTAL / 0.25) + 1)],
                       keep_out=KEEP_OUT, turns=[],
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
