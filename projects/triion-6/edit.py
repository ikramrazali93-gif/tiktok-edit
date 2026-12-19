"""Edit for the car-care odour spray ("spray pewangi kereta"), Triion folder video 5, "road trip" look.
Angle: MACAM TAK MASUK AKAL, BAU MACAM CAR WASH. Single source IMG_6981 (work139: master1080.mp4 / proxy.mp4), she sits
in the open car door with the bottle:
  "Macam tak masuk akal hampa, bau macam baru keluar daripada car wash. Padahal kita spray sekali dua je kat sofa macam
   tu. Dah bau wangi dalam kereta, semerbak dah hampa. Dah segar, elok duduk dalam kereta pun rasa tenang. Boleh jalan
   jauh kan. Tu, guna hat ni saja."  ->  [safety claims CUT: "selamat, dia water based", "sangat-sangat sesuai untuk
   kita, baby ke apa, duduk dalam kereta kan", and the unclear sign-off]  ->  end card over her thumbs-up (muted, 0.8x).
The graphics layer is a HyperFrames (HTML + GSAP) composition in a road-trip language: cream "map paper" cards with
retro sunset stripes on an orange offset, navy ink, map pins and dashed road lines, all at the edges:
a route card "MACAM TAK MASUK AKAL / Bau macam car wash!" (a dashed route draws itself, the pin drops on "car wash"),
a spray pill "Spray sekali, dua je" (mist puffs + 1/2 counter) -> "SPRAY | pewangi kereta", a sunset card "BAU WANGI /
Wangi!" -> "Semerbak!" (the sun rises on "semerbak"), a two-state pill "Dah segar" -> "Rasa tenang", a mini-map card "BOLEH / jalan
jauh" (a little car drives the winding road to the pin on "jauh"), a pin pill "Guna hat ni saja!", map-pin drops on
cuts, a left-edge road progress strip with a little car, and an end card ("SPRAY PEWANGI KERETA" + orange
"TEKAN BEG KUNING 🛒").
Righteous 400 + Hanken Grotesk 700/800/900 (OFL, bundled); sunset orange + navy, amber, coral, cream.
Every word on screen is hers or the generic product name; no label promises the smell is gone for good.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(her white hijab + face veil + glasses); no price / promo / stock / urgency lines; generic product name only;
NO safety / health claims; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of IMG_6981, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, pin marks, end card + head boxes for each (this script)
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
# IMG_6981 (28.8s, lav mic). Kept: 0.50-19.00 (pauses + filler trimmed); end card picture 26.80-28.40 muted.
#   0.50- 4.44  HOOK "Macam tak masuk akal hampa, bau macam baru keluar daripada car wash." (2.10-2.54 breath trimmed;
#               "keluar": medium "kulap", large-v3 "kulak" = northern "keluaq"; "daripada": source runs "pada", medium on the
#               preview "keluar daripada"; "akal" is her northern "akai")
#   4.50- 7.56  "Padahal kita spray sekali dua je kat sofa macam tu." ("kat": medium x2, large-v3 "dekat") (5.9-7.9 camera on the back seat, she sprays)
#   8.02-10.66  "Dah bau wangi dalam kereta, semerbak dah hampa." ("bau wangi": source runs "berwangi", preview "bawangi")
#  10.70-14.34  "Dah segar, elok duduk dalam kereta pun rasa tenang." ("duduk dalam": medium; large-v3 "dekat")
#  14.70-16.55  "Boleh jalan jauh kan."  (16.55-17.32 "aa ni dia" filler tail CUT)
#  17.64-19.00  "Tu, guna hat ni saja." ("saja" = s 18.75 + voiced 18.82-18.97; "selamat" starts 19.02)
#  19.00-26.80  CUT: "Selamat, dia water based (sikit?). Sangat-sangat sesuai lah untuk kita, baby ke apa. Kalau duduk
#               dalam kereta kan." (safety claims) + "Tu hampa (great/gerak?) terima kasih" (unclear, models disagree)
#  26.80-28.40  her thumbs-up next to the bottle, MUTED (the veil hides the lips), 0.8x, music only
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Macam tak masuk akal hampa," | "bau macam baru keluar dari car wash."
    dict(name="hook", a="same", v=[(0.50, 2.10, 1, 1.0), (2.54, 4.44, 1, 1.0)]),
    # "Padahal kita spray sekali dua je dekat sofa macam tu."
    dict(name="spray", a="same", v=[(4.50, 5.68, 1, 1.0), (5.68, 7.56, 1, 1.04)]),
    # "Dah bau wangi dalam kereta, semerbak dah hampa."
    dict(name="wangi", a="same", v=[(8.02, 10.66, 1, 1.05)]),
    # "Dah segar," | "elok duduk dalam kereta pun rasa tenang."
    dict(name="segar", a="same", v=[(10.70, 11.62, 1, 1.0), (11.62, 14.34, 1, 1.08)]),
    # "Boleh jalan jauh kan."  ("aa ni dia" filler tail 16.55-17.32 cut)
    dict(name="jauh", a="same", v=[(14.70, 16.55, 1, 1.0)]),
    # "Tu, guna hat ni saja."
    dict(name="hatni", a="same", v=[(17.64, 19.00, 1, 1.04)]),
    # end card: her thumbs-up with the bottle, 0.8x, music only
    dict(name="cta", a=None, v=[(26.80, 28.40, 0.8, 1.0)]),
]

# hand-checked words (source times) from the energy envelope + medium + large-v3 (work139/lv3.txt)
WORDS = [
    ("Macam", 0.52, 0.72), ("tak", 0.74, 0.90), ("masuk", 0.92, 1.20), ("akal", 1.30, 1.66), ("hampa,", 1.70, 2.06),
    ("Bau", 2.58, 2.72), ("macam", 2.72, 2.98), ("baru", 3.02, 3.30), ("keluar", 3.30, 3.62), ("daripada", 3.62, 3.84),
    ("car", 3.86, 4.06), ("wash.", 4.06, 4.40),
    ("Padahal", 4.54, 4.86), ("kita", 4.90, 5.16), ("spray", 5.36, 5.60), ("sekali", 5.76, 6.06), ("dua", 6.08, 6.26),
    ("je", 6.26, 6.42), ("kat", 6.44, 6.62), ("sofa", 6.66, 6.98), ("macam", 7.02, 7.36), ("tu.", 7.38, 7.54),
    ("Dah", 8.04, 8.18), ("bau", 8.18, 8.40), ("wangi", 8.40, 9.02), ("dalam", 9.04, 9.20), ("kereta,", 9.20, 9.38),
    ("semerbak", 9.46, 10.12), ("dah", 10.14, 10.36), ("hampa.", 10.36, 10.62),
    ("Dah", 10.72, 11.00), ("segar,", 11.14, 11.54), ("elok", 11.74, 12.12), ("duduk", 12.14, 12.56),
    ("dalam", 12.58, 12.68), ("kereta", 12.68, 12.96), ("pun", 13.02, 13.12), ("rasa", 13.20, 13.46),
    ("tenang.", 13.50, 14.30),
    ("Boleh", 14.74, 14.92), ("jalan", 14.94, 15.32), ("jauh", 15.36, 15.72), ("kan.", 15.74, 16.30),
    ("Tu,", 17.68, 17.86), ("guna", 17.88, 18.20), ("hat", 18.22, 18.40), ("ni", 18.42, 18.74), ("saja.", 18.80, 18.98),
]
BREAK_BEFORE = {2.58, 3.62, 5.76, 6.44, 9.46, 11.74, 13.02}   # forced caption chunk starts (source times)
KEYWORDS = {"CAR", "WASH", "SPRAY", "WANGI", "SEMERBAK", "SEGAR", "TENANG", "JAUH"}

# ---------------------------------------------------------------- heads (face avoidance)
# Head boxes (her white hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheets
# (work139 headgrid1/2/3.jpg every 0.5s), fractions of the frame (x0, y0, x1, y1) at source times, padded HP.
# 6.2-7.6: the camera is on the back seat (only the back of her hijab, face out of frame right);
# 27.2-27.8: her thumbs-up hand top-left (kept clear too).
_RAW = [
    (0.50, (0.40, 0.15, 0.95, 0.60)), (0.75, (0.58, 0.14, 1.00, 0.58)), (1.25, (0.55, 0.22, 1.00, 0.60)),
    (1.75, (0.35, 0.26, 0.98, 0.62)), (2.25, (0.40, 0.21, 1.00, 0.60)), (2.75, (0.45, 0.21, 1.00, 0.60)),
    (3.25, (0.40, 0.24, 0.98, 0.62)), (3.75, (0.48, 0.22, 1.00, 0.62)), (4.25, (0.52, 0.25, 1.00, 0.62)),
    (4.75, (0.52, 0.23, 1.00, 0.62)), (5.25, (0.58, 0.24, 1.00, 0.62)), (5.75, (0.70, 0.18, 1.00, 0.58)),
    (6.10, (0.78, 0.15, 1.00, 0.50)), (6.75, (0.62, 0.28, 1.00, 0.62)), (7.25, (0.62, 0.28, 1.00, 0.62)),
    (7.75, (0.62, 0.25, 1.00, 0.62)),
    (8.25, (0.40, 0.15, 1.00, 0.56)), (8.75, (0.40, 0.20, 0.98, 0.60)), (9.25, (0.38, 0.22, 1.00, 0.60)),
    (9.75, (0.36, 0.22, 0.98, 0.60)), (10.25, (0.36, 0.22, 0.95, 0.62)), (10.75, (0.40, 0.20, 0.98, 0.60)),
    (11.25, (0.43, 0.22, 0.98, 0.62)), (11.75, (0.45, 0.24, 1.00, 0.62)), (12.25, (0.48, 0.25, 0.92, 0.55)),
    (12.75, (0.50, 0.27, 0.92, 0.56)), (13.25, (0.48, 0.28, 0.90, 0.56)), (13.75, (0.38, 0.28, 0.82, 0.58)),
    (14.25, (0.38, 0.27, 0.84, 0.58)), (14.75, (0.42, 0.25, 0.92, 0.58)), (15.25, (0.45, 0.25, 0.95, 0.58)),
    (15.75, (0.52, 0.25, 1.00, 0.58)), (16.25, (0.52, 0.22, 0.98, 0.60)), (16.75, (0.45, 0.16, 1.00, 0.60)),
    (17.25, (0.45, 0.13, 1.00, 0.60)), (17.75, (0.50, 0.11, 1.00, 0.58)), (18.25, (0.48, 0.11, 1.00, 0.58)),
    (18.75, (0.50, 0.11, 1.00, 0.58)), (19.10, (0.50, 0.11, 1.00, 0.58)),
    (26.75, (0.52, 0.17, 1.00, 0.58)), (27.25, (0.52, 0.16, 1.00, 0.58)), (27.25, (0.00, 0.03, 0.20, 0.24)),
    (27.75, (0.52, 0.18, 1.00, 0.58)), (27.75, (0.00, 0.04, 0.32, 0.30)), (28.25, (0.50, 0.20, 1.00, 0.58)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.5          # samples are 0.5s apart: look a little further either side
# preferred centres (px): cards in the top-left corner (she sits right), pills low, captions lower
TOP_Y, LOW_Y, CAP_Y = 270, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under the voice
# road progress strip on the left edge (px): hidden whenever a head box comes within MARGIN of it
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
    """Few, compact labels (user rule), road-trip language, her words or the generic product name:
      - hook: route card "MACAM TAK MASUK AKAL / Bau macam car wash!" (top-left, she sits right); a dashed route draws
        itself while she talks, the map pin drops on "car wash"
      - "spray sekali dua je dekat sofa": spray pill "Spray sekali, dua je" (mist puff + 1/2 counter on "sekali", "dua")
        -> "SPRAY | pewangi kereta" on "sofa"
      - "Dah bau wangi ... semerbak": sunset card "BAU WANGI / Wangi!" -> "Semerbak!", the sun rises on "semerbak"
      - "Dah segar ... rasa tenang": two-state pill, breeze "Dah segar" -> steering wheel "Rasa tenang"
      - "Boleh jalan jauh": mini-map card "BOLEH / jalan jauh", a little car drives the winding road to the pin
      - "Tu, guna hat ni saja": pin pill "Guna hat ni saja!"
      - end card: "SPRAY PEWANGI KERETA" + orange "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small map-pin drops (top corners, face-aware)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK route card (top-left): route draws, pin drops on "car wash"
    lab("route", max(0.0, tl(0.52) - 0.04), bend("hook") + 0.02, kick="MACAM TAK<br>MASUK AKAL", main="Bau macam<br>car wash!",
        main_at=tl(2.58) - 0.04, pin=tl(3.86) - 0.02, px=SAFE_L + 120, py=TOP_Y + 40, sound="pop", vol=0.22)
    sfx += [("tick", tl(0.92), 0.10), ("tick", tl(1.30), 0.10), ("whoosh", tl(2.56), 0.10), ("pow", tl(3.86), 0.16),
            ("ding", tl(4.08), 0.12)]
    # spray pill (bottom band): puffs on "sekali", "dua"; product name on "sofa"
    lab("spray", tl(4.54) - 0.06, bend("spray") - 0.04, main1="Spray sekali, dua je", kick2="SPRAY",
        main2="pewangi kereta", puffs=[tl(5.78), tl(6.10)], swap=tl(6.66) - 0.04, py=LOW_Y, sound="whoosh", vol=0.14)
    sfx += [("psst", tl(5.78), 0.12), ("tick", tl(5.80), 0.12), ("psst", tl(6.10), 0.12), ("tick", tl(6.12), 0.12),
            ("whoosh", tl(6.62), 0.14), ("pop", tl(6.68), 0.16)]
    mark(BT["wangi"]["t0"], "02")
    # sunset card (top-left): the sun rises on "semerbak"
    lab("sunset", tl(8.04) - 0.05, bend("wangi") - 0.05, kick="BAU WANGI", main0="Wangi!", main="Semerbak!", hit=tl(9.46) - 0.02,
        px=SAFE_L + 130, py=TOP_Y + 40, sound="pop", vol=0.22)
    sfx += [("ding", tl(9.48), 0.16)]
    # two-state pill (bottom band): breeze -> steering wheel
    lab("list", tl(10.72) - 0.06, bend("segar") - 0.04, py=LOW_Y, sound="whoosh", vol=0.14,
        rows=[dict(txt="Dah segar", icon="breeze", at=tl(10.72) - 0.06),
              dict(txt="Rasa tenang", icon="wheel", at=tl(13.20) - 0.04)])
    sfx += [("tick", tl(11.16), 0.14), ("pop", tl(13.20), 0.16)]
    mark(BT["jauh"]["t0"], "03")
    # mini-map card (top-left): the little car drives to the pin on "jalan jauh"
    lab("trip", tl(14.74) - 0.05, bend("jauh") - 0.05, kick="BOLEH", main="jalan jauh", drive=tl(14.94),
        arrive=tl(15.72), px=SAFE_L + 150, py=TOP_Y + 40, sound="pop", vol=0.22)
    sfx += [("whoosh", tl(14.94), 0.10), ("beep", tl(15.74), 0.10), ("pow", tl(15.76), 0.10)]
    # pin pill (bottom band) on "guna hat ni saja"
    lab("pin", tl(17.68) - 0.06, bend("hatni") - 0.03, main="Guna hat ni saja!", hit=tl(18.80), py=LOW_Y,
        sound="pop", vol=0.18)
    sfx += [("pow", tl(18.80), 0.12)]
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.06
    end = dict(t0=c0, t1=TOTAL, main="Bau macam car wash", head="SPRAY PEWANGI KERETA", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.55, pulse2=c0 + 1.15)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("beep", c0 + 0.5, 0.10), ("ding", c0 + 0.57, 0.14)]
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
