#!/usr/bin/env python3
"""Edit for the gecko & cockroach glue trap ("perangkap cicak & lipas"), video 3 of 9 (IMG_4868), "Packing list"
look. Angle: WHAT'S IN THE BOX: one box holds ten pieces, the bait comes with it, the glue sits in the middle of the
trap: open it, put the bait in, it gets stuck. The graphics layer is a HyperFrames (HTML + GSAP) composition: red
rubber-stamp labels (Saira Stencil One) slammed onto the frame, a kraft packing slip "ISI KOTAK" whose checkboxes are
ticked as she shows each item (Courier Prime), captions on a strip of masking tape with a red ink block under the
spoken word, a packing-tape progress bar, and a compact kraft shipping-tag end card.
User rules: keep the CENTRE (x 160-920, y 480-1340) free of text and animation, never cover her face (veil
included), no prices / promo lines, no brand name in graphics, no overclaims, few compact labels, no full-screen
wipes, no shipping label / barcode on screen, video longer than 15s.

Pipeline (all times in BLOCKS are source times of master1080/proxy = IMG_4868):
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, stamps, packing slip, end card + head boxes for each of them (this script)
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
# Source = master1080 (IMG_4868, 36.1s, one take, seated on a chair on the grass, green box on her lap, a red folding
# trap and a strip of bait sachets in her hands). Speech (Whisper medium + large-v3 per chunk + loudness envelope):
#   0.0-6.5  unclear talk while she waves at someone ("...bila buat live...")                      -> cut
#   6.5-8.0  "Apa dia tu? Apa dia tu?"                                                              -> keep the 2nd
#   8.6-11.1 "Ni perangkap lipas dengan cicak."
#  11.2-14.9 "Ni dapat satu kotak ni ada sepuluh (apa tu) pieces ni."  (she lifts the green box)    -> HOOK, "apa tu" cut
#  15.7-18.7 "Lepas tu dia dapat sekali dengan makanan dia, umpan dia."
#  18.7-23.5 "Jadi dia, gam kat tengah ni kita buka, (le)tak umpan, (dah boh umpan) nanti dia main." -> repeat cut
#  24.4-26.5 "Dia terperangkap dekat sini."
#  27.0-28.7 "Sangat sesuai lah (untuk...)"                                                         -> "untuk" cut
#  29.0-35.7 "Grab cepat... harga dia kalau kembali ke asal... murah ni, beli laju-laju"           -> CUT (price/promo)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Ni dapat satu kotak ni ada sepuluh | pieces ni." over her lifting the green box (picture runs on
    # continuously across the cut "apa tu": her mouth is veiled)
    dict(name="hook", a=[(11.14, 13.65), (14.24, 14.89)], v=[(11.14, 14.30, 1, 1.0)]),
    # "Apa dia tu?"
    dict(name="apa", a="same", v=[(7.28, 7.90, 1, 1.0)]),
    # "Ni perangkap lipas dengan cicak."
    dict(name="perangkap", a="same", v=[(8.52, 11.13, 1, 1.0)]),
    # "Lepas tu dia dapat sekali dengan makanan dia, umpan dia."  (holds the bait strip up)
    dict(name="umpan", a="same", v=[(15.62, 18.70, 1, 1.0)]),
    # "Jadi gam kat tengah ni kita buka, kita umpan."  (opens the trap, points inside; the repeat "tabur umpan" and
    # the unclear "nanti dia main/pemain" after it, 21.90-23.50, are cut)
    dict(name="gam", a="same", v=[(18.72, 21.70, 1, 1.0)]),
    # "Dia terperangkap dekat sini."
    dict(name="lekat", a="same", v=[(24.38, 26.48, 1, 1.0)]),
    # "Sangat sesuai lah."
    dict(name="sesuai", a="same", v=[(27.02, 28.74, 1, 1.0)]),
    # end card over the wider shot of her holding the trap + bait, box on her lap (muted: price talk), last frame held;
    # starts at 30.20 because a hand crosses the bottom-left of the lens at 29.35-30.15
    dict(name="end", a=None, v=[(30.20, 31.60, 1, 1.0), (31.58, 31.62, 0.04, 1.0)]),
]

FIX = {"perangkat": "perangkap", "terperangkat": "terperangkap", "cicok": "cicak", "cicok.": "cicak."}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (full-take medium + per-chunk medium / large-v3, loudness envelope)
OVERRIDE = {
    11.14: _w(("Ni,", 11.18, 11.32), ("dapat", 11.32, 11.64), ("satu", 11.64, 12.00), ("kotak", 12.00, 12.26),
              ("ni", 12.26, 12.42), ("ada", 12.42, 12.66), ("sepuluh", 12.66, 13.60)),
    14.24: _w(("pieces", 14.26, 14.58), ("ni.", 14.58, 14.86)),
    7.28: _w(("Apa", 7.31, 7.42), ("dia", 7.42, 7.60), ("tu?", 7.60, 7.84)),
    8.52: _w(("Ni", 8.60, 8.96), ("perangkap", 8.96, 9.40), ("lipas", 9.40, 9.90), ("dengan", 9.90, 10.18),
             ("cicak.", 10.18, 11.10)),
    15.62: _w(("Lepas", 15.68, 15.90), ("tu", 15.90, 16.06), ("dia", 16.06, 16.20), ("dapat", 16.20, 16.44),
              ("sekali", 16.44, 16.90), ("dengan", 16.90, 17.28), ("makanan", 17.28, 17.74), ("dia,", 17.74, 17.86),
              ("umpan", 17.88, 18.24), ("dia.", 18.24, 18.68)),
    18.72: _w(("Jadi", 18.78, 19.48), ("gam", 19.50, 19.58), ("kat", 19.58, 19.72),
              ("tengah", 19.72, 19.88), ("ni", 19.88, 19.96), ("kita", 19.96, 20.16), ("buka,", 20.16, 20.74),
              ("kita", 20.92, 21.16), ("umpan.", 21.26, 21.60)),
    24.38: _w(("Dia", 24.42, 24.86), ("terperangkap", 24.86, 25.52), ("dekat", 25.52, 25.76), ("sini.", 25.76, 26.44)),
    27.02: _w(("Sangat", 27.20, 27.80), ("sesuai", 27.92, 28.40), ("lah.", 28.40, 28.72)),
}
DROP = []
BREAK_BEFORE = {12.42, 17.88, 19.96, 20.92, 25.52}   # forced chunk starts (source)
KEYWORDS = {"SATU", "KOTAK", "SEPULUH", "PIECES", "PERANGKAP", "LIPAS", "CICAK", "UMPAN", "MAKANAN", "GAM",
            "TENGAH", "BUKA", "LETAK", "TERPERANGKAP", "LEKAT", "SESUAI"}

# ---------------------------------------------------------------- heads (face avoidance)
# Her head box (hijab crown + face + face veil) from gridded proxy frames (fractions of the frame: x0, y0, x1, y1,
# source time), every 0.5s (she moves the products around her face; at 27.0-27.6 the camera swings left and at 29s it
# pulls back). edit.py turns these into px boxes for each graphic's time window; the composition keeps every graphic
# HEAD_MARGIN px clear of all of them. Checked on the frames (work dir grid/, check.py).
HEADS = [
    (7.0, (0.30, 0.15, 0.68, 0.45)), (7.5, (0.30, 0.16, 0.68, 0.46)), (8.0, (0.35, 0.12, 0.72, 0.45)),
    (8.5, (0.29, 0.10, 0.68, 0.46)), (9.0, (0.28, 0.11, 0.66, 0.49)), (9.5, (0.31, 0.11, 0.70, 0.47)),
    (10.0, (0.29, 0.11, 0.70, 0.47)), (10.5, (0.31, 0.10, 0.72, 0.47)), (11.0, (0.29, 0.11, 0.68, 0.47)),
    (11.5, (0.30, 0.12, 0.70, 0.47)), (12.0, (0.31, 0.11, 0.70, 0.47)), (12.5, (0.30, 0.10, 0.67, 0.47)),
    (13.0, (0.32, 0.10, 0.70, 0.47)), (13.5, (0.36, 0.10, 0.73, 0.47)), (14.0, (0.34, 0.11, 0.72, 0.47)),
    (14.5, (0.36, 0.10, 0.76, 0.47)), (15.0, (0.30, 0.11, 0.70, 0.47)), (15.5, (0.31, 0.10, 0.70, 0.47)),
    (16.0, (0.34, 0.10, 0.72, 0.47)), (16.5, (0.31, 0.08, 0.70, 0.45)), (17.0, (0.29, 0.08, 0.68, 0.45)),
    (17.5, (0.35, 0.08, 0.72, 0.45)), (18.0, (0.36, 0.09, 0.72, 0.45)), (18.5, (0.38, 0.07, 0.75, 0.45)),
    (19.0, (0.28, 0.11, 0.68, 0.45)), (19.5, (0.32, 0.12, 0.70, 0.45)), (20.0, (0.36, 0.11, 0.75, 0.46)),
    (20.5, (0.32, 0.12, 0.70, 0.46)), (21.0, (0.29, 0.11, 0.67, 0.46)), (21.5, (0.29, 0.10, 0.68, 0.46)),
    (22.0, (0.29, 0.09, 0.66, 0.45)), (22.5, (0.29, 0.09, 0.68, 0.45)), (23.0, (0.33, 0.14, 0.70, 0.48)),
    (23.5, (0.31, 0.15, 0.67, 0.49)), (24.0, (0.29, 0.15, 0.70, 0.49)), (24.5, (0.33, 0.17, 0.68, 0.51)),
    (25.0, (0.29, 0.20, 0.66, 0.53)), (25.5, (0.28, 0.20, 0.68, 0.53)), (26.0, (0.30, 0.20, 0.67, 0.53)),
    (26.5, (0.25, 0.20, 0.66, 0.53)), (27.0, (0.00, 0.10, 0.40, 0.45)), (27.25, (0.04, 0.14, 0.46, 0.48)),
    (27.5, (0.10, 0.18, 0.50, 0.51)), (27.75, (0.22, 0.19, 0.62, 0.52)), (28.0, (0.31, 0.20, 0.70, 0.53)),
    (28.5, (0.33, 0.20, 0.71, 0.53)), (29.0, (0.33, 0.27, 0.69, 0.59)), (29.5, (0.29, 0.30, 0.68, 0.61)),
    (30.0, (0.30, 0.34, 0.66, 0.63)), (30.5, (0.38, 0.31, 0.76, 0.61)), (31.0, (0.33, 0.31, 0.69, 0.61)),
    (31.5, (0.43, 0.30, 0.73, 0.61)),
]
FACES = []


def head_pad(st):
    """samples are 0.5s apart (pad 0.35), 0.25s apart in the camera swing 27.0-27.75 (pad 0.2)"""
    return 0.2 if 26.9 <= st <= 27.8 else 0.35


# one continuous handheld shot (no camera cuts inside the source)
SHOT_CUTS = []
# preferred centres (px): stamps in the top-left corner beside her head, the packing slip just above the captions
TOP_Y, LOW_Y, CAP_Y = 300, 1376, 1452
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.075   # music.wav gain alone / under the voice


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


def block_at(t):
    for b in BLOCKS:
        if b["t0"] - 1e-6 <= t < b["t0"] + b["dur"]:
            return b["name"]
    return BLOCKS[-1]["name"]


def _windows(t0, t1):
    for c in VCLIPS:
        a, b = max(t0, c["t"]), min(t1, c["t"] + c["d"])
        if a < b:
            yield c, c["s"] + (a - c["t"]) * c["sp"], c["s"] + (b - c["t"]) * c["sp"]


def faces_for(t0, t1):
    """Pillow-smiley points (px) shown in timeline window [t0, t1] (close-ups only, see FACES)."""
    pts = []
    for c, s0, s1 in _windows(t0, t1):
        z = c["z"]
        for st, ps in FACES:
            if s0 - 0.5 <= st <= s1 + 0.5:
                pts += [[round((x * z - (z - 1) * 0.5) * CW), round((y * z - (z - 1) * 0.3) * CH)] for x, y in ps]
    return pts


def heads_for(t0, t1):
    """Head boxes (px, 1080x1920 composition space) for timeline window [t0, t1]: every sample whose source
    time falls in (or within head_pad of) the source range shown in that window, with the clip's zoom applied."""
    boxes = []
    for c in VCLIPS:
        a, b = max(t0, c["t"]), min(t1, c["t"] + c["d"])
        if a >= b:
            continue
        s0 = c["s"] + (a - c["t"]) * c["sp"]
        s1 = c["s"] + (b - c["t"]) * c["sp"]
        z = c["z"]
        shots = {sum(st >= x for x in SHOT_CUTS) for st in (s0, s1)}
        for st, (x0, y0, x1, y1) in HEADS:
            if s0 - head_pad(st) <= st <= s1 + head_pad(st) and sum(st >= x for x in SHOT_CUTS) in shots:
                # same crop as render_base: centred in x, 60% of the excess cut from the top
                fx = lambda x: (x * z - (z - 1) * 0.5) * CW
                fy = lambda y: (y * z - (z - 1) * 0.3) * CH
                boxes.append([round(fx(x0)), round(fy(y0)), round(fx(x1)), round(fy(y1))])
    return boxes


