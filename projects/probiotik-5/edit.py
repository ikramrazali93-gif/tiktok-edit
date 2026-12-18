#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 3 ("Halal, yakin"), "calm trust seal" look.
Combined from four takes (IMG_4864 + IMG_4858 + IMG_4862 + IMG_4855, same outfit and day; see build_comb.py in the
work dir): "Yang bestnya, yang kita yakin ni, dia ada halal. | Inilah, yakin lah, kita yakin kan. | [crew hand holds
the jar to the lens] Ada halal, yakin, insyaAllah. | Ada halal pula. Memang bagus sangat produk ni." The graphics
layer is a HyperFrames (HTML + GSAP) composition: white pill captions with a deep-sage hairline and an inner sage
ring (seal-like double rule), a pale-sage pill behind the spoken word; a hook seal badge ("Yang bestnya…" ->
"yang kita yakin…" -> "dia ada halal" with a rosette seal that stamps its check on "halal"); a product card
"Inilah dia / Probiotik" with a thin-line capsule icon and a checklist row whose circles tick on her words "Ada
halal" and "yakin"; small rosette seal marks on cuts; a thin sage progress line in the left strip; and an end card
(white title card "Ada halal · yakin / Probiotik" + deep-sage "TEKAN BEG KUNING 🛒" pill).
Lexend 500/600/700 + Young Serif (OFL, bundled); soft sage + white, thin line icons, calm eases.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; generic product name only; NO health or
efficacy claims (berkesan / usus / kulit / membantu lines all cut; only "ada halal", "yakin", generic praise);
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
#    0.00- 3.90  IMG_4864 [37.00-40.90]  "(Dan) yang bestnya, yang kita yakin ni dia ada halal. (Okey…)"
#    3.90- 6.70  IMG_4858 [28.70-31.50]  "(…dia) Inilah, yakin lah kita yakin kan. (Dan…)"  jar pushed to the lens
#    6.70-12.30  IMG_4862 [21.00-26.60]  "(InsyaAllah memang berkesan,) ada halal, yakin, insyaAllah."  a crew hand
#                                          holds the jar to the lens, she sits behind it (blurred)
#   12.30-18.25  IMG_4855 [12.60-18.55]  "(…tau.) Ada halal pula. Memang bagus sangat produk ni."
#   18.25-21.45  IMG_4855 [0.00-3.20]    "(Tiba-tiba harga…)" price talk -> picture only, MUTED, end card
# Cut tests (large-v3 on each exact range): from 0.32 "Dan" is gone cleanly ("Yang bestnya…"; 0.24 left "best ni");
# 4.18 drops the "dia" tail of the line before; 6.48 keeps "kan." without "Dan"; 9.66 sits in the gap after
# "berkesan," (claim -> CUT); 12.64 sits in the dip after "tau." (price line -> CUT).
# Her face is behind the veil, so no lip-sync issue anywhere.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Yang bestnya, | yang kita yakin ni, dia ada halal."  (punch-in on the second "yang")
    dict(name="hook", a="same", v=[(0.32, 0.92, 1, 1.0), (0.92, 3.44, 1, 1.06)]),
    # "Inilah, yakin lah, kita yakin kan."  (jar pushed to the lens)
    dict(name="inilah", a="same", v=[(4.18, 6.48, 1, 1.0)]),
    # crew hand brings the jar to the lens, music only (product card)
    dict(name="showcase", a=None, v=[(7.26, 9.66, 1, 1.0)]),
    # "Ada halal, yakin, insyaAllah."  (same shot continues)
    dict(name="halal", a="same", v=[(9.66, 11.84, 1, 1.0)]),
    # "Ada halal pula. Memang bagus sangat produk ni."
    dict(name="bagus", a="same", v=[(12.64, 15.90, 1, 1.0)]),
    # end card: her with the jar beside her face (picture of the cut price line), music only
    dict(name="cta", a=None, v=[(18.35, 21.35, 1, 1.0)]),
]


