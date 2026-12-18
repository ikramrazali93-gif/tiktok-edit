#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 4 (IMG_4859), "magazine spotlight" look.
Angle: KUALITI & REVIEW: "Kualiti produk ni memang tak dinafikan lah. Kalau dia punya packaging tu lagi lah,
[jar spotlight beat] Yang bagusnya dia ada halal dan banyak sangat feedback. Memang pengguna dia sangat-sangat ramai.
Boleh baca dekat beg kuning dia, review-review dia semua." + end card. The graphics layer is a HyperFrames
(HTML + GSAP) composition in an editorial magazine language: cream paper cards with black hairline rules, a big
pull-quote for the hook (her own words, typed in word by word, giant coral quote marks), a black "PACKAGING /
lagi lah!" section tab, a "SOROTAN / Probiotik" cover line on the jar spotlight beat, slim index chips "Ada halal" /
"Banyak sangat feedback", a "RAMAI PENGGUNA" chip with little monoline people, a "Baca review / BEG KUNING" chip,
folio numbers on cuts, a hairline column-rule progress bar in the left strip, and an end card (masthead "KUALITI" +
pull-quote "Memang tak dinafikan" + coral "TEKAN BEG KUNING 🛒" button). Quote marks only ever wrap HER words (no fake reviews).
DM Serif Display (regular + italic) + Manrope 500/700/800 (OFL, bundled); black + cream + coral.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / stock lines; generic product name only; NO health claims
("kesan", "berkesan" lines all cut); few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, folio marks, end card + her head (and jar) boxes for each (this script)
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
# One 30.7s take. 0-7.8s: rear camera on the amber jar in her hand over the grass (voice only, no face); from ~10s
# she sits on the grass in a white hijab + face veil + glasses and a brown batik dress, holding the jar. Lav mic
# carries all speech (Whisper medium + large-v3 on the kept ranges; energy envelope checked at every cut, each cut
# re-transcribed with large-v3):
#   0.00-1.24   "Untuk kesan dan"      -> CUT ("kesan" = efficacy word)
#   1.30-1.60   "kualiti"              (start in the k onset; 1.24-1.28 starts still re-transcribe "dan")
#   1.72-2.21   "harga"                -> CUT (price word; 1.60-1.70 is the gap before it; starts at 2.15 kept a
#               "ga" remnant, large-v3 on the mix heard "Kuali kau produk"; 2.22 re-transcribes "Kualiti produk")
#   2.22-4.84   "produk ni memang tak dinafikan lah."   => HOOK "Kualiti produk ni memang tak dinafikan lah."
#               (spliced audio laid over continuous jar close-up 0.05-2.98: no face, no lip sync)
#   5.12-7.72   "Kalau dia punya packaging tu lagi lah,"  (clean gap 7.72-8.32)
#   8.34-10.12  "dah produk pun berkesan kan."  -> CUT (efficacy claim)
#   11.27-15.02 "Yang bagusnya dia ada halal dan banyak sangat feedback."  (medium "Ya, yang": one long "Yang")
#   15.40-15.62 "Apa/Atau/Hampa" unclear       -> CUT (a 15.54 start re-transcribed as "Aku boleh" in the mix)
#   15.64-18.02 "Boleh baca dekat beg kuning dia, review-review dia semua."  (end before "insyaAllah", which
#               runs on from "semua" without a dip; an 18.07 end re-transcribed "semua ni")
#   18.02-20.38 "insyaAllah banyak yang berkesan lah."  -> CUT (claim)
#   20.54-22.04 "Okay, teri cakap dekat beg kuning" -> CUT: the CTA verb is unclear (medium "teri cakap", large-v3
#               "terus cakap", "Terima kasih kerana menonton" in isolation); the end card carries the CTA instead
#   22.22-26.40 "sementara masih ada lagi stok. Stok dia laju tahu hampa, sebab" -> CUT (stock scarcity)
#   26.71-28.57 "Memang pengguna dia sangat-sangat ramai."  (kept: generic popularity, no claim)
#   28.66-30.14 "Kekat sekarang!" (unclear, urgency) -> CUT; picture 28.62-30.70 reused MUTED (0.7x) for the end card
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Kualiti | produk ni memang tak dinafikan lah."  (spliced voice over the continuous jar close-up)
    dict(name="hook", a=[(1.30, 1.61), (2.22, 4.84)], v=[(0.05, 1.55, 1, 1.0), (1.55, 2.98, 1, 1.06)]),
    # "Kalau dia punya packaging tu lagi lah,"  (punch-in on "packaging")
    dict(name="pack", a="same", v=[(5.12, 6.24, 1, 1.0), (6.24, 7.72, 1, 1.06)]),
    # jar spotlight beat, music only (close-up just after the hook picture)
    dict(name="spot", a=None, v=[(3.05, 4.20, 1, 1.04)]),
    # "Yang bagusnya dia ada halal | dan banyak sangat feedback."
    dict(name="halal", a="same", v=[(11.27, 13.32, 1, 1.0), (13.32, 15.02, 1, 1.05)]),
    # "Memang pengguna dia sangat-sangat ramai."
    dict(name="ramai", a="same", v=[(26.71, 28.57, 1, 1.0)]),
    # "Boleh baca dekat beg kuning dia, | review-review dia semua."
    dict(name="review", a="same", v=[(15.64, 18.02, 1, 1.0)]),
    # end card: she holds the jar beside her face (picture of the cut "Kekat sekarang"), 0.7x, music only
    dict(name="cta", a=None, v=[(28.62, 30.70, 0.7, 1.0)]),
]


