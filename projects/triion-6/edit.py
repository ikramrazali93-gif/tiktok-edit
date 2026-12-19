"""Edit for the car-care odour spray ("spray pewangi kereta"), Triion folder video 6, "air-freshener tag" look.
Angle: SATU KERETA SEMERBAK. Voice source IMG_6982 (work140: master1080.mp4 / proxy.mp4), she sits in the car with the
bottle. Only ~8s of it is usable, so the video is built to > 15s with silent spraying / product footage under a
generated music bed (the b-roll is muted; no speech is taken from it):
  cold open (muted): IMG_6983 she sprays the back seat (pink bottle) + IMG_6980 she sprays a cushion
  -> "Ini spray saja dalam kereta. Terus bau satu kereta semerbak, fresh macam baru keluar daripada car wash.
      Sangat-sangat berguna."  (IMG_6982 5.14-13.82, two pauses trimmed)
  -> (muted) IMG_6980 close-up: she slips the bottle into the door pocket
  -> end card over IMG_6982 0.95-3.75 (she points at the bottle, muted, 0.85x).
CUT from IMG_6982: 0-5.1 "Jangan simpan, jangan terlalu (hijau?). Terus cekap sebelum harganya berubah tahu." (price /
urgency), "apa" filler, 13.9-18.1 "Ada bayi ke apa ke dia selamat sebab dia water-based" (safety claim), 18.8-21.1 "Terus
cekap, terus cekap. Jangan tunggu lama-lama." (urgency). Their pictures carry no price / claim text; only 0.95-3.75 is reused.
The graphics layer is a HyperFrames (HTML + GSAP) composition in a hanging air-freshener language: glossy black and hot
pink tags that hang on a string from the top safe line and swing in, a gloss sheen sweeping across them, scent waves,
mist dots and four-point sparkles, all at the edges:
a hook tag "SATU KERETA / Semerbak!" over the spray cold open, a product pill "SPRAY | pewangi kereta" (mist puffs on
"spray"), a little car-shaped freshener charm that swings in on "satu kereta" and bursts into scent waves on "semerbak", a
bubble pill "Fresh macam car wash!", a pink tag "SANGAT-SANGAT / Berguna!" over the door-pocket close-up, sparkle bursts
on cuts, a small scent-strip progress gauge at the lower-left edge, and the end card (chip "SPRAY PEWANGI KERETA" + pink
"TEKAN BEG KUNING 🛒").
Unbounded 800/900 + Red Hat Display 700/800/900 (OFL, bundled); hot pink + glossy black, white, blush.
Every word on screen is hers or the generic product name; no label promises the smell is gone for good.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover a face
(her white hijab + face veil + glasses); no price / promo / stock / urgency lines; generic product name only;
NO safety / health claims; few compact labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip named in the 5th field, default IMG_6982 = the proxy given):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, sparkle marks, end card + head boxes for each (this script)
  3. hf.mp4        - comp/index.html rendered by HyperFrames with base.mp4 as its muted video layer; the
                     composition places every graphic itself, scanning the safe area for the spot nearest its
                     preferred position that keeps a margin clear of every head box in its time window
  4. preview.mp4 / final.mp4 - hf.mp4 video + base.mp4 audio (preview is scaled to 720x1280)

Usage: python3 edit.py <work140/proxy.mp4|work140/master1080.mp4> <transcript.json> <sfx_dir> <out_dir> [--final]
         [--no-render | --graphics-only]
       (the b-roll is read from the sibling work dirs work141/ and work138/, same file name as the one given)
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
# picture sources: the voice clip (argv) + muted b-roll of the same product from the sibling work dirs
_ROOT = os.path.dirname(os.path.dirname(PROXY))
SRCS = {"6982": PROXY,
        "6983": os.path.join(_ROOT, "work141", os.path.basename(PROXY)),
        "6980": os.path.join(_ROOT, "work138", os.path.basename(PROXY))}

# ---------------------------------------------------------------- EDL
# IMG_6982 (22.0s, lav mic). Voice kept: 5.14-13.82 (two pauses trimmed). Everything else of it is cut.
#   5.14- 7.32  "Ini spray saja dalam kereta."  ("saja": medium; large-v3 "je" - the envelope shows two syllables;
#               "kereta": she says northern "reta")                      (7.32-7.62 pause trimmed)
#   7.62-12.44  "Terus bau satu kereta semerbak, fresh macam baru keluar daripada car wash." ("semerbak": medium
#               "semerbuk", large-v3 "semua bau"; "keluar": medium "kulak", large-v3 "pulang" = her northern "keluaq",
#               cf. IMG_6981/6984 "bau macam baru keluar daripada car wash")  (12.44-12.80 pause trimmed)
#  12.80-13.82  "Sangat-sangat berguna."  ("apa" tag 13.84-14.10 CUT)
#  CUT: 0.00-5.10 "Jangan simpan, jangan terlalu (hijau?). Terus cekap sebelum harganya berubah tahu." (price/urgency);
#       13.84-18.10 "apa. Ada bayi ke apa ke dia selamat sebab dia water-based." (safety claim); 18.80-21.10 "Terus
#       cekap, terus cekap. Jangan tunggu lama-lama." (urgency)
#   0.95- 3.75  her pointing at the bottle (picture of the cut opener, no text on screen), MUTED (the veil hides the
#               lips), 0.85x, under the end card
# b-roll (muted, music + SFX only): IMG_6983 25.00-26.25 she sprays the back seat; IMG_6980 4.85-5.95 she sprays a
#   cushion; IMG_6980 19.45-21.85 she slips the bottle into the door pocket (close-up, no face)
# v: list of (src_in, src_out, speed, zoom[, source]); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # COLD OPEN (muted): the pink bottle sprays the back seat, then a cushion
    dict(name="cold", a=None, v=[(25.00, 26.25, 1, 1.0, "6983"), (4.85, 5.95, 1, 1.0, "6980")]),
    # "Ini spray saja dalam kereta."
    dict(name="s1", a="same", v=[(5.14, 7.32, 1, 1.0)]),
    # "Terus bau satu kereta semerbak, fresh macam baru keluar daripada car wash."  (punch-in hides the jump)
    dict(name="s2", a="same", v=[(7.62, 12.44, 1, 1.08)]),
    # "Sangat-sangat berguna."
    dict(name="s3", a="same", v=[(12.80, 13.82, 1, 1.0)]),
    # (muted) close-up: the bottle goes into the door pocket
    dict(name="door", a=None, v=[(19.45, 21.85, 1, 1.0, "6980")]),
    # end card: she points at the bottle, 0.85x, music only
    dict(name="cta", a=None, v=[(0.95, 3.75, 0.85, 1.0)]),
]

# hand-checked words (source times) from the energy envelope + medium + large-v3 (work140/lv3.txt)
WORDS = [
    ("Ini", 5.22, 5.40), ("spray", 5.40, 5.80), ("saja", 5.86, 6.42), ("dalam", 6.44, 6.64), ("kereta.", 6.66, 7.26),
    ("Terus", 7.66, 8.18), ("bau", 8.20, 8.44), ("satu", 8.46, 8.70), ("kereta", 8.72, 9.38),
    ("semerbak,", 9.58, 10.20), ("fresh", 10.38, 10.58), ("macam", 10.60, 10.84), ("baru", 10.86, 11.16),
    ("keluar", 11.18, 11.42), ("daripada", 11.42, 11.72), ("car", 11.84, 12.02), ("wash.", 12.02, 12.40),
    ("Sangat-sangat", 12.86, 13.32), ("berguna.", 13.32, 13.80),
]
BREAK_BEFORE = {8.46, 10.38, 11.18}   # forced caption chunk starts (source times)
KEYWORDS = {"SPRAY", "SEMERBAK", "FRESH", "CAR", "WASH", "BERGUNA"}

# ---------------------------------------------------------------- heads (face avoidance)
# Head boxes (her white hijab crown to below the face veil, incl. glasses) read once from the gridded proxy sheets
# (work140 hg1-3.jpg every 0.5s + hx1/hx2.jpg at 360x640), fractions of the frame (x0, y0, x1, y1) at source times of
# that source, padded HP. IMG_6982: she sits left (head top-left, bottle right); 8.0-9.5 the camera swings right while
# she sprays (only the edge of her face at the left). IMG_6983 / IMG_6980 b-roll: her face at the right edge;
# IMG_6980 19.45-21.85 is a close-up of the door pocket (no face).
_RAW = [
    ("6982", 0.75, (0.00, 0.06, 0.50, 0.45)), ("6982", 1.00, (0.00, 0.10, 0.45, 0.45)),
    ("6982", 1.50, (0.00, 0.08, 0.48, 0.45)), ("6982", 2.00, (0.00, 0.06, 0.48, 0.44)),
    ("6982", 2.50, (0.00, 0.06, 0.46, 0.44)), ("6982", 3.00, (0.00, 0.06, 0.48, 0.44)),
    ("6982", 3.50, (0.00, 0.06, 0.48, 0.45)), ("6982", 4.00, (0.00, 0.08, 0.45, 0.45)),
    ("6982", 5.00, (0.00, 0.09, 0.44, 0.45)), ("6982", 5.50, (0.00, 0.10, 0.42, 0.45)),
    ("6982", 6.00, (0.00, 0.11, 0.42, 0.46)), ("6982", 6.50, (0.00, 0.13, 0.44, 0.48)),
    ("6982", 7.00, (0.00, 0.19, 0.36, 0.50)), ("6982", 7.50, (0.00, 0.21, 0.32, 0.52)),
    ("6982", 8.00, (0.00, 0.16, 0.30, 0.48)), ("6982", 8.50, (0.00, 0.18, 0.18, 0.46)),
    ("6982", 9.00, (0.00, 0.00, 0.28, 0.42)), ("6982", 9.50, (0.00, 0.00, 0.32, 0.34)),
    ("6982", 10.00, (0.00, 0.02, 0.48, 0.44)), ("6982", 10.50, (0.02, 0.05, 0.54, 0.44)),
    ("6982", 11.00, (0.06, 0.08, 0.56, 0.44)), ("6982", 11.50, (0.04, 0.08, 0.56, 0.44)),
    ("6982", 12.00, (0.04, 0.04, 0.55, 0.44)), ("6982", 12.50, (0.06, 0.04, 0.58, 0.44)),
    ("6982", 13.00, (0.10, 0.08, 0.62, 0.44)), ("6982", 13.50, (0.12, 0.06, 0.62, 0.45)),
    ("6982", 14.00, (0.14, 0.06, 0.62, 0.45)),
    ("6983", 25.00, (0.72, 0.08, 1.00, 0.48)), ("6983", 25.40, (0.82, 0.08, 1.00, 0.45)),
    ("6983", 25.80, (0.82, 0.08, 1.00, 0.45)), ("6983", 26.25, (0.66, 0.03, 1.00, 0.45)),
    ("6980", 4.75, (0.58, 0.04, 1.00, 0.50)), ("6980", 5.25, (0.62, 0.03, 1.00, 0.50)),
    ("6980", 5.75, (0.66, 0.03, 1.00, 0.50)), ("6980", 6.10, (0.70, 0.00, 1.00, 0.50)),
]
HP = 0.03
HEADS = [(s, t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for s, t, b in _RAW]
HEAD_PAD = 0.5          # samples are 0.5s apart: look a little further either side
# preferred centres (px): tags hang from the top band away from her head, pills low, captions lower
TOP_Y, LOW_Y, CAP_Y = 290, 1372, 1446
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.75, 0.08   # music.wav gain alone (it carries ~7s of b-roll) / under the voice
# scent-strip progress gauge at the lower-left edge (px): hidden whenever a head box comes within MARGIN of it
RULE_BOX = (SAFE_L, 1120, SAFE_L + 26, 1330)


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
            vclips.append(dict(s=s, e=e, sp=sp, z=z, t=t + dur, d=d, block=b["name"], src=v[4] if len(v) > 4 else "6982"))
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
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["door"]["t0"] - 0.1]
    for i, ch in enumerate(chunks):
        last = i + 1 == len(chunks)
        end = ch[-1]["e"] + (0.55 if last else 0.22)   # last line ends at the file end: hold it into the end card
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["door"]["t0"] + 0.05)   # speech ends at the door-pocket cut; its tag carries the last line
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), hanging air-freshener language, her words or the generic product name:
      - cold open (muted spray shots, her face at the right edge): black glossy hook tag "SATU KERETA / Semerbak!"
        swings in on its string top-left, mist puffs + sparkles on the sprays, re-swings on the second shot
      - "Ini spray saja dalam kereta": product pill "SPRAY | pewangi kereta" (mist puffs on "spray", "saja")
      - "Terus bau satu kereta semerbak": a little car-shaped freshener charm swings in (top right) on "satu kereta"
        and bursts into scent waves + sparkles on "semerbak" (no text)
      - "fresh macam baru keluar daripada car wash": bubble pill "Fresh macam car wash!" (bubbles pop on "car wash")
      - door-pocket close-up (muted): pink glossy tag "SANGAT-SANGAT / Berguna!" (her last line)
      - end card: chip "SPRAY PEWANGI KERETA" + pink "TEKAN BEG KUNING 🛒" button
    Nothing is drawn in the centre KEEP_OUT box; cuts get small sparkle bursts (top corners, face-aware)."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, max(0.0, t0 - 0.03), vol))

    def mark(t, n, sound="shine", vol=0.10):
        marks.append(dict(t=t, n=n, heads=heads_for(t, t + 0.75)))
        sfx.append((sound, t - 0.04, vol))

    cold2 = BT["cold"]["t0"] + 1.25            # second cold-open shot (the cushion)
    # HOOK tag (top-left, her face is at the right edge in both spray shots)
    lab("hook", 0.0, bend("cold") - 0.03, kick="SATU KERETA", main="Semerbak!", hit=cold2,
        puffs=[0.22, 0.62, cold2 + 0.22, cold2 + 0.6], px=SAFE_L + 260, py=SAFE_T, maxw=560, sound="whoosh", vol=0.12)
    sfx += [("psst", 0.20, 0.16), ("psst", 0.60, 0.14), ("pop", 0.30, 0.18), ("shine", 0.62, 0.10),
            ("psst", cold2 + 0.20, 0.15), ("psst", cold2 + 0.58, 0.13), ("ding", cold2 + 0.05, 0.10)]
    # product pill (bottom band): puffs on "spray", "saja"
    lab("pill", tl(5.22) - 0.06, bend("s1") - 0.04, icon="spray", kick="SPRAY", main="pewangi kereta",
        puffs=[tl(5.42), tl(5.88)], py=LOW_Y, sound="pop", vol=0.18)
    sfx += [("psst", tl(5.42), 0.12), ("tick", tl(5.44), 0.10), ("psst", tl(5.88), 0.10)]
    # car charm (top right): swings in on "satu kereta", scent waves + sparkles on "semerbak"
    lab("charm", tl(8.46) - 0.10, tl(10.24), hit=tl(9.58) - 0.02, px=CW - SAFE_R - 140, py=SAFE_T,
        sound="whoosh", vol=0.10)
    sfx += [("tick", tl(8.72), 0.10), ("ding", tl(9.58), 0.14), ("shine", tl(9.62), 0.12)]
    # bubble pill (bottom band): bubbles pop on "car wash"
    lab("pill", tl(10.38) - 0.06, bend("s2") - 0.04, icon="bubbles", main="Fresh macam car wash!",
        puffs=[tl(10.40), tl(11.86)], py=LOW_Y, sound="pop", vol=0.18)
    sfx += [("pop", tl(11.86), 0.12), ("pop", tl(12.04), 0.10)]
    mark(BT["s3"]["t0"], "01")
    # pink tag over the door-pocket close-up (no face): her last line
    d0 = BT["door"]["t0"]
    lab("tag", d0 + 0.06, bend("door") - 0.05, kick="SANGAT-SANGAT", main="Berguna!", hit=d0 + 0.75,
        px=SAFE_L + 260, py=SAFE_T, sound="whoosh", vol=0.14)
    sfx += [("pop", d0 + 0.30, 0.16), ("ding", d0 + 0.77, 0.12)]
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.06
    end = dict(t0=c0, t1=TOTAL, main="Satu kereta semerbak", head="SPRAY PEWANGI KERETA", no="",
               cta="TEKAN BEG KUNING 🛒", heads=heads_for(c0, TOTAL), pulse=c0 + 0.55, pulse2=c0 + 1.15)
    sfx += [("whoosh", e0 - 0.04, 0.16), ("pop", c0 + 0.02, 0.30), ("shine", c0 + 0.5, 0.10), ("ding", c0 + 0.57, 0.14)]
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
