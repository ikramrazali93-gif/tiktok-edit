#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 7 (IMG_4873),
"Kitchen gingham / recipe card" look. Angle: MAK-MAK MESTI ADA, a kitchen essential: "Mak-mak ni mesti kena ada lah
ni. Apa dia ni? Tahu dah apa dia? Mesti tak faham kan? Ni dia perangkap lipas, perangkap cicak ni sangat berguna
lah. Hat ni sekali dengan umpan dia bagi. Dalam ni ada gam. Lepas dah buka gam, tabur umpan dia. Pasanglah
perangkap duduk kat bawah dapur. Memang sesuai." The graphics layer is a HyperFrames
(HTML + GSAP) composition: cream recipe-card captions with a gingham top strip and a tomato chip on the spoken word,
a recipe card for the hook ("Resepi dapur kita": her words written in as she says them), round gingham jar-lid tags
"Lipas" / "Cicak", numbered recipe-step cards (umpan / buka gam, tabur umpan / bawah dapur), a recipe title card
with a little tomato, gingham corner folds on cuts, a gingham ribbon progress bar in the left strip.
Caveat (handwritten) + Fraunces (soft serif), OFL, bundled; tomato red / cream / olive green.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo / "ambil laju" lines;
generic product name only; no claims beyond what she says (nothing about health/hygiene, no "hapus terus");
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
# One 40.9s take: she stands on the grass by a white pillar with the red paper-house trap, a strip of bait sachets and
# the green box; the camera pushes in on the box from ~37s. Lav mic carries all speech (Whisper medium, east-coast):
#   0.00-6.60  "Serbis-serbis, produk-produk, tukar banyak-banyak dah. Ni hat ni kita nak suggest."  -> CUT (unclear)
#   6.84-8.66  "Apa dia ni? Tahu tak apa dia?" (large-v3 + retx "tak"; medium "dah")        9.60-10.54 "Mesti tak faham kan?"  (pause 8.7-9.5 trimmed)
#   11.00-14.86 "Ni dia perangkap lipas, perangkap cicak ni sangat berguna lah."  ("perangkat", "cicok" = dialect/ASR)
#   15.04-16.68 "Mak-mak ni mesti kena ada lah ni."    HOOK (moved to the front)
#   17.34-19.20 "Hat ni sekali dengan umpan dia bagi."  19.34-20.26 "Dalam ni ada gam."
#   20.98-23.20 "Lepas dah buka gam, tabur umpan dia."  (Whisper "tabung")
#   23.60-25.58 "Pasanglah perangkap duduk kat bawah dapur"  25.58-26.74 "ke, mana-mana ke" (Whisper "kau buat mari
#               kau": unclear) -> CUT          26.86-27.56 "Memang sesuai."
#   27.78-33.0 "Apa dia? Gunalah ni untuk kita hapuskan keturunan. Keturunannya" -> CUT (overclaim); its picture
#               (trap + box held up) is reused MUTED for the title-card beat
#   33.0-39.1  "ambil laju-laju sekarang. Harga tak masuk akal. Ish promo. Jimat dia harga dia." -> CUT (price/promo);
#               picture 34.0-36.6 reused MUTED as the end card
#   39.40-40.87 "Amik-amik satu kotak ada banyak." -> CUT: the "amik"/"satu" boundary is not clean (every cut point
#               tried left an extra syllable in re-transcription) and "banyak" is cut short by the end of the file
# Her face is behind the veil, so moving an audio line onto nearby picture shows no lip mismatch.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Mak-mak ni mesti kena ada lah ni." (punch-in on "mesti kena ada")
    dict(name="hook", a="same", v=[(14.96, 15.54, 1, 1.0), (15.54, 16.80, 1, 1.07)]),
    # "Apa dia ni? Tahu dah apa dia?"
    dict(name="tease", a="same", v=[(6.76, 8.74, 1, 1.0)]),
    # "Mesti tak faham kan?" (pause trimmed, punch-in hides the jump)
    dict(name="tease2", a="same", v=[(9.50, 10.70, 1, 1.07)]),
    # "Ni dia perangkap lipas, | perangkap cicak ni sangat berguna lah."
    dict(name="reveal", a="same", v=[(10.92, 12.24, 1, 1.0), (12.24, 14.92, 1, 1.05)]),
    # title-card beat: music only, she holds the trap + box (picture from the cut "hapuskan keturunan" line)
    dict(name="show", a=None, v=[(28.30, 29.90, 1, 1.03)]),
    # "Hat ni sekali dengan umpan dia bagi."
    dict(name="umpan", a="same", v=[(17.28, 19.28, 1, 1.0)]),
    # "Dalam ni ada gam."
    dict(name="gam", a="same", v=[(19.30, 20.40, 1, 1.05)]),
    # "Lepas dah buka gam, tabur umpan dia."
    dict(name="tabur", a="same", v=[(20.92, 23.40, 1, 1.0)]),
    # "Pasanglah perangkap duduk kat bawah dapur" | "Memang sesuai."
    dict(name="dapur", a="same", v=[(23.40, 25.60, 1, 1.05)]),   # contiguous with "tabur": keeps the "P" of Pasanglah
    dict(name="sesuai", a="same", v=[(26.80, 27.58, 1, 1.0)]),
    # end card: she holds the trap + box (picture from the cut promo line), music only
    dict(name="cta", a=None, v=[(34.00, 36.20, 0.9, 1.0)]),   # stops before the 37s push-in (keeps the top band free)
]


