#!/usr/bin/env python3
"""Edit for the car odour spray ("spray pewangi kereta"), triion series video 2 ("Jangan biar kereta bau busuk"),
"car-wash foam" look. Single take IMG_6978 (open car boot outdoors): "Jangan biar kereta hampa bau busuk, jadi sarang
lipas, nanti orang nak naik pun tak lalu hampa. Ni spray ni je. | Ni bau dia fresh macam hampa baru keluar daripada
car wash tu. | Best dia, | bau dia fresh, itulah sangat-sangat berguna. Tekan dekat beg kuning bawah sekarang."
The graphics layer is a HyperFrames (HTML + GSAP) composition: white foam-plate captions (soap bubbles sitting on the
top edge, aqua bubble pill behind the spoken word, aqua rinse bar); the hook line is a bigger aqua car-wash sign in
the bottom band (two lines, navy pill on the spoken word, stink squiggles over "busuk" that a squeegee wipes away);
round soap-bubble badges in the top-left gutter beside her head ("JADI SARANG LIPAS?" with a crossed cockroach,
"FRESH" + "CAR WASH" pair, "SANGAT BERGUNA" with a check), a squeegee-revealed product tag ("NI JE!" chip, generic
spray bottle, "Spray pewangi kereta"); squeegee wipes down the left edge strip on the jump cuts; soap bubbles rising
in the bottom-left edge strip; a thin rinse-line progress bar just under the clean centre with a mini squeegee riding
its front; end card = kicker chip "SPRAY PEWANGI KERETA" + aqua "TEKAN BEG KUNING 🛒" button with foam bubbles.
Titan One + M PLUS Rounded 1c 700/800 (OFL, bundled); white, aqua, deep aqua, navy ink.
User rules: MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and animation; never cover her face
(white hijab + face veil + glasses); no price / promo / urgency lines; no safety / health claims ("water based,
jadi tak bahaya" is cut); generic product name only (no brand); few compact labels; no full-screen wipes (squeegee
wipes stay in the edge strips / inside a label).

Pipeline (all times in BLOCKS are source times of <work>/master1080.mp4 = proxy.mp4 timeline):
  1. base.mp4      - cut video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, wipes, end card + her head boxes for each (this script)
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
# Source = IMG_6978 (28.9s). Cut tests: 20 ms voice-band energy (quiet runs) + large-v3 on each exact range.
#    1.78- 9.92  "Jangan biar kereta hampa bau busuk, jadi sarang lipas, nanti orang nak naik pun tak lalu hampa.
#                 Ni spray ni je."  (1.78 = quiet before the soft "J"; 9.92 = quiet 9.89-9.97 after "je")
#    9.92-10.83  CUT "Haa, tu," (filler)              10.83 = quiet 10.82-10.84 before the soft "ni"
#   10.83-14.12  "Ni bau dia fresh macam hampa baru keluar daripada car wash tu."  (14.12 = quiet 14.11-14.21)
#   14.12-19.42  CUT "Order hampa, stok gerak… Ya Allah, ni pun tengah ada harga promo"  (order / stock / PRICE)
#   19.42-20.50  "Best dia,"   (19.42 = after the "promo" tail, quiet 19.27-19.44; 20.50 = quiet 20.48-20.51)
#   20.50-24.12  CUT "dia daripada water based, jadi tak bahaya. Lepas tu" (safety claim; label not legible)
#   24.12-28.60  "bau dia fresh, itulah sangat-sangat berguna. Tekan dekat beg kuning bawah sekarang."
#                (24.12 = quiet 24.09-24.16; 27.33 = quiet 27.31-27.34 splits the CTA block; 28.60 = end of voice)
#   28.60-28.88  silent tail at 0.4x under the end card
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    dict(name="hook", a="same", v=[(1.78, 9.92, 1, 1.0)]),
    dict(name="fresh", a="same", v=[(10.83, 14.12, 1, 1.0)]),
    dict(name="best", a="same", v=[(19.42, 20.50, 1, 1.0)]),
    dict(name="berguna", a="same", v=[(24.12, 27.33, 1, 1.0)]),
    dict(name="cta", a="same", v=[(27.33, 28.60, 1, 1.0)]),
    dict(name="tail", a=None, v=[(28.60, 28.88, 0.4, 1.0)]),
]


# hand-checked words (source times) from the 20 ms voice-band energy bursts + large-v3 word times
WORDS = [
    ("Jangan", 2.18, 2.46), ("biar", 2.46, 2.76), ("kereta", 2.76, 3.26), ("hampa", 3.26, 3.46), ("bau", 3.46, 3.84),
    ("busuk,", 3.84, 4.42), ("jadi", 4.42, 4.68), ("sarang", 4.68, 5.12), ("lipas,", 5.12, 5.64),
    ("nanti", 5.64, 5.94), ("orang", 5.94, 6.10), ("nak", 6.10, 6.42), ("naik", 6.42, 6.78), ("pun", 6.78, 7.08),
    ("tak", 7.08, 7.40), ("lalu", 7.40, 8.06), ("hampa.", 8.06, 8.40),
    ("Ni", 8.72, 8.96), ("spray", 9.02, 9.44), ("ni", 9.46, 9.62), ("je.", 9.64, 9.88),
    ("Ni", 10.84, 11.26), ("bau", 11.29, 11.74), ("dia", 11.76, 11.86), ("fresh,", 11.86, 12.04),
    ("macam", 12.04, 12.40), ("hampa", 12.40, 12.58), ("baru", 12.58, 12.72), ("keluar", 12.72, 12.92),
    ("daripada", 12.92, 13.16), ("car", 13.16, 13.34), ("wash", 13.34, 13.62), ("tu.", 13.62, 13.95),
    ("Best", 19.44, 19.90), ("dia,", 20.16, 20.44),
    ("bau", 24.14, 24.38), ("dia", 24.38, 24.58), ("fresh,", 24.60, 25.10),
    ("itulah,", 25.30, 26.08), ("sangat-sangat", 26.10, 26.80), ("berguna.", 26.80, 27.28),
    ("Tekan", 27.36, 27.62), ("dekat", 27.62, 27.76), ("beg", 27.78, 27.88), ("kuning", 27.88, 28.08),
    ("bawah", 28.10, 28.32), ("sekarang.", 28.34, 28.58),
]
HOOK_END = 4.42        # the hook line "Jangan biar kereta hampa | bau busuk," is one two-line car-wash sign
HOOK_BR = {3.46}       # line break before "bau"
BREAK_BEFORE = {5.64, 7.08, 12.04, 12.92, 25.30}   # "jadi sarang lipas, | nanti orang nak naik pun | tak lalu
                       # hampa." / "Ni bau dia fresh, | macam hampa baru keluar | daripada car wash tu." / "… fresh, | itulah"
SKIP_CHUNKS = set()
KEYWORDS = {"BUSUK", "LIPAS", "SPRAY", "FRESH", "CAR", "WASH", "BERGUNA"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head box (hijab crown to below the face veil, incl. glasses) read once from 0.4s gridded 270x480 proxy strips
# (work dir hg/hook.jpg, s1-s5.jpg), fractions of the frame (x0, y0, x1, y1), padded HP. At 1.8s the camera is still
# swinging from the car boot to her (head entering on the left).
_RAW = [
    (1.8, (0.00, 0.22, 0.22, 0.47)), (2.0, (0.00, 0.22, 0.30, 0.47)), (2.4, (0.30, 0.25, 0.66, 0.49)),
    (2.8, (0.31, 0.25, 0.67, 0.48)), (3.2, (0.42, 0.24, 0.78, 0.50)), (3.6, (0.40, 0.17, 0.80, 0.49)),
    (4.0, (0.33, 0.16, 0.76, 0.48)), (4.4, (0.36, 0.13, 0.76, 0.48)), (4.8, (0.43, 0.11, 0.82, 0.48)),
    (5.2, (0.50, 0.13, 0.92, 0.48)), (5.6, (0.54, 0.15, 0.92, 0.48)), (6.0, (0.54, 0.15, 0.94, 0.48)),
    (6.4, (0.46, 0.13, 0.90, 0.48)), (6.8, (0.42, 0.11, 0.82, 0.48)), (7.2, (0.40, 0.11, 0.81, 0.48)),
    (7.6, (0.39, 0.11, 0.78, 0.48)), (8.0, (0.39, 0.11, 0.76, 0.48)), (8.4, (0.39, 0.12, 0.81, 0.48)),
    (8.8, (0.41, 0.14, 0.76, 0.48)), (9.2, (0.37, 0.13, 0.74, 0.48)), (9.6, (0.35, 0.15, 0.72, 0.48)),
    (10.0, (0.35, 0.16, 0.72, 0.48)), (10.9, (0.37, 0.18, 0.72, 0.48)), (11.3, (0.28, 0.17, 0.65, 0.48)),
    (11.7, (0.26, 0.18, 0.65, 0.48)), (12.1, (0.28, 0.19, 0.67, 0.48)), (12.5, (0.29, 0.20, 0.69, 0.48)),
    (12.9, (0.31, 0.19, 0.71, 0.48)), (13.3, (0.29, 0.19, 0.69, 0.48)), (13.7, (0.28, 0.19, 0.65, 0.48)),
    (14.1, (0.11, 0.22, 0.48, 0.49)),
    (19.4, (0.05, 0.22, 0.48, 0.49)), (19.8, (0.07, 0.19, 0.45, 0.48)), (20.2, (0.15, 0.15, 0.50, 0.48)),
    (20.6, (0.24, 0.14, 0.61, 0.48)),
    (24.1, (0.31, 0.17, 0.67, 0.48)), (24.5, (0.31, 0.17, 0.69, 0.48)), (24.9, (0.29, 0.18, 0.67, 0.48)),
    (25.3, (0.28, 0.16, 0.65, 0.48)), (25.7, (0.26, 0.16, 0.63, 0.48)), (26.1, (0.28, 0.15, 0.65, 0.48)),
    (26.5, (0.31, 0.14, 0.69, 0.48)), (26.9, (0.33, 0.17, 0.71, 0.48)), (27.3, (0.31, 0.17, 0.69, 0.48)),
    (27.7, (0.37, 0.18, 0.72, 0.48)), (28.1, (0.41, 0.18, 0.76, 0.48)), (28.5, (0.44, 0.19, 0.80, 0.48)),
    (28.9, (0.46, 0.19, 0.82, 0.49)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.4          # samples are 0.4s apart: look a little further either side
# preferred centres (px): badges in the top-left gutter beside her head, captions / end card low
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
    """Few, compact labels (user rule), car-wash foam language, her words or the generic product name only:
      - hook: the first caption is a two-line aqua car-wash sign in the bottom band (captions.hook)
      - "jadi sarang lipas": soap-bubble badge (top-left gutter) "JADI / SARANG / LIPAS?" with a crossed cockroach
      - "Ni spray ni je.": squeegee-revealed tag (top-left) "NI JE!" chip, generic spray bottle, "Spray pewangi kereta"
      - "Ni bau dia fresh … car wash tu.": bubble pair (top-left) "FRESH" (sparkles) then "CAR WASH" (car + suds)
      - "itulah sangat-sangat berguna": bubble badge (top-left) "SANGAT / BERGUNA", check pops on "berguna"
      - end card: kicker chip "SPRAY PEWANGI KERETA" + aqua "TEKAN BEG KUNING 🛒" button (bottom band)
    Nothing is drawn in the centre KEEP_OUT box; each jump cut gets a squeegee wipe down the left edge strip."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="pop", vol=0.22, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def mark(t, sound="squeak", vol=0.13):
        marks.append(dict(t=t, heads=heads_for(t, t + 0.7)))
        sfx.append((sound, t - 0.01, vol))

    # hook sign (caption 0): suds + squeegee squeak as it wipes in, squeak again as it is wiped off
    sfx += [("bubbles", 0.03, 0.20), ("squeak", 0.06, 0.12)]
    # "jadi sarang lipas" bubble
    b0 = tl(4.62) - 0.08
    lab("bubble", b0, tl(7.30), kind="roach", d=226, lines=[("k", "JADI"), ("m", "SARANG"), ("l", "LIPAS?")],
        sound="pop", vol=0.26)
    sfx += [("pop", tl(7.30) - 0.14, 0.12)]
    # "Ni spray ni je." tag
    g0 = tl(8.72) - 0.06
    lab("tag", g0, bend("hook") - 0.05, chip="NI JE!", main="Spray", sub=["pewangi", "kereta"], chip_at=tl(9.64) - 0.02,
        sound="squeak", vol=0.15)
    sfx += [("tick", tl(9.64) - 0.02, 0.22)]
    # "fresh … car wash" bubble pair
    f0, c0 = tl(11.86) - 0.06, tl(13.16) - 0.06
    lab("duo", f0, tl(13.66), a=dict(kind="sparkle", d=142, lines=[("f", "FRESH")]),
        b=dict(kind="car", d=136, lines=[("s", "CAR"), ("s", "WASH")]), b_at=c0, sound="pop", vol=0.24)
    sfx += [("ding", f0 + 0.08, 0.08), ("pop", c0, 0.22), ("bubbles", c0 + 0.04, 0.14)]
    # "sangat-sangat berguna" bubble, check on "berguna"
    s0, ck = tl(26.10) - 0.06, tl(26.80) - 0.02
    lab("bubble", s0, tl(28.10), kind="thumb", d=144, lines=[("s2", "SANGAT"), ("s2", "BERGUNA")], check_at=ck,
        sound="pop", vol=0.24)
    sfx += [("tick", ck, 0.24)]
    # squeegee wipes on the jump cuts (left edge strip only)
    for name in ("fresh", "best", "berguna"):
        mark(BT[name]["t0"])
    e0 = BT["cta"]["t0"]
    c0 = e0 + 0.10
    end = dict(t0=c0, t1=TOTAL, kicker="SPRAY PEWANGI KERETA", cta="TEKAN BEG KUNING 🛒",
               heads=heads_for(c0, TOTAL), pulse=c0 + 0.7, pulse2=c0 + 1.25)
    sfx += [("whoosh", e0 - 0.04, 0.14), ("pop", c0 + 0.02, 0.28), ("ding", c0 + 0.3, 0.16)]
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
