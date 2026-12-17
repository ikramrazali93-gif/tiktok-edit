#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 8 (IMG_4874),
"8-bit arcade" look. Angle: RUNSING? The feeling of being fed up (cicak + tahi cicak + tahi lipas + bau) and the
simple answer in one box (perangkap + gam + umpan): "Yang mana runsing-runsing tu, cicak banyak, tahi cicak pula
banyak, ya Allah, tahi lipas banyak, bau pula kan? Nah ni, beli ni perangkap lipas ni, dapat banyak ni, 10 pieces
satu kotak ni. Dapat sekali dengan perangkap gam ni dan juga dapat dia punya umpan. Senanglah nak hapuskan, banteras
keturunan-keturunan cicak dengan lipas." The graphics layer is a HyperFrames (HTML + GSAP) composition: a pixel-art
HUD in the left edge strip (MISI / LV / SKOR counter that ticks up each time she names a thing / segmented time bar),
black RPG dialog-box captions with a neon-green pixel border and a magenta cursor block on the spoken word, a typed
"RUNSING?" title box for the hook, pixel cicak and lipas sprites on the top/left edge only (droppings pellets on
"tahi", stink lines on "bau"), dialog labels ITEM BARU / x10 / BONUS slots GAM + UMPAN / LEVEL UP!, HUD flashes on
cuts, PRESS-START style end card. Press Start 2P (short tags, HUD) + VT323 (captions, dialog text), OFL, bundled.
Black + neon green + magenta + yellow.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo lines (none in this clip);
generic product name only; no claims beyond what she says (no label about elimination or health); few compact
labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + chiptune bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, HUD events, end card + her head boxes for each (this script)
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
# One 27.2s take: she stands by a white pillar outdoors, holding the red paper-house trap, the strip of bait sachets
# and the green box. Lav mic carries all speech. East-coast dialect ("hok" = yang, "cicok" = cicak, "lipah" = lipas).
# Speech (Whisper medium + one large-v3 pass, word edges from a 20 ms level envelope):
#   1.32-5.64  "Yang mana runsing-runsing tu, cicak banyak, tahi cicak pula banyak, ya Allah,"   HOOK (original opening)
#              ("Hok mana"; "runsing" large-v3; "tahi" heard as "tak" by both models: UNCERTAIN, context = droppings)
#   5.68-6.90  "tahi cicak banyak,"  (repeat)                                   -> CUT
#   6.94-10.28 "tahi lipas banyak, bau pula kan?"  ("lipah"; "banyaaak" and "kaaan?" drawn out)
#   10.30-10.58 "Nah ni,"
#   10.74-11.17 one unclear word ("ambo/ampun/pembe-")                           -> CUT
#   11.23-15.18 "beli ni perangkap lipas ni, dapat banyak ni, 10 pieces satu kotak ni."
#   15.68-16.70 "Dapat sekali dengan" | 16.72-17.18 pause + breathy false start  -> CUT
#   17.20-19.76 "perangkap gam ni dan juga dapat dia punya umpan."
#   19.88-20.80 "Haa" (filler)                                                    -> CUT
#   20.81-25.63 "Senanglah nak hapuskan, banteras keturunan-keturunan cicak dengan lipas,"  (/s/ from 20.81)
#   25.70-26.10 "okey?"                                                           -> CUT (end card picture, music only)
# No price / promo / voucher words anywhere in this clip.
# Her face is behind the veil, so small jump cuts are masked by a zoom change on the cut.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Yang mana runsing-runsing tu, cicak banyak, | tahi cicak pula banyak, ya Allah," (punch-in on "tahi")
    dict(name="hook", a="same", v=[(1.30, 3.72, 1, 1.0), (3.72, 5.66, 1, 1.05)]),
    # "tahi lipas banyak, | bau pula kan?" (punch-in on "bau")
    dict(name="lipas", a="same", v=[(6.91, 8.60, 1, 1.0), (8.60, 10.29, 1, 1.06)]),
    # "Nah ni, | beli ni perangkap lipas ni, dapat banyak ni, 10 pieces satu kotak ni."
    dict(name="beli", a="same", v=[(10.29, 10.60, 1, 1.0), (11.19, 15.22, 1, 1.05)]),
    # "Dapat sekali dengan | perangkap gam ni dan juga dapat dia punya umpan."
    dict(name="gam", a="same", v=[(15.65, 16.73, 1, 1.0), (17.17, 19.79, 1, 1.05)]),
    # "Senanglah nak hapuskan, | banteras keturunan-keturunan cicak dengan lipas,"
    dict(name="senang", a="same", v=[(20.81, 23.44, 1, 1.0), (23.44, 25.66, 1, 1.05)]),
    # end card: she holds up the trap and the box, slowed a little, music only
    dict(name="cta", a=None, v=[(25.66, 27.20, 0.6, 1.0)]),
]


