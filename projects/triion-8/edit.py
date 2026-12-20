"""Edit for the car-care odour spray ("spray pewangi kereta"), Triion folder video 8, "love-letter pastel" look.
Angle: TAK KENAL MAKA TAK CINTA. Single source IMG_6984 (work142: master1080.mp4 / proxy.mp4, 48.2s), she sits in the
car with the bottle and talks to the camera:
  "Orang kata kalau tak kenal maka tak cinta. Kalau dah kenal, berkali-kali repeat order."   (hook, "hmm" cut)
  -> "Spray je dekat mana? Dekat atas bumbung ke? Dekat sofa ke?"  -> "Dah wangi dah."
  -> "Kan? Dua spray saja tadi dah bau macam baru keluar daripada car wash."  (the stronger of the two car-wash lines)
  -> "Yang ni sangat-sangat berguna kalau anak makan, tumpah ayam goreng ke apa. Kalau ada bau, bau ikan, kalau bau
      kepam, bau kasut. Kusyen ni masam-masam peluh kan? Ha, ni untuk kita kurangkan bau tu, apa, boleh spray ni."
  -> "Nak cuba satu dulu pun boleh."  (her opener, moved to the end as a soft CTA)  -> end card (muted 45.6-47.9 picture)
CUT: "Apa tu?" (unclear), "Haa", "bau... apa tu" (unclear), "Allah. Spray dekat sofa ke?" (repeat), the first car-wash line 18.9-21.4 (weaker repeat),
pauses, "In sya Allah... ter.. ter.. wangi (dah reta / nak kita)" (no clean gap before the
next words) and 45.2-48.2 "ambil tu laju-laju sebelum harga promo ni tamat" (price / urgency; its picture is reused muted
under the end card, no text on screen).
The graphics layer is a HyperFrames (HTML + GSAP) composition in a love-letter stationery language: cream letter paper,
blush envelopes whose flap opens, a rose heart wax seal, postage stamps with a postmark, little hearts, a thin rose ribbon
progress line at the top edge and rose envelope corners at the four corners of the safe frame, all at the edges:
envelope "ORANG KATA / Tak kenal, maka tak cinta", stamp "KALAU DAH KENAL / Berkali-kali repeat order", pill "SPRAY |
pewangi kereta" (hearts on "bumbung", "sofa"), pill "DUA SPRAY | bau macam car wash!", envelope "SANGAT-SANGAT /
Berguna!", a lined note "ADA BAU?" (ayam goreng, ikan, kepam, kasut, kusyen peluh, written in one by one), envelope
"NI UNTUK KITA / Kurangkan bau tu", heart bursts on cuts, end card (envelope "SPRAY PEWANGI KERETA / Tak kenal maka tak
cinta" + rose "TEKAN BEG KUNING 🛒").
Courgette 400 (script titles) + Mulish 700/800/900 (captions, kickers) - OFL, bundled; rose + blush + cream, deep rose ink.
Every word on screen is hers or the generic product name; no label promises the smell is gone for good.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(her white hijab + face veil + glasses); no price / promo / stock / urgency lines; generic product name only;
NO safety / health claims; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of IMG_6984):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, heart marks, end card + head boxes for each (this script)
  3. hf.mp4        - comp/index.html rendered by HyperFrames with base.mp4 as its muted video layer; the
                     composition places every graphic itself, scanning the safe area for the spot nearest its
                     preferred position that keeps a margin clear of every head box in its time window
  4. preview.mp4 / final.mp4 - hf.mp4 video + base.mp4 audio (preview is scaled to 720x1280)

Usage: python3 edit.py <work142/proxy.mp4|work142/master1080.mp4> <transcript.json> <sfx_dir> <out_dir> [--final]
         [--no-render | --graphics-only | --graphics-only --comp-only]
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
SRC = "6984"
SRCS = {SRC: PROXY}

# ---------------------------------------------------------------- EDL
# IMG_6984 (48.2s, lav mic). Boundaries set on the 10ms energy envelope (dips / silences), words from medium + large-v3
# (work142/lv3.json; large-v3 runs ~0.2s early here).
#   2.19- 6.50  "Orang kata kalau tak kenal maka tak cinta. Kalau dah kenal,"   (6.50-7.30 "hmm" + pause CUT)
#   7.30- 8.80  "berkali-kali repeat order."                ("Apa tu?" 9.04-9.50 CUT: unclear, medium p=0.10)
#   9.80-12.02  "Spray je dekat mana? Dekat atas bumbung ke?"  (she tilts the camera to the roof lining)
#  12.68-14.12  "Dekat sofa ke?"   ("Haa" before it CUT; 14.2-16.8 "Allah. Spray dekat sofa ke? Haa" CUT: repeat)
#  16.82-18.10  "Dah wangi dah."   (18.9-21.9 "Dah bau macam bau keluar daripada car wash. Haa" CUT: weaker repeat)
#  21.92-25.54  "Kan? Dua spray saja tadi dah bau macam baru keluar daripada car wash." ("baru keluar": both models
#               hear "bau keluar/kelak" = her northern "baru keluaq")
#  25.88-26.52  "Yang ni"   (pause 26.52-27.30 CUT)
#  27.30-35.39  "sangat-sangat berguna kalau anak makan, tumpah ayam goreng ke apa. Kalau ada bau, bau ikan, kalau
#               bau kepam, bau kasut."  (one shot, split at 29.04 for the labels; "anak makan": medium "anak hampir
#               makan", large-v3 "anak apa makan", preview re-transcription "anak nak makan"; "tumpah": large-v3
#               "tumpuh", medium "tu hampir"; "Kalau" x2: medium / large-v3 / re-transcription "Kau" (once "ke") = fast "kalau";
#               "kepam": all "kepamis")       (35.4-36.77 "bau... apa tu" + pause CUT: unclear, "bau/so" filler)
#  36.77-42.08  "Kusyen ni masam-masam peluh kan? Ha, ni untuk kita kurangkan bau tu, apa, boleh spray ni."
#               ("peluh": large-v3; medium "perlu"; "apa" filler before "boleh" kept: no clean gap)
#   0.40- 2.17  "Nak cuba satu dulu pun boleh."  (her opener, used as the soft CTA before the end card)
#  45.60-47.90  end card picture, MUTED (she holds the bottle up; the veil hides the lips)
#  CUT: 42.1-48.2 "In sya Allah... ter.. ter.. Wangi (dah reta / nak kita) ambil tu je laju-laju sebelum harga promo
#       ni tamat" ("wangi" runs into the next words without a gap; price / urgency)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    dict(name="hook", a="same", v=[(2.19, 6.50, 1, 1.0), (7.30, 8.80, 1, 1.06)]),
    dict(name="q", a="same", v=[(9.80, 12.02, 1, 1.0), (12.68, 14.12, 1, 1.06)]),
    dict(name="wangi", a="same", v=[(16.82, 18.10, 1, 1.0)]),
    dict(name="dua", a="same", v=[(21.92, 25.54, 1, 1.06)]),
    dict(name="guna", a="same", v=[(25.88, 26.52, 1, 1.0), (27.30, 29.04, 1, 1.06)]),
    dict(name="bau", a="same", v=[(29.04, 35.39, 1, 1.06)]),      # continues the same shot (no jump)
    dict(name="kusyen", a="same", v=[(36.77, 42.08, 1, 1.06)]),
    dict(name="cuba", a="same", v=[(0.40, 2.17, 1, 1.0)]),
    dict(name="cta", a=None, v=[(45.60, 47.90, 1, 1.0)]),
]

# hand-checked words (source times): medium timings snapped to the energy envelope, spelling from medium + large-v3
WORDS = [
    ("Orang", 2.20, 2.64), ("kata", 2.66, 3.16), ("kalau", 3.20, 3.56), ("tak", 3.58, 3.82), ("kenal,", 3.84, 4.28),
    ("maka", 4.30, 4.62), ("tak", 4.64, 4.82), ("cinta.", 4.84, 5.36),
    ("Kalau", 5.46, 5.74), ("dah", 5.76, 5.94), ("kenal,", 5.96, 6.46),
    ("berkali-kali", 7.32, 8.10), ("repeat", 8.12, 8.44), ("order.", 8.46, 8.76),
    ("Spray", 9.84, 10.24), ("je", 10.24, 10.36), ("dekat", 10.36, 10.60), ("mana?", 10.60, 10.86),
    ("Dekat", 10.90, 11.14), ("atas", 11.14, 11.38), ("bumbung", 11.38, 11.84), ("ke?", 11.85, 12.00),
    ("Dekat", 12.77, 13.28), ("sofa", 13.30, 13.80), ("ke?", 13.84, 14.10),
    ("Dah", 16.84, 17.08), ("wangi", 17.10, 17.62), ("dah.", 17.66, 18.06),
    ("Kan?", 21.94, 22.30), ("Dua", 22.32, 22.80), ("spray", 22.86, 23.12), ("saja", 23.12, 23.40),
    ("tadi", 23.40, 23.62), ("dah", 23.62, 24.00), ("bau", 24.00, 24.20), ("macam", 24.20, 24.42),
    ("baru", 24.42, 24.72), ("keluar", 24.72, 24.88), ("daripada", 24.88, 25.10), ("car", 25.10, 25.30),
    ("wash.", 25.30, 25.46),
    ("Yang", 25.90, 26.12), ("ni", 26.12, 26.50), ("sangat-sangat", 27.34, 27.96), ("berguna", 27.98, 28.40),
    ("kalau", 28.43, 28.62), ("anak", 28.62, 29.02),
    ("makan,", 29.10, 29.90), ("tumpah", 29.92, 30.45), ("ayam", 30.46, 30.66), ("goreng", 30.66, 31.13),
    ("ke", 31.18, 31.34), ("apa.", 31.46, 31.67), ("Kalau", 31.74, 31.88),
    ("ada", 31.88, 32.18), ("bau,", 32.18, 32.68), ("bau", 32.70, 33.00), ("ikan,", 33.00, 33.54), ("kalau", 33.58, 33.76),
    ("bau", 33.78, 34.02), ("kepam,", 34.04, 34.58), ("bau", 34.60, 34.80),
    ("kasut.", 34.82, 35.38),
    ("Kusyen", 36.80, 37.20), ("ni", 37.20, 37.38),
    ("masam-masam", 37.40, 37.88), ("peluh", 37.95, 38.15), ("kan?", 38.16, 38.34),
    ("Ha,", 38.70, 38.98), ("ni", 38.98, 39.10), ("untuk", 39.10, 39.36), ("kita", 39.36, 39.70),
    ("kurangkan", 39.70, 40.60), ("bau", 40.60, 40.82), ("tu,", 40.86, 41.08), ("apa,", 41.12, 41.30),
    ("boleh", 41.56, 41.72), ("spray", 41.72, 41.90), ("ni.", 41.90, 42.04),
    ("Nak", 0.48, 0.74), ("cuba", 0.74, 1.06), ("satu", 1.06, 1.34), ("dulu", 1.34, 1.60), ("pun", 1.60, 1.86),
    ("boleh.", 1.86, 2.16),
]
BREAK_BEFORE = {4.30, 7.32, 23.62, 24.88, 28.43, 29.92, 31.74, 33.58, 37.40, 39.70, 41.12}  # forced chunk starts
KEYWORDS = {"CINTA", "REPEAT", "ORDER", "SPRAY", "SOFA", "WANGI", "DUA", "CAR", "WASH", "BERGUNA", "KASUT", "KUSYEN",
            "KURANGKAN", "CUBA"}

# ---------------------------------------------------------------- heads (face avoidance)
# Head boxes (her white hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheets
# (work142 hg1.jpg / hg2.jpg, every 1s, 0.1 grid), fractions of the frame (x0, y0, x1, y1) at source times, padded HP.
# She sits at the left: head x 0-0.63, crown y 0.20-0.47, veil bottom y 0.53-0.66 (11-12s she leans down; 11.5 added from a 0.5s check).
_RAW = [
    (0, (0.08, 0.27, 0.56, 0.54)), (1, (0.04, 0.28, 0.52, 0.55)), (2, (0.06, 0.28, 0.52, 0.55)),
    (3, (0.02, 0.29, 0.50, 0.56)), (4, (0.00, 0.28, 0.50, 0.57)), (5, (0.02, 0.26, 0.54, 0.55)),
    (6, (0.02, 0.27, 0.50, 0.55)), (7, (0.00, 0.32, 0.46, 0.58)), (8, (0.00, 0.28, 0.48, 0.58)),
    (9, (0.02, 0.24, 0.50, 0.56)), (10, (0.00, 0.30, 0.42, 0.60)), (11, (0.06, 0.43, 0.50, 0.65)), (11.5, (0.10, 0.47, 0.52, 0.66)),
    (12, (0.08, 0.42, 0.50, 0.64)), (13, (0.00, 0.28, 0.44, 0.56)), (14, (0.02, 0.26, 0.44, 0.55)),
    (15, (0.08, 0.24, 0.50, 0.54)), (16, (0.12, 0.21, 0.62, 0.54)), (17, (0.18, 0.20, 0.63, 0.53)),
    (18, (0.08, 0.26, 0.54, 0.56)), (19, (0.00, 0.37, 0.58, 0.68)), (20, (0.06, 0.26, 0.48, 0.56)),
    (21, (0.04, 0.33, 0.42, 0.60)), (22, (0.04, 0.28, 0.44, 0.57)), (23, (0.08, 0.28, 0.50, 0.56)),
    (24, (0.17, 0.37, 0.60, 0.62)), (25, (0.06, 0.36, 0.52, 0.62)), (26, (0.17, 0.33, 0.58, 0.60)),
    (27, (0.15, 0.32, 0.58, 0.60)), (28, (0.08, 0.39, 0.54, 0.62)), (29, (0.02, 0.35, 0.46, 0.60)),
    (30, (0.04, 0.35, 0.48, 0.60)), (31, (0.02, 0.35, 0.46, 0.60)), (32, (0.00, 0.33, 0.38, 0.62)),
    (33, (0.02, 0.28, 0.38, 0.58)), (34, (0.04, 0.28, 0.46, 0.58)), (35, (0.02, 0.29, 0.42, 0.60)),
    (36, (0.02, 0.29, 0.42, 0.60)), (37, (0.02, 0.30, 0.42, 0.60)), (38, (0.04, 0.27, 0.46, 0.60)),
    (39, (0.04, 0.27, 0.42, 0.58)), (40, (0.00, 0.25, 0.38, 0.56)), (41, (0.02, 0.23, 0.42, 0.55)),
    (42, (0.04, 0.26, 0.42, 0.56)), (43, (0.06, 0.21, 0.48, 0.53)), (44, (0.06, 0.22, 0.44, 0.54)),
    (45, (0.02, 0.22, 0.42, 0.54)), (46, (0.04, 0.23, 0.42, 0.55)), (47, (0.04, 0.23, 0.44, 0.55)),
    (48, (0.04, 0.23, 0.44, 0.55)),
]
HP = 0.03
HEADS = [(SRC, float(t), (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.6          # samples are 1s apart: every window also takes the neighbouring samples
# preferred centres (px): letters sit in the top band above her head, pills low, captions lower
TOP_Y, LOW_Y, CAP_Y = 300, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.70, 0.08   # music.wav gain alone (end card) / under the voice
# rose ribbon progress line along the top safe edge (px): above her head at all times
RULE_BOX = (SAFE_L, SAFE_T + 2, CW - SAFE_R, SAFE_T + 10)


# ---------------------------------------------------------------- timeline
def build_timeline():
    vclips, aclips, t = [], [], 0.0
    src_map = []
    for b in BLOCKS:
        b["t0"] = t
        dur = 0.0
        for v in b["v"]:
            s, e, sp, z = v[:4]
            d = (e - s) / sp
            vclips.append(dict(s=s, e=e, sp=sp, z=z, t=t + dur, d=d, block=b["name"], src=v[4] if len(v) > 4 else SRC))
            dur += d
        al = [v[:2] for v in b["v"]] if b["a"] == "same" else b["a"]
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
        for src, st, (x0, y0, x1, y1) in HEADS:
            # never borrow a sample across the clip's own range (neighbouring clips can be other moments / sources)
            if src == c["src"] and max(s0 - HEAD_PAD, c["s"] - 0.02) <= st <= min(s1 + HEAD_PAD, c["e"] + 0.02):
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
        end = min(end, BT["cta"]["t0"] - 0.08)   # speech ends at the end-card cut; clear of the CTA slot
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].rstrip(",") if j + 1 == len(ch) else x["w"], s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for j, x in enumerate(ch)]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), love-letter stationery, her words or the generic product name:
      - hook: envelope "ORANG KATA / Tak kenal, maka tak cinta" (flap opens, heart seal pops on "cinta")
      - "Kalau dah kenal, berkali-kali repeat order": postage stamp, postmark stamped on "repeat order"
      - "Spray je dekat mana? ... bumbung ke? ... sofa ke?": pill "SPRAY | pewangi kereta", hearts on "bumbung", "sofa"
      - "Dah wangi dah": heart burst
      - "Dua spray saja tadi ... car wash": pill "DUA SPRAY | bau macam car wash!" (two hearts count in)
      - "sangat-sangat berguna": envelope "SANGAT-SANGAT / Berguna!"
      - smells: lined note "ADA BAU?" with ayam goreng, ikan, kepam, kasut, kusyen peluh written in on her words
      - "ni untuk kita kurangkan bau tu": envelope "NI UNTUK KITA / Kurangkan bau tu"
      - "Nak cuba satu dulu pun boleh" + end: envelope "SPRAY PEWANGI KERETA / Tak kenal maka tak cinta" + rose
        "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small heart bursts (top corners, face-aware)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, max(0.0, t0 - 0.03), vol))

    def mark(t, n, sound="shine", vol=0.10):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.04, vol))

    # hook envelope (top band, above her head)
    lab("env", 0.0, tl(5.40), kick="ORANG KATA", main="Tak kenal, maka tak cinta", hit=tl(4.84),
        px=CW / 2 - 40, py=TOP_Y, sound="whoosh", vol=0.12)
    sfx += [("pop", 0.34, 0.16), ("ding", tl(4.86), 0.12), ("shine", tl(4.90), 0.08)]
    # postage stamp: "Kalau dah kenal, berkali-kali repeat order" (postmark on "repeat order")
    lab("stamp", tl(5.42), bend("hook") - 0.03, kick="KALAU DAH KENAL", main="Berkali-kali repeat order",
        hit=tl(8.12), px=CW / 2, py=TOP_Y, sound="pop", vol=0.22)
    sfx += [("tick", tl(7.34), 0.10), ("pow", tl(8.12), 0.10), ("ding", tl(8.46), 0.10)]
    # product pill (top band): hearts on "spray", "bumbung", "sofa"
    q0 = BT["q"]["t0"]
    lab("pill", q0 + 0.02, bend("q") - 0.04, icon="spray", kick="SPRAY", main="pewangi kereta",
        puffs=[tl(9.86), tl(11.40), tl(13.32)], px=CW / 2, py=TOP_Y, sound="pop", vol=0.18)
    sfx += [("psst", tl(9.88), 0.12), ("tick", tl(11.42), 0.10), ("tick", tl(13.34), 0.10)]
    # "Dah wangi dah": heart burst
    mark(BT["wangi"]["t0"] + 0.04, "01", sound="ding", vol=0.12)
    sfx += [("shine", BT["wangi"]["t0"] + 0.30, 0.08)]
    # "Dua spray saja tadi ... car wash" pill (bottom band): two hearts count in on "Dua", "spray"; bubbles on "car wash"
    lab("pill", tl(22.30), bend("dua") - 0.04, icon="hearts", kick="DUA SPRAY", main="bau macam car wash!",
        puffs=[tl(22.34), tl(22.88), tl(25.12)], px=CW / 2, py=LOW_Y, sound="pop", vol=0.18)
    sfx += [("psst", tl(22.90), 0.12), ("pop", tl(22.36), 0.10), ("pop", tl(25.14), 0.10)]
    # "Yang ni sangat-sangat berguna": envelope (top band)
    g0 = BT["guna"]["t0"]
    lab("env", g0 + 0.02, bend("guna") - 0.03, kick="SANGAT-SANGAT", main="Berguna!", hit=tl(27.98),
        px=CW / 2 + 60, py=TOP_Y, sound="whoosh", vol=0.12)
    sfx += [("pop", g0 + 0.36, 0.14), ("ding", tl(28.00), 0.12)]
    mark(g0 + 0.02, "02", sound="shine", vol=0.08)
    # lined note: the smells she lists, each written in on her word
    lab("note", tl(30.30), tl(38.36) + 0.10, kick="ADA BAU?",
        items=[["ayam goreng", tl(30.46)], ["ikan", tl(33.00)], ["kepam", tl(34.04)], ["kasut", tl(34.82)],
               ["kusyen peluh", tl(36.80)]],
        px=CW / 2, py=TOP_Y, sound="pop", vol=0.18)
    sfx += [("tick", tl(30.48), 0.10), ("tick", tl(33.02), 0.10), ("tick", tl(34.06), 0.10),
            ("tick", tl(34.84), 0.10), ("tick", tl(36.82), 0.10)]
    # "ni untuk kita kurangkan bau tu, boleh spray ni": envelope (top band)
    lab("env", tl(38.98) - 0.04, bend("kusyen") - 0.03, kick="NI UNTUK KITA", main="Kurangkan bau tu",
        hit=tl(39.72), px=CW / 2 - 40, py=TOP_Y, sound="whoosh", vol=0.12)
    sfx += [("pop", tl(39.30), 0.14), ("ding", tl(39.74), 0.10), ("psst", tl(41.74), 0.12)]
    # end card: envelope panel over "Nak cuba satu dulu pun boleh", CTA button on the muted end shot
    p0 = BT["cuba"]["t0"] + 0.10
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.04
    end = dict(t0=c0, t1=TOTAL, pt0=p0, main="Tak kenal maka tak cinta", head="SPRAY PEWANGI KERETA", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pheads=heads_for(p0, TOTAL),
               pulse=c0 + 0.55, pulse2=c0 + 1.15)
    sfx += [("whoosh", p0 - 0.04, 0.12), ("ding", p0 + 0.45, 0.10),
            ("pop", c0 + 0.02, 0.30), ("shine", c0 + 0.5, 0.10), ("ding", c0 + 0.57, 0.14)]
    return labels, marks, end, sfx


def box_off(box):
    """Time ranges where a fixed edge decoration (px box) would come within 44px of a head box: it fades out there."""
    x0, y0, x1, y1 = box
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


def ruler_off():
    return box_off(RULE_BOX)


# envelope corners (comp corners(): 58px squares at the four corners of the safe frame, TL, TR, BR, BL)
_CT, _CB = SAFE_T + 24, CH - SAFE_B - 60
CORNERS = [(SAFE_L + 2, _CT, SAFE_L + 60, _CT + 58), (CW - SAFE_R - 60, _CT, CW - SAFE_R - 2, _CT + 58),
           (CW - SAFE_R - 60, _CB, CW - SAFE_R - 2, _CB + 58), (SAFE_L + 2, _CB, SAFE_L + 60, _CB + 58)]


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
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{c['s']}", "-to", f"{c['e']}", "-i", SRCS[c["src"]], "-an",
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
                captions=caption_chunks(words), labels=labels, marks=marks, end=end, ruler_off=ruler_off(), corner_off=[box_off(b) for b in CORNERS],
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
    if "--comp-only" in sys.argv:              # --comp-only: refresh comp/data.js (layout checks), no render
        sys.exit(0)
    render_hyperframes()
