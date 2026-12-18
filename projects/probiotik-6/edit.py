#!/usr/bin/env python3
"""Edit for the probiotic capsules ("probiotik"), probiotik series video 6, "postcard / airmail letter" look.
Angle: PESANAN MESRA. Combined from three clips (work dir build_comb.py -> master1080.mp4 / proxy.mp4):
  IMG_4860: [him, selfie camera] "Saya ada pesanan mesra sikit untuk siapa-siapa yang rajin add to cart tu kan?"
            -> camera swings to her: "Jangan simpan kat troli, terus check out."
  IMG_4856: jar close-up in her hand (music only) -> "Probiotik ni sangat-sangat bagus."
  IMG_4858: "Dia ada halal." (jar pushed to the camera)
  IMG_4860: her holding the jar (muted, 0.75x) -> end card.
The graphics layer is a HyperFrames (HTML + GSAP) composition in a postcard / airmail language: a perforated
postage stamp "PESANAN mesra" with a postmark that thumps on (hook), a postcard note "✗ Simpan kat troli" (struck
through on "troli") / "✓ Terus check out", a postcard title "POSKAD / Probiotik" on the jar beat, a ribbon chip
"♥ Sangat-sangat bagus", a blue airmail sticker "✓ ADA HALAL", tiny numbered stamps on cuts, a dashed airmail route
progress line with an envelope in the left strip (hidden whenever a face is near it), and an envelope end card
("Pesanan mesra" + "TERUS CHECK OUT" + red "TEKAN BEG KUNING 🛒"). Pacifico + Zilla Slab 500/700 (OFL, bundled);
airmail blue + red + cream, navy ink. Every word on screen is theirs or the generic product name.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(his face + cap in the hook; her white hijab + face veil + glasses); no price / promo / stock / urgency lines;
generic product name only; NO health claims; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are times of the combined master, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, stamp marks, end card + head (and jar) boxes for each (this script)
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
# Combined master (17.03s, frame-exact concat, see work dir build_comb.py; lav mic carries all speech):
#   0.00- 7.50  IMG_4860 0.00-7.50: him (selfie camera, cap + glasses) "Saya ada pesanan mesra sikit untuk siapa-siapa
#               yang rajin add to cart tu kan?" (the take starts inside "Saya": large-v3 hears "Saya ada" in every run,
#               medium "ada"), camera swing 4.4-5.2, her "Jangan simpan kat troli, terus check out." Cut at 7.50:
#               "laju-laju sebab apa produk ni dia last batch" follows (urgency/scarcity -> CUT); a 7.43/7.47 end loses
#               "out", 7.62 adds "lah". IMG_4860 7.62-18.40 (laju-laju, last batch, stok baru, harga makin naik,
#               harga promo, claim voucher, grab laju-laju) -> all CUT.
#   7.50- 9.77  IMG_4856 19.50-21.77: rear-camera jar close-up in her hand (MUTED: "Ni je, ha, tu. Okay, insyaAllah")
#   9.77-11.70  IMG_4856 8.63-10.57: "Probiotik ni sangat-sangat bagus." (start after "Ya Allah ... usus ni je",
#               end before "terus grab sekarang tengah promo"). Rest of IMG_4856 (tak berak, bagus untuk usus, promo,
#               last day promo, laju-laju) -> CUT.
#  11.70-13.53  IMG_4858 26.80-28.63: "Dia ada halal." (start after "Dan" and the cut "sangat-sangat berkesan";
#               audio ends 28.30 = 13.20, the rest of the jar push is music only)
#  13.53-17.03  IMG_4860 12.90-16.40: her holding the jar beside her face (MUTED price lines), used 0.75x for the end card
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK (him): "Saya ada pesanan mesra sikit untuk siapa-siapa yang rajin add to cart tu kan?" + camera swing
    dict(name="hook", a="same", v=[(0.00, 4.80, 1, 1.0)]),
    # her: "Jangan simpan kat troli, | terus check out."  (punch-in on "terus")
    dict(name="mesra", a="same", v=[(4.80, 6.58, 1, 1.0), (6.58, 7.50, 1, 1.08)]),
    # jar close-up in her hand, music only
    dict(name="spot", a=None, v=[(7.5333, 9.7333, 1, 1.0)]),
    # "Probiotik ni sangat-sangat bagus."
    dict(name="bagus", a="same", v=[(9.7667, 11.70, 1, 1.0)]),
    # "Dia ada halal."
    dict(name="halal", a="same", v=[(11.70, 13.20, 1, 1.0)]),
    # end card: rest of the jar push (music) + her holding the jar beside her face, 0.75x, music only
    dict(name="cta", a=None, v=[(13.20, 13.5333, 1, 1.0), (13.5667, 15.60, 0.75, 1.0)]),
]

# hand-checked words (combined times) from the energy envelope + medium + large-v3 cut tests (build_comb.py)
WORDS = [
    ("Saya", 0.00, 0.14), ("ada", 0.16, 0.30), ("pesanan", 0.32, 0.68), ("mesra", 0.70, 1.14), ("sikit", 1.16, 1.44),
    ("untuk", 1.46, 1.78), ("siapa-siapa", 1.80, 2.44), ("yang", 2.46, 2.68), ("rajin", 2.70, 3.02), ("add", 3.04, 3.18),
    ("to", 3.28, 3.42), ("cart", 3.48, 3.74), ("tu", 3.80, 4.02), ("kan?", 4.08, 4.62),
    ("Jangan", 5.22, 5.58), ("simpan", 5.60, 5.90), ("kat", 5.92, 6.06), ("troli,", 6.08, 6.54), ("terus", 6.60, 6.94),
    ("check", 6.96, 7.16), ("out.", 7.18, 7.48),
    ("Probiotik", 9.89, 10.39), ("ni", 10.51, 10.63), ("sangat-sangat", 10.65, 11.37), ("bagus.", 11.40, 11.69),
    ("Dia", 11.72, 12.00), ("ada", 12.02, 12.30), ("halal.", 12.32, 13.10),
]
BREAK_BEFORE = {1.16, 2.46, 3.80, 6.60, 10.65}   # forced caption chunk starts (combined times)
KEYWORDS = {"PESANAN", "MESRA", "CART", "TROLI", "CHECK", "OUT", "PROBIOTIK", "BAGUS", "HALAL"}

# ---------------------------------------------------------------- heads (face avoidance) + the jar close-ups
# Head boxes (his cap + face in the hook; her hijab crown to below the face veil, incl. glasses) read once from the
# gridded proxy sheets (work dir hookgrid.jpg / headgrid.jpg), fractions of the frame (x0, y0, x1, y1), padded HP.
_RAW = [
    (0.2, (0.00, 0.00, 0.50, 0.50)), (0.6, (0.00, 0.00, 0.56, 0.50)), (1.0, (0.00, 0.00, 0.38, 0.56)),
    (1.4, (0.00, 0.00, 0.35, 0.52)), (1.7, (0.00, 0.00, 0.32, 0.52)), (2.0, (0.00, 0.00, 0.48, 0.52)),
    (2.3, (0.00, 0.00, 0.62, 0.52)), (2.6, (0.00, 0.00, 0.58, 0.54)), (2.9, (0.00, 0.00, 0.58, 0.56)),
    (3.2, (0.00, 0.00, 0.85, 0.62)), (3.5, (0.00, 0.00, 1.00, 0.66)), (3.8, (0.00, 0.00, 1.00, 0.66)),
    (4.1, (0.00, 0.00, 0.92, 0.70)),
    (5.0, (0.40, 0.36, 0.80, 0.64)), (5.5, (0.40, 0.36, 0.80, 0.64)), (6.0, (0.38, 0.35, 0.80, 0.64)),
    (6.5, (0.36, 0.35, 0.78, 0.64)), (7.0, (0.34, 0.34, 0.76, 0.64)), (7.45, (0.34, 0.34, 0.76, 0.64)),
    (9.8, (0.00, 0.21, 0.42, 0.57)), (10.15, (0.08, 0.20, 0.48, 0.57)), (10.6, (0.18, 0.20, 0.55, 0.57)),
    (11.1, (0.24, 0.19, 0.60, 0.57)), (11.6, (0.27, 0.19, 0.62, 0.57)),
    (11.75, (0.46, 0.07, 1.00, 0.56)), (12.1, (0.52, 0.09, 1.00, 0.56)), (12.5, (0.58, 0.11, 1.00, 0.56)),
    (12.9, (0.55, 0.05, 1.00, 0.52)), (13.3, (0.58, 0.05, 1.00, 0.52)),
    (13.6, (0.36, 0.29, 0.80, 0.63)), (14.0, (0.36, 0.29, 0.80, 0.63)), (14.6, (0.34, 0.29, 0.80, 0.63)),
    (15.0, (0.44, 0.26, 0.84, 0.61)), (15.45, (0.47, 0.24, 0.86, 0.59)),
]
# the jar itself in the close-ups (no face there): kept clear too, unpadded
_JAR = [
    (7.55, (0.25, 0.20, 0.72, 0.68)), (7.8, (0.28, 0.24, 0.68, 0.66)), (8.4, (0.30, 0.24, 0.66, 0.66)),
    (9.0, (0.36, 0.24, 0.68, 0.66)), (9.6, (0.30, 0.24, 0.68, 0.66)),
    (11.75, (0.24, 0.36, 0.55, 0.66)), (12.5, (0.26, 0.36, 0.58, 0.66)), (12.9, (0.25, 0.22, 0.60, 0.66)),
    (13.3, (0.24, 0.10, 0.67, 0.67)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW] + _JAR
HEAD_PAD = 0.3          # samples are 0.3-0.6s apart: look a little further either side
# preferred centres (px): stamp / cards in the top band above the heads, captions low
TOP_Y, LOW_Y, CAP_Y = 270, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.07   # music.wav gain alone / under the voice
# airmail route progress line in the left strip (px): hidden whenever a head box comes within MARGIN of it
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
            # combined master: neighbouring clips are other shots, so never borrow a sample across the clip's own range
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
        end = min(end, BT["cta"]["t0"] + (0.5 if last else 0))   # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), postcard / airmail language, their words or the generic product name:
      - hook: perforated postage stamp "PESANAN / mesra" in the top-right band (his face + cap fill the left), a
        postmark thumps on at "mesra"; it leaves before his cap swings into that corner
      - "Jangan simpan kat troli, terus check out": postcard note in the top band, "✗ Simpan kat troli" struck through
        on "troli", then "✓ Terus check out" on "terus"
      - jar beat (music only): postcard title "POSKAD" + "Probiotik" with a small stamp (top band)
      - "sangat-sangat bagus": ribbon chip "♥ Sangat-sangat bagus" (top band)
      - "ada halal": blue airmail sticker "✓ ADA HALAL" (bottom band, above the captions)
      - end card: envelope panel "TERUS CHECK OUT | Pesanan mesra" + red "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small numbered stamps in the top-left corner."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.6)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK stamp (top-right), postmark on "mesra"
    lab("stamp", tl(0.32) - 0.04, 1.98, kick="PESANAN", main="mesra", px=CW - SAFE_R - 140, py=TOP_Y + 20,
        pm=tl(0.70) + 0.02, sound="pop", vol=0.22)
    sfx += [("pow", tl(0.70) + 0.02, 0.22), ("ding", tl(0.70) + 0.12, 0.12)]
    sfx.append(("whoosh", 4.45, 0.14))                                   # the camera swing to her
    # postcard note: ✗ Simpan kat troli (struck on "troli") / ✓ Terus check out
    lab("note", tl(5.60) - 0.05, bend("mesra") - 0.05, kick="PESANAN MESRA", l1="Simpan kat troli",
        l2="Terus check out", strike=tl(6.08), at2=tl(6.60) - 0.04, py=TOP_Y + 30, sound="whoosh", vol=0.16)
    sfx += [("tick", tl(6.08), 0.20), ("pop", tl(6.60) - 0.04, 0.26)]
    # jar beat: postcard title
    s0 = BT["spot"]["t0"]
    mark(s0, "02")
    lab("title", s0 + 0.14, bend("spot") - 0.05, kick="POSKAD", main="Probiotik", py=TOP_Y + 10, sound="whoosh", vol=0.18)
    sfx += [("ding", s0 + 0.40, 0.16)]
    mark(BT["bagus"]["t0"], "03")
    lab("chip", tl(10.65) - 0.06, bend("bagus") - 0.05, main="Sangat-sangat bagus", py=TOP_Y - 20)
    mark(BT["halal"]["t0"], "04")
    # the jar rises into the top band and her face fills the top-right here: the sticker sits low, above the captions
    lab("air", tl(12.02) - 0.05, bend("halal") - 0.04, main="ADA HALAL", hit=tl(12.32) - 0.02, py=LOW_Y,
        sound="pow", vol=0.20)
    sfx.append(("ding", tl(12.32), 0.16))
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.55      # the last caption ("Dia ada halal.") holds into the jar push, then the CTA comes in
    end = dict(t0=c0, t1=TOTAL, main="Pesanan mesra", head="TERUS CHECK OUT", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.18), ("pop", c0 + 0.02, 0.30), ("ding", c0 + 0.3, 0.18)]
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
