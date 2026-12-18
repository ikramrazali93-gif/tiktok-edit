"""Edit for the car-care odour spray ("spray pewangi kereta"), Triion folder video 1, "eco clean-up" look.
Angle: LEPAS BUANG SAMPAH. Combined from two clips (work dir build_comb.py -> master1080.mp4 / proxy.mp4):
  IMG_6976: [hook] "Lepas buang sampah, bonet jadi busuk. Korang spray je ni. Ya Allah, tu dia wangi!"
  IMG_6977: "Kita ni kan guna kereta ni untuk angkut sampah. Lepas tu bila dah buang sampah, bau tu masih melekat lah, hampa."
            -> "Refresh bau dia, hampa. Haa, hilang dah."
  IMG_6976: "Bau-bau kasut semua dah hilang."
  IMG_6977: "Dua botol pun tak puas-puas. Sangat berguna tau." -> "Tekan beg kuning" (J-cut over her holding the bottle,
            0.7x, end card).
The graphics layer is a HyperFrames (HTML + GSAP) composition in an eco clean-up language: a recycle-bin badge
"LEPAS BUANG / sampah" whose stink lines rise on "busuk" and get misted away on "spray" (hook), a leaf chip
"Tu dia, wangi!" with a sparkle on "wangi", a checklist pill that ticks "Angkut sampah" / "Buang sampah" and crosses
"Bau masih melekat", a spray tag "SPRAY PEWANGI KERETA | Refresh bau", a green "SANGAT BERGUNA" sticker with a tick
badge, small numbered recycle badges on cuts, a grey track + green fill progress line with a bin pin in the left strip
(hidden whenever a face is near it) and an end card ("SPRAY PEWANGI KERETA" + green "TEKAN BEG KUNING 🛒").
Bricolage Grotesque 800 + Outfit 600/700 (OFL, bundled); fresh green + grey, charcoal ink. Every word on screen is
hers or the generic product name; no label promises the smell is gone for good.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(her white hijab + face veil + glasses); no price / promo / stock / urgency lines; generic product name only;
NO safety / health claims; few compact labels; no full-screen wipes.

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
# Combined master (30.60s, frame-exact concat of generous handles, see build_comb.py; lav mic carries all speech):
#   0.00- 7.20  IMG_6976 0.00-7.20: hook "Lepas buang sampah, bonet jadi busuk. Korang spray je ni. Ya Allah, tu dia
#               wangi!" ("bonet": large-v3 "Bonnet", medium "bawang naik"; "tu dia": medium "tu kaya", large "Tori").
#               Cut 7.00+: "Korang, sekarang ni last batch ni tinggal last stock aje. Ambil laju-laju. Nanti takut harga
#               ni makin naik ... Ambil sekarang, dapat harga diskaun, harga promo. Ambil laju-laju." -> all CUT.
#   7.20-14.40  IMG_6977 0.00-7.20: "Kita ni kan guna kereta ni untuk angkut sampah. Lepas tu bila dah buang sampah, bau tu
#               masih melekat lah, hampa." ("ni kan": large-v3 on the source + medium on the preview) (cut 6.66: "Tak mahu, spr.. ni" unclear -> CUT)
#  14.40-20.40  IMG_6977 7.80-13.80: (8.4-10.8 her at the boot, no speech: unused) "Refresh bau dia, hampa. Haa, hilang dah."
#               Cut after: "Cepat-cepat. Ini siapa nak grab. Tekan beg kuning sekarang sebelum harga ni tamat. Ini stok
#               tak banyak. Ambil laju-laju. Siapa nak ambil tu." -> CUT (only "Tekan beg kuning" kept, below)
#  20.40-23.40  IMG_6976 20.00-23.00: "Bau-bau kasut semua dah hilang." (6976 18.36 "Sangat-sangat bermanfaat tau"
#               not used: same point as 6977's "Sangat berguna tau")
#  23.40-26.60  IMG_6977 23.60-26.80: "Dua botol pun tak puas-puas. Sangat berguna tau."
#  26.60-28.00  IMG_6977 16.20-17.60: "Tekan beg kuning" (16.53-17.13, before "sekarang sebelum harga ni tamat") AUDIO ONLY
#  28.00-30.60  IMG_6977 21.40-24.00: her holding the bottle at the open boot (MUTED "siapa nak ambil tu"; veil hides the lips)
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Lepas buang sampah, bonet jadi busuk. Korang spray je ni." | "Ya Allah," | "tu dia wangi!" (pauses trimmed)
    dict(name="hook", a="same", v=[(0.40, 4.10, 1, 1.0), (4.48, 5.06, 1, 1.08), (5.46, 6.90, 1, 1.0)]),
    # "Kita ni kan guna kereta ni" | "untuk angkut sampah." | "Lepas tu bila dah buang sampah, bau tu masih melekat lah, hampa."
    dict(name="kereta", a="same", v=[(7.88, 10.30, 1, 1.0), (10.62, 13.86, 1, 1.06)]),
    # "Refresh bau dia, hampa. Haa, hilang dah."
    dict(name="refresh", a="same", v=[(17.48, 19.80, 1, 1.0)]),
    # "Bau-bau kasut semua dah hilang."
    dict(name="kasut", a="same", v=[(20.84, 23.40, 1, 1.0)]),
    # "Dua botol pun tak puas-puas. Sangat berguna tau."
    dict(name="berguna", a="same", v=[(23.86, 26.22, 1, 1.0)]),
    # end card: "Tekan beg kuning" J-cut over her holding the bottle at the boot, then the same shot 0.7x, music only
    # (audio ends 27.5333 = src 17.13: the "s" of "sekarang" starts 17.14 and was heard as "kunis")
    dict(name="cta", a=[(26.9333, 27.5333)], v=[(28.20, 28.80, 1, 1.0)]),
    dict(name="tail", a=None, v=[(28.80, 30.50, 0.7, 1.0)]),
]

# hand-checked words (combined times) from the energy envelope + medium + large-v3 (build_comb.py)
WORDS = [
    ("Lepas", 0.48, 0.80), ("buang", 0.82, 1.00), ("sampah,", 1.04, 1.50), ("bonet", 1.62, 2.04), ("jadi", 2.08, 2.30),
    ("busuk.", 2.30, 2.82), ("Korang", 3.04, 3.26), ("spray", 3.46, 3.68), ("je", 3.72, 3.86), ("ni.", 3.86, 4.02),
    ("Ya", 4.56, 4.70), ("Allah,", 4.70, 4.94), ("tu", 5.60, 5.72), ("dia", 5.72, 5.88), ("wangi!", 5.90, 6.56),
    ("Kita", 8.02, 8.22), ("ni", 8.28, 8.42), ("kan", 8.42, 8.54), ("guna", 8.58, 8.90), ("kereta", 9.00, 9.32),
    ("ni", 9.36, 9.52), ("untuk", 9.56, 9.70), ("angkut", 9.72, 9.92), ("sampah.", 10.00, 10.26), ("Lepas", 10.68, 10.88), ("tu", 10.88, 11.02), ("bila", 11.02, 11.16),
    ("dah", 11.16, 11.28), ("buang", 11.28, 11.56), ("sampah,", 11.64, 11.92), ("bau", 11.94, 12.10), ("tu", 12.10, 12.20),
    ("masih", 12.22, 12.40), ("melekat", 12.44, 12.70), ("lah,", 12.88, 13.04), ("hampa.", 13.06, 13.60),
    ("Refresh", 17.52, 17.86), ("bau", 17.88, 18.04), ("dia,", 18.08, 18.22), ("hampa.", 18.24, 18.54),
    ("Haa,", 18.76, 19.12), ("hilang", 19.18, 19.56), ("dah.", 19.58, 19.72),
    ("Bau-bau", 20.88, 21.72), ("kasut", 21.78, 22.06), ("semua", 22.24, 22.46), ("dah", 22.46, 22.66), ("hilang.", 22.68, 23.20),
    ("Dua", 23.94, 24.16), ("botol", 24.18, 24.34), ("pun", 24.38, 24.48), ("tak", 24.52, 24.72), ("puas-puas.", 24.76, 25.12),
    ("Sangat", 25.16, 25.48), ("berguna", 25.50, 25.94), ("tau.", 25.98, 26.16),
]
BREAK_BEFORE = {1.62, 9.56, 11.94}   # forced caption chunk starts (combined times)
KEYWORDS = {"SAMPAH", "BUSUK", "SPRAY", "WANGI", "MELEKAT", "REFRESH", "KASUT", "BERGUNA"}

# ---------------------------------------------------------------- heads (face avoidance)
# Head boxes (her white hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheet
# (work dir headgrid.jpg / tailgrid.jpg), fractions of the frame (x0, y0, x1, y1) at combined times, padded HP.
_RAW = [
    (0.5, (0.04, 0.15, 0.50, 0.45)), (1.0, (0.04, 0.15, 0.50, 0.45)), (1.5, (0.00, 0.08, 0.48, 0.42)),
    (2.0, (0.04, 0.08, 0.50, 0.45)), (2.5, (0.00, 0.10, 0.48, 0.45)), (3.0, (0.02, 0.08, 0.50, 0.44)),
    (3.5, (0.00, 0.10, 0.45, 0.42)), (4.0, (0.00, 0.10, 0.45, 0.42)), (4.6, (0.00, 0.08, 0.42, 0.46)),
    (5.0, (0.00, 0.08, 0.42, 0.46)), (5.6, (0.00, 0.00, 0.65, 0.50)), (6.0, (0.00, 0.00, 0.66, 0.50)),
    (6.5, (0.00, 0.00, 0.66, 0.48)), (6.85, (0.00, 0.00, 0.66, 0.50)),
    (8.0, (0.12, 0.20, 0.58, 0.50)), (9.0, (0.08, 0.18, 0.52, 0.48)), (10.0, (0.12, 0.17, 0.55, 0.48)),
    (10.7, (0.15, 0.17, 0.58, 0.48)), (11.5, (0.22, 0.10, 0.62, 0.42)), (12.5, (0.22, 0.15, 0.62, 0.48)),
    (13.4, (0.28, 0.18, 0.68, 0.50)),
    (17.5, (0.02, 0.00, 0.62, 0.42)), (18.3, (0.10, 0.00, 0.75, 0.42)), (19.0, (0.25, 0.00, 0.85, 0.40)),
    (19.7, (0.00, 0.00, 0.60, 0.40)),
    (20.9, (0.18, 0.18, 0.62, 0.50)), (21.6, (0.00, 0.22, 0.72, 0.60)), (22.3, (0.22, 0.20, 0.68, 0.52)),
    (23.0, (0.12, 0.20, 0.55, 0.52)), (23.35, (0.08, 0.16, 0.55, 0.52)),
    (23.9, (0.32, 0.24, 0.68, 0.52)), (24.6, (0.28, 0.24, 0.66, 0.52)), (25.3, (0.22, 0.24, 0.62, 0.52)),
    (26.0, (0.22, 0.22, 0.60, 0.52)),
    (28.2, (0.08, 0.14, 0.62, 0.45)), (28.8, (0.20, 0.18, 0.62, 0.46)), (29.4, (0.26, 0.20, 0.66, 0.46)),
    (29.9, (0.28, 0.21, 0.68, 0.46)), (30.3, (0.30, 0.22, 0.70, 0.46)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.5          # samples are 0.5-1.0s apart: look a little further either side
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
        end = min(end, BT["cta"]["t0"])   # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), eco clean-up language, her words or the generic product name:
      - hook: recycle-bin badge "LEPAS BUANG / sampah" in the top-right band (she stands left); stink lines rise on
        "busuk", a mist puff + sparkle clears them on "spray"
      - "Ya Allah, tu dia wangi!": leaf chip, sparkle burst on "wangi" (she steps close: bottom band)
      - "angkut sampah ... buang sampah ... masih melekat": checklist pill ☑ Angkut sampah -> ☑ Buang sampah ->
        ☒ Bau masih melekat
      - "Refresh bau dia": spray tag "SPRAY PEWANGI KERETA | Refresh bau" with a mist puff
      - "Sangat berguna tau": green sticker "SANGAT BERGUNA" + lime tick badge on "berguna"
      - end card: "SPRAY PEWANGI KERETA" + green "TEKAN BEG KUNING 🛒" button (on "Tekan beg kuning")
    Nothing is drawn in the centre KEEP_OUT box; cuts get small numbered recycle badges (top corners, face-aware)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, n, sound="whoosh", vol=0.13):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.06, vol))

    # HOOK bin badge (top-right), stink lines on "busuk", mist + sparkle on "spray"
    lab("bin", tl(0.48) - 0.04, tl(4.02) + 0.12, kick="LEPAS BUANG", main="sampah", px=CW - SAFE_R - 150,
        py=TOP_Y + 20, stink=tl(2.30), spray=tl(3.46) - 0.02, sound="pop", vol=0.22)
    sfx += [("boing", tl(2.32), 0.10), ("whoosh", tl(3.44), 0.16), ("ding", tl(3.56), 0.10)]
    # "Ya Allah, tu dia wangi!": leaf chip, sparkle on "wangi"
    lab("chip", tl(4.56) - 0.05, bend("hook") - 0.05, main="Tu dia, wangi!", hit=tl(5.90), py=LOW_Y, sound="pop", vol=0.24)
    sfx.append(("ding", tl(5.92), 0.16))
    mark(BT["kereta"]["t0"], "02")
    # checklist pill (her head is high in this shot: bottom band)
    lab("check", tl(9.72) - 0.06, bend("kereta") - 0.05, py=LOW_Y, sound="whoosh", vol=0.14,
        rows=[dict(txt="Angkut sampah", mark="tick", at=tl(9.72) + 0.14), dict(txt="Buang sampah", mark="tick", at=tl(11.28)),
              dict(txt="Bau masih melekat", mark="cross", at=tl(12.44))])
    sfx += [("tick", tl(9.72) + 0.16, 0.20), ("tick", tl(11.30), 0.20), ("pow", tl(12.46), 0.14)]
    mark(BT["refresh"]["t0"], "03")
    lab("tag", tl(17.52) - 0.06, bend("refresh") - 0.05, kick="SPRAY PEWANGI KERETA", main="Refresh bau", py=LOW_Y,
        mist=tl(17.52) + 0.05, sound="whoosh", vol=0.16)
    sfx.append(("pop", tl(17.52) + 0.10, 0.18))
    mark(BT["kasut"]["t0"], "04")
    mark(BT["berguna"]["t0"], "05")
    lab("sticker", tl(24.76) - 0.05, bend("berguna") - 0.04, main="SANGAT BERGUNA", hit=tl(25.50) - 0.02, py=TOP_Y,
        sound="pop", vol=0.20)
    sfx += [("pow", tl(25.50) - 0.02, 0.18), ("ding", tl(25.52), 0.14)]
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.1       # the CTA plate comes in on "Tekan beg kuning", just after the last caption has left
    end = dict(t0=c0, t1=TOTAL, main="Lepas buang sampah", head="SPRAY PEWANGI KERETA", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=tl(27.38), pulse2=c0 + 1.3)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("ding", tl(27.40), 0.18)]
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
