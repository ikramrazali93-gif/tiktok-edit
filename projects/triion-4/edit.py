#!/usr/bin/env python3
"""Edit for the car odour spray ("spray pewangi kereta"), triion series video 4 ("Ramai dah pesan: spray kat sofa,
cushion"), "car dashboard HUD" look. Single take IMG_6980 (inside the car, watermelon cushion on her lap):
"Ramai dah repeat order tau ni. Spray dekat sofa, cushion kereta ni. | Bau kereta ter-refresh, tak ada lagi bau
kepam. | Spray kat bantal macam ni, | dah wangi-wangi. Senang je, simpan kat tepi ni, kat dalam kereta. Sangat-sangat
berguna. Anak makan, bau busuk, | bau sampah ke, apa-apa, | spray je, | dah bau fresh. Tak adalah malu kalau orang
naik kereta kita kan."
The graphics layer is a HyperFrames (HTML + GSAP) composition: dark smoked-glass HUD captions with neon-cyan corner
brackets, a cyan readout bar behind the spoken word and a scan-line timer along the bottom edge; the hook line is a
bigger HUD display (Orbitron, two lines) with a mini speedometer whose needle revs to the red line on "repeat order",
scanned on and off by a cyan beam; compact dashboard instruments in the top-left gutter beside her head: a "SPRAY KAT"
mode panel (SOFA / CUSHION LEDs light as she says them), a round "FRESH" gauge (needle sweeps on "refresh"), a "WANGI"
level meter (bars step up on "wangi-wangi"), a product readout card ("SENANG SIMPAN" chip, generic spray bottle,
"Spray pewangi kereta"), a "SANGAT BERGUNA" status dial with a check, and an amber warning-light cluster ("ANAK MAKAN",
"BAU BUSUK", "BAU SAMPAH") that a cyan scan switches off on "spray je" before "DAH BAU FRESH" lights; a scan beam runs
down the left edge strip on the jump cuts; a slow speed tape scrolls in the bottom-left edge strip; a thin odometer
progress line just under the clean centre with a glowing chevron; end card = kicker chip "SPRAY PEWANGI KERETA" + an
engine-start style "TEKAN BEG KUNING 🛒" button. Orbitron 700/900 + Chakra Petch 600/700 (OFL, bundled); smoked
black glass, neon cyan, ice white, amber only for the warning lights.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; no safety / health claims; generic product name
only (no brand); few compact labels; no full-screen wipes (scan beams stay in the edge strips / inside a label).

Pipeline (all times in BLOCKS are source times of <work>/master1080.mp4 = proxy.mp4 timeline):
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, scans, end card + her head boxes for each (this script)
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
# Source = IMG_6980 (31.4s). Cut points from 10/20 ms voice-band energy + pitch tracks; words from Whisper medium +
# large-v3 (full clip) aligned to the voiced runs.
#    1.58- 3.90  ⭐ HOOK "Ramai dah repeat order tau ni."   (voice starts 1.66; quiet 3.80-4.26)
#    3.90- 4.18  CUT pause
#    4.18- 6.88  "Spray dekat sofa, cushion kereta ni."   (6.88 = dip after the drawn "ni"; 30 ms fade)
#    6.88- 7.44  CUT "Haa," (filler; 7.44 = dip before "bau")
#    7.44-10.44  "Bau kereta ter-refresh, tak ada lagi bau kepam."   (10.44 = quiet 10.40-10.56; "kepam(is)" unclear)
#   10.44-11.92  CUT "tu. Tu dia," (filler; quiet 11.78-11.98 before the "s" of spray)
#   11.92-13.94  "Spray kat bantal macam ni,"   (13.94 = dip between the drawn "ni" and "haa")
#   13.94-14.72  CUT "haa, kan" (filler; quiet 14.62-14.94)
#   14.72-21.54  "dah wangi-wangi. Senang je, simpan kat tepi ni, kat dalam kereta. Sangat-sangat berguna. Anak makan,
#                 bau busuk,"   (21.54 = quiet 21.48-21.62)
#   21.54-22.92  CUT "luk-luk dalam kereta ke," (unclear word: Whisper medium + large-v3 "luk-luk"; quiet 22.92)
#   22.92-24.48  "bau sampah ke, apa-apa,"   (24.48 = quiet 24.48-24.62)
#   24.48-26.12  CUT "jadi sarang lipas ke, ba…" (unclear tail + long pause; quiet 25.88-26.14)
#   26.12-26.74  "spray je,"   (26.74 = dip after "je")
#   26.74-27.31  CUT "haa" (filler)
#   27.31-30.70  "dah bau fresh. Tak adalah malu kalau orang naik kereta kita kan."
#   30.70-31.40  silent tail at 0.4x under the end card
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    dict(name="hook", a="same", v=[(1.58, 3.90, 1, 1.0)]),
    dict(name="sofa", a="same", v=[(4.18, 6.88, 1, 1.0)]),
    dict(name="refresh", a="same", v=[(7.44, 10.44, 1, 1.0)]),
    dict(name="bantal", a="same", v=[(11.92, 13.94, 1, 1.0)]),
    dict(name="wangi", a="same", v=[(14.72, 21.54, 1, 1.0)]),
    dict(name="sampah", a="same", v=[(22.92, 24.48, 1, 1.0)]),
    dict(name="sprayje", a="same", v=[(26.12, 26.74, 1, 1.0)]),
    dict(name="fresh", a="same", v=[(27.31, 30.70, 1, 1.0)]),
    dict(name="cta", a=None, v=[(30.70, 31.40, 0.4, 1.0)]),
]


# hand-checked words (source times): voiced runs of the 10 ms voice-band energy + both Whisper word times
WORDS = [
    ("Ramai", 1.66, 2.08), ("dah", 2.10, 2.30), ("repeat", 2.34, 2.64), ("order", 2.72, 3.12), ("tau", 3.14, 3.40),
    ("ni.", 3.46, 3.78),
    ("Spray", 4.26, 4.62), ("dekat", 4.62, 4.84), ("sofa,", 4.86, 5.42), ("cushion", 5.52, 5.98), ("kereta", 6.04, 6.44),
    ("ni.", 6.50, 6.86),
    ("Bau", 7.46, 7.62), ("kereta", 7.63, 7.98), ("ter-refresh,", 8.06, 8.90), ("tak", 9.02, 9.16), ("ada", 9.16, 9.34),
    ("lagi", 9.36, 9.50), ("bau", 9.50, 9.76), ("kepam.", 9.80, 10.40),
    ("Spray", 11.98, 12.22), ("kat", 12.24, 12.38), ("bantal", 12.42, 12.76), ("macam", 12.80, 13.12), ("ni,", 13.16, 13.90),
    ("dah", 14.98, 15.18), ("wangi-wangi.", 15.18, 16.15),
    ("Senang", 16.20, 16.48), ("je,", 16.50, 16.66), ("simpan", 16.70, 17.08), ("kat", 17.10, 17.30), ("tepi", 17.32, 17.60),
    ("ni,", 17.62, 17.74), ("kat", 17.74, 17.86), ("dalam", 17.86, 18.02), ("kereta.", 18.02, 18.42),
    ("Sangat-sangat", 18.48, 19.22), ("berguna.", 19.26, 19.84),
    ("Anak", 20.19, 20.44), ("makan,", 20.46, 20.76), ("bau", 20.78, 21.06), ("busuk,", 21.08, 21.50),
    ("bau", 22.96, 23.10), ("sampah", 23.10, 23.46), ("ke,", 23.56, 23.74), ("apa-apa,", 23.82, 24.32),
    ("spray", 26.16, 26.50), ("je,", 26.52, 26.70),
    ("dah", 27.33, 27.50), ("bau", 27.52, 27.70), ("fresh.", 27.86, 28.38),
    ("Tak", 28.62, 28.72), ("adalah", 28.72, 28.98), ("malu", 29.00, 29.26), ("kalau", 29.28, 29.46), ("orang", 29.46, 29.64),
    ("naik", 29.64, 29.82), ("kereta", 29.84, 30.04), ("kita", 30.06, 30.28), ("kan.", 30.30, 30.56),
]
HOOK_END = 4.20        # the hook line "Ramai dah | repeat order tau ni." is one two-line HUD display
HOOK_BR = {2.34}       # line break before "repeat"
BREAK_BEFORE = {5.52, 9.02, 14.98, 22.96, 26.16, 29.28, 29.84}
                       # "Spray dekat sofa, | cushion kereta ni." / "Bau kereta ter-refresh, | tak ada lagi bau kepam." /
                       # "…macam ni, | dah wangi-wangi." / "Anak makan, bau busuk, | bau sampah ke, apa-apa, |
                       # spray je, dah bau fresh." / "Tak adalah malu | kalau orang naik | kereta kita kan."
SKIP_CHUNKS = set()
KEYWORDS = {"REPEAT", "ORDER", "SOFA", "CUSHION", "TER-REFRESH", "WANGI-WANGI", "BERGUNA", "BUSUK", "SAMPAH", "FRESH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head box (hijab crown to below the face veil, incl. glasses) read once from 0.4s gridded 216x384 proxy strips
# (work dir t4/hg/s0-s2.jpg), fractions of the frame (x0, y0, x1, y1), padded HP. She sits close to the camera on the
# right, so the box is big; 18.4-23.2 is the door-pocket close-up (no head), 26.5-27.3 the back-seat spray shot (head
# off the right edge).
_RAW = [
    (1.6, (0.56, 0.00, 1.00, 0.48)), (2.0, (0.48, 0.00, 1.00, 0.48)), (2.4, (0.48, 0.00, 1.00, 0.50)),
    (2.8, (0.52, 0.04, 0.98, 0.50)), (3.2, (0.52, 0.03, 0.98, 0.50)), (3.6, (0.50, 0.03, 0.98, 0.50)),
    (3.9, (0.55, 0.05, 1.00, 0.50)), (4.2, (0.58, 0.00, 1.00, 0.48)), (4.6, (0.62, 0.00, 1.00, 0.46)),
    (5.0, (0.68, 0.00, 1.00, 0.46)), (5.4, (0.70, 0.04, 1.00, 0.50)), (5.8, (0.72, 0.04, 1.00, 0.50)),
    (6.2, (0.72, 0.04, 1.00, 0.50)), (6.5, (0.56, 0.00, 1.00, 0.48)), (6.9, (0.54, 0.00, 1.00, 0.50)),
    (7.4, (0.53, 0.02, 1.00, 0.50)), (7.8, (0.54, 0.09, 1.00, 0.52)), (8.2, (0.58, 0.12, 1.00, 0.52)),
    (8.6, (0.64, 0.14, 1.00, 0.54)), (9.0, (0.66, 0.14, 1.00, 0.54)), (9.4, (0.70, 0.15, 1.00, 0.54)),
    (9.8, (0.68, 0.14, 1.00, 0.54)), (10.2, (0.63, 0.16, 1.00, 0.55)), (10.4, (0.58, 0.16, 1.00, 0.55)),
    (11.9, (0.32, 0.08, 0.80, 0.50)), (12.3, (0.40, 0.07, 0.86, 0.50)), (12.7, (0.46, 0.09, 0.92, 0.50)),
    (13.1, (0.50, 0.11, 0.96, 0.52)), (13.5, (0.50, 0.11, 0.96, 0.52)), (13.9, (0.53, 0.11, 1.00, 0.52)),
    (14.4, (0.53, 0.11, 1.00, 0.52)), (14.8, (0.53, 0.21, 1.00, 0.58)), (15.2, (0.56, 0.21, 1.00, 0.58)),
    (15.6, (0.55, 0.21, 1.00, 0.58)), (16.0, (0.53, 0.20, 1.00, 0.58)), (16.4, (0.46, 0.17, 0.96, 0.56)),
    (16.8, (0.43, 0.14, 0.94, 0.54)), (17.2, (0.38, 0.09, 0.90, 0.50)), (17.6, (0.36, 0.07, 0.96, 0.52)),
    (18.0, (0.38, 0.00, 0.96, 0.48)),
    (23.6, (0.40, 0.11, 0.90, 0.50)), (24.0, (0.48, 0.14, 0.88, 0.50)), (24.4, (0.52, 0.14, 0.90, 0.50)),
    (26.1, (0.78, 0.18, 1.00, 0.50)), (26.5, (0.88, 0.25, 1.00, 0.60)),
    (27.7, (0.78, 0.00, 1.00, 0.50)), (28.1, (0.53, 0.00, 1.00, 0.58)), (28.5, (0.58, 0.00, 1.00, 0.58)),
    (28.9, (0.50, 0.04, 1.00, 0.58)), (29.3, (0.48, 0.07, 0.97, 0.60)), (29.7, (0.43, 0.09, 0.92, 0.62)),
    (30.1, (0.40, 0.11, 0.90, 0.62)), (30.5, (0.38, 0.12, 0.92, 0.62)), (30.9, (0.32, 0.12, 0.86, 0.62)),
    (31.3, (0.30, 0.13, 0.86, 0.62)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4s apart: look a little further either side
# preferred centres (px): instruments in the top-left gutter beside her head, captions / end card low
TOP_Y, LOW_Y, CAP_Y = 300, 1410, 1446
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
    chunks, cur = [], []
    for w in words:
        hook = bool(cur) and cur[0]["src"] < HOOK_END and w["src"] < HOOK_END   # the hook sign is one chunk
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and not hook and (len(cur) >= 6 or chars > 32 or w.get("src") in BREAK_BEFORE or w["src"] >= HOOK_END > cur[0]["src"]
                                 or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1
              and ch[0]["src"] not in SKIP_CHUNKS]   # every spoken line is captioned; the CTA line is the end card
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        hook = ch[0]["src"] < HOOK_END
        t0 = 0.05 if hook else ch[0]["s"]                # the hook sign is up before her first word
        end = ch[-1]["e"] + (0.55 if last else 0.22)
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])   # the CTA line is "captioned" by the end card in the same band
        out.append(dict(t0=t0, t1=end, y=CAP_Y, hook=hook, heads=heads_for(t0, end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"], br=x["src"] in HOOK_BR,
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact dashboard instruments (user rule), her words or the generic product name only:
      - hook: the first caption is a two-line HUD display with a mini speedometer (captions.hook), needle revs to the
        red line on "repeat order"
      - "Spray dekat sofa, cushion kereta ni": mode panel "SPRAY KAT" (top-left), SOFA / CUSHION LEDs light as spoken
      - "Bau kereta refresh": round gauge "FRESH" (top-left), the arc sweeps up on "refresh"
      - "dah wangi-wangi": level meter "WANGI" (top-left), bars step up through "wangi-wangi"
      - "Senang je, simpan kat tepi ni": product readout card "SENANG SIMPAN" chip, generic bottle, "Spray pewangi kereta"
      - "Sangat-sangat berguna": status dial "SANGAT / BERGUNA" (top-left), check on "berguna"
      - "Anak makan, bau busuk, … bau sampah ke": amber warning lights light one by one; a cyan scan switches them off
        on "spray je" and "DAH BAU FRESH" lights on "fresh"
      - end card: kicker chip "SPRAY PEWANGI KERETA" + engine-start "TEKAN BEG KUNING 🛒" button (bottom band)
    Nothing is drawn in the centre KEEP_OUT box; each jump cut gets a scan beam down the left edge strip."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="blip", vol=0.14, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def mark(t, sound="scan", vol=0.06):
        marks.append(dict(t=t, heads=heads_for(t, t + 0.7)))
        sfx.append((sound, t - 0.01, vol))

    # hook display: power-on blip as the beam scans it on, rev ticks while the speedo needle climbs
    sfx += [("blip", 0.04, 0.14), ("count", tl(2.34) - 0.10, 0.09)]
    # "Spray dekat sofa, cushion kereta ni." mode panel
    m0 = tl(4.26) - 0.06
    lab("modes", m0, bend("sofa") - 0.06, head="SPRAY KAT",
        items=[dict(t="SOFA", at=tl(4.86) - 0.03), dict(t="CUSHION", at=tl(5.52) - 0.03)])
    sfx += [("tick", tl(4.86) - 0.04, 0.22), ("tick", tl(5.52) - 0.04, 0.22)]
    # "Bau kereta refresh," FRESH gauge
    g0 = tl(7.63) - 0.06
    lab("gauge", g0, bend("refresh") - 0.06, kicker="BAU KERETA", main="FRESH", sweep_at=tl(8.24) - 0.04, d=226)
    sfx += [("scan", tl(8.24) - 0.06, 0.07), ("ding", tl(8.66), 0.08)]
    # "dah wangi-wangi." WANGI level meter
    w0 = tl(14.98) - 0.06
    lab("meter", w0, tl(16.20) - 0.10, title="WANGI", n=6, fill_at=tl(15.18) - 0.02, fill_to=tl(16.00))
    sfx += [("count", tl(15.18) - 0.06, 0.07)]
    # "Senang je, simpan kat tepi ni, kat dalam kereta." product readout card
    p0 = tl(16.20) - 0.06
    lab("tag", p0, tl(18.40) - 0.06, chip="SENANG SIMPAN", main="Spray", sub=["pewangi", "kereta"], chip_at=tl(16.70) - 0.02,
        sound="scan", vol=0.07)
    sfx += [("tick", tl(16.70) - 0.03, 0.22)]
    # "Sangat-sangat berguna." status dial, check on "berguna"
    s0 = tl(18.48) - 0.06
    lab("status", s0, tl(20.19) - 0.14, kicker="STATUS", lines=["SANGAT", "BERGUNA"], check_at=tl(19.26) - 0.02, d=210)
    sfx += [("tick", tl(19.26) - 0.03, 0.24), ("ding", tl(19.26) + 0.04, 0.08)]
    # warning lights: "anak makan", "bau busuk", "bau sampah" -> off on "spray je" -> "DAH BAU FRESH" on "fresh"
    a0 = tl(20.19) - 0.06
    lab("warn", a0, tl(28.38) + 0.40, sound="warn", vol=0.10,
        items=[dict(t="ANAK MAKAN", ic="food", at=a0 + 0.02), dict(t="BAU BUSUK", ic="stink", at=tl(20.78) - 0.04),
               dict(t="BAU SAMPAH", ic="trash", at=tl(22.96) - 0.04)],
        off_at=tl(26.16) - 0.04, ok="DAH BAU FRESH", ok_at=tl(27.86) - 0.04)
    sfx += [("warn", tl(20.78) - 0.06, 0.09), ("warn", tl(22.96) - 0.06, 0.09), ("scan", tl(26.16) - 0.08, 0.08),
            ("ding", tl(27.86), 0.12)]
    # scan beams on the jump cuts (left edge strip only)
    for name in ("refresh", "bantal", "sampah", "sprayje"):
        mark(BT[name]["t0"])
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.04
    end = dict(t0=c0, t1=TOTAL, kicker="SPRAY PEWANGI KERETA", cta="TEKAN BEG KUNING 🛒",
               heads=heads_for(c0, TOTAL), pulse=c0 + 0.62, pulse2=c0 + 1.2)
    sfx += [("whoosh", e0 - 0.06, 0.12), ("blip", c0 + 0.02, 0.18), ("ding", c0 + 0.3, 0.14)]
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
