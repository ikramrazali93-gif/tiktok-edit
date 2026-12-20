#!/usr/bin/env python3
"""Edit for the car odour spray ("spray pewangi kereta"), triion series video 9 ("Standby satu dalam kereta, balik
kampung"), "highway road signs" look. Single take IMG_6985 (inside the car), lines re-ordered with L-cuts (her face
veil hides her mouth, so the picture runs on continuously while the voice skips the fillers):
"Standby je satu dalam kereta. Dah senang tu nak balik kampung, | nak kemas-kemas kereta kan. | Tak payah fikir-fikir
dah ni. | Tak payah dah nak pergi car wash. | Spray ni dah bau wangi semerbak, dah hilang, dah bau kepam-kepam, bau apa
peluh-peluh melekat dekat cushion, | InsyaAllah. | Dah sangat-sangat berguna kan? Standby satu dalam kereta okey?"
The graphics layer is a HyperFrames (HTML + GSAP) composition: captions are green expressway guide signs (white
retro-reflective border, corner bolts, white Overpass type, amber marker box on the spoken word, white dashed lane
line as the timer); the hook is two bigger gantry signs that drop in, with a route shield "1" thumped on "satu" and a
kampung pictogram + exit arrow drawn on "kampung"; compact road-sign labels at the edges only: a destination guide
sign "BALIK KAMPUNG / KEMAS KERETA" with arrows (top-left), a round prohibition sign over a car-wash pictogram with
the plate "TAK PAYAH / CAR WASH" (top-left), supplementary plates on top of two caption signs ("SPRAY PEWANGI KERETA"
with a generic bottle, "BAU KEPAM" struck through on "kepam"), green check plates on "hilang" / "berguna", route
shield "1" on the last "satu"; a kampung skyline (rumah kampung on stilts + coconut trees) silhouette stands at the
left end of an asphalt-road progress line (white dashed lane, a little car drives along it) under the clean centre;
a yellow chevron board swings in at the left edge on the jump cut; end card = green sign "SPRAY PEWANGI KERETA"
with a kampung skyline on top + amber "TEKAN BEG KUNING 🛒" sign. Overpass 700/800/900 + Big Shoulders Display
800/900 (OFL, bundled); sign green, white, amber, asphalt.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; no safety / health claims; generic product name
only (no brand); few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of <work>/master1080.mp4 = proxy.mp4 timeline):
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, marks, end card + her head boxes for each (this script)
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
# Source = IMG_6985 (31.3s). Cut points from 10/20 ms voice-band energy (dips = stop closures / gaps) + Whisper medium
# (full clip and the re-cut audio) + one large-v3 pass on the full clip and on the re-cut hook.
#    0.00- 1.77  CUT camera pointing at the back seat + "Hmm"
#    1.77- 3.47  "Tak payah fikir-fikir dah ni."       (voice moved after "kemas-kemas kereta kan.", picture 9.08-10.85)
#    3.52- 7.67  ⭐ HOOK "Standby je satu dalam kereta. Dah senang tu nak balik kampung,"  ("tu": large-v3 x2, medium no)
#    7.67- 7.87  CUT "kau" (filler; medium "kau", large-v3 "ke")
#    7.87- 9.28  "nak kemas-kemas kereta kan."
#    9.28-10.42  CUT "Ha ni" (picture kept under "Tak payah fikir-fikir")
#   10.42-12.32  "Tak payah dah nak pergi car wash."
#   12.32-12.93  CUT "ke apa kau" (filler)
#   12.93-20.95  "Spray ni dah bau wangi semerbak, dah hilang, dah bau kepam-kepam, bau apa peluh-peluh melekat dekat cushion,"
#   20.95-21.42  CUT "ke apa kau" (filler)
#   21.42-22.08  "InsyaAllah."                          (picture 22.26-22.92 = the cut "Hmm": the one visible jump cut)
#   22.08-22.92  CUT "Hmm"
#   22.92-26.90  "Dah sangat-sangat berguna kan? Standby satu dalam kereta okey?"
#   26.90-28.90  silent tail under the end card (bottle held up to the camera); "Kita/Kena dah satu mami-mami" CUT
#                (unclear: medium "Kita dah satu mami-mami", large-v3 "Kena dah satu mami-mami")
#   28.90-31.34  CUT (she turns away)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    dict(name="hook", a=[(3.52, 7.67)], v=[(3.52, 7.67, 1, 1.0)]),
    dict(name="kemas", a=[(7.87, 9.28)], v=[(7.67, 9.08, 1, 1.0)]),
    dict(name="fikir", a=[(1.77, 3.47)], v=[(9.08, 10.78, 1, 1.0)]),
    dict(name="carwash", a=[(10.42, 12.32)], v=[(10.78, 12.68, 1, 1.0)]),
    dict(name="wangi", a=[(12.93, 20.95)], v=[(12.68, 20.70, 1, 1.0)]),
    dict(name="insya", a=[(21.42, 22.08)], v=[(22.26, 22.92, 1, 1.0)]),
    dict(name="berguna", a="same", v=[(22.92, 25.50, 1, 1.0)]),
    dict(name="standby", a="same", v=[(25.50, 26.90, 1, 1.0)]),
    dict(name="cta", a=None, v=[(26.90, 28.90, 1, 1.0)]),
]


# hand-checked words (source times): energy dips/peaks of the 10 ms voice band + both Whisper word times
WORDS = [
    ("Standby", 3.56, 3.98), ("je", 4.00, 4.11), ("satu", 4.12, 4.38), ("dalam", 4.40, 4.65), ("kereta.", 4.67, 5.17),
    ("Dah", 5.19, 5.38), ("senang", 5.40, 5.95), ("tu", 5.98, 6.22), ("nak", 6.28, 6.53), ("balik", 6.55, 6.98),
    ("kampung,", 7.00, 7.64),
    ("nak", 7.88, 8.00), ("kemas-kemas", 8.02, 8.52), ("kereta", 8.54, 9.05), ("kan.", 9.07, 9.26),
    ("Tak", 1.78, 2.07), ("payah", 2.10, 2.44), ("fikir-fikir", 2.47, 3.01), ("dah", 3.03, 3.18), ("ni.", 3.20, 3.44),
    ("Tak", 10.44, 10.62), ("payah", 10.64, 11.02), ("dah", 11.04, 11.25), ("nak", 11.27, 11.42), ("pergi", 11.44, 11.85),
    ("car", 11.87, 12.06), ("wash.", 12.08, 12.30),
    ("Spray", 12.97, 13.24), ("ni", 13.27, 13.48), ("dah", 13.51, 13.79), ("bau", 13.82, 14.00), ("wangi", 14.03, 14.53),
    ("semerbak,", 14.56, 15.40), ("dah", 15.43, 15.70), ("hilang,", 15.86, 16.38),
    ("dah", 16.42, 16.74), ("bau", 16.76, 17.04), ("kepam-kepam,", 17.08, 18.34),
    ("bau", 18.46, 18.98), ("apa", 19.02, 19.24), ("peluh-peluh", 19.27, 19.84), ("melekat", 19.87, 20.37),
    ("dekat", 20.40, 20.56), ("cushion,", 20.58, 20.93),
    ("InsyaAllah.", 21.45, 22.05),
    ("Dah", 22.96, 23.66), ("sangat-sangat", 23.70, 24.42), ("berguna", 24.72, 25.22), ("kan?", 25.24, 25.42),
    ("Standby", 25.58, 25.90), ("satu", 25.92, 26.13), ("dalam", 26.15, 26.28), ("kereta", 26.30, 26.62), ("okey?", 26.64, 26.88),
]
HOOK_SPLIT = {5.19}        # second hook sign starts at "Dah"
HOOK_BR = {4.40, 6.28}     # "Standby je satu | dalam kereta." / "Dah senang tu | nak balik kampung,"
BREAK_BEFORE = {11.27, 14.56, 16.42, 18.46, 20.40}
                           # "Tak payah dah | nak pergi car wash." / "Spray ni dah bau wangi | semerbak, dah hilang, |
                           # dah bau kepam-kepam, | bau apa peluh-peluh melekat | dekat cushion, InsyaAllah."
SKIP_CHUNKS = set()
KEYWORDS = {"STANDBY", "KAMPUNG", "CAR", "WASH", "WANGI", "SEMERBAK", "BERGUNA"}
# marks on the caption signs: route shield "1" on "satu", kampung pictogram + exit arrow on "kampung", green check
# plates on "hilang" / "berguna"
STAMPS = {4.12: "shield", 7.00: "exit", 15.86: "ok", 24.72: "ok", 25.92: "shield"}
# supplementary plates on top of a caption sign (key = src time of the chunk's first word)
TABS = {12.97: dict(text="SPRAY PEWANGI KERETA", icon="bottle"), 16.42: dict(text="BAU KEPAM", strike=17.08)}

# ---------------------------------------------------------------- her head (face avoidance)
# Head box (hijab crown to below the face veil, incl. glasses) read once from 0.4s gridded 216x384 proxy strips
# (work dir hg/s0-s3.jpg, 180x320 zoom of 9.0-12.9 in hg/z1.jpg), fractions of the frame (x0, y0, x1, y1), padded
# HP. She sits on the right for the hook with the bottle up on the left; 10.2-13.3 the bottle is in front of her
# veil (head centre-right); 15.7-17.3 her head touches the top edge; 28.4-29.0 the bottle is held up to the lens.
_RAW = [
    (3.5, (0.33, 0.18, 0.97, 0.64)), (3.9, (0.30, 0.16, 0.97, 0.62)), (4.3, (0.28, 0.05, 0.88, 0.56)),
    (4.7, (0.50, 0.08, 1.00, 0.56)), (5.1, (0.52, 0.18, 1.00, 0.64)), (5.5, (0.52, 0.18, 1.00, 0.64)),
    (5.9, (0.48, 0.14, 0.97, 0.62)), (6.3, (0.48, 0.12, 0.97, 0.60)), (6.7, (0.48, 0.14, 1.00, 0.62)),
    (7.1, (0.48, 0.12, 1.00, 0.60)), (7.5, (0.48, 0.12, 0.97, 0.62)), (7.9, (0.48, 0.12, 0.97, 0.62)),
    (8.3, (0.48, 0.10, 1.00, 0.58)), (8.7, (0.48, 0.08, 1.00, 0.56)), (9.1, (0.50, 0.08, 0.97, 0.58)),
    (9.5, (0.52, 0.10, 0.97, 0.60)), (9.9, (0.48, 0.10, 0.95, 0.60)), (10.2, (0.40, 0.12, 0.92, 0.60)),
    (10.5, (0.38, 0.12, 0.90, 0.58)), (10.8, (0.36, 0.12, 0.88, 0.58)), (11.2, (0.32, 0.10, 0.85, 0.56)),
    (11.6, (0.33, 0.08, 0.86, 0.55)), (12.0, (0.32, 0.10, 0.85, 0.56)), (12.4, (0.30, 0.12, 0.86, 0.56)),
    (12.9, (0.30, 0.12, 0.86, 0.56)), (13.3, (0.30, 0.12, 0.86, 0.56)), (13.7, (0.24, 0.08, 0.78, 0.52)),
    (14.1, (0.24, 0.08, 0.78, 0.52)), (14.5, (0.28, 0.06, 0.82, 0.52)), (14.9, (0.30, 0.05, 0.86, 0.50)),
    (15.3, (0.30, 0.03, 0.86, 0.48)), (15.7, (0.22, 0.00, 0.78, 0.44)), (16.1, (0.22, 0.00, 0.76, 0.42)),
    (16.5, (0.12, 0.00, 0.76, 0.42)), (16.9, (0.12, 0.00, 0.76, 0.44)), (17.3, (0.12, 0.00, 0.76, 0.44)),
    (17.7, (0.08, 0.03, 0.72, 0.50)), (18.1, (0.08, 0.03, 0.72, 0.50)), (18.5, (0.12, 0.05, 0.76, 0.52)),
    (18.9, (0.12, 0.05, 0.74, 0.50)), (19.3, (0.18, 0.05, 0.76, 0.50)), (19.7, (0.18, 0.05, 0.76, 0.50)),
    (20.1, (0.18, 0.05, 0.76, 0.50)), (20.5, (0.22, 0.05, 0.82, 0.50)), (20.9, (0.22, 0.03, 0.82, 0.50)),
    (22.0, (0.28, 0.03, 0.86, 0.52)), (22.5, (0.30, 0.00, 0.86, 0.48)), (22.9, (0.33, 0.00, 0.86, 0.44)),
    (23.3, (0.28, 0.00, 0.86, 0.44)), (23.7, (0.33, 0.00, 0.86, 0.44)), (24.1, (0.33, 0.00, 0.86, 0.44)),
    (24.5, (0.33, 0.00, 0.86, 0.44)), (24.9, (0.28, 0.00, 0.86, 0.44)), (25.3, (0.28, 0.00, 0.86, 0.44)),
    (25.6, (0.22, 0.00, 0.82, 0.47)), (26.0, (0.18, 0.03, 0.77, 0.50)), (26.4, (0.18, 0.03, 0.77, 0.50)),
    (26.8, (0.18, 0.08, 0.77, 0.57)), (27.2, (0.22, 0.08, 0.82, 0.57)), (27.6, (0.28, 0.10, 0.82, 0.57)),
    (28.0, (0.28, 0.08, 0.82, 0.57)), (28.4, (0.00, 0.06, 0.78, 0.57)), (28.7, (0.00, 0.03, 0.80, 0.55)),
    (29.0, (0.00, 0.00, 0.72, 0.47)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4s apart: look a little further either side
# preferred centres (px): road-sign labels in the top band, captions / end card low
TOP_Y, LOW_Y, CAP_Y = 300, 1410, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.60, 0.09   # music.wav gain alone / under her voice (she talks almost throughout)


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
    HOOK_T = bend("hook") - 0.02          # the hook block (timeline) is two bigger gantry signs
    chunks, cur = [], []
    for w in words:
        hook = bool(cur) and cur[0]["s"] < HOOK_T and w["s"] < HOOK_T and w["src"] not in HOOK_SPLIT
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and not hook and (len(cur) >= 6 or chars > 32 or w.get("src") in BREAK_BEFORE or w["s"] >= HOOK_T > cur[0]["s"]
                                 or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1
              and ch[0]["src"] not in SKIP_CHUNKS]   # every spoken line is captioned; the end card follows
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        hook = ch[0]["s"] < HOOK_T
        t0 = 0.05 if i == 0 else (out[-1]["t1"] if hook else ch[0]["s"])   # the first hook sign is up before her first word
        end = ch[-1]["e"] + (0.55 if last else 0.22)
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])   # the end card takes the band
        stamp = None
        for x in ch:
            if x["src"] in STAMPS:
                stamp = dict(kind=STAMPS[x["src"]], at=x["s"] - 0.03)
        tab = None
        if ch[0]["src"] in TABS:
            T = TABS[ch[0]["src"]]
            tab = dict(text=T["text"], icon=T.get("icon"), at=t0 + 0.12,
                       strike=(tl(T["strike"]) - 0.02) if T.get("strike") else None)
        out.append(dict(t0=t0, t1=end, y=CAP_Y, hook=hook, heads=heads_for(t0, end), stamp=stamp, tab=tab,
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"], br=x["src"] in HOOK_BR,
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact road-sign labels at the edges (user rule), her words or the generic product name only:
      - hook: two bigger gantry signs (captions.hook); route shield "1" thumps on with "satu", kampung pictogram +
        exit arrow drawn on "kampung"
      - "Tak payah fikir-fikir dah ni": destination guide sign "BALIK KAMPUNG" (exit arrow) / "KEMAS KERETA" (ahead
        arrow), top-left (her head sits right, the bottle centre)
      - "Tak payah dah nak pergi car wash": round prohibition sign (red ring + slash over a car-wash pictogram) with
        the plate "TAK PAYAH / CAR WASH", top-left; the slash draws on "car wash"
      - supplementary plates on the caption signs: "SPRAY PEWANGI KERETA" (generic bottle) on "Spray ni dah bau
        wangi", "BAU KEPAM" struck through on "kepam"; green check plates on "hilang" / "berguna"; shield "1" on the
        last "satu" (captions[].stamp / .tab)
      - kampung skyline silhouette (rumah kampung + coconut trees) at the left end of the road progress line
      - end card: green sign "SPRAY PEWANGI KERETA" with a kampung skyline + amber "TEKAN BEG KUNING 🛒" sign
    Nothing is drawn in the centre KEEP_OUT box; a yellow chevron board swings in at the left edge on the jump cut."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.12, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def mark(t, sound="whoosh", vol=0.06):
        marks.append(dict(t=t, heads=heads_for(t, t + 0.9)))
        sfx.append((sound, t - 0.02, vol))

    # hook signs drop in; shield thump on "satu", exit arrow on "kampung", second sign flips in on "Dah"
    sfx += [("whoosh", 0.0, 0.09), ("pop", 0.10, 0.12), ("stamp", tl(4.12) - 0.03, 0.26),
            ("pop", tl(5.19) - 0.06, 0.10), ("tick", tl(7.00) - 0.02, 0.20), ("ding", tl(7.10), 0.06)]
    # destination guide sign (top-left) while "Tak payah fikir-fikir dah ni" plays over the bottle-up picture
    g0 = BT["fikir"]["t0"] + 0.05
    lab("guide", g0, bend("fikir") - 0.04, rows=[dict(arrow="exit", text=["BALIK", "KAMPUNG"]),
                                                 dict(arrow="up", text=["KEMAS", "KERETA"])],
        tab="KELUAR", row_at=[g0 + 0.30, g0 + 0.62])
    sfx += [("tick", g0 + 0.28, 0.12), ("tick", g0 + 0.60, 0.12)]
    # prohibition sign "TAK PAYAH CAR WASH"
    n0 = BT["carwash"]["t0"] + 0.06
    lab("noentry", n0, bend("carwash") + 0.30, lines=["TAK PAYAH", "CAR WASH"], slash_at=tl(11.87) - 0.02)
    sfx += [("stamp", tl(11.87) - 0.04, 0.22)]
    # caption plates / stamps
    for src, kind in STAMPS.items():
        if kind == "ok":
            sfx += [("stamp", tl(src) - 0.03, 0.20), ("ding", tl(src) + 0.08, 0.07)]
        elif kind == "shield" and src > 20:
            sfx += [("stamp", tl(src) - 0.03, 0.22)]
    for src, T in TABS.items():
        sfx += [("pop", tl(src) + 0.10, 0.10)]
        if T.get("strike"):
            sfx += [("tick", tl(T["strike"]) - 0.03, 0.18)]
    # kampung skyline silhouette at the left end of the road (fixed, after the hook)
    k0 = bend("hook") + 0.1
    lab("kampung", k0, BT["cta"]["t0"] - 0.1, sound=None)
    # yellow chevron board on the jump cut
    mark(BT["insya"]["t0"])
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.04
    end = dict(t0=c0, t1=TOTAL, kicker="SPRAY PEWANGI KERETA", cta="TEKAN BEG KUNING 🛒",
               heads=heads_for(c0, TOTAL), pulse=c0 + 0.70, pulse2=c0 + 1.35)
    sfx += [("whoosh", e0 - 0.06, 0.12), ("stamp", c0 + 0.28, 0.18), ("ding", c0 + 0.42, 0.14)]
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
                       keep_out=KEEP_OUT, turns=[dict(t=m["t"] + 0.15) for m in marks],
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    if "--no-render" in sys.argv:
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
