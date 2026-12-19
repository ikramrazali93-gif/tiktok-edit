"""Edit for the car-care odour spray ("spray pewangi kereta"), Triion folder video 3, "family kenduri warmth" look.
Angle: LEPAS KENDURI, ANAK MAKAN. Single source IMG_6979 (work137: master1080.mp4 / proxy.mp4), she sits in the car:
  "Kadang-kadang anak kita makan dalam kereta masa-masa kenduri ni. Balik kenduri, tisu pun tinggal dekat tepi ni. Tu dia,
   sampah pun penuh. Ya Allah, ramai-ramai. Biasalah kan, anak ramai. Ha, ni kereta pula bau. Spray ni (kuang?). Ya Allah,
   tu dia bau fresh, bau wangi macam ni."  ->  [voucher / laju-laju / stok terhad lines CUT]  ->
  "Ya Allah, memang sangat-sangat berguna."  ->  end card over her thumbs-up with the bottle (muted, 0.8x, music only).
The graphics layer is a HyperFrames (HTML + GSAP) composition in a family-kenduri language: cream cards on terracotta
kawung-batik offsets, a mangkuk-tingkat (tiffin carrier) card "LEPAS KENDURI / anak makan dalam kereta" whose lid lifts
with steam on "makan", a slim leftovers pill (tissue -> rubbish bag: "Tisu tinggal" -> "Sampah penuh"), a family card
"BIASALAH / anak ramai" with little heads popping in, a two-state tag ("Kereta pula bau..." -> "SPRAY | pewangi kereta"
with a mist puff), a jasmine (bunga melur) sticker "BAU FRESH / Wangi!" that blooms on "wangi", a batik seal stamp
"SANGAT BERGUNA" on "berguna", kawung rosettes on cuts, a batik-ribbon progress strip on the left edge and an end card
("SPRAY PEWANGI KERETA" + terracotta "TEKAN BEG KUNING 🛒").
Yeseva One 400 + Plus Jakarta Sans 600/700/800 (OFL, bundled); terracotta + cream, warm brown ink, kenduri gold.
Every word on screen is hers or the generic product name; no label promises the smell is gone for good.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(her white hijab + face veil + glasses); no price / promo / stock / urgency lines; generic product name only;
NO safety / health claims; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of IMG_6979, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, stamp marks, end card + head boxes for each (this script)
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
# IMG_6979 (26.4s, lav mic). Kept: 0.42-15.04 (two pauses trimmed) + 22.98-25.42; end card picture 18.00-19.90 muted.
#   0.42- 3.54  "Kadang-kadang anak kita makan dalam kereta masa-masa kenduri ni." ("dalam": medium "lah", large-v3 "Raita"
#               = "(da)lam (ke)reta"; "masa-masa": large-v3 "masing-masing"; "Kadang-kadang": large-v3 + medium on the preview)
#   3.54- 8.20  "Balik kenduri, tisu pun tinggal dekat tepi ni. Tu dia, sampah pun penuh." (5.2-6.3 camera on the door
#               pocket with the tissue)
#   8.20-10.76  "Ya Allah, ramai-ramai. Biasalah kan, anak ramai."            (10.76-11.00 pause trimmed)
#  11.00-15.04  "Ha, ni kereta pula bau. Spray ni (kuang?)." (12.04-12.30 pause trimmed) "Ya Allah, tu dia bau fresh, bau
#               wangi macam ni." ("tu dia": medium "teri", large-v3 "terlalu"; her habit, cf. triion-1; "fresh": both "fray";
#               the word after "Spray ni": medium "koang", large-v3 "kuang" -> left out of the captions)
#  15.04-22.98  CUT: "Ha kalau ada voucher terus laju-laju pun. Ada voucher jangan lepaskan peluang ambil laju-laju. Okey?
#               Ha stok ni sangat-sangat terhad." (voucher / urgency / scarcity)
#  22.98-25.42  "Ya Allah, memang sangat-sangat berguna."
#  18.00-19.90  her thumbs-up next to the bottle (MUTED "voucher jangan lepaskan peluang"; the veil hides the lips), 0.8x
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Kadang-kadang anak kita makan dalam kereta masa-masa kenduri ni."
    dict(name="hook", a="same", v=[(0.42, 3.54, 1, 1.0)]),
    # "Balik kenduri, tisu pun tinggal dekat tepi ni." | (door pocket) | "Tu dia, sampah pun penuh."
    dict(name="tisu", a="same", v=[(3.54, 5.15, 1, 1.07), (5.15, 6.62, 1, 1.0), (6.62, 8.20, 1, 1.05)]),
    # "Ya Allah, ramai-ramai. Biasalah kan, anak ramai."
    dict(name="anak", a="same", v=[(8.20, 10.76, 1, 1.0)]),
    # "Ha, ni kereta pula bau." | "Spray ni .. Ya Allah, tu dia bau fresh, bau wangi macam ni."
    dict(name="bau", a="same", v=[(11.00, 12.04, 1, 1.06), (12.30, 15.04, 1, 1.0)]),
    # "Ya Allah, memang sangat-sangat berguna."
    dict(name="berguna", a="same", v=[(22.98, 25.42, 1, 1.0)]),
    # end card: her thumbs-up with the bottle, 0.8x, music only
    dict(name="cta", a=None, v=[(18.00, 19.90, 0.8, 1.0)]),
]

# hand-checked words (source times) from the energy envelope + medium + large-v3 (work137/lv3.txt)
WORDS = [
    ("Kadang-kadang", 0.50, 0.72), ("anak", 0.72, 0.88), ("kita", 0.88, 1.04), ("makan", 1.10, 1.38),
    ("dalam", 1.45, 1.64), ("kereta", 1.64, 2.02), ("masa-masa", 2.14, 2.66), ("kenduri", 2.68, 3.18), ("ni.", 3.18, 3.50),
    ("Balik", 3.54, 3.92), ("kenduri,", 3.96, 4.42), ("tisu", 4.50, 4.92), ("pun", 4.96, 5.14), ("tinggal", 5.16, 5.48),
    ("dekat", 5.52, 5.76), ("tepi", 5.84, 6.20), ("ni.", 6.20, 6.48),
    ("Tu", 6.84, 6.98), ("dia,", 6.98, 7.12), ("sampah", 7.16, 7.58), ("pun", 7.60, 7.78), ("penuh.", 7.84, 8.16),
    ("Ya", 8.20, 8.34), ("Allah,", 8.34, 8.70), ("ramai-ramai.", 8.70, 9.54), ("Biasalah", 9.56, 9.92), ("kan,", 9.92, 10.08),
    ("anak", 10.08, 10.30), ("ramai.", 10.30, 10.68),
    ("Ha,", 11.06, 11.20), ("ni", 11.20, 11.30), ("kereta", 11.32, 11.52), ("pula", 11.54, 11.72), ("bau.", 11.72, 11.96),
    ("Spray", 12.36, 12.46), ("ni.", 12.46, 12.56),
    ("Ya", 12.80, 12.92), ("Allah,", 12.92, 13.18), ("tu", 13.18, 13.30), ("dia", 13.30, 13.46), ("bau", 13.48, 13.64),
    ("fresh,", 13.66, 13.86), ("bau", 13.88, 14.10), ("wangi", 14.12, 14.58), ("macam", 14.60, 14.76), ("ni.", 14.76, 14.98),
    ("Ya", 23.06, 23.14), ("Allah,", 23.14, 23.40), ("memang", 23.40, 23.62), ("sangat-sangat", 23.62, 24.52),
    ("berguna.", 24.54, 25.30),
]
BREAK_BEFORE = {1.45, 2.14, 4.50, 12.80, 23.40}   # forced caption chunk starts (source times)
KEYWORDS = {"KENDURI", "MAKAN", "TISU", "SAMPAH", "SPRAY", "FRESH", "WANGI", "BERGUNA"}

# ---------------------------------------------------------------- heads (face avoidance)
# Head boxes (her white hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheets
# (work137 headgrid.jpg every 0.5s / tailgrid.jpg), fractions of the frame (x0, y0, x1, y1) at source times, padded HP.
# 5.2-6.3: the camera is on the door pocket (no head in frame).
_RAW = [
    (0.25, (0.52, 0.13, 1.00, 0.48)), (0.75, (0.55, 0.12, 1.00, 0.48)), (1.25, (0.55, 0.08, 1.00, 0.48)),
    (1.75, (0.48, 0.12, 1.00, 0.48)), (2.25, (0.40, 0.10, 0.95, 0.48)), (2.75, (0.50, 0.12, 1.00, 0.48)),
    (3.25, (0.52, 0.17, 0.98, 0.55)), (3.75, (0.45, 0.17, 1.00, 0.55)), (4.25, (0.36, 0.24, 0.95, 0.62)),
    (4.75, (0.40, 0.20, 1.00, 0.60)),
    (6.75, (0.86, 0.22, 1.00, 0.62)), (7.25, (0.68, 0.30, 1.00, 0.65)), (7.75, (0.68, 0.26, 1.00, 0.62)),
    (8.25, (0.60, 0.10, 1.00, 0.50)), (8.75, (0.58, 0.03, 1.00, 0.48)), (9.25, (0.60, 0.00, 1.00, 0.45)),
    (9.75, (0.60, 0.00, 1.00, 0.45)), (10.25, (0.60, 0.00, 1.00, 0.45)), (10.75, (0.62, 0.03, 1.00, 0.50)),
    (11.25, (0.62, 0.05, 1.00, 0.50)), (11.75, (0.65, 0.08, 1.00, 0.55)), (12.25, (0.60, 0.10, 1.00, 0.50)),
    (12.75, (0.60, 0.10, 1.00, 0.50)), (13.25, (0.65, 0.08, 1.00, 0.50)), (13.75, (0.60, 0.10, 1.00, 0.50)),
    (14.25, (0.52, 0.10, 1.00, 0.50)), (14.75, (0.52, 0.10, 1.00, 0.50)), (15.10, (0.55, 0.10, 1.00, 0.50)),
    (17.8, (0.48, 0.10, 1.00, 0.50)), (18.3, (0.52, 0.08, 1.00, 0.50)), (18.8, (0.58, 0.08, 1.00, 0.50)),
    (19.3, (0.60, 0.08, 1.00, 0.50)), (19.8, (0.58, 0.10, 1.00, 0.52)),
    (22.8, (0.52, 0.15, 1.00, 0.55)), (23.3, (0.52, 0.15, 1.00, 0.55)), (23.8, (0.50, 0.15, 1.00, 0.58)),
    (24.3, (0.55, 0.16, 1.00, 0.58)), (24.8, (0.55, 0.18, 1.00, 0.58)), (25.3, (0.55, 0.18, 1.00, 0.58)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.5          # samples are 0.5-1.0s apart: look a little further either side
# preferred centres (px): stamp / cards in the top band above the heads, captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under the voice
# batik-ribbon progress strip on the left edge (px): hidden whenever a head box comes within MARGIN of it
RULE_BOX = (SAFE_L, KEEP_OUT[1] + 20, SAFE_L + 34, KEEP_OUT[3] - 20)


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
            # never borrow a sample across the clip's own range (neighbouring clips can be other moments)
            if max(s0 - HEAD_PAD, c["s"] - 0.02) <= st <= min(s1 + HEAD_PAD, c["e"] + 0.02):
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
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1]
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        end = ch[-1]["e"] + (0.55 if last else 0.22)   # last line ends at the file end: hold it into the end card
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])   # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), family-kenduri language, her words or the generic product name:
      - hook: mangkuk-tingkat card "LEPAS KENDURI / anak makan dalam kereta" (top-left, she sits right); the lid lifts
        with steam on "makan", gold sparkles on "kenduri"
      - "tisu pun tinggal ... sampah pun penuh": leftovers pill, tissue "Tisu tinggal" -> rubbish bag "Sampah penuh"
      - "ramai-ramai. Biasalah kan, anak ramai": family card "BIASALAH / anak ramai", little heads pop in (top-left)
      - "ni kereta pula bau. Spray ni": two-state tag "Kereta pula bau..." (stink curls) -> "SPRAY | pewangi kereta" (mist)
      - "tu dia bau fresh, bau wangi": jasmine sticker "BAU FRESH / Wangi!", the flower blooms on "wangi"
      - "memang sangat-sangat berguna": batik seal stamp "SANGAT BERGUNA" lands on "berguna"
      - end card: "SPRAY PEWANGI KERETA" + terracotta "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small kawung rosettes (top corners, face-aware)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK tiffin card (top-left), steam on "makan", sparkles on "kenduri"
    lab("tingkat", tl(0.50) - 0.04, tl(3.50) + 0.10, kick="LEPAS KENDURI", main="anak makan<br>dalam kereta",
        px=SAFE_L + 150, py=TOP_Y + 60, steam=tl(1.10), spark=tl(2.70), sound="pop", vol=0.22)
    sfx += [("tick", tl(1.12), 0.14), ("ding", tl(2.72), 0.12)]
    # leftovers pill (bottom band)
    lab("list", tl(4.50) - 0.06, tl(8.16) + 0.04, py=LOW_Y, sound="whoosh", vol=0.14,
        rows=[dict(txt="Tisu tinggal", icon="tisu", at=tl(4.50) - 0.06), dict(txt="Sampah penuh", icon="bag", at=tl(7.16))])
    sfx += [("tick", tl(4.52), 0.18), ("pow", tl(7.18), 0.14)]
    # family card (top-left), little heads pop in
    lab("family", tl(8.70) - 0.05, bend("anak") - 0.05, kick="BIASALAH", main="anak ramai", px=SAFE_L + 170,
        py=TOP_Y + 40, pops=[tl(8.74), tl(8.98), tl(9.22), tl(9.40), tl(10.10)], hit=tl(10.30), sound="pop", vol=0.22)
    sfx += [("tick", tl(8.74), 0.12), ("tick", tl(8.98), 0.10), ("tick", tl(9.22), 0.12), ("tick", tl(9.40), 0.10),
            ("ding", tl(10.32), 0.12)]
    mark(BT["bau"]["t0"], "02")
    # two-state tag (bottom band): problem -> product
    lab("tag", tl(11.32) - 0.06, tl(13.18) - 0.04, main1="Kereta pula bau…", kick2="SPRAY", main2="pewangi kereta",
        swap=tl(12.36) - 0.04, py=LOW_Y, sound="whoosh", vol=0.14)
    sfx += [("boing", tl(11.74), 0.08), ("whoosh", tl(12.34), 0.16), ("pop", tl(12.42), 0.16)]
    # jasmine sticker (top-left), blooms on "wangi"
    lab("wangi", tl(13.18) - 0.05, bend("bau") - 0.05, kick="BAU FRESH", main="Wangi!", hit=tl(14.12) - 0.02,
        px=SAFE_L + 160, py=TOP_Y + 30, sound="pop", vol=0.22)
    sfx += [("ding", tl(14.14), 0.16)]
    mark(BT["berguna"]["t0"], "03")
    # batik seal stamp (top-left) on "berguna"
    lab("stamp", tl(23.62) - 0.05, bend("berguna") - 0.04, main="SANGAT<br>BERGUNA", hit=tl(24.54) - 0.02,
        px=SAFE_L + 160, py=TOP_Y + 40, sound="whoosh", vol=0.12)
    sfx += [("pow", tl(24.54) - 0.02, 0.18), ("ding", tl(24.58), 0.14)]
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.06
    end = dict(t0=c0, t1=TOTAL, main="Lepas kenduri", head="SPRAY PEWANGI KERETA", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.55, pulse2=c0 + 1.15)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("ding", c0 + 0.57, 0.16)]
    return labels, marks, end, sfx


def ruler_off():
    """Time ranges where the left-strip progress line would come within 44px of a head box: it fades out there."""
    x0, y0, x1, y1 = RULE_BOX
    off, cur = [], None
    n = int(TOTAL / 0.1) + 1
    for i in range(n):
        t = i * 0.1
        hit = any(min(x1 + 44, b[2]) > max(x0 - 44, b[0]) and min(y1 + 44, b[3]) > max(y0 - 44, b[1])
                  for b in heads_for(t - 0.05, t + 0.15))
        if hit and cur is None:
            cur = [max(0.0, t - 0.15), None]
        if not hit and cur is not None:
            cur[1] = t + 0.1; off.append(cur); cur = None
    if cur is not None:
        cur[1] = TOTAL; off.append(cur)
    return [[round(a, 2), round(b, 2)] for a, b in off]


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
                captions=caption_chunks(words), labels=labels, marks=marks, end=end, ruler_off=ruler_off(),
                rule_box=RULE_BOX,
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
