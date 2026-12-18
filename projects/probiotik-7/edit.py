#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 7 ("Kenali ringkas"), "minimal clean lab"
look. Combined from four takes (IMG_4854 + IMG_4858 + IMG_4864 + IMG_4859, same outfit and day; see build_comb.py):
"30 kapsul untuk satu botol ni. | [jar at the lens, jar close-up: music] | Memang ada jual dekat farmasi pun, semua
ada. | [her with the jar, jar close-up, finger heart: music + recap + end card]". Her speech is short (~5s), so the
video is carried by the jar footage, a clean numeric label set, the music bed and a ~3s end card (> 15s total).
The graphics layer is a HyperFrames (HTML + GSAP) composition: white specimen-card captions with aqua hairlines,
corner crop marks and a pale-aqua pill behind the spoken word; a top-left spec card ("30" counts up, "kapsul",
"1 botol" row with a monoline jar); a capsule tray (10 x 3 monoline capsules fill one by one, "Probiotik / 1 botol",
counter 00 -> 30 kapsul); a top-left "Ada di farmasi" card (monoline shop icon, check on "semua ada"); a recap row
of three numeric chips ("30 kapsul", "1 botol", "Farmasi") that tick in turn; aqua reticle marks on cuts; a
graduated-tube progress bar in the left margin; and an end card (mono kicker "PROBIOTIK · KENALI RINGKAS" + teal
"TEKAN BEG KUNING 🛒" button). Sora 600/700/800 + IBM Plex Mono 500/600 (OFL, bundled); white, pale aqua, teal.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; generic product name only; NO health or
efficacy claims and no invented specs (only her own words: 30 kapsul, satu botol, ada jual dekat farmasi);
few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are times of the combined master, same timeline as the combined proxy):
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
# Source = <work>/master1080.mp4 built by build_comb.py (hard cuts between takes). Combined times, source in []:
#    0.00- 4.64  IMG_4854 [15.40-20.04]  "(…Ambil laju-laju.) 30 kapsul untuk satu botol ni." + 2s of the jar at the
#                                          lens (silent tail of the take)
#    4.64- 6.04  IMG_4858 [31.50-32.90]  jar close-up, focus pull; spoken price line -> picture only
#    6.04-10.94  IMG_4864 [41.70-46.60]  "(Okey yang ni.) Memang ada jual dekat farmasi pun, semua ada. (Jadi yang
#                                          bestnya… harga promo…)" -> line kept to 8.53, rest picture only
#   10.94-11.94  IMG_4858 [36.55-37.55]  jar close-up; spoken price line -> picture only
#   11.94-15.14  IMG_4859 [23.00-26.20]  her with the jar + finger heart; spoken stock/urgency line -> picture only
# Cut tests (large-v3 on each exact range): 15.40 starts in the silence after "Ambil laju-laju." (promo urgency, CUT);
# 18.04 sits in the silence after "ni."; 41.70 drops "Okey yang ni" (filler); 44.19 sits in the dip before "Jadi
# yang bestnya… harga promo" (price, CUT).  Her face is behind the veil, so muted shots have no lip-sync issue.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "30 kapsul | untuk satu botol ni."  (she holds the jar up, then to the lens; punch-in on "untuk")
    dict(name="hook", a="same", v=[(0.00, 1.50, 1, 1.0), (1.50, 2.64, 1, 1.05)]),
    # the jar stays at the lens (silent tail of the take), music: capsule tray fills
    dict(name="tail", a=None, v=[(2.64, 4.64, 1, 1.05)]),
    # jar close-up, focus pull, 0.7x, music
    dict(name="focus", a=None, v=[(4.64, 6.04, 0.7, 1.0)]),
    # "Memang ada jual dekat farmasi pun, semua ada."
    dict(name="farmasi", a="same", v=[(6.04, 8.53, 1, 1.0)]),
    # she keeps talking (price line, muted) and points at the jar: recap chips, music
    dict(name="recap", a=None, v=[(8.53, 10.93, 1, 1.0)]),
    # jar close-up, 0.7x, music (recap stays)
    dict(name="jar2", a=None, v=[(10.94, 11.94, 0.7, 1.0)]),
    # end card: finger heart with the jar, music only
    dict(name="cta", a=None, v=[(11.94, 15.14, 1, 1.0)]),
]


