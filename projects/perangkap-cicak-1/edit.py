#!/usr/bin/env python3
"""Edit for the gecko & cockroach glue trap ("perangkap cicak & lipas"), video 1 of 9 (IMG_4866), "Surprise gift
box" look. Angle: SURPRISE / mystery reveal: a parcel she didn't know about -> "benda apa ni?" -> a gecko trap, and it
works for cockroaches too (cicak boleh, lipas boleh). The graphics layer is a HyperFrames (HTML + GSAP) composition:
gift-tag labels on a string, a cicak/lipas chip pair that ticks as she says them, a fast-forward chip on the sped-up
unboxing, confetti bursts only at the top corners of the frame, a red ribbon progress bar with a bow, captions on a
cream pill with a red ribbon box under the spoken word, and a compact gift-box end card.
User rules: keep the CENTRE (x 160-920, y 480-1340) free of text and animation, never cover her face (veil
included), no prices / promo lines, no brand name in graphics, no overclaims, few compact labels, no full-screen
wipes, no shipping label / barcode on screen, video longer than 15s.

Pipeline (all times in BLOCKS are source times of master1080/proxy = IMG_4866):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, tags, chips, confetti, end card + head boxes for each of them (this script)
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
# Source = master1080 (IMG_4866, 39.0s, one take, seated on a chair on the grass). A man off camera (lower voice)
# opens with "Surprise! Cuba buka, bagi tahu benda apa tu." and she answers "Apa dia ni? Aku tak tahu pun. Bila masa
# yang beli ni?" while she opens a courier bag (its waybill sticker + barcode is only on screen in 0-2.3s, so the hook
# picture starts at 2.40 instead: her face is veiled, so no lip mismatch). Silent unboxing 8-16s (sped up x3, the
# "Bismillahirrahmanirrahim" in it is cut), then "Perangkap cicak." (reveal), unclear words 17.3-18.8 (cut),
# "Ya Allah, sangat berguna ya.", "Perangkap lipas pun boleh kan. Dia ada gambar lipas kan ni. Lipas boleh, cicak
# boleh. Macam mana cara guna dia ni?", "Boleh tengok instruksi, nanti kita beritahu macam mana.", "Dapatkan
# sekarang.", "Wah, bagus bagus bagus ni. Ish, lipas pun banyak tu kan kat dapur." No price / promo lines in this take.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: his "Surprise! Cuba buka, bagi tahu benda apa tu." + her "Apa dia ni? Aku tak tahu pun. Bila masa yang
    # beli ni?" (0.5s pause cut) over her opening the bag (2.40-9.39: waybill side turned away)
    dict(name="hook", a=[(0.05, 4.18), (4.66, 7.52)], v=[(2.40, 9.39, 1, 1.0)]),
    # unboxing x3 (silent, music + whoosh): the green pack comes out at ~11.6
    dict(name="buka", a=None, v=[(9.39, 15.80, 3.0, 1.0)]),
    # REVEAL "Perangkap cicak."
    dict(name="reveal", a="same", v=[(15.82, 17.27, 1, 1.0)]),
    # "Ya Allah, sangat berguna ya."
    dict(name="berguna", a="same", v=[(18.86, 21.18, 1, 1.0)]),
    # "Perangkap lipas pun boleh kan. Dia ada gambar lipas kan ni. | Lipas boleh, cicak boleh. Macam mana cara guna dia ni?"
    dict(name="lipas", a=[(21.62, 27.92)], v=[(21.62, 24.62, 1, 1.0), (24.62, 27.92, 1, 1.0)]),
    # "Boleh tengok instruksi, nanti kita beritahu macam mana."  (her soft "haa" before it is cut)
    dict(name="instruksi", a="same", v=[(28.60, 31.98, 1, 1.0)]),
    # "Dapatkan sekarang."
    dict(name="cta", a="same", v=[(32.26, 33.02, 1, 1.0)]),
    # "Wah, bagus bagus bagus ni. Ish, lipas pun banyak tu kan kat dapur."  (camera moves in close)
    dict(name="bagus", a="same", v=[(33.52, 37.85, 1, 1.0)]),
    # end card over the top-down shot of the pack on her lap (muted: someone talks at 38.6), last frame held
    dict(name="end", a=None, v=[(37.85, 38.93, 1, 1.0), (38.90, 38.94, 0.025, 1.0)]),
]

FIX = {}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (full-take + per-chunk re-transcription with medium, pitch per segment, loudness envelope)
OVERRIDE = {
    0.05: _w(("Surprise!", 0.10, 1.02), ("Cuba", 1.14, 1.44), ("buka,", 1.44, 1.86), ("bagi", 1.86, 2.30),
             ("tahu", 2.30, 2.58), ("benda", 2.58, 3.06), ("apa", 3.06, 3.58), ("tu?", 3.58, 4.04)),
    4.66: _w(("Apa", 4.68, 4.92), ("dia", 4.92, 5.06), ("ni?", 5.06, 5.22), ("Aku", 5.24, 5.40), ("tak", 5.40, 5.64),
             ("tahu", 5.64, 5.82), ("pun.", 5.82, 6.06), ("Bila", 6.16, 6.34), ("masa", 6.34, 6.78),
             ("yang", 6.78, 6.92), ("beli", 6.92, 7.28), ("ni?", 7.28, 7.50)),
    15.82: _w(("Perangkap", 15.86, 16.70), ("cicak!", 16.70, 17.24)),
    18.86: _w(("Ya", 18.87, 19.04), ("Allah,", 19.04, 19.90), ("sangat", 20.16, 20.44), ("berguna", 20.44, 21.02),
              ("ya.", 21.02, 21.16)),
    21.62: _w(("Perangkap", 21.70, 22.28), ("lipas", 22.28, 22.76), ("pun", 22.76, 22.94), ("boleh", 22.94, 23.20),
              ("kan.", 23.20, 23.40), ("Dia", 23.48, 23.56), ("ada", 23.56, 23.68), ("gambar", 23.68, 23.88),
              ("lipas", 23.88, 24.16), ("kan", 24.16, 24.34), ("ni.", 24.34, 24.58),
              ("Lipas", 24.64, 25.28), ("boleh,", 25.28, 25.54), ("cicak", 25.70, 25.98), ("boleh.", 25.98, 26.46),
              ("Macam", 26.84, 27.02), ("mana", 27.02, 27.18), ("cara", 27.18, 27.34), ("guna", 27.34, 27.62),
              ("dia", 27.62, 27.74), ("ni?", 27.74, 27.90)),
    28.60: _w(("Boleh", 28.64, 28.96), ("tengok", 28.96, 29.40), ("instruksi,", 29.40, 30.18), ("nanti", 30.44, 30.88),
              ("kita", 30.88, 31.02), ("beritahu", 31.02, 31.38), ("macam", 31.38, 31.56), ("mana.", 31.56, 31.96)),
    32.26: _w(("Dapatkan", 32.34, 32.72), ("sekarang!", 32.72, 32.96)),
    33.52: _w(("Wah,", 33.54, 34.42), ("bagus", 34.72, 34.88), ("bagus", 34.88, 35.14), ("bagus", 35.14, 35.32),
              ("ni!", 35.32, 35.70), ("Ish,", 36.07, 36.22), ("lipas", 36.30, 36.52), ("pun", 36.52, 36.68),
              ("banyak", 36.68, 36.86), ("tu", 36.86, 37.00), ("kan", 37.08, 37.17), ("kat", 37.20, 37.32),
              ("dapur.", 37.32, 37.80)),
}
DROP = []
BREAK_BEFORE = {1.86, 5.24, 6.16, 23.48, 24.64, 26.84, 30.44, 36.07, 37.08}   # forced chunk starts (source)
KEYWORDS = {"SURPRISE", "APA", "PERANGKAP", "CICAK", "LIPAS", "BERGUNA", "GAMBAR", "CARA", "GUNA", "INSTRUKSI",
            "DAPATKAN", "SEKARANG", "BAGUS", "DAPUR"}

# ---------------------------------------------------------------- heads (face avoidance)
# Her head box (hijab crown + face + veil) from gridded proxy frames (fractions of the frame: x0, y0, x1, y1, source
# time), every 1s, every 0.5s from 32s where the camera moves in close (at 35-38s her face is at the very top of the
# frame and leaves it). edit.py turns these into px boxes (zoom applied) for each graphic's time window; the
# composition keeps every graphic HEAD_MARGIN px clear of all of them. Checked on the frames (work dir grid/, check.py).
HEADS = [
    (2.5, (0.28, 0.24, 0.66, 0.52)), (3.5, (0.30, 0.25, 0.68, 0.52)), (4.5, (0.38, 0.26, 0.76, 0.53)),
    (5.5, (0.40, 0.27, 0.80, 0.54)), (6.5, (0.33, 0.23, 0.74, 0.52)), (7.5, (0.28, 0.16, 0.72, 0.50)),
    (8.5, (0.28, 0.20, 0.72, 0.50)), (9.5, (0.36, 0.20, 0.74, 0.50)), (10.5, (0.36, 0.20, 0.74, 0.50)),
    (11.5, (0.36, 0.20, 0.74, 0.50)), (12.5, (0.23, 0.20, 0.64, 0.52)), (13.5, (0.28, 0.20, 0.70, 0.52)),
    (14.5, (0.36, 0.20, 0.77, 0.53)), (15.5, (0.36, 0.19, 0.76, 0.52)), (16.0, (0.33, 0.18, 0.72, 0.52)),
    (17.0, (0.28, 0.22, 0.68, 0.54)), (19.3, (0.28, 0.18, 0.70, 0.52)), (20.0, (0.28, 0.19, 0.70, 0.52)),
    (21.0, (0.30, 0.19, 0.72, 0.52)), (21.7, (0.33, 0.20, 0.74, 0.52)), (22.5, (0.34, 0.22, 0.74, 0.54)),
    (23.5, (0.28, 0.18, 0.70, 0.52)), (24.5, (0.28, 0.16, 0.70, 0.50)), (25.5, (0.26, 0.16, 0.68, 0.50)),
    (26.5, (0.23, 0.12, 0.64, 0.48)), (27.5, (0.28, 0.10, 0.70, 0.48)), (28.3, (0.36, 0.12, 0.77, 0.48)),
    (29.0, (0.36, 0.12, 0.77, 0.48)), (30.0, (0.36, 0.10, 0.78, 0.47)), (31.0, (0.38, 0.10, 0.82, 0.46)),
    (32.0, (0.20, 0.09, 0.64, 0.46)), (32.5, (0.26, 0.10, 0.68, 0.46)), (33.0, (0.28, 0.15, 0.70, 0.48)),
    (33.5, (0.36, 0.10, 0.77, 0.46)), (34.0, (0.28, 0.08, 0.72, 0.44)), (34.5, (0.18, 0.00, 0.74, 0.38)),
    (35.0, (0.03, 0.00, 0.68, 0.34)), (35.5, (0.00, 0.00, 0.58, 0.34)), (36.0, (0.00, 0.00, 0.58, 0.32)),
    (36.5, (0.00, 0.00, 0.72, 0.28)), (37.0, (0.00, 0.00, 0.78, 0.22)), (37.5, (0.00, 0.00, 0.45, 0.17)),
    (37.85, (0.00, 0.00, 0.30, 0.13)), (38.0, (0.00, 0.00, 0.26, 0.11)), (38.2, (0.00, 0.00, 0.22, 0.09)),
    (38.5, (0.00, 0.00, 0.15, 0.05)), (38.9, (0.00, 0.00, 0.05, 0.02)),
]
FACES = []


def head_pad(st):
    """samples are 1s apart (pad 0.6), 0.5s apart from 32s where the camera moves (pad 0.35), 0.15-0.35s apart from
    37.5s where her face leaves the top of the frame (pad 0.15)"""
    return 0.15 if st >= 37.5 else 0.35 if st >= 32.0 else 0.6


# one continuous handheld shot (no camera cuts inside the source)
SHOT_CUTS = []
# preferred centres (px): tags in the top band above her hijab, slim chips just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 250, 1370, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under the voices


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
    """Head boxes (px, 1080x1920 composition space) for timeline window [t0, t1]: every 1s sample whose source
    time falls in (or within HEAD_PAD of) the source range shown in that window, with the clip's zoom applied."""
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
                if txt.startswith("-") and out and out[-1]["clip"] == id(c):   # "gebu" + "-gebas"
                    out[-1]["w"] = out[-1]["w"].rstrip(",.") + txt
                    out[-1]["e"] = e
                elif txt.strip(",.?!"):
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"], block=block_at(s + 0.01)))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) for x in cur) + len(w["w"])
        if cur and (((len(cur) >= 5 or chars > 28) and not tail) or len(cur) >= 7 or w.get("src") in BREAK_BEFORE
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
        end = min(end, blk["t0"] + blk["dur"])  # never past its own block (the next shot has other head boxes)
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end), faces=faces_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(",."), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
# gift-box palette: packaging red, packaging mint, cream gift paper, cocoa ink, deep green, gold ribbon
TONE = dict(red="#E2383F", mint="#2FC08F", cream="#FFF5E6", ink="#3A1C19", deep="#0E5A44", gold="#FFC93C",
            blush="#FFD9D2")