def timeline_words():
    segs = json.load(open(TRANSCRIPT))
    words = [w for s in segs for w in s["words"]]
    out, seen = [], set()
    for c in ACLIPS:
        if "silence" in c:
            continue
        src = OVERRIDE.get(c["s"], words)
        for w in src:
            inside = c["s"] - 0.08 <= w["s"] <= c["e"] - 0.04
            straddle = c["s"] - 0.6 <= w["s"] < c["s"] and w["e"] > c["s"] + 0.15
            key = (round(w["s"], 2), w["w"])
            if key in seen:
                continue
            if (inside or straddle) and not any(d0 <= w["s"] < d1 for d0, d1 in DROP):
                seen.add(key)
                txt = w["w"].strip()
                core = txt.strip(",.?!")
                txt = txt.replace(core, FIX.get(core, core))
                s = c["t"] + max(w["s"], c["s"]) - c["s"]
                e = c["t"] + min(w["e"], c["e"]) - c["s"]
                if txt.strip(",.?!"):
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"], block=block_at(s + 0.01)))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    """Typewriter captions are wide (monospace), so chunks are short: max 4 words / 24 characters."""
    chunks, cur = [], []
    for w in words:
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah", "tu") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (((len(cur) >= 4 or chars > 24) and not tail) or len(cur) >= 5 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35
                    or w["block"] != cur[-1]["block"] or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    for i, ch in enumerate(chunks):
        end = ch[-1]["e"] + 0.18
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["end"]["t0"])        # never under the end card
        blk = BT[ch[0]["block"]]
        end = min(end, blk["t0"] + blk["dur"])  # never past its own block
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end), faces=faces_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
# packing-list palette: kraft card, light kraft, masking tape, stamp-ink red, charcoal ink, paper white, CTA yellow
TONE = dict(kraft="#C49A6C", kraft2="#E2C79F", tape="#F1E4C3", red="#C8312B", ink="#2B2926", paper="#FBF7EE",
            yel="#FFD43B", green="#2F7D4F")


def graphics():
    """Few, compact labels (user rule): the hook rubber stamp "1 kotak / 10 keping", the kraft packing slip "ISI
    KOTAK" (Perangkap / Umpan / Gam ticked as she shows each), the "TERPERANGKAP!" stamp and the end card."""
    labels, sfx = [], []

    def stamp(t0, t1, head, kick="", tilt=-6.0, px=None, py=None, size="m", alts=None, vol=0.42):
        """rubber stamp; head may hold alternatives separated by ' || ' (tried in order), '|' = line break, a
        leading '#' on a line makes it the big number line"""
        labels.append(dict(style="stamp", t0=t0, t1=t1, alts=head.split(" || "), kick=kick, tilt=tilt, size=size,
                           px=px, py=py or TOP_Y, heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        sfx.append(("stamp", t0 + 0.10, vol))

    hk = BT["hook"]
    # HOOK "Ni dapat satu kotak ni ada sepuluh pieces ni." -> stamp "1 KOTAK / 10 / KEPING" (top-left corner beside
    # her head), else one line just above the captions
    stamp(tl(11.64) - 0.10, hk["t0"] + hk["dur"] - 0.05, "#10|KEPING", kick="1 KOTAK", tilt=-4.0,
          px=190, py=320, size="m")
    # packing slip "ISI KOTAK": Perangkap (on "perangkap"), Umpan (on "umpan dia"), Gam (on "gam kat tengah"),
    # from "Ni perangkap lipas dengan cicak" to the end of "Dia terperangkap dekat sini"
    s0 = BT["perangkap"]["t0"] + 0.02
    s1 = BT["lekat"]["t0"] + BT["lekat"]["dur"] - 0.05
    items = [dict(text="Perangkap", t=tl(8.96)), dict(text="Umpan", t=tl(17.88)), dict(text="Gam", t=tl(19.50))]
    labels.append(dict(style="slip", t0=s0, t1=s1, title="ISI KOTAK", items=items, px=480, py=LOW_Y,
                       heads=heads_for(s0, s1), faces=[]))
    sfx += [("tape", s0 - 0.06, 0.30)] + [("tick", it["t"] + 0.20, 0.40) for it in items]
    # "Dia terperangkap dekat sini." -> stamp "TERPERANGKAP!" in the top band above her head (or the top-left corner)
    lk = BT["lekat"]
    stamp(tl(25.52) - 0.12, lk["t0"] + lk["dur"] - 0.05, "TERPERANGKAP! || TERPERANGKAP! || LEKAT!", kick="DEKAT GAM",
          tilt=4.0, px=480, py=250, size="s", vol=0.40)
    # end card over the wider shot (her head is low in the frame there): kraft shipping tag in the top band
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, kick="ISI KOTAK ✓", head="Perangkap cicak & lipas", line="10 keping · umpan sekali",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx += [("slide", e0 - 0.02, 0.30), ("stamp", e0 + 0.55, 0.30), ("bell", e0 + 0.75, 0.22)]
    return labels, end, sfx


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
                    f"fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration={c['d'] + 0.5:.2f},trim=end_frame={n}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "12" if FINAL else "16", "-pix_fmt", "yuv420p",
             path])
        lst.append(f"file '{os.path.abspath(path)}'")
    with open(os.path.join(cdir, "list.txt"), "w") as f:
        f.write("\n".join(lst) + "\n")
    render_audio(sfx, ["-f", "concat", "-safe", "0", "-i", os.path.join(cdir, "list.txt")],
                 os.path.join(OUT, "base.mp4"))