# hand-checked words (source times); standard spelling for dialect words ("hok" = yang, "cicok" = cicak,
# "lipah" = lipas)
WORDS = [
    ("Yang", 1.34, 1.58), ("mana", 1.60, 1.94), ("runsing-runsing", 2.04, 2.68), ("tu,", 2.72, 2.86),
    ("cicak", 2.92, 3.34), ("banyak,", 3.38, 3.70), ("tahi", 3.74, 3.88), ("cicak", 3.90, 4.28), ("pula", 4.30, 4.46),
    ("banyak,", 4.48, 4.82), ("ya", 4.94, 5.16), ("Allah,", 5.18, 5.62),
    ("tahi", 6.94, 7.18), ("lipas", 7.26, 7.52), ("banyak,", 7.54, 8.58), ("bau", 8.62, 8.98), ("pula", 9.02, 9.60),
    ("kan?", 9.64, 10.28),
    ("Nah", 10.30, 10.44), ("ni,", 10.46, 10.58), ("beli", 11.23, 11.58), ("ni", 11.60, 11.78),
    ("perangkap", 11.86, 12.20), ("lipas", 12.22, 12.54), ("ni,", 12.56, 12.84), ("dapat", 12.86, 13.18),
    ("banyak", 13.20, 13.42), ("ni,", 13.44, 13.62), ("10", 13.78, 14.02), ("pieces", 14.04, 14.38),
    ("satu", 14.40, 14.78), ("kotak", 14.80, 15.06), ("ni.", 15.08, 15.18),
    ("Dapat", 15.68, 16.04), ("sekali", 16.06, 16.40), ("dengan", 16.42, 16.70),
    ("perangkap", 17.20, 17.88), ("gam", 17.90, 18.12), ("ni", 18.14, 18.32), ("dan", 18.34, 18.60),
    ("juga", 18.62, 18.82), ("dapat", 18.84, 19.14), ("dia", 19.18, 19.32), ("punya", 19.34, 19.48),
    ("umpan.", 19.50, 19.76),
    ("Senanglah", 20.86, 21.40), ("nak", 21.42, 21.68), ("hapuskan,", 21.70, 22.30), ("banteras", 22.74, 23.40),
    ("keturunan-keturunan", 23.44, 24.56), ("cicak", 24.60, 24.86), ("dengan", 24.88, 25.14), ("lipas.", 25.16, 25.63),
]
BREAK_BEFORE = {2.92, 3.74, 4.94, 6.94, 8.62, 11.86, 12.86, 13.78, 17.20, 18.84, 22.74, 24.60}   # forced chunk starts
KEYWORDS = {"RUNSING-RUNSING", "CICAK", "TAHI", "LIPAS", "BAU", "PERANGKAP", "10", "KOTAK", "GAM", "UMPAN",
            "SENANGLAH"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (hijab crown to below the face veil, incl. glasses) read once from a gridded proxy sheet
# (work dir headgrid.jpg, 1 frame/s at src i+0.5), fractions of the frame (x0, y0, x1, y1), padded HP each side.
_RAW = [
    (0.5, (0.42, 0.07, 0.82, 0.31)), (1.5, (0.30, 0.04, 0.68, 0.30)), (2.5, (0.42, 0.00, 0.84, 0.27)),
    (3.5, (0.12, 0.00, 0.70, 0.27)), (4.5, (0.30, 0.00, 0.88, 0.28)), (5.5, (0.27, 0.00, 0.85, 0.28)),
    (6.5, (0.22, 0.00, 0.73, 0.29)), (7.5, (0.18, 0.00, 0.69, 0.31)), (8.5, (0.12, 0.00, 0.66, 0.32)),
    (9.5, (0.19, 0.00, 0.70, 0.31)), (10.5, (0.34, 0.11, 0.81, 0.36)), (11.5, (0.42, 0.13, 0.88, 0.38)),
    (12.5, (0.38, 0.11, 0.83, 0.37)), (13.5, (0.26, 0.10, 0.73, 0.36)), (14.5, (0.35, 0.10, 0.83, 0.37)),
    (15.5, (0.46, 0.14, 0.94, 0.41)), (16.5, (0.37, 0.16, 0.80, 0.42)), (17.5, (0.32, 0.17, 0.77, 0.43)),
    (18.5, (0.34, 0.17, 0.79, 0.43)), (19.5, (0.36, 0.17, 0.83, 0.43)), (20.5, (0.42, 0.15, 0.87, 0.40)),
    (21.5, (0.29, 0.18, 0.76, 0.44)), (22.5, (0.08, 0.18, 0.55, 0.44)), (23.5, (0.17, 0.18, 0.61, 0.43)),
    (24.5, (0.23, 0.19, 0.68, 0.45)), (25.5, (0.25, 0.21, 0.70, 0.49)), (26.5, (0.31, 0.19, 0.76, 0.45)),
]
HP = 0.03
HEADS = [(t, (b[0] - HP, b[1] - HP, b[2] + HP, b[3] + HP)) for t, b in _RAW]
HEAD_PAD = 0.75         # samples are ~1s apart: look a little further either side
# preferred centres (px): sprites top-left, dialog labels just above the captions, captions low
TOP_Y, LOW_Y, CAP_Y = 260, 1376, 1450
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
# pixel HUD in the left edge strip (x 60-158), below every head box of this clip (lowest padded head y ~1000)
HUD_BOX = (60, 1150, 158, 1332)
MUSIC_VOL, MUSIC_DUCK = 0.30, 0.065   # music.wav gain alone / under her voice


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
        chars = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        if cur and (len(cur) >= 6 or chars > 32 or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35 or cur[-1]["w"][-1] in ".?!"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1]   # hook captioned too
    for i, ch in enumerate(chunks):
        end = ch[-1]["e"] + 0.22
        if i + 1 < len(chunks):
            end = min(end, chunks[i + 1][0]["s"])
        end = min(end, BT["cta"]["t0"])          # the CTA line is "captioned" by the CTA plate itself
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(","), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule), 8-bit arcade language, all her words or the generic product name:
      - hook: typed "RUNSING?" title dialog box (tab "MISI 1"), just above the captions
      - "cicak banyak, tahi cicak": pixel cicak sprite on the top/left edge, droppings pellets on "tahi"
      - "tahi lipas banyak, bau": pixel lipas sprite on the top/left edge, stink lines + "BAU!" on "bau"
      - "Nah ni, beli ni perangkap lipas": dialog "ITEM BARU" + "Perangkap cicak & lipas"
      - "10 pieces satu kotak": dialog "x10" (counts 1 -> 10) "keping / 1 kotak"
      - "dapat sekali ... gam ... umpan": BONUS inventory, slots fill GAM / UMPAN as she says them
      - "Senanglah": "LEVEL UP!" + "senang!" (no elimination claim)
      - HUD (left strip): MISI / LV / SKOR ticks up each time she names a thing / time bar; flashes on cuts
      - end card: title dialog + blinking yellow "TEKAN BEG KUNING 🛒" (press-start style)
    Nothing is drawn in the centre KEEP_OUT box."""
    labels, marks, sfx, score, levels = [], [], [], [], []

    def lab(style, t0, t1, sound="blip", vol=0.26, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.02, vol))

    def mark(t, sound="blip", vol=0.16):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.03, vol))

    def pts(src, add):
        t = tl(src) - 0.02
        score.append(dict(t=t, add=add))
        sfx.append(("coin", t, 0.20 if add < 500 else 0.24))

    levels.append(dict(t=0.0, lv=1, misi="RUNSING"))
    # HOOK title, typed in at once, glitch on "runsing-runsing"
    lab("title", 0.06, bend("hook") - 0.04, main="RUNSING?", tab="MISI 1", glitch=tl(2.04) - 0.02, py=LOW_Y,
        sound="hit", vol=0.24)
    sfx += [("blip", 0.06 + i * 0.055, 0.10) for i in range(8)]
    # "cicak banyak, tahi cicak pula banyak"
    lab("sprite", tl(2.92) - 0.04, bend("hook") - 0.06, kind="cicak", tag="CICAK", beat=tl(3.74) - 0.02,
        py=TOP_Y, sound="hit", vol=0.20)
    pts(2.92, 100); pts(3.74, 100)
    mark(BT["lipas"]["t0"])
    # "tahi lipas banyak, bau pula kan?"
    lab("sprite", BT["lipas"]["t0"] + 0.04, tl(10.00) - 0.02, kind="lipas", tag="LIPAS", beat=tl(8.62) - 0.02,
        py=TOP_Y, sound="hit", vol=0.20)
    pts(7.26, 100); pts(8.62, 100)
    mark(BT["beli"]["t0"])
    levels.append(dict(t=BT["beli"]["t0"], lv=2, misi="JAWAPAN"))
    # "Nah ni, beli ni perangkap lipas ni, dapat banyak ni,"
    lab("item", BT["beli"]["t0"] + 0.04, tl(13.62) - 0.02, head="ITEM BARU", main="Perangkap cicak &amp; lipas",
        py=LOW_Y, sound="power", vol=0.26)
    pts(11.86, 1000)
    # "10 pieces satu kotak ni."
    lab("count", tl(13.78) - 0.04, bend("beli") - 0.04, n=10, sub=["keping", "1 kotak"], py=LOW_Y, sound="blip",
        vol=0.24)
    sfx += [("blip", tl(13.78) + i * 0.045, 0.09) for i in range(1, 10)]
    pts(13.78, 1000)
    mark(BT["gam"]["t0"])
    levels.append(dict(t=BT["gam"]["t0"], lv=3, misi="BONUS"))
    # "Dapat sekali dengan perangkap gam ni dan juga dapat dia punya umpan."
    lab("bonus", BT["gam"]["t0"] + 0.04, bend("gam") - 0.04, head="BONUS", slots=["GAM", "UMPAN"],
        beats=[tl(17.90) - 0.03, tl(19.50) - 0.03], py=LOW_Y, sound="blip", vol=0.22)
    sfx += [("power", tl(17.90) - 0.03, 0.22), ("power", tl(19.50) - 0.03, 0.22)]
    pts(17.90, 500); pts(19.50, 500)
    mark(BT["senang"]["t0"])
    levels.append(dict(t=BT["senang"]["t0"], lv=4, misi="SENANG"))
    # "Senanglah nak hapuskan," (label = level up + her word "senang", nothing about elimination)
    lab("levelup", tl(20.86) - 0.04, tl(22.70), main="LEVEL UP!", sub="senang!", py=LOW_Y, sound="levelup",
        vol=0.26)
    pts(20.86, 1000)
    mark(BT["cta"]["t0"])
    e0 = BT["cta"]["t0"]
    levels.append(dict(t=e0, lv=4, misi="BEG KUNING"))
    end = dict(t0=e0, t1=TOTAL, main="Perangkap cicak &amp; lipas", main2="Perangkap<br>cicak &amp; lipas",
               cta="Tekan beg kuning 🛒", heads=heads_for(e0, TOTAL), blink=e0 + 0.6)
    sfx += [("select", e0 - 0.02, 0.24), ("coin", e0 + 0.6, 0.16), ("coin", e0 + 1.2, 0.14)]
    return labels, marks, end, sfx, score, levels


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
    labels, marks, end, sfx, score, levels = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, marks=marks, end=end, score=score, levels=levels,
                hud=HUD_BOX,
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