def graphics():
    """Few, compact labels (user rule): the hook gift tag, a fast-forward chip on the sped-up unboxing, the reveal gift
    tag, a cicak / lipas chip pair, an instruction tag and the end card. Confetti bursts only at the top corners (never
    in the centre KEEP_OUT box, never on her head)."""
    labels, bursts, sfx = [], [], []

    def tag(t0, t1, head, kick="", tone="red", tilt=-3.0, px=None, py=None, size="m", sound="pop", vol=0.30,
            inline=False):
        """gift tag; head may hold alternatives separated by ' || ' (tried in order), '|' = line break"""
        labels.append(dict(style="tag", t0=t0, t1=t1, alts=head.split(" || "), kick=kick, tone=tone, tilt=tilt,
                           size=size, inline=inline, px=px, py=py or TOP_Y, heads=heads_for(t0, t1),
                           faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def burst(t, vol=0.34):
        bursts.append(dict(t=t, heads=heads_for(t, t + 1.1)))
        sfx.append(("popper", t - 0.03, vol))
        sfx.append(("confetti", t + 0.05, 0.30))

    hk = BT["hook"]
    # HOOK: "Surprise! ... benda apa tu?" -> gift tag "SURPRISE! / Benda apa ni?" + a confetti pop on "Surprise!"
    burst(0.06, vol=0.30)
    # (ends at 4.3s: from src 7.3 she sits up and her hijab rises into the top band)
    tag(0.10, 4.30, "Benda apa ni?", kick="SURPRISE! 🎁", tone="red", tilt=-3.0, px=560, sound="pop", vol=0.26)
    # sped-up unboxing
    bk = BT["buka"]
    labels.append(dict(style="speed", t0=bk["t0"] + 0.04, t1=bk["t0"] + bk["dur"] - 0.04, text="Buka bungkusan",
                       rate="x3", px=300, py=TOP_Y, heads=heads_for(bk["t0"], bk["t0"] + bk["dur"]),
                       faces=[]))
    sfx += [("whoosh", bk["t0"] - 0.08, 0.30), ("tick", bk["t0"] + 0.06, 0.22)]
    # REVEAL "Perangkap cicak." -> big mint gift tag + confetti + ding
    rv, bg = BT["reveal"], BT["berguna"]
    burst(rv["t0"] + 0.04)
    sfx.append(("ding", rv["t0"] + 0.02, 0.30))
    tag(rv["t0"] + 0.06, bg["t0"] + bg["dur"] - 0.06, "Perangkap cicak 🦎", kick="Rupanya…", tone="mint", tilt=1.5,
        px=540, size="l", sound=None, inline=True)
    # "Perangkap lipas pun boleh kan ... Lipas boleh, cicak boleh." -> chip pair above the captions
    c0, c1 = tl(21.70) - 0.06, tl(26.46)
    items = [dict(text="Cicak", emoji="🦎", t=c0 + 0.12), dict(text="Lipas", emoji="🪳", t=tl(22.28) - 0.04)]
    pulses = [dict(i=1, t=tl(24.64)), dict(i=0, t=tl(25.70))]
    labels.append(dict(style="chips", t0=c0, t1=c1, title="Untuk", items=items, pulses=pulses, px=540,
                       py=LOW_Y, heads=heads_for(c0, c1), faces=[]))
    sfx += [("pop", c0 - 0.02, 0.24)] + [("tick", it["t"] + 0.18, 0.30) for it in items] + \
           [("pop", p["t"], 0.16) for p in pulses]
    # "Boleh tengok instruksi" -> small cream tag: two lines in the top-left corner beside her head if it fits there,
    # else one slim line just above the captions (her hijab is high in this shot, so there is no room above it)
    ib = BT["instruksi"]
    tag(tl(28.64) - 0.04, ib["t0"] + ib["dur"] - 0.06, "Ada kertas|cara guna 📄 || Ada kertas cara guna 📄", kick="",
        tone="cream", tilt=0.0, px=200, py=330, size="s", sound="pop", vol=0.24)
    # end card over the top-down shot of the pack + held last frame
    e0 = BT["end"]["t0"]
    burst(e0 + 0.08, vol=0.26)
    end = dict(t0=e0, t1=TOTAL, head="Perangkap cicak & lipas", line="Untuk dapur & rumah 🏠",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("chime", e0 + 0.12, 0.22))
    return labels, bursts, end, sfx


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
    labels, bursts, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, bursts=bursts, end=end, tone=TONE,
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
