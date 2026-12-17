#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 9 (IMG_4875),
"Minimal Swiss infographic" look. Angle: RUMAH SIAPA JE TAK ADA CICAK?, an every-home problem that is hard to get rid
of, so keep a box on hand: "Rumah siapa je tak ada cicak? Rumah siapa je tak ada lipas? Kan? Nak hilangkan itu
memang susah. Tahu tak ni apa dia ni? Ni perangkap cicak dan perangkap lipas. Ni satu kotak ni banyak, ada sepuluh.
Kita nak banteras dia." The graphics layer is a HyperFrames (HTML + GSAP) composition: off-white captions with a thin
ink rule and a trap-red block on the spoken word, a hook card ("01 Setiap rumah": "Rumah siapa je tak ada [cicak?]",
the red word flipping to "lipas?" on her second line), a senang-susah scale with a red marker, a two-row legend
card ("Untuk: 01 Cicak / 02 Lipas"), a big numeral card that counts 1-10 to "10" on "sepuluh", a check-box note
"Sedia sekotak di rumah", numbered section marks on cuts, a hairline ruler progress bar in the left strip.
Inter Tight 500/700/800 (neo-grotesk, OFL, bundled); off-white / ink / one trap red, thin rules, small caps.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo / "ambil laju" / value lines;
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
# One 30.9s take: she stands outdoors by a white pillar holding the red paper-house trap, a strip of bait sachets
# and the green box. Lav mic carries all speech (Whisper medium + one large-v3 pass on 9.4-27.4, energy envelope
# checked at every cut):
#   0.00-4.80  "Kalau beli satu, tak berbaloi. Beli sepuluh baru betul-betul berbaloi."  -> CUT (value/price talk)
#   5.52-8.40  "Ni satu kotak ni banyak, ada sepuluh."  (medium "Nampak ni": only a faint mumble before "ni"; the
#              cut test re-transcribes as "ni satu kotak")
#   9.60-10.48 "Haa. Okey,"  -> CUT (filler; energy dip 10.46-10.55 before "tahu", cut at 10.50)
#   10.55-14.40 "Tahu tak ni apa dia ni? Ni perangkap cicak dan perangkap lipas."  ("perangkat" = ASR)
#   14.98-18.28 "Rumah siapa je tak ada cicak. Rumah siapa je tak ada lipas."  HOOK (moved to the front; onset 14.98
#              from the envelope, medium says 15.28)
#   18.44-21.30 "Kan? Nak hilangkan itu memang susah."  (contiguous with the hook)
#   21.36-21.60 "Okey," -> CUT          21.66-23.44 "Kita nak banteras dia."
#   23.62-27.32 "[Aje/Ayuh?] kita banteras dia beramai-ramai, keturunan-keturunan dia." -> CUT: the first word is
#              unclear (medium "Aje", large-v3 "Kita") and every cut point tried re-transcribed with an extra
#              syllable; also a repeat of the line before (and "keturunan" is elimination hyperbole)
#   27.32-30.87 "Ambil laju-laju, murah campah. Harga promo harganya sekarang banyak." -> CUT (price/promo); its
#              picture 28.0-30.6 (she holds the trap + box, head to the right) is reused MUTED as the end card
# Her face is behind the veil, so moving an audio line onto nearby picture shows no lip mismatch.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Rumah siapa je tak ada cicak. | Rumah siapa je tak ada lipas." (punch-in on the second line)
    dict(name="hook", a="same", v=[(14.92, 16.74, 1, 1.0), (16.74, 18.40, 1, 1.06)]),
    # "Kan? | Nak hilangkan itu memang susah."  (contiguous; zoom back out on "Kan?", in again on "Nak")
    dict(name="susah", a="same", v=[(18.40, 19.42, 1, 1.0), (19.42, 21.34, 1, 1.05)]),
    # "Tahu tak ni apa dia ni? | Ni perangkap cicak dan perangkap lipas."
    dict(name="reveal", a="same", v=[(10.50, 11.44, 1, 1.0), (11.44, 14.52, 1, 1.05)]),
    # "Ni satu kotak ni banyak, | ada sepuluh."  (+0.3s of her holding the box)
    dict(name="kotak", a="same", v=[(5.46, 7.62, 1, 1.0), (7.62, 8.70, 1, 1.07)]),
    # "Kita nak banteras dia."
    dict(name="banteras", a="same", v=[(21.62, 23.52, 1, 1.04)]),
    # end card: she holds the trap + box (picture from the cut promo line), music only
    dict(name="cta", a=None, v=[(28.00, 30.60, 1, 1.0)]),
]