def render_audio(sfx, video_input, out_path):
    """Voice + music + SFX mix, muxed with input 0's video stream (stream copy)."""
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
    labels, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, end=end, tone=TONE,
                blocks=[dict(name=b["name"], t0=b["t0"], dur=b["dur"]) for b in BLOCKS])
    with open(os.path.join(OUT, "edl.json"), "w") as f:
        json.dump(dict(data, sfx=sfx, heads_tl=[(round(i * 0.25, 2), heads_for(i * 0.25, i * 0.25 + 0.01))
                                                for i in range(int(TOTAL / 0.25) + 1)],
                       faces_tl=[(round(i * 0.25, 2), faces_for(i * 0.25, i * 0.25 + 0.01))
                                 for i in range(int(TOTAL / 0.25) + 1)],
                       keep_out=KEEP_OUT,
                       vblocks=[{k: b[k] for k in ("name", "t0", "dur", "v", "a")} for b in BLOCKS]),
                  f, ensure_ascii=False, indent=1)
    print(f"timeline {TOTAL:.2f}s, {len(VCLIPS)} clips, {len(labels)} labels, {len(sfx)} sfx")
    for c in data["captions"]:
        print(f"  {c['t0']:6.2f}-{c['t1']:6.2f}  " + " ".join(w["w"] for w in c["words"]))
    if "--no-render" in sys.argv:
        if "--data" in sys.argv:            # refresh comp/data.js only (quick placement checks in a browser)
            with open(os.path.join(COMP, "data.js"), "w") as f:
                f.write("// generated by edit.py - do not edit by hand\nwindow.EDIT = " +
                        json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