# hand-checked words (combined times) from the 20 ms voice-band energy bursts + large-v3 word times
WORDS = [
    ("30", 0.06, 0.34), ("kapsul", 0.36, 1.12), ("untuk", 1.54, 1.80), ("satu", 1.84, 2.00), ("botol", 2.02, 2.30),
    ("ni.", 2.32, 2.58),
    ("Memang", 6.20, 6.36), ("ada", 6.36, 6.48), ("jual", 6.48, 6.74), ("dekat", 6.74, 6.90), ("farmasi", 6.90, 7.54),
    ("pun,", 7.54, 7.70), ("semua", 7.72, 7.98), ("ada.", 7.98, 8.50),
]
BREAK_BEFORE = {6.74}  # forced caption chunk starts (combined times): "Memang ada jual | dekat farmasi pun, semua ada."
SKIP_CHUNKS = set()
KEYWORDS = {"30", "KAPSUL", "BOTOL", "FARMASI"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses and the jar when it is at her face) read once
# from gridded combined-proxy sheets (work dir headgrid.jpg / headgrid2.jpg), fractions of the frame (x0, y0, x1, y1),
# padded HP. Close-ups: the jar (cap + label) is its own box, her blurred hood another.
_RAW = [
    (0.0, (0.36, 0.05, 0.90, 0.58)), (0.4, (0.38, 0.04, 0.93, 0.58)), (0.8, (0.38, 0.00, 0.98, 0.60)),
    (1.2, (0.38, 0.00, 1.00, 0.60)), (1.6, (0.38, 0.00, 1.00, 0.60)), (2.0, (0.38, 0.00, 1.00, 0.60)),
    (2.4, (0.38, 0.00, 1.00, 0.60)), (2.8, (0.38, 0.00, 1.00, 0.60)), (3.2, (0.38, 0.00, 1.00, 0.60)),
    (3.6, (0.40, 0.00, 1.00, 0.60)), (4.0, (0.40, 0.00, 1.00, 0.60)), (4.4, (0.36, 0.00, 0.90, 0.58)),
    (4.8, (0.30, 0.00, 0.80, 0.58)), (4.8, (0.62, 0.15, 1.00, 0.62)), (5.2, (0.33, 0.00, 0.80, 0.58)),
    (5.2, (0.64, 0.15, 1.00, 0.62)), (5.6, (0.34, 0.00, 0.80, 0.58)), (5.6, (0.66, 0.15, 1.00, 0.62)),
    (6.0, (0.25, 0.00, 0.80, 0.60)), (6.0, (0.70, 0.20, 1.00, 0.62)),
    (6.4, (0.40, 0.19, 0.70, 0.41)), (6.8, (0.41, 0.19, 0.70, 0.41)), (7.2, (0.41, 0.19, 0.71, 0.41)),
    (7.6, (0.41, 0.18, 0.71, 0.42)), (8.0, (0.38, 0.16, 0.72, 0.42)), (8.4, (0.38, 0.14, 0.80, 0.42)),
    (8.8, (0.40, 0.12, 0.82, 0.41)), (9.2, (0.38, 0.12, 0.82, 0.41)), (9.6, (0.38, 0.11, 0.80, 0.41)),
    (10.0, (0.38, 0.11, 0.80, 0.41)), (10.4, (0.36, 0.11, 0.80, 0.41)), (10.8, (0.38, 0.11, 0.80, 0.41)),
    (11.0, (0.28, 0.00, 0.78, 0.62)), (11.0, (0.58, 0.20, 1.00, 0.60)), (11.2, (0.30, 0.00, 0.76, 0.62)),
    (11.2, (0.58, 0.20, 1.00, 0.60)), (11.6, (0.32, 0.05, 0.74, 0.60)), (11.6, (0.60, 0.22, 1.00, 0.60)),
    (11.9, (0.32, 0.05, 0.74, 0.60)),
    (12.0, (0.33, 0.15, 0.83, 0.48)), (12.4, (0.35, 0.13, 0.85, 0.48)), (12.8, (0.34, 0.13, 0.84, 0.48)),
    (13.2, (0.33, 0.15, 0.81, 0.48)), (13.6, (0.33, 0.16, 0.81, 0.48)), (14.0, (0.33, 0.16, 0.82, 0.48)),
    (14.4, (0.33, 0.16, 0.82, 0.48)), (14.8, (0.36, 0.17, 0.85, 0.48)), (15.1, (0.38, 0.17, 0.85, 0.48)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4-0.8s apart: look a little further either side
# preferred centres (px): title card in the top band above her head, hook / product card + captions low
TOP_Y, LOW_Y, CAP_Y = 250, 1410, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.62, 0.08   # music.wav gain alone / under her voice (music carries ~60% of this video)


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
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1
              and ch[0]["src"] not in SKIP_CHUNKS]   # every spoken line is captioned (hook included)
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
    """Few, compact labels (user rule), minimal-lab language, her words or the generic product name only:
      - hook: top-left spec card: "30" counts up on her "30", unit "kapsul", then the "1 botol" row (monoline jar)
        draws in on "satu botol" (captions run below as usual)
      - jar at the lens + focus close-up (music): capsule tray in the bottom band: 10 x 3 monoline capsules fill
        one by one, "Probiotik / 1 botol", counter 00 -> 30 kapsul
      - "Memang ada jual dekat farmasi pun, semua ada.": top-left card "Ada di / farmasi" (monoline shop icon) on
        her word "farmasi", a check row "semua ada" ticks on "semua"
      - recap (music): three numeric chips "30 kapsul" / "1 botol" / "Farmasi" tick in turn (bottom band), kept
        over the next jar close-up
      - end card: mono kicker "PROBIOTIK · KENALI RINGKAS" + teal "TEKAN BEG KUNING 🛒" button (bottom band)
    Nothing is drawn in the centre KEEP_OUT box; cuts into the close-ups get an aqua reticle mark (top-left)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="blip", vol=0.24, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n="reticle", sound="blip", vol=0.14):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.02, vol))

    # HOOK spec card: counter on "30", "1 botol" row on "satu"
    row_at = tl(1.84) - 0.04
    lab("spec", 0.04, bend("tail") - 0.34, kicker="KENALI RINGKAS", num=30, unit="kapsul", row="1 botol",
        count0=tl(0.06), count1=tl(0.34) + 0.1, row_at=row_at, sound="blip", vol=0.26)
    sfx += [("scan", tl(0.06), 0.12), ("tick", row_at, 0.22)]
    # capsule tray over the jar at the lens + the focus close-up
    t0 = BT["tail"]["t0"] + 0.2          # the hook's last caption clears first
    f0, f1 = t0 + 0.2, t0 + 1.3
    lab("tray", t0, bend("focus") - 0.08, name="Probiotik", sub="1 botol", n=30, unit="kapsul", f0=f0, f1=f1,
        py=LOW_Y, sound="blip", vol=0.22)
    sfx += [("count", f0 - 0.02, 0.20), ("tick", f1 + 0.02, 0.22)]
    mark(BT["focus"]["t0"])
    # "Memang ada jual dekat farmasi pun, semua ada.": top-left card on "farmasi", check on "semua"
    c0, ck = tl(6.90) - 0.04, tl(7.72) - 0.02
    lab("shop", c0, bend("farmasi") - 0.04, head="Ada di", main="farmasi", check="semua ada", check_at=ck,
        sound="blip", vol=0.26)
    sfx += [("tick", ck, 0.24)]
    # recap row (after the last caption clears), kept over the next close-up
    r0 = bend("farmasi") + 0.56
    items = [dict(icon="caps", t="30 kapsul"), dict(icon="jar", t="1 botol"), dict(icon="shop", t="Farmasi")]
    ticks = [r0 + 0.45 + 0.32 * i for i in range(3)]
    lab("recap", r0, bend("jar2") - 0.06, kicker="KENALI RINGKAS", items=items, ticks=ticks, py=LOW_Y,
        sound="scan", vol=0.16)
    sfx += [("tick", t, 0.22) for t in ticks]
    mark(BT["jar2"]["t0"])
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.1
    end = dict(t0=c0, t1=TOTAL, kicker="PROBIOTIK · KENALI RINGKAS", cta="TEKAN BEG KUNING 🛒",
               heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("ding", c0 + 0.3, 0.18)]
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