# hand-checked words (source times); standard spelling ("perangkat" = perangkap, "ilangkan" = hilangkan,
# "bantras" = banteras); hook / "Kan?" onsets from the energy envelope
WORDS = [
    ("Rumah", 15.00, 15.58), ("siapa", 15.60, 15.86), ("je", 15.86, 16.02), ("tak", 16.02, 16.10),
    ("ada", 16.10, 16.22), ("cicak?", 16.24, 16.68),
    ("Rumah", 16.78, 16.98), ("siapa", 16.98, 17.30), ("je", 17.30, 17.40), ("tak", 17.40, 17.52),
    ("ada", 17.52, 17.62), ("lipas?", 17.62, 18.28),
    ("Kan?", 18.44, 18.80), ("Nak", 19.46, 19.68), ("hilangkan", 19.68, 20.26), ("itu", 20.28, 20.40),
    ("memang", 20.42, 20.68), ("susah.", 20.70, 21.30),
    ("Tahu", 10.55, 10.68), ("tak", 10.68, 10.82), ("ni", 10.82, 10.98), ("apa", 10.98, 11.12), ("dia", 11.12, 11.24),
    ("ni?", 11.24, 11.40), ("Ni", 11.48, 11.86), ("perangkap", 11.88, 12.50), ("cicak", 12.52, 13.06),
    ("dan", 13.08, 13.26), ("perangkap", 13.28, 13.68), ("lipas.", 13.70, 14.40),
    ("Ni", 5.52, 5.80), ("satu", 5.82, 6.18), ("kotak", 6.20, 6.70), ("ni", 6.72, 7.08), ("banyak,", 7.10, 7.58),
    ("ada", 7.64, 7.88), ("sepuluh.", 7.90, 8.40),
    ("Kita", 21.66, 22.02), ("nak", 22.04, 22.52), ("banteras", 22.54, 23.16), ("dia.", 23.18, 23.44),
]
BREAK_BEFORE = {11.48, 13.08, 7.10, 19.46}   # forced caption chunk starts (source times)
KEYWORDS = {"CICAK", "LIPAS", "PERANGKAP", "SUSAH", "KOTAK", "SEPULUH", "BANTERAS"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses) read once from a gridded proxy sheet
# (work dir headgrid.jpg, 1 frame/s), fractions of the frame (x0, y0, x1, y1), padded HP each side below.
_RAW = [
    (5.0, (0.38, 0.20, 0.78, 0.47)), (6.0, (0.35, 0.21, 0.74, 0.47)), (7.0, (0.32, 0.20, 0.70, 0.46)),
    (8.0, (0.36, 0.22, 0.74, 0.48)), (9.0, (0.33, 0.22, 0.72, 0.48)), (10.0, (0.33, 0.25, 0.72, 0.50)),
    (11.0, (0.35, 0.25, 0.73, 0.50)), (12.0, (0.34, 0.25, 0.72, 0.50)), (13.0, (0.34, 0.21, 0.73, 0.47)),
    (14.0, (0.24, 0.19, 0.66, 0.47)), (15.0, (0.34, 0.20, 0.73, 0.47)), (16.0, (0.36, 0.24, 0.75, 0.50)),
    (17.0, (0.37, 0.24, 0.76, 0.50)), (18.0, (0.33, 0.21, 0.71, 0.47)), (19.0, (0.32, 0.24, 0.71, 0.49)),
    (20.0, (0.34, 0.24, 0.73, 0.49)), (21.0, (0.36, 0.21, 0.75, 0.47)), (22.0, (0.31, 0.20, 0.70, 0.46)),
    (23.0, (0.30, 0.20, 0.69, 0.47)), (24.0, (0.38, 0.20, 0.77, 0.47)), (27.0, (0.43, 0.24, 0.83, 0.50)),
    (28.0, (0.56, 0.25, 0.96, 0.52)), (29.0, (0.61, 0.30, 1.00, 0.56)), (30.0, (0.50, 0.30, 0.90, 0.56)),
    (30.9, (0.50, 0.30, 0.90, 0.56)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): legend / numeral cards in the top-left band, scale / note above her head, captions low
TOP_Y, LOW_Y, CAP_Y = 290, 1372, 1446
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
    """Few, compact labels (user rule), Swiss infographic language, her words or the generic product name:
      - hook: off-white card "01 / Setiap rumah" in the bottom band (no captions then): "Rumah siapa je tak ada"
        + a red word slot that drops in "cicak?" on her word and flips to "lipas?" on her second line
      - "Nak hilangkan itu memang susah": a senang-susah scale in the top band, red marker slides to SUSAH
      - "perangkap cicak dan perangkap lipas": legend card "Untuk" with rows 01 Cicak / 02 Lipas (top-left band)
      - "satu kotak ni banyak, ada sepuluh": numeral card "Dalam 1 kotak", counts 1-10 and lands on 10 on "sepuluh"
      - "Kita nak banteras dia": check-box note "Sedia sekotak di rumah" in the top band
      - end card: title card "Perangkap cicak & lipas" (top-left) + red "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get a small numbered section mark in the top-left corner."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="tick", vol=0.30, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.14):
        marks.append(dict(t=t, n=n))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Rumah siapa je tak ada cicak? Rumah siapa je tak ada lipas?"
    beats = [0.06, tl(16.24) - 0.03, tl(16.78) - 0.03, tl(17.62) - 0.03]
    lab("shout", 0.06, bend("hook") - 0.04, head="Setiap rumah", no="01", pre="Rumah siapa je tak ada",
        words=["cicak?", "lipas?"], beats=beats, py=CAP_Y - 30, sound="ding", vol=0.20)
    sfx += [("tick", beats[1], 0.34), ("tick", beats[3], 0.34)]
    # "Nak hilangkan itu memang susah."  scale, marker slides to SUSAH on the word
    lab("meter", tl(19.46) - 0.05, bend("susah") - 0.04, lo="Senang", hi="Susah", at=tl(20.70) - 0.05, py=TOP_Y - 75)
    sfx.append(("tick", tl(20.70) - 0.05, 0.30))
    mark(BT["reveal"]["t0"], "02")
    # "Ni perangkap cicak dan perangkap lipas."  legend card, one row per word
    lab("legend", tl(12.52) - 0.05, bend("reveal") - 0.04, head="Untuk", rows=["Cicak", "Lipas"],
        beats=[tl(12.52) - 0.05, tl(13.70) - 0.05], py=TOP_Y)
    sfx.append(("tick", tl(13.70) - 0.05, 0.30))
    mark(BT["kotak"]["t0"], "03")
    # "Ni satu kotak ni banyak, ada sepuluh."  numeral card, counts up and lands on 10 on "sepuluh"
    c0, c1 = tl(7.10), tl(7.90) - 0.03
    lab("numeral", tl(6.20) - 0.05, bend("kotak") - 0.04, head="Dalam 1 kotak", n=10,
        steps=[c0 + (c1 - c0) * i / 9 for i in range(10)], py=TOP_Y + 20)
    sfx += [("tick", c0 + (c1 - c0) * i / 9, 0.12 + 0.02 * i) for i in range(9)] + [("ding", c1, 0.18)]
    mark(BT["banteras"]["t0"], "04")
    # "Kita nak banteras dia."  check-box note (keep a box on hand; no elimination claim)
    lab("check", tl(22.04) - 0.05, bend("banteras") - 0.04, main="Sedia sekotak di rumah", tick_at=tl(22.54),
        py=TOP_Y - 75)
    sfx.append(("tick", tl(22.54), 0.30))
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...dia.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Perangkap cicak<br>&amp; lipas", head="Perangkap gam", no="05",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.18), ("tick", c0 + 0.02, 0.30), ("ding", c0 + 0.3, 0.18)]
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
