#!/usr/bin/env python3
"""Edit for the car odour spray ("spray pewangi kereta"), triion series video 7 ("Wajib ada satu dalam kereta"),
"glovebox essentials kit" look. Single take IMG_6983 (inside the car); the promo opener 0-13.7s is cut:
"Ya Allah, yang ni saya memang wajib dah, kena ada satu dalam kereta. | Letak je dekat dalam kereta ni. | Nak makan
apa-apa kat dalam kereta, | Kita ambik terus spray je. Spray dekat sofa macam tu. [spray] Dah wangi, spray kat atas ni
pun boleh. | Dah wangi."
The graphics layer is a HyperFrames (HTML + GSAP) composition: captions are manila luggage tags (khaki card, punched
eyelet with a red string loop, dark-brown ink, red marker box behind the spoken word, red stitched timer line); the
hook is two bigger luggage tags with a red rubber stamp "WAJIB" thumped on as she says "wajib"; compact kit labels
at the edges only: a hanging product tag ("LETAK DALAM KERETA" stamp, generic bottle, "Spray pewangi kereta", a
checklist row "MAKAN APA-APA?" ticked on "makan"), a narrow vertical tag "AMBIL TERUS SPRAY JE!" in the top-right
gutter, a "SPRAY DEKAT SOFA" tag with a seat icon and tick; red check stamps on "wangi" / "boleh" inside the captions;
a tiny 3-box kit checklist in the bottom-left edge strip ticks at the key beats; mini tags swing down the left edge
strip on the jump cuts; a khaki webbing strap with red stitching and a buckle is the progress line under the clean
centre; end card = kicker tag "SPRAY PEWANGI KERETA" + red "TEKAN BEG KUNING 🛒" button. Alfa Slab One + Work Sans
700/800/900 (OFL, bundled); manila / khaki / olive, signal red, dark-brown ink.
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
# Source = IMG_6983 (33.5s; voice ends 32.2, the last 1.3s is silent). Cut points from 20 ms voice-band energy +
# voicing (autocorrelation) + hiss tracks; words from Whisper medium (full clip) + large-v3 (13.5-32s) on those runs.
#    0.00-13.74  CUT promo opener ("Promo ni bila-bila masa je boleh tamat… harga… grab sekarang tahu") - price/urgency
#   13.74-16.96  ⭐ HOOK "Ya Allah, yang ni saya memang wajib dah, kena ada satu dalam kereta."   (voice 13.82-16.90;
#                "dah": medium x2, large-v3 "wajiblah")
#   16.96-18.97  "Letak je dekat dalam kereta ni."   (quiet 16.90-17.20 kept: she reaches down to the cup holder)
#   18.97-21.20  "Nak makan apa-apa kat dalam kereta,"   (cup-holder close-up; 21.20 = end of "kereta")
#   21.20-21.50  CUT breath + blurry camera swing
#   21.50-23.48  "Kita ambik terus spray je."
#   23.48-26.24  "Spray dekat sofa macam tu."   (she sprays the back seat)
#   26.24-27.12  silent spray b-roll (natural "psst" of the trigger)
#   27.12-28.68  "Dah wangi,"
#   28.68-30.06  "spray kat atas ni pun boleh."   (30.06 = quiet 30.02-30.14)
#   30.06-30.83  CUT "Okay," (filler)
#   30.83-32.22  "Dah wangi."   (thumbs up; voice ends 32.20)
#   32.22-33.50  silent tail at 0.75x under the end card (bottle held up)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    dict(name="hook", a="same", v=[(13.74, 16.96, 1, 1.0)]),
    dict(name="letak", a="same", v=[(16.96, 18.97, 1, 1.0)]),
    dict(name="makan", a="same", v=[(18.97, 21.20, 1, 1.0)]),
    dict(name="sprayje", a="same", v=[(21.50, 23.48, 1, 1.0)]),
    dict(name="sofa", a="same", v=[(23.48, 26.24, 1, 1.0)]),
    dict(name="psst", a="same", v=[(26.24, 27.12, 1, 1.0)]),
    dict(name="wangi", a="same", v=[(27.12, 28.68, 1, 1.0)]),
    dict(name="atas", a="same", v=[(28.68, 30.06, 1, 1.0)]),
    dict(name="wangi2", a="same", v=[(30.83, 32.22, 1, 1.0)]),
    dict(name="cta", a=None, v=[(32.22, 33.50, 0.75, 1.0)]),
]


# hand-checked words (source times): voiced runs of the 20 ms voicing track + both Whisper word times
WORDS = [
    ("Ya", 13.82, 14.08), ("Allah,", 14.10, 14.46), ("yang", 14.48, 14.66), ("ni", 14.68, 14.82), ("saya", 14.86, 15.04),
    ("memang", 15.06, 15.32), ("wajib", 15.34, 15.64), ("dah,", 15.66, 15.78),
    ("kena", 15.80, 15.96), ("ada", 15.98, 16.12), ("satu", 16.14, 16.32), ("dalam", 16.34, 16.52), ("kereta.", 16.54, 16.90),
    ("Letak", 17.22, 17.76), ("je", 17.78, 17.94), ("dekat", 17.96, 18.14), ("dalam", 18.16, 18.34), ("kereta", 18.36, 18.68),
    ("ni.", 18.70, 18.94),
    ("Nak", 19.00, 19.32), ("makan", 19.36, 19.90), ("apa-apa", 19.94, 20.46), ("kat", 20.48, 20.64), ("dalam", 20.66, 20.80),
    ("kereta,", 20.82, 21.16),
    ("Kita", 21.54, 21.76), ("ambik", 21.78, 22.24), ("terus", 22.38, 22.68), ("spray", 22.78, 23.14), ("je.", 23.16, 23.40),
    ("Spray", 23.56, 23.94), ("dekat", 23.96, 24.30), ("sofa", 24.32, 25.06), ("macam", 25.08, 25.56), ("tu.", 25.60, 26.20),
    ("Dah", 27.16, 27.72), ("wangi,", 27.76, 28.60),
    ("spray", 28.74, 28.90), ("kat", 28.92, 29.10), ("atas", 29.12, 29.30), ("ni", 29.32, 29.44), ("pun", 29.46, 29.56),
    ("boleh.", 29.58, 30.00),
    ("Dah", 30.88, 31.18), ("wangi.", 31.20, 32.10),
]
HOOK_END = 16.95       # the hook sentence is two bigger luggage tags
HOOK_SPLIT = {15.80}   # second hook tag starts at "kena"
HOOK_BR = {15.06, 16.34}   # "Ya Allah, yang ni saya | memang wajib dah," / "kena ada satu | dalam kereta."
BREAK_BEFORE = {20.48, 21.54, 23.56, 25.08, 28.74, 29.58}
                       # "Nak makan apa-apa | kat dalam kereta," / "Kita ambil terus spray je." / "Spray dekat sofa |
                       # macam tu." /
                       # "Dah wangi, | spray kat atas ni pun | boleh." ("boleh." goes to the top band: the camera
                       # tilts up to the roof and her head drops through the bottom band)
SKIP_CHUNKS = set()
KEYWORDS = {"WAJIB", "SATU", "SOFA", "WANGI", "ATAS", "BOLEH"}
STAMPS = {27.76: "wangi", 29.58: "boleh", 31.20: "wangi"}   # red check stamp on the caption tag on these words

# ---------------------------------------------------------------- her head (face avoidance)
# Head box (hijab crown to below the face veil, incl. glasses) read once from 0.4s gridded 216x384 proxy strips
# (work dir hg/s0-s5.jpg + tail.jpg), fractions of the frame (x0, y0, x1, y1), padded HP. She sits on the left for
# the hook; 18.7-21.1 is the cup-holder close-up (no head); 25.1-25.9 the back-seat spray (head at the top-right
# edge); 29.6-31.1 the camera tilts up to the roof, so her head drops LOW in the frame (dense samples 29.5-30.06
# from 180x320 gridded frames, work dir hg/z2.jpg).
_RAW = [
    (13.9, (0.00, 0.08, 0.50, 0.50)), (14.3, (0.00, 0.08, 0.50, 0.50)), (14.7, (0.00, 0.00, 0.52, 0.48)),
    (15.1, (0.00, 0.00, 0.50, 0.48)), (15.5, (0.00, 0.06, 0.58, 0.52)), (15.9, (0.00, 0.06, 0.60, 0.52)),
    (16.3, (0.00, 0.04, 0.67, 0.55)), (16.7, (0.00, 0.00, 0.78, 0.54)), (17.1, (0.00, 0.00, 0.65, 0.56)),
    (17.5, (0.00, 0.00, 0.68, 0.56)), (17.9, (0.00, 0.00, 0.70, 0.50)), (18.3, (0.00, 0.00, 0.55, 0.45)),
    (21.5, (0.00, 0.00, 0.70, 0.30)), (21.9, (0.20, 0.02, 0.74, 0.40)), (22.3, (0.06, 0.15, 0.68, 0.44)),
    (22.7, (0.10, 0.24, 0.63, 0.55)), (23.1, (0.08, 0.27, 0.58, 0.55)), (23.5, (0.05, 0.24, 0.52, 0.53)),
    (23.9, (0.00, 0.06, 0.53, 0.50)), (24.3, (0.02, 0.06, 0.52, 0.50)), (24.7, (0.25, 0.00, 0.72, 0.45)),
    (25.1, (0.76, 0.00, 1.00, 0.33)), (25.5, (0.78, 0.00, 1.00, 0.33)), (25.9, (0.78, 0.00, 1.00, 0.33)),
    (26.3, (0.66, 0.00, 1.00, 0.36)), (26.7, (0.30, 0.00, 0.78, 0.35)), (27.1, (0.35, 0.00, 0.82, 0.36)),
    (27.5, (0.38, 0.04, 0.88, 0.42)), (27.9, (0.30, 0.06, 0.80, 0.46)), (28.3, (0.25, 0.10, 0.72, 0.46)),
    (28.7, (0.22, 0.14, 0.68, 0.48)), (29.1, (0.20, 0.16, 0.66, 0.46)), (29.5, (0.20, 0.18, 0.64, 0.44)),
    (29.55, (0.26, 0.20, 0.63, 0.44)), (29.7, (0.18, 0.27, 0.55, 0.49)), (29.8, (0.36, 0.32, 0.70, 0.54)),
    (29.9, (0.40, 0.36, 0.75, 0.62)), (30.0, (0.40, 0.47, 0.80, 0.74)), (30.06, (0.40, 0.50, 0.80, 0.77)),
    (30.83, (0.28, 0.55, 0.80, 0.94)), (30.3, (0.28, 0.58, 0.78, 0.92)), (30.7, (0.28, 0.60, 0.78, 0.96)),
    (31.1, (0.30, 0.48, 0.80, 0.86)), (31.5, (0.24, 0.28, 0.72, 0.62)), (31.9, (0.22, 0.26, 0.85, 0.56)),
    (32.1, (0.22, 0.18, 0.74, 0.50)), (32.5, (0.30, 0.20, 0.90, 0.50)), (32.9, (0.27, 0.19, 0.87, 0.50)),
    (33.3, (0.19, 0.17, 0.80, 0.50)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4s apart: look a little further either side
# preferred centres (px): kit labels in the top band, captions / end card low
TOP_Y, LOW_Y, CAP_Y = 300, 1410, 1438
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
        hook = bool(cur) and cur[0]["src"] < HOOK_END and w["src"] < HOOK_END and w["src"] not in HOOK_SPLIT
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
        t0 = 0.05 if i == 0 else (out[-1]["t1"] if hook else ch[0]["s"])   # the first hook tag is up before her first word
        end = ch[-1]["e"] + (0.55 if last else 0.22)
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])   # the CTA line is "captioned" by the end card in the same band
        stamp = None
        if hook:      # the red "WAJIB" stamp thumps on with "wajib" and stays on the second hook tag
            wj = [x for x in words if x["w"].upper().startswith("WAJIB")][0]
            stamp = dict(text="WAJIB", at=wj["s"] - 0.03 if wj in ch else None)
        for x in ch:
            if x["src"] in STAMPS:
                stamp = dict(text="ok", at=x["s"] - 0.03)
        out.append(dict(t0=t0, t1=end, y=CAP_Y, hook=hook, heads=heads_for(t0, end), stamp=stamp,
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"], br=x["src"] in HOOK_BR,
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact kit labels at the edges (user rule), her words or the generic product name only:
      - hook: two bigger luggage tags (captions.hook); a red "WAJIB" rubber stamp thumps on as she says "wajib"
      - "Letak je … dalam kereta ni. Nak makan apa-apa": hanging product tag (top band, head out of frame): stamp
        "LETAK DALAM KERETA", generic bottle, "Spray pewangi kereta", checklist row "MAKAN APA-APA?" ticked on "makan"
      - "spray je": narrow vertical tag "AMBIL TERUS / SPRAY JE!" in the top-right gutter, tick on "je"
      - "Spray dekat sofa": "SPRAY DEKAT / SOFA" tag with a seat icon + tick (top-left, while she sprays the back seat)
      - "Dah wangi" / "pun boleh": red check stamps on the caption tags (captions[].stamp)
      - kit checklist: three tiny boxes in the bottom-left edge strip, ticked at the key beats
      - end card: kicker tag "SPRAY PEWANGI KERETA" + red "TEKAN BEG KUNING 🛒" button (bottom band)
    Nothing is drawn in the centre KEEP_OUT box; a mini tag swings down the left edge strip on each jump cut."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.12, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def mark(t, sound="whoosh", vol=0.05):
        marks.append(dict(t=t, heads=heads_for(t, t + 0.9)))
        sfx.append((sound, t - 0.02, vol))

    # hook tags: swing in on the string, stamp on "wajib", second tag flips in on "kena"
    sfx += [("whoosh", 0.0, 0.09), ("pop", 0.10, 0.12), ("stamp", tl(15.34) - 0.03, 0.30), ("pop", tl(15.80) - 0.06, 0.10)]
    # hanging product tag (head out of frame from 18.4)
    p0 = tl(18.75)
    lab("ptag", p0, tl(21.05), stamp="LETAK DALAM KERETA", stamp_at=p0 + 0.36, main="Spray", sub="pewangi kereta",
        row="MAKAN APA-APA?", row_at=tl(19.36) - 0.02)
    sfx += [("stamp", p0 + 0.34, 0.24), ("tick", tl(19.36) - 0.04, 0.24)]
    # narrow vertical tag in the top-right gutter
    v0 = tl(22.75)
    lab("vtag", v0, tl(24.25), kicker=["AMBIL", "TERUS"], lines=["SPRAY", "JE!"], check_at=tl(23.16) - 0.02)
    sfx += [("tick", tl(23.16) - 0.04, 0.24), ("ding", tl(23.16) + 0.02, 0.07)]
    # "SPRAY DEKAT SOFA" tag while she sprays the back seat
    s0 = tl(25.15)
    lab("seat", s0, tl(26.25), kicker="SPRAY DEKAT", main="SOFA", check_at=s0 + 0.34)
    sfx += [("stamp", s0 + 0.32, 0.22)]
    # red check stamps on the caption tags
    for src in STAMPS:
        sfx += [("stamp", tl(src) - 0.03, 0.22), ("ding", tl(src) + 0.08, 0.07)]
    # kit checklist strip (bottom-left edge): ticks after "kereta" (hook), "spray je", the last "wangi"
    k_end = BT["cta"]["t0"] - 0.1
    lab("kit", 0.5, k_end, sound=None, ticks=[tl(16.70), tl(23.30), tl(31.50)])
    sfx += [("tick", tl(16.70) - 0.03, 0.16), ("tick", tl(23.30) - 0.03, 0.14), ("tick", tl(31.50) - 0.03, 0.16)]
    # mini tags swing down the left edge strip on the jump cuts
    for name in ("sprayje", "wangi2"):
        mark(BT[name]["t0"])
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.04
    end = dict(t0=c0, t1=TOTAL, kicker="SPRAY PEWANGI KERETA", cta="TEKAN BEG KUNING 🛒",
               heads=heads_for(c0, TOTAL), pulse=c0 + 0.62, pulse2=c0 + 1.2)
    sfx += [("whoosh", e0 - 0.06, 0.12), ("stamp", c0 + 0.28, 0.20), ("ding", c0 + 0.4, 0.14)]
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
