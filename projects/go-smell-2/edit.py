#!/usr/bin/env python3
"""Edit for the natural-based deodorant spray, GoSmell series video 2 (IMG_4852 + one line of IMG_4849),
"Scent palette" look. Angle: SCENT GUIDE: first time? start with vanilla, then the other scents, less body odour when
sweating, a month of use and it is not finished yet, a gift for the husband. The graphics layer is a HyperFrames
(HTML + GSAP) composition: soft cream cards, rounded Quicksand type, little colour chips taken from each bottle's
label stripe (vanilla brown, berry pink, moon-melon teal), a scent-bar progress line and edge-only "mist" accents.
User rules: keep the CENTRE (x 160-920, y 480-1340) free of text and animation, never cover a face (two people
here: the man's selfie and the woman in the face veil), no prices / promo lines, no brand name in graphics,
few compact labels, no full-screen wipes.

Pipeline (all times in BLOCKS are source times of master1080/proxy = IMG_4852 (0-31.43) + IMG_4849 (31.43-50.31)):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, scent chips, mist accents, end card + head boxes for each of them (this script)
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
# Source = master1080 (IMG_4852 then IMG_4849, joined at 31.43s). IMG_4852: the man (selfie, cap, no glasses) says he
# tried the vanilla one and recommends it for first-timers, asks what other scents there are; the woman (white hijab,
# face veil, glasses) lists the scents, "semua wangi-wangi", less body odour when sweating, buy it for your husband.
# IMG_4849: the other man (glasses, under a roof) "pakai sebulan pun tak habis lagi" and the woman "tahan lama tau".
# Cut (user rules): his brand-name intro "aku ada beli produk ni nama dia ..." (weaker than the hook), "Kan?",
# and EVERY price / promo line of IMG_4849 ("harga pula mampu milik", "harga promo, last day promo",
# "jangan simpan kat troli ... check out sekarang", "ambil laju-laju", "memang sangat-sangatlah").
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Aku cuba yang vanilla vogue | untuk | pertama kali siapa yang nak beli, aku sarankan yang tu."
    # (two small pauses removed; zoom alternates so the jump cuts read as punch-ins)
    dict(name="hook", a="same", v=[(2.60, 4.32, 1, 1.0), (4.60, 5.20, 1, 1.07), (5.46, 8.00, 1, 1.0)]),
    # "Tapi kita ada bauan apa lagi ya?"
    dict(name="ask", a="same", v=[(8.00, 10.62, 1, 1.05)]),
    # "Wuih, macam-macam ada: honeydew, ada berry, ada moon melon. Semua wangi-wangi tau."
    dict(name="list", a="same", v=[(10.96, 16.96, 1, 1.0)]),
    # "Yang best dia dapat kurangkan bau badan | hampa bila hampa berpeluh."
    dict(name="best", a="same", v=[(17.02, 18.98, 1, 1.0), (18.98, 20.80, 1, 1.07)]),
    # IMG_4849 man: "pakai sebulan pun tak habis lagi." (L-cut: his last words run over the woman's next shot,
    # so his face-filling close-up from 35.5s on is never on screen under a caption; her face is veiled, so the
    # b-roll of her talking shows no lip mismatch)
    dict(name="sebulan", a=[(34.44, 36.24)], v=[(34.44, 35.30, 1, 1.0), (47.12, 48.06, 1, 1.0)]),
    # IMG_4849 woman: "Tahan lama tau, banyak ni."
    dict(name="tahan", a="same", v=[(48.06, 49.46, 1, 1.0)]),
    # "Belikan untuk suami, itu yang paling penting sekali."
    dict(name="suami", a="same", v=[(20.88, 23.30, 1, 1.0)]),
    # "Barulah hampa | makin love-love dengan suami hampa."  (0.8s pause removed)
    dict(name="love", a="same", v=[(25.10, 26.00, 1, 1.0), (26.80, 28.86, 1, 1.06)]),
    # CTA: "Hei, wangi tau. Ni, hampa gerak laju-laju."
    dict(name="cta", a="same", v=[(28.98, 31.14, 1, 1.0)]),
    # end card over IMG_4849's two-bottle shot (muted: that stretch is promo talk)
    dict(name="end", a=None, v=[(39.62, 41.82, 1, 1.0)]),
]

FIX = {"tahu": "tau"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (full-take + per-chunk re-transcription with medium, and the loudness envelope)
OVERRIDE = {
    2.60: _w(("Aku", 2.62, 2.88), ("cuba", 2.88, 3.20), ("yang", 3.20, 3.56), ("vanilla", 3.56, 4.04),
             ("vogue", 4.04, 4.30)),
    4.60: _w(("untuk", 4.64, 5.18)),
    5.46: _w(("pertama", 5.48, 5.80), ("kali,", 5.80, 5.98), ("siapa", 5.98, 6.22), ("yang", 6.22, 6.32),
             ("nak", 6.32, 6.46), ("beli,", 6.46, 6.92), ("aku", 7.00, 7.14), ("sarankan", 7.14, 7.56),
             ("yang", 7.56, 7.78), ("tu.", 7.78, 7.98)),
    8.00: _w(("Tapi", 8.02, 8.22), ("kita", 8.22, 8.46), ("ada", 8.46, 9.30), ("bauan", 9.66, 10.12),
             ("apa", 10.12, 10.26), ("lagi", 10.26, 10.46), ("ya?", 10.46, 10.60)),
    10.96: _w(("Wuih,", 11.00, 11.30), ("macam-macam", 11.30, 11.84), ("ada", 11.86, 12.08), ("honeydew,", 12.10, 13.02),
              ("ada", 13.26, 13.48), ("berry,", 13.48, 14.08), ("ada", 14.30, 14.50), ("moon", 14.50, 14.80),
              ("melon.", 14.80, 15.16), ("Semua", 15.88, 16.18), ("wangi-wangi", 16.18, 16.78), ("tau.", 16.78, 16.94)),
    17.02: _w(("Yang", 17.06, 17.24), ("best", 17.24, 17.48), ("dia", 17.48, 17.64), ("dapat", 17.64, 17.84),
              ("kurangkan", 17.84, 18.52), ("bau", 18.52, 18.76), ("badan", 18.76, 18.98)),
    18.98: _w(("hampa", 18.98, 19.16), ("bila", 19.16, 19.36), ("hampa", 19.36, 19.56), ("berpeluh.", 19.56, 20.56)),
    34.44: _w(("Pakai", 34.50, 34.84), ("sebulan", 34.88, 35.40), ("pun", 35.42, 35.56), ("tak", 35.56, 35.70),
              ("habis", 35.70, 35.94), ("lagi.", 35.94, 36.20)),
    48.06: _w(("Tahan", 48.22, 48.52), ("lama", 48.52, 48.74), ("tau,", 48.74, 48.92), ("banyak", 48.92, 49.22),
              ("ni.", 49.22, 49.42)),
    20.88: _w(("Belikan", 20.94, 21.34), ("untuk", 21.34, 21.52), ("suami,", 21.52, 21.88), ("itu", 21.88, 22.06),
              ("yang", 22.06, 22.20), ("paling", 22.20, 22.44), ("penting", 22.44, 22.82), ("sekali.", 22.82, 23.22)),
    25.10: _w(("Barulah", 25.14, 25.62), ("hampa", 25.62, 25.98)),
    26.80: _w(("makin", 26.86, 27.24), ("love-love", 27.24, 27.70), ("dengan", 27.70, 27.92), ("suami", 27.92, 28.14),
              ("hampa.", 28.14, 28.80)),
    28.98: _w(("Wangi", 29.32, 29.68), ("tau.", 29.68, 30.04), ("Ni,", 30.22, 30.36),
              ("hampa", 30.36, 30.56), ("gerak", 30.56, 30.72), ("laju-laju.", 30.72, 31.10)),
}
DROP = []
BREAK_BEFORE = {5.98, 7.00, 12.10, 13.26, 14.30, 15.88, 17.84, 18.98, 35.56, 21.88}   # forced chunk starts (source)
KEYWORDS = {"VANILLA", "VOGUE", "PERTAMA", "HONEYDEW", "BERRY", "MOON", "MELON", "WANGI-WANGI", "WANGI", "BAU",
            "BADAN", "BERPELUH", "SEBULAN", "HABIS", "TAHAN", "LAMA", "SUAMI", "LOVE-LOVE", "LAJU-LAJU", "SARANKAN"}

# ---------------------------------------------------------------- heads (face avoidance, two people)
# Head box (cap / hijab + face + veil + beard) from gridded proxy frames every 1s (fractions of the frame, x0, y0, x1,
# y1, master time). edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition
# keeps every graphic HEAD_MARGIN px clear of all of them. Checked by drawing them on the frames (work dir grid/).
HEADS = [
    # IMG_4852 man (selfie, head on the left half)
    (2, (0.00, 0.03, 0.50, 0.58)), (3, (0.00, 0.03, 0.47, 0.56)), (4, (0.00, 0.03, 0.46, 0.56)),
    (5, (0.00, 0.05, 0.32, 0.55)), (6, (0.00, 0.05, 0.38, 0.55)), (7, (0.00, 0.05, 0.48, 0.57)),
    (8, (0.00, 0.05, 0.34, 0.56)), (9, (0.00, 0.05, 0.42, 0.56)), (10, (0.00, 0.06, 0.50, 0.60)),
    # IMG_4852 woman
    (10.96, (0.20, 0.56, 0.64, 0.80)), (11, (0.15, 0.50, 0.62, 0.78)), (11.3, (0.10, 0.35, 0.55, 0.65)), (12, (0.04, 0.27, 0.65, 0.66)), (13, (0.08, 0.20, 0.62, 0.53)),
    (14, (0.30, 0.24, 0.80, 0.52)), (15, (0.58, 0.27, 1.00, 0.56)), (16, (0.36, 0.19, 0.88, 0.50)),
    (17, (0.30, 0.21, 0.80, 0.49)), (18, (0.30, 0.21, 0.82, 0.52)), (19, (0.45, 0.28, 0.90, 0.57)),
    (20, (0.38, 0.28, 0.92, 0.57)), (21, (0.38, 0.27, 0.96, 0.58)), (22, (0.40, 0.26, 0.93, 0.54)),
    (23, (0.46, 0.27, 0.94, 0.54)), (24, (0.44, 0.25, 0.88, 0.52)), (25, (0.40, 0.22, 0.88, 0.52)),
    (26, (0.36, 0.19, 0.85, 0.50)), (27, (0.38, 0.19, 0.88, 0.49)), (28, (0.40, 0.19, 0.91, 0.50)),
    (29, (0.35, 0.29, 0.80, 0.57)), (30, (0.35, 0.38, 0.75, 0.62)), (31, (0.00, 0.20, 0.50, 0.57)),
    # IMG_4849 man (glasses, face fills the top 3/4)
    (34, (0.00, 0.15, 0.60, 0.70)), (34.5, (0.00, 0.17, 0.56, 0.70)), (35, (0.00, 0.14, 0.56, 0.70)),
    (35.3, (0.00, 0.07, 0.60, 0.68)), (35.6, (0.00, 0.04, 0.68, 0.67)), (36, (0.12, 0.02, 1.00, 0.85)),
    # IMG_4849 woman
    (39, (0.18, 0.17, 0.85, 0.48)), (40, (0.24, 0.18, 0.72, 0.47)), (41, (0.31, 0.17, 0.87, 0.50)),
    (42, (0.31, 0.18, 0.80, 0.50)), (47, (0.26, 0.17, 0.83, 0.52)), (47.12, (0.28, 0.17, 0.83, 0.47)),
    (47.4, (0.24, 0.17, 0.83, 0.47)), (48, (0.24, 0.17, 0.83, 0.53)),
    (49, (0.42, 0.23, 0.83, 0.53)),
]
FACES = []
HEAD_PAD = 0.6          # samples are 1s apart (0.3-0.5s where the camera moves): look a little either side
# camera shot changes inside the sources: a head sample is only used for footage of the same shot
SHOT_CUTS = [10.80, 31.43, 36.90]
# preferred centres (px): cards in the top band, slim lines just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 300, 1368, 1440
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.055   # music.wav gain alone / under the voices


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
        shots = {sum(st >= x for x in SHOT_CUTS) for st in (s0, s1)}
        for st, (x0, y0, x1, y1) in HEADS:
            if s0 - HEAD_PAD <= st <= s1 + HEAD_PAD and sum(st >= x for x in SHOT_CUTS) in shots:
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
        if cur and ((len(cur) >= 5 or (chars > 30 and not tail)) or w.get("src") in BREAK_BEFORE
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
# scent colours, taken from each bottle's label stripe
SCENT = dict(v="#8A5534", b="#E0307F", m="#1FB8C9")


def graphics():
    """Few, compact labels (user rule): 4 soft cards in the top band, a scent-chip row, one slim line and the CTA.
    Nothing is drawn in the centre KEEP_OUT box; speaker changes get an edge-only "mist" accent."""
    labels, mists, sfx = [], [], []

    def lab(t0, t1, html, kick="", style="card", emoji="", sound="pop", vol=0.30, accent="v", py=None, px=None,
            chips=None, fs=None):
        """style 'card': kicker + rounded headline (may hold a <br>), prefers the top band.
        style 'line': one slim pill (dot + text), prefers the lower band above the captions.
        style 'chips': a row of scent chips that pop in one by one at chips[i]['t'] (top band)."""
        labels.append(dict(t0=t0, t1=t1, html=html, kick=kick, emoji=emoji, style=style, accent=SCENT[accent],
                           py=py or (LOW_Y if style == "line" else TOP_Y), px=px,
                           chips=chips or [], fs=fs, heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mist(block, accent, sound="mist", vol=0.22):
        t = BT[block]["t0"]
        mists.append(dict(t=t, color=SCENT[accent], heads=heads_for(t, t + 1.0)))
        sfx.append((sound, t - 0.10, vol))

    # hook: "Aku cuba yang vanilla vogue untuk pertama kali siapa yang nak beli, aku sarankan yang tu."
    lab(0.08, tl(7.98) + 0.12, 'Cuba yang<br><span class="v">Vanilla</span><br>dulu', "First time?",
        sound="sparkle", vol=0.20, accent="v")
    # "Wuih, macam-macam ada: honeydew, ada berry, ada moon melon."  scent chips pop in as they are named
    l0 = BT["list"]["t0"] + 0.15
    lab(l0, tl(15.16) + 0.55, "Pilih bau", style="chips", sound="bubble", vol=0.25,
        chips=[dict(name="Vanilla", color=SCENT["v"], t=l0),
               dict(name="Berry", color=SCENT["b"], t=tl(13.48) - 0.05),
               dict(name="Moon Melon", color=SCENT["m"], t=tl(14.50) - 0.05)])
    sfx += [("mist", tl(13.48) - 0.08, 0.26), ("mist", tl(14.50) - 0.08, 0.26)]
    # "Semua wangi-wangi tau."
    lab(tl(15.88) - 0.05, tl(16.94) + 0.35, "Semua wangi-wangi", style="card", emoji="✨", accent="b",
        sound="twinkle", vol=0.22)
    # "Yang best dia dapat kurangkan bau badan hampa bila hampa berpeluh."
    lab(tl(17.84) - 0.08, tl(20.56) + 0.2, "Kurang bau badan", "Bila berpeluh 💦", accent="m", sound="pop", vol=0.28)
    # "Pakai sebulan pun tak habis lagi." | "Tahan lama tau, banyak ni."   (starts on the woman's shot)
    sb = BT["sebulan"]
    lab(sb["t0"] + 0.86, BT["suami"]["t0"] + 0.45, "Sebulan pakai, tak habis lagi", style="line", emoji="⏳",
        accent="v", py=TOP_Y - 60, sound="pop", vol=0.28)
    # "Belikan untuk suami, itu yang paling penting sekali."
    lab(tl(21.52) - 0.05, tl(23.22) + 0.35, 'Hadiah untuk <span class="b">suami</span>', "Idea hadiah 💝",
        accent="b", sound="ding", vol=0.18)
    # CTA "Ni, hampa gerak laju-laju."
    lab(tl(30.22) - 0.05, BT["cta"]["t0"] + BT["cta"]["dur"] - 0.04, "Tekan beg kuning", style="line", emoji="👇",
        accent="b", sound="ding", vol=0.18, fs=29)
    mist("list", "b")
    mist("sebulan", "v")
    mist("suami", "m")
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, head="Pilih bau kegemaran", dots=[SCENT["v"], SCENT["b"], SCENT["m"]],
               line="Spray deodoran · natural based", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("shimmer", e0 - 0.02, 0.20))
    return labels, mists, end, sfx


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
    labels, mists, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, mists=mists, end=end,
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
        sys.exit(0)
    if "--graphics-only" not in sys.argv:      # --graphics-only: reuse out/base.mp4, re-render the overlay layer
        render_base(sfx)
    write_comp(data)
    render_hyperframes()