# hand-checked words (source times) from the energy envelope + large-v3 (medium runs ~0.2s late here)
WORDS = [
    ("Kualiti", 1.30, 1.60), ("produk", 2.22, 2.34), ("ni", 2.36, 2.62), ("memang", 2.66, 2.88), ("tak", 2.90, 3.20),
    ("dinafikan", 3.24, 4.28), ("lah.", 4.34, 4.80),
    ("Kalau", 5.14, 5.42), ("dia", 5.44, 5.66), ("punya", 5.74, 6.22), ("packaging", 6.26, 6.94), ("tu", 6.98, 7.10),
    ("lagi", 7.12, 7.44), ("lah,", 7.46, 7.70),
    ("Yang", 11.28, 11.72), ("bagusnya", 11.74, 12.36), ("dia", 12.38, 12.50), ("ada", 12.52, 12.68),
    ("halal", 12.70, 13.30), ("dan", 13.34, 13.58), ("banyak", 13.62, 13.94), ("sangat", 13.96, 14.16),
    ("feedback.", 14.18, 15.00),
    ("Memang", 26.72, 26.90), ("pengguna", 26.92, 27.40), ("dia", 27.42, 27.54), ("sangat-sangat", 27.56, 28.14),
    ("ramai.", 28.16, 28.56),
    ("Boleh", 15.66, 15.84), ("baca", 15.90, 16.02), ("dekat", 16.10, 16.28), ("beg", 16.30, 16.44),
    ("kuning", 16.46, 16.64), ("dia,", 16.66, 16.80), ("review-review", 16.82, 17.40), ("dia", 17.42, 17.60),
    ("semua.", 17.74, 18.00),
]
BREAK_BEFORE = {6.98, 13.34, 16.82}   # forced caption chunk starts (source times)
KEYWORDS = {"PACKAGING", "HALAL", "FEEDBACK", "RAMAI", "REVIEW-REVIEW", "BEG", "KUNING"}
HOOK_BREAK = 4                        # pull-quote line break before word #4 ("tak")

