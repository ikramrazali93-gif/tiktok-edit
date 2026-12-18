#!/usr/bin/env python3
"""Edit for the probiotic supplement capsules ("probiotik"), series video 1 (IMG_4861 + IMG_4864 combined),
"Persiapan raya" look. Angle: getting ready for raya, 2-3 months to go, first take care of the inside, many repeat:
"Nak bersiap pergi beraya ke ni? Raya lagi 2-3 bulan ni. Dan ke kalau kita nak ambil produk ni? Sementara ada waktu
ni, kita nak raya dah ni. Apa patut kita buat untuk kita bersiap untuk raya? Pertama sekali jaga dalaman.
Sangat-sangat ramai yang dah guna, dah repeat berkali-kali." The graphics layer is a HyperFrames (HTML + GSAP)
composition: emerald captions with a gold songket edge and a gold pill on the spoken word, an emerald songket hook
card, a hanging ketupat tag "probiotik", three pelita lamps that light up, a raya list card ("Apa patut kita buat?" ->
"01 Jaga dalaman" + gold tick), a "Ramai / Repeat" card, ketupat section marks on cuts, a songket-strip progress
bar in the left strip, end card title card + gold "TEKAN BEG KUNING" button.
El Messiri 500/600/700 (display) + Figtree 600/800 (captions), both OFL, bundled; emerald / gold / cream.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); supplement rules: no price / promo / scarcity lines and NO health or efficacy
claims (usus, sihat, kulit, membuang, berkesan, cantik all cut); generic product name only, no brand; few compact
labels; no full-screen wipes.

Pipeline (all times in BLOCKS are times of the combined source file, same timeline as its proxy):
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
# Combined source (scratchpad work130_probiotik-1/master1080.mp4, built by build_comb.py there) - three pieces of two
# takes, all times below are COMBINED-file times:
#   comb  0.00- 6.30 = IMG_4861  0.00- 6.30  "Nak bersiap pergi beraya ke ni? Raya lagi 2-3 bulan ni. Dan ke kalau kita
#                                             nak ambil produk ni?"  ("Dan ke" = northern "sempat ke"; medium heard
#                                             "peperaya", large-v3 "pergi beraya")
#   comb  6.30-16.50 = IMG_4864  1.60-11.80  "Sementara ada waktu ni, kita nak raya dah ni. Apa patut kita buat untuk
#                                             kita ber- [0.9s pause] siap untuk raya? [1.2s pause] Pertama sekali jaga
#                                             dalaman."  -> kept up to "dalaman" (the usus/kulit/sihat lines after it cut)
#   comb 16.50-24.30 = IMG_4861 20.70-28.50  "Sangat-sangat ramai yang dah [err] guna dah repeat berkali-kali." then
#                                             "Kira ambil laju-laju" (scarcity -> CUT; picture reused MUTED as end card)
# Cut from IMG_4861: "Yow, MashaAllah yang ni" (filler), "Bagus sangat produk ni untuk usus", "bila usus kita sihat...
# kulit kita pun sihat", "nak raya ni nak cantik kan", "insyaAllah memang berkesan" (health claims), "ambil laju-laju".
# Cut from IMG_4864: "di tangan anda", everything after "jaga dalaman" (usus / membuang / kulit / sihat / berkesan /
# halal + farmasi (kept for other videos of the series) / harga promo).
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Nak bersiap pergi beraya ke ni? | Raya lagi 2-3 bulan ni."  (punch-in on the second line)
    dict(name="hook", a="same", v=[(0.00, 1.94, 1, 1.08), (1.94, 3.84, 1, 1.14)]),
    # "Dan ke kalau kita nak ambil produk ni?"  (0.12s of the pause trimmed, zoom back out hides it; cut 3.96 keeps the "D")
    dict(name="dan", a="same", v=[(3.96, 6.10, 1, 1.0)]),
    # IMG_4864: "Sementara ada waktu ni, kita nak raya dah ni. | Apa patut kita buat untuk kita ber-"
    dict(name="waktu", a="same", v=[(6.46, 9.30, 1, 1.0), (9.30, 11.68, 1, 1.05)]),
    # "-siap untuk raya?"  (her 0.9s mid-word pause cut: ber|siap)
    dict(name="siap", a="same", v=[(12.56, 13.70, 1, 1.0)]),
    # "Pertama sekali jaga dalaman."  (1.1s pause cut; starts 0.16s early so the soft "P" burst stays)
    dict(name="dalaman", a="same", v=[(14.76, 16.46, 1, 1.08)]),
    # IMG_4861: "Sangat-sangat ramai yang dah | guna dah repeat berkali-kali."  ("err" filler + pause cut)
    dict(name="ramai", a="same", v=[(16.66, 18.22, 1, 1.0)]),
    dict(name="repeat", a="same", v=[(19.24, 21.18, 1, 1.04)]),
    # end card: she brings the jar up to the lens (picture of the cut "ambil laju-laju" line), music only
    dict(name="cta", a=None, v=[(21.22, 24.22, 1, 1.0)]),
]


# hand-checked words (combined times): medium + large-v3 (whole range and per-pause chunks) placed on the 20 ms
# energy envelope of each piece; "2-3", "Sangat-sangat", "berkali-kali" one token each
WORDS = [
    ("Nak", 0.00, 0.18), ("bersiap", 0.18, 0.50), ("pergi", 0.56, 0.88), ("beraya", 0.88, 1.40), ("ke", 1.40, 1.56),
    ("ni?", 1.58, 1.92), ("Raya", 1.96, 2.20), ("lagi", 2.20, 2.48), ("2-3", 2.50, 3.06), ("bulan", 3.08, 3.48),
    ("ni.", 3.48, 3.74),
    ("Dan", 4.12, 4.32), ("ke", 4.40, 4.56), ("kalau", 4.58, 4.84), ("kita", 4.94, 5.10), ("nak", 5.12, 5.34),
    ("ambil", 5.36, 5.56), ("produk", 5.62, 5.90), ("ni?", 5.92, 6.04),
    ("Sementara", 6.50, 6.86), ("ada", 6.86, 7.10), ("waktu", 7.10, 7.30), ("ni,", 7.42, 7.86), ("kita", 7.90, 8.16),
    ("nak", 8.16, 8.40), ("raya", 8.40, 8.84), ("dah", 8.86, 8.98), ("ni.", 8.98, 9.30),
    ("Apa", 9.32, 9.52), ("patut", 9.66, 9.88), ("kita", 9.94, 10.14), ("buat", 10.24, 10.46), ("untuk", 10.46, 10.88),
    ("kita", 10.96, 11.24), ("bersiap", 11.40, 12.78), ("untuk", 12.80, 13.00), ("raya?", 13.02, 13.66),
    ("Pertama", 14.92, 15.24), ("sekali", 15.24, 15.54), ("jaga", 15.54, 15.72), ("dalaman.", 15.72, 16.40),
    ("Sangat-sangat", 16.70, 17.34), ("ramai", 17.40, 17.78), ("yang", 17.80, 17.94), ("dah", 17.94, 18.20),
    ("guna,", 19.26, 19.48), ("dah", 19.50, 19.62), ("repeat", 19.64, 19.92), ("berkali-kali.", 20.02, 21.16),
]
BREAK_BEFORE = {5.12, 7.90, 19.26}   # forced caption chunk starts (source times)
KEYWORDS = {"RAYA", "BERSIAP", "PRODUK", "DALAMAN", "RAMAI", "REPEAT", "BERKALI-KALI"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab box (hijab crown to below the face veil, incl. glasses) read once from a gridded 1 fps sheet of the
# combined proxy (work dir headgrid.jpg; 5.6 and 17.6-19.6 re-read on a finer 0.05 grid, headfine.jpg), fractions of the frame (x0, y0, x1, y1), padded HP each side below.
_RAW = [
    (0.1, (0.33, 0.19, 0.68, 0.40)), (1.0, (0.36, 0.18, 0.70, 0.40)), (2.0, (0.38, 0.14, 0.76, 0.38)),
    (3.0, (0.36, 0.11, 0.78, 0.38)), (4.0, (0.34, 0.09, 0.80, 0.38)), (5.0, (0.36, 0.01, 0.84, 0.40)),
    (5.6, (0.33, 0.00, 0.82, 0.40)), (6.0, (0.30, 0.01, 0.82, 0.42)), (7.0, (0.38, 0.15, 0.76, 0.38)), (8.0, (0.38, 0.14, 0.76, 0.37)),
    (9.0, (0.36, 0.13, 0.74, 0.38)), (10.0, (0.38, 0.12, 0.76, 0.37)), (11.0, (0.36, 0.12, 0.74, 0.37)),
    (12.0, (0.34, 0.11, 0.74, 0.37)), (13.0, (0.34, 0.11, 0.74, 0.37)), (14.0, (0.34, 0.13, 0.74, 0.38)),
    (15.0, (0.34, 0.15, 0.78, 0.42)), (16.0, (0.36, 0.13, 0.80, 0.42)), (17.0, (0.40, 0.08, 0.92, 0.42)),
    (17.6, (0.42, 0.18, 0.76, 0.45)), (18.0, (0.44, 0.16, 0.82, 0.48)), (19.0, (0.48, 0.09, 0.90, 0.45)),
    (19.6, (0.53, 0.00, 1.00, 0.42)), (20.0, (0.45, 0.00, 1.00, 0.45)),
    (21.0, (0.52, 0.00, 1.00, 0.35)), (22.0, (0.75, 0.00, 1.00, 0.35)), (23.0, (0.75, 0.00, 1.00, 0.30)),
    (24.3, (0.72, 0.00, 1.00, 0.40)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): cards in the top-left band (her head fills the top-centre), chips above captions, captions low
TOP_Y, LOW_Y, CAP_Y = 300, 1372, 1446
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
    """Few, compact labels (user rule), raya-festive language (emerald + gold songket borders, ketupat weave, pelita
    glow), her words or the generic product name only, nothing about health:
      - hook: emerald songket card "Persiapan raya" in the bottom band (no captions then): her question
        "Nak bersiap pergi beraya ke ni?" writes in word by word, then swaps to "Raya lagi [2-3 bulan]" (gold slot)
      - "ambil produk ni?": a hanging ketupat with a gold tag "probiotik" (top-left band)
      - "Sementara ada waktu ni, kita nak raya dah ni": three pelita lamps light up, "Nak raya dah ni"
      - "Apa patut kita buat ... bersiap untuk raya? Pertama sekali jaga dalaman": list card "Bersiap raya" asks
        "Apa patut kita buat?", then "01 Jaga dalaman" writes in on her words and gets a gold tick
      - "Sangat-sangat ramai yang dah guna, dah repeat berkali-kali": narrow card, rows "Ramai / dah guna" and
        "Repeat / berkali-kali" with a turning repeat arrow
      - end card: title card "Probiotik" (top-left) + gold "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts between takes get a small ketupat section mark (top-left)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="tick", vol=0.30, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.14):
        marks.append(dict(t=t, n=n))
        sfx.append((sound, t - 0.06, vol))

    # HOOK "Nak bersiap pergi beraya ke ni? Raya lagi 2-3 bulan ni."
    line1 = [("Nak", 0.00), ("bersiap", 0.18), ("pergi", 0.56), ("beraya", 0.88), ("ke", 1.40), ("ni?", 1.58)]
    beats = [tl(1.96) - 0.04, tl(2.50) - 0.03]
    lab("hook", 0.06, bend("hook") - 0.04, head="Persiapan raya",
        words=[dict(w=w, t=round(max(0.10, tl(s) - 0.02), 3)) for w, s in line1],
        pre="Raya lagi", slot="2–3 bulan", beats=beats, py=CAP_Y - 34, sound="ding", vol=0.20)
    sfx += [("whoosh", beats[0] - 0.04, 0.10), ("tick", beats[1], 0.34)]
    # "Dan ke kalau kita nak ambil produk ni?"  hanging ketupat tag with the generic name (from "nak ambil")
    lab("tag", tl(5.12) - 0.06, bend("dan") - 0.04, main="probiotik", py=TOP_Y - 20)
    mark(BT["waktu"]["t0"], "02")
    # "Sementara ada waktu ni, kita nak raya dah ni."  three pelita light up one by one
    lamps = [tl(7.42) - 0.03, tl(8.40) - 0.03, tl(8.86) - 0.03]
    lab("pelita", BT["waktu"]["t0"] + 0.58, tl(9.32) - 0.06, main="Nak raya<br>dah ni", lamps=lamps, py=TOP_Y)
    sfx += [("ding", t, 0.07) for t in lamps]
    # "Apa patut kita buat untuk kita bersiap untuk raya? Pertama sekali jaga dalaman."  raya list card
    lab("senarai", tl(9.32) - 0.03, bend("dalaman") - 0.04, head="Bersiap raya", q="Apa patut<br>kita buat?",
        no="01", item="Jaga<br>dalaman", no_at=tl(14.92) - 0.05, item_at=tl(15.54) - 0.05, tick_at=tl(16.10),
        py=TOP_Y + 10)
    sfx += [("tick", tl(14.92) - 0.05, 0.30), ("tick", tl(15.54) - 0.05, 0.24), ("ding", tl(16.10), 0.12)]
    mark(BT["ramai"]["t0"], "03")
    # "Sangat-sangat ramai yang dah guna, dah repeat berkali-kali."  two rows on her words
    lab("ulang", tl(17.40) - 0.05, bend("repeat") - 0.04, rows=[["Ramai", "dah guna"], ["Repeat", "berkali-kali"]],
        beats=[tl(17.40) - 0.05, tl(19.64) - 0.05], py=TOP_Y + 10)
    sfx.append(("tick", tl(19.64) - 0.05, 0.30))
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("...berkali-kali.") holds into the end card, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Probiotik", head="Persiapan raya",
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