# hand-checked words (source times); standard spelling ("Mok-mok" = Mak-mak, "perangkat" = perangkap,
# "cicok" = cicak, "tabung" = tabur)
WORDS = [
    ("Mak-mak", 15.04, 15.32), ("ni", 15.34, 15.54), ("mesti", 15.56, 15.74), ("kena", 15.74, 16.06),
    ("ada", 16.08, 16.22), ("lah", 16.24, 16.40), ("ni.", 16.42, 16.68),
    ("Apa", 6.84, 7.30), ("dia", 7.32, 7.46), ("ni?", 7.48, 7.64), ("Tahu", 7.96, 8.06), ("tak", 8.06, 8.16),
    ("apa", 8.16, 8.32), ("dia?", 8.32, 8.66),
    ("Mesti", 9.60, 9.90), ("tak", 9.90, 10.08), ("faham", 10.08, 10.34), ("kan?", 10.34, 10.54),
    ("Ni", 11.00, 11.16), ("dia", 11.16, 11.32), ("perangkap", 11.32, 11.78), ("lipas,", 11.80, 12.18),
    ("perangkap", 12.28, 12.96), ("cicak", 12.98, 13.66), ("ni", 13.68, 14.00), ("sangat", 14.02, 14.26),
    ("berguna", 14.28, 14.66), ("lah.", 14.68, 14.86),
    ("Hat", 17.34, 17.54), ("ni", 17.56, 17.68), ("sekali", 17.70, 18.04), ("dengan", 18.06, 18.20),
    ("umpan", 18.22, 18.58), ("dia", 18.60, 18.72), ("bagi.", 18.74, 19.20),
    ("Dalam", 19.34, 19.56), ("ni", 19.58, 19.70), ("ada", 19.72, 20.02), ("gam.", 20.04, 20.26),
    ("Lepas", 20.98, 21.26), ("dah", 21.28, 21.42), ("buka", 21.44, 21.64), ("gam,", 21.66, 21.88),
    ("tabur", 22.04, 22.24), ("umpan", 22.26, 22.62), ("dia.", 22.64, 23.10),
    ("Pasanglah", 23.60, 24.06), ("perangkap", 24.08, 24.42), ("duduk", 24.44, 24.82), ("kat", 24.84, 25.02),
    ("bawah", 25.04, 25.22), ("dapur.", 25.24, 25.56),
    ("Memang", 26.86, 27.08), ("sesuai.", 27.10, 27.50),
]
BREAK_BEFORE = {7.96, 12.28, 14.02, 18.06, 22.04, 24.44}   # forced caption chunk starts (source times)
KEYWORDS = {"MAK-MAK", "LIPAS", "CICAK", "PERANGKAP", "BERGUNA", "GAM", "UMPAN", "DAPUR", "KOTAK"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses) read once from a gridded proxy sheet
# (work dir headgrid.jpg, 1 frame/s), fractions of the frame (x0, y0, x1, y1), padded HP each side below.
_RAW = [
    (6.0, (0.22, 0.10, 0.70, 0.37)), (7.0, (0.28, 0.10, 0.75, 0.38)), (8.0, (0.38, 0.10, 0.82, 0.37)),
    (9.0, (0.35, 0.09, 0.78, 0.36)), (10.0, (0.30, 0.08, 0.75, 0.35)), (11.0, (0.33, 0.03, 0.80, 0.33)),
    (12.0, (0.35, 0.07, 0.80, 0.33)), (13.0, (0.30, 0.10, 0.70, 0.35)), (14.0, (0.28, 0.10, 0.72, 0.36)),
    (15.0, (0.37, 0.17, 0.87, 0.47)), (16.0, (0.52, 0.20, 1.00, 0.50)), (17.0, (0.45, 0.20, 0.88, 0.48)),
    (18.0, (0.30, 0.18, 0.82, 0.47)), (19.0, (0.28, 0.16, 0.78, 0.44)), (20.0, (0.22, 0.12, 0.72, 0.40)),
    (21.0, (0.28, 0.16, 0.78, 0.44)), (22.0, (0.39, 0.19, 0.94, 0.50)), (23.0, (0.33, 0.12, 0.89, 0.47)),
    (24.0, (0.28, 0.19, 0.78, 0.50)), (25.0, (0.33, 0.19, 0.83, 0.50)), (26.0, (0.22, 0.16, 0.78, 0.47)),
    (27.0, (0.28, 0.12, 0.78, 0.44)), (28.0, (0.28, 0.12, 0.83, 0.44)), (29.0, (0.28, 0.12, 0.83, 0.40)),
    (30.0, (0.28, 0.12, 0.80, 0.42)), (33.0, (0.22, 0.12, 0.72, 0.44)), (34.0, (0.33, 0.22, 0.83, 0.53)),
    (35.0, (0.33, 0.25, 0.83, 0.53)), (36.0, (0.28, 0.22, 0.78, 0.50)), (37.0, (0.25, 0.00, 0.65, 0.25)),
    (40.0, (0.45, 0.00, 1.00, 0.30)), (40.9, (0.45, 0.00, 1.00, 0.30)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): jar-lid tags in the top-left band, step cards just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 300, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.32, 0.07   # music.wav gain alone / under her voice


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
    """Few, compact labels (user rule), kitchen recipe-card language, her words or the generic product name:
      - hook: cream recipe card "Resepi dapur kita" in the bottom band (no captions then): "Mak-mak ni / mesti kena
        ada / lah ni!", each part written in as she says it
      - "perangkap lipas, perangkap cicak": round gingham jar-lid tags "Lipas" / "Cicak" on the words (top-left band)
      - title beat (no speech): recipe title card "Perangkap cicak & lipas" with a little tomato (bottom band)
      - numbered recipe-step cards above the captions: 1 "Umpan ada sekali", 2 "Buka gam, tabur umpan",
        3 "Pasang bawah dapur"
      - end card: title card + tomato "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get a small gingham corner fold in the top-left corner only."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, sound="whoosh", vol=0.16):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Mak-mak ni mesti kena ada lah ni."  parts written in on the words
    beats = [0.06, tl(15.56) - 0.03, tl(16.24) - 0.03]
    lab("shout", 0.06, bend("hook") - 0.04, lines=["Mak-mak ni", "mesti kena ada", "lah ni!"], beats=beats,
        head="Resepi dapur kita", py=CAP_Y - 34, sound="ding", vol=0.20)
    sfx += [("pop", t, 0.22) for t in beats[1:]]
    mark(BT["tease"]["t0"])
    mark(BT["reveal"]["t0"])
    # "Ni dia perangkap lipas, perangkap cicak ..."
    lab("burst", tl(11.80) - 0.04, bend("reveal") - 0.04, main="Lipas", rot=-6, fill="#C8321F", py=TOP_Y - 55,
        sound="pop", vol=0.28)
    lab("burst", tl(12.98) - 0.04, bend("reveal") - 0.04, main="Cicak", rot=6, fill="#5E7A1F", py=TOP_Y + 105,
        sound="pop", vol=0.28)
    # title beat (music only): recipe title card where the captions usually sit
    lab("panel", BT["show"]["t0"] + 0.16, bend("show") - 0.06, main="Perangkap cicak &amp; lipas",
        main2="Perangkap cicak<br>&amp; lipas", py=CAP_Y - 34, sound="ding", vol=0.18)
    mark(BT["umpan"]["t0"])
    lab("bubble", tl(18.22) - 0.05, bend("umpan") - 0.04, main="Umpan ada sekali", num="1", py=LOW_Y)
    mark(BT["gam"]["t0"])
    lab("bubble", tl(21.44) - 0.05, bend("tabur") - 0.04, main="Buka gam, tabur umpan", num="2", py=LOW_Y)
    mark(BT["dapur"]["t0"])
    lab("bubble", tl(25.04) - 0.05, bend("sesuai") - 0.04, main="Pasang bawah dapur", num="3", py=LOW_Y)
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...banyak.") holds 0.5s into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Perangkap cicak &amp; lipas", main2="Perangkap cicak<br>&amp; lipas",
               cta="Tekan beg kuning 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.20), ("pop", c0 + 0.02, 0.22), ("ding", c0 + 0.3, 0.18)]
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