# ---------------------------------------------------------------- her head (face avoidance) + the jar close-ups
# Head + hood box (hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheet
# (work dir headgrid.jpg), fractions of the frame (x0, y0, x1, y1), padded HP below.
_RAW = [
    (11.4, (0.20, 0.12, 0.66, 0.46)), (12.0, (0.22, 0.12, 0.70, 0.46)), (13.0, (0.25, 0.13, 0.75, 0.47)),
    (14.0, (0.25, 0.14, 0.76, 0.48)), (15.0, (0.24, 0.21, 0.72, 0.52)), (15.7, (0.30, 0.22, 0.76, 0.52)),
    (16.6, (0.32, 0.24, 0.80, 0.52)), (17.5, (0.30, 0.20, 0.78, 0.50)), (18.5, (0.28, 0.19, 0.76, 0.50)),
    (26.0, (0.34, 0.19, 0.82, 0.48)), (26.8, (0.30, 0.19, 0.78, 0.48)), (27.6, (0.32, 0.24, 0.78, 0.52)),
    (28.5, (0.30, 0.20, 0.78, 0.50)), (29.5, (0.34, 0.19, 0.82, 0.48)), (30.4, (0.30, 0.19, 0.78, 0.48)),
]
# the jar itself in the rear-camera close-ups (no face there): kept clear too, unpadded
_JAR = [
    (0.1, (0.32, 0.26, 0.80, 0.70)), (1.0, (0.18, 0.26, 0.70, 0.70)), (2.0, (0.22, 0.30, 0.68, 0.74)),
    (3.0, (0.12, 0.26, 0.86, 0.66)), (4.0, (0.18, 0.20, 0.86, 0.66)), (5.0, (0.25, 0.16, 0.76, 0.70)),
    (6.0, (0.28, 0.20, 0.82, 0.66)), (7.0, (0.26, 0.21, 0.80, 0.64)), (7.6, (0.34, 0.21, 0.76, 0.64)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW] + _JAR
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): slim chips / cover lines in the top band above her head, index chips low, captions low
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
    chunks = [ch for ch in chunks if bend("hook") - 0.1 <= ch[0]["s"] < BT["cta"]["t0"] - 0.1]   # hook = pull-quote card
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
    """Few, compact labels (user rule), editorial magazine language, her words or the generic product name:
      - hook: cream pull-quote card in the top band (no captions then): kicker "SOROTAN · KUALITI", giant coral
        quote marks around HER line "Kualiti produk ni memang tak dinafikan lah." typed in word by word with a coral
        underline on the spoken word
      - "packaging": black section tab "PACKAGING" + coral italic "lagi lah!" (top band)
      - jar spotlight beat (music only): cover line "SOROTAN" + "Probiotik" (top band)
      - "halal" / "feedback": slim index chips "01 Ada halal" -> "02 Banyak sangat feedback" (bottom band)
      - "pengguna ... ramai": chip "RAMAI PENGGUNA" + little monoline people popping in (top band)
      - "beg kuning ... review": chip "Baca review" + "BEG KUNING 🛒" (top band)
      - end card: masthead "KUALITI" / pull-quote "Memang tak dinafikan" (her exact words) + coral CTA button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small folio numbers in the top-left corner."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.6)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK pull-quote, words typed in at her timing
    hw = [dict(w=x["w"], s=x["s"], e=x["e"]) for x in timeline_words() if x["s"] < bend("hook")]
    lab("quote", 0.06, bend("hook") - 0.04, kick="SOROTAN · KUALITI", words=hw, brk=HOOK_BREAK, py=TOP_Y + 60,
        sound="ding", vol=0.20)
    sfx += [("tick", w["s"] - 0.02, 0.10) for w in hw[1:]]
    mark(BT["pack"]["t0"], "02")
    # "packaging" section tab
    lab("tab", tl(6.26) - 0.05, bend("pack") - 0.05, kick="PACKAGING", main="lagi lah!", py=TOP_Y)
    # jar spotlight: cover line
    s0 = BT["spot"]["t0"]
    lab("cover", s0 + 0.12, bend("spot") - 0.05, kick="SOROTAN", main="Probiotik", py=TOP_Y, sound="whoosh", vol=0.18)
    sfx += [("ding", s0 + 0.35, 0.16)]
    mark(BT["halal"]["t0"], "03")
    # index chips (bottom band, above the captions)
    lab("chip", tl(12.70) - 0.04, tl(13.62) - 0.06, num="01", main="Ada halal", py=LOW_Y)
    lab("chip", tl(13.62) - 0.04, bend("halal") - 0.05, num="02", main="Banyak sangat feedback", py=LOW_Y)
    mark(BT["ramai"]["t0"], "04")
    lab("crowd", tl(26.92) - 0.04, bend("ramai") - 0.05, main="RAMAI PENGGUNA", n=5,
        beats=[tl(27.56) + 0.1 * i for i in range(5)], py=TOP_Y)
    sfx += [("tick", tl(27.56) + 0.1 * i, 0.16) for i in range(5)]
    mark(BT["review"]["t0"], "05")
    lab("read", tl(16.30) - 0.05, bend("review") - 0.05, main="Baca review", cta="BEG KUNING 🛒",
        cta_at=tl(16.82) - 0.05, py=TOP_Y)
    sfx.append(("tick", tl(16.82) - 0.05, 0.22))
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...semua.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Memang tak dinafikan", head="KUALITI", no="",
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