# hand-checked words (combined times) from the 20 ms energy envelope + large-v3 word times on each kept range
WORDS = [
    ("Yang", 0.33, 0.50), ("bestnya,", 0.50, 0.88), ("yang", 0.94, 1.13), ("kita", 1.14, 1.42), ("yakin", 1.60, 1.97),
    ("ni,", 2.04, 2.18), ("dia", 2.19, 2.34), ("ada", 2.35, 2.55), ("halal.", 2.56, 3.10),
    ("Inilah,", 4.42, 4.86), ("yakin", 4.98, 5.28), ("lah,", 5.28, 5.40), ("kita", 5.42, 5.58), ("yakin", 5.60, 6.06),
    ("kan.", 6.10, 6.45),
    ("Ada", 9.72, 9.88), ("halal,", 9.88, 10.42), ("yakin,", 10.44, 10.68), ("insyaAllah.", 10.88, 11.72),
    ("Ada", 12.70, 12.86), ("halal", 12.88, 13.44), ("pula.", 13.46, 13.68), ("Memang", 14.02, 14.34),
    ("bagus", 14.36, 14.70), ("sangat", 14.72, 15.14), ("produk", 15.18, 15.48), ("ni.", 15.50, 15.84),
]
BREAK_BEFORE = {5.42, 10.88}   # forced caption chunk starts (combined times)
SKIP_CHUNKS = {9.72}           # "Ada halal, yakin," is shown word-synced by the product card's checklist
KEYWORDS = {"HALAL", "YAKIN", "BAGUS", "PROBIOTIK"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses and the jar when it is at her face) read once
# from a gridded combined-proxy sheet (work dir headgrid*.jpg), fractions of the frame (x0, y0, x1, y1), padded HP.
# In the crew-hand shot her blurred head (right) and the jar (centre) are separate boxes.
_RAW = [
    (0.4, (0.30, 0.20, 0.70, 0.47)), (1.2, (0.33, 0.20, 0.76, 0.47)), (2.0, (0.33, 0.20, 0.76, 0.47)),
    (2.8, (0.33, 0.20, 0.74, 0.47)), (3.4, (0.33, 0.20, 0.72, 0.47)),
    (4.2, (0.08, 0.15, 0.85, 0.67)), (4.8, (0.10, 0.14, 0.80, 0.67)), (5.4, (0.08, 0.11, 0.78, 0.62)),
    (6.0, (0.08, 0.17, 0.82, 0.67)), (6.45, (0.05, 0.08, 0.85, 0.62)),
    (7.3, (0.60, 0.13, 0.92, 0.44)), (7.3, (0.33, 0.19, 0.76, 0.60)), (7.7, (0.60, 0.13, 0.92, 0.44)),
    (7.7, (0.34, 0.21, 0.74, 0.60)), (8.1, (0.60, 0.13, 0.92, 0.44)), (8.1, (0.34, 0.20, 0.74, 0.60)),
    (8.5, (0.60, 0.13, 0.92, 0.44)), (8.5, (0.34, 0.20, 0.74, 0.60)), (8.9, (0.60, 0.13, 0.92, 0.44)),
    (8.9, (0.34, 0.20, 0.74, 0.60)), (9.3, (0.60, 0.13, 0.92, 0.44)), (9.3, (0.34, 0.20, 0.74, 0.60)),
    (9.7, (0.60, 0.13, 0.92, 0.44)), (9.7, (0.33, 0.18, 0.74, 0.60)), (10.1, (0.60, 0.13, 0.92, 0.44)),
    (10.1, (0.33, 0.19, 0.76, 0.60)), (10.5, (0.50, 0.15, 0.90, 0.46)), (10.5, (0.20, 0.19, 0.70, 0.62)),
    (10.9, (0.50, 0.15, 0.90, 0.46)), (10.9, (0.22, 0.19, 0.72, 0.60)), (11.3, (0.50, 0.15, 0.90, 0.46)),
    (11.3, (0.25, 0.18, 0.74, 0.60)), (11.75, (0.52, 0.06, 0.90, 0.42)), (11.75, (0.24, 0.09, 0.74, 0.56)),
    (12.7, (0.28, 0.19, 0.88, 0.62)), (13.2, (0.05, 0.14, 0.95, 0.62)), (13.7, (0.05, 0.11, 0.95, 0.62)),
    (14.2, (0.05, 0.05, 1.00, 0.65)), (14.7, (0.05, 0.05, 1.00, 0.65)), (15.2, (0.05, 0.05, 0.98, 0.65)),
    (15.7, (0.10, 0.09, 0.92, 0.60)),
    (18.3, (0.28, 0.26, 0.78, 0.60)), (18.8, (0.25, 0.26, 0.74, 0.60)), (19.3, (0.30, 0.26, 0.76, 0.60)),
    (19.8, (0.33, 0.26, 0.78, 0.60)), (20.3, (0.35, 0.26, 0.80, 0.60)), (20.8, (0.38, 0.26, 0.82, 0.60)),
    (21.3, (0.40, 0.25, 0.85, 0.60)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4-0.8s apart: look a little further either side
# preferred centres (px): title card in the top band above her head, hook / product card + captions low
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
    chunks = [ch for ch in chunks if bend("hook") - 0.1 <= ch[0]["s"] < BT["cta"]["t0"] - 0.1
              and ch[0]["src"] not in SKIP_CHUNKS]   # hook = seal badge, checklist words = product card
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
    """Few, compact labels (user rule), calm seal/badge language, her words or the generic product name only:
      - hook: white seal badge in the bottom band (no captions then): "Yang bestnya…" header, the serif line flips
        "yang kita yakin…" -> "dia ada halal" and the rosette seal stamps its check on "halal"
      - jar to the lens (music only) + "Ada halal, yakin,": product card "Inilah dia / Probiotik" with a thin-line
        capsule icon; its checklist row "Ada halal" / "Yakin" ticks exactly on her words (that card is the caption
        for those two words; "insyaAllah." gets a normal caption after it)
      - end card: white title card "Ada halal · yakin / Probiotik" (top band) + deep-sage "TEKAN BEG KUNING 🛒" pill
    Nothing is drawn in the centre KEEP_OUT box; cuts get small rosette seal marks (top-left, kept off her head)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Yang bestnya, yang kita yakin ni, dia ada halal."
    beats = [0.06, tl(0.94) - 0.03, tl(2.19) - 0.03]
    stamp = tl(2.56) - 0.02
    lab("seal", 0.06, bend("hook") - 0.04, head="Yang bestnya…", words=["yang kita yakin…", "dia ada halal"],
        beats=beats, stamp=stamp, py=CAP_Y - 30, sound="ding", vol=0.18)
    sfx += [("tick", beats[1], 0.24), ("tick", beats[2], 0.24), ("stamp", stamp, 0.42)]
    mark(BT["inilah"]["t0"], "01")
    # jar to the lens + "Ada halal, yakin,": product card, checklist ticks on her words
    s0 = BT["showcase"]["t0"]
    ticks = [tl(9.88) - 0.02, tl(10.44) - 0.02]
    lab("check", s0 + 0.22, tl(10.68) + 0.12, head="Inilah dia", main="Probiotik", items=["Ada halal", "Yakin"],
        rows_at=s0 + 1.70, ticks=ticks, py=CAP_Y - 24, sound="pop", vol=0.28)
    sfx += [("whoosh", s0 - 0.05, 0.16), ("tick", s0 + 1.70, 0.22)] + [("stamp", t, 0.34) for t in ticks]
    mark(BT["bagus"]["t0"], "02")
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...produk ni.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Probiotik", head="Ada halal · yakin",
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
