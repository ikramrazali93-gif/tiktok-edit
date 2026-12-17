#!/usr/bin/env python3
"""Edit for the glue trap for geckos and cockroaches ("perangkap cicak & lipas"), series video 6 (IMG_4872),
"Breaking news TV" look. Angle: VIEWER POLL -> 3 MOVES: she opens with "Banyak tak cicak?" (a question to the
viewers), "cicak banyak, lipas banyak", the trap, one box has many, then sets it up in three moves (pasang, tarik
gam, tabur umpan), "cicak dengan lipas main, dia lekat kat sini", "beli yang ni". The graphics layer is a
HyperFrames (HTML + GSAP) composition: red + navy + white lower-third bars (Fira Sans Condensed), a
"AMARAN | LANGSUNG" breaking banner, a poll card, a 3-step tracker, a red flash strap, and a thin news ticker with
the progress line docked just above the caption plate.
User rules: ONE clip = ONE video and MORE than 15s; keep the CENTRE (x 160-920, y 480-1340) free of text and
animation; never cover her face (white hijab + face veil + glasses); no price / promo / "ambil laju" lines; generic
product name only; no claims beyond what she says (no "hapus terus", nothing about health/hygiene); few compact
labels; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + soft music bed + SFX   (ffmpeg)
  2. comp/data.js  - captions, labels, corner marks, end card + her head boxes for each (this script)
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
# One 30.7s take, standing by a white wall/pillar outdoors, handheld selfie-ish framing: her head is always in the
# upper right (x 0.42-1.0, y 0-0.5), the red paper-house trap + green box in her hands on the left/middle.
# Speech (Whisper medium + one targeted large-v3 pass on 0-5.3 / 8.7-11.2 / 16.3-18.0 + the loudness envelope):
#   0.30-4.78  "Banyak tak cicak? Tu dia, cicak banyak, lipas banyak ni dia."   (dialect "cicok", "lipah";
#              large-v3 hears an "Eh," fused onto "Banyak": no gap to cut, kept)
#   5.18-8.46  "Perangkap cicak, perangkap lipas. Satu kotak ni ada banyak tau."
#   8.88-9.68  "Lepas tu kita"  | 9.92-10.22 "dia..." hesitation + breaths -> CUT (9.70-10.53)
#   10.56-14.74 "pasang tu, dia ada gam kat dalam dia. Tarik gam dia tu, tabur dia punya umpan."  ("tabung" in
#              Whisper = tabur)
#   15.26-17.58 "Nanti cicak dengan lipas main, dia lekat kat sini lah."  (dialect "tang ni" = kat sini: Whisper
#              medium "tangan ni", large-v3 "tahun ni" / prompted "kat ni")
#   18.00-27.42 "Okey. Jadi apa yang mana nak apa tu kurangkan hapuskan apa tu keturunan-keturunan dia pun." -> CUT
#              (rambling + "hapuskan keturunan" claim)
#   27.76-28.24 "Beli yang ni."                         -> closing CTA line (end card starts here)
#   28.58-30.12 "Nah ambiklah jual-jual. Okey." ("ambil laju-laju")  -> CUT (urgency line); picture reused muted
#              under the end card
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK "Banyak tak cicak? | Tu dia, cicak banyak, lipas banyak ni dia." (punch in on "dia, cicak banyak")
    dict(name="hook", a="same", v=[(0.24, 2.27, 1, 1.0), (2.27, 4.84, 1, 1.06)]),
    # "Perangkap cicak, perangkap lipas. | Satu kotak ni ada banyak tau." (punch in on "Satu kotak")
    dict(name="reveal", a="same", v=[(5.12, 7.04, 1, 1.0), (7.04, 8.50, 1, 1.07)]),
    # "Lepas tu kita | pasang tu, dia ada gam kat dalam dia. | Tarik gam dia tu, | tabur dia punya umpan."
    # (the "dia..." hesitation is cut; a punch-in hides the jump, then the zoom changes on each step)
    dict(name="steps", a="same", v=[(8.86, 9.70, 1, 1.0), (10.53, 12.32, 1, 1.07), (12.32, 13.30, 1, 1.0),
                                    (13.30, 14.80, 1, 1.06)]),
    # "Nanti cicak dengan lipas main, | dia lekat kat sini lah." (punch in on "lekat")
    dict(name="lekat", a="same", v=[(15.22, 16.92, 1, 1.0), (16.92, 17.66, 1, 1.1)]),
    # CTA "Beli yang ni."
    dict(name="cta", a="same", v=[(27.72, 28.40, 1, 1.04)]),
    # end card: she lifts the trap and box, "nah ambiklah jual-jual. Okey." muted
    dict(name="end", a=None, v=[(28.40, 30.60, 1, 1.0)]),
]


# hand-checked words (source times); standard spelling for dialect words (she says "cicok", "lipah")
WORDS = [
    ("Banyak", 0.32, 0.70), ("tak", 0.70, 0.90), ("cicak?", 0.90, 1.50),
    ("Tu", 1.86, 2.24), ("dia,", 2.30, 2.74), ("cicak", 2.86, 3.30), ("banyak,", 3.32, 3.80),
    ("lipas", 3.84, 4.18), ("banyak", 4.20, 4.54), ("ni", 4.54, 4.64), ("dia.", 4.64, 4.78),
    ("Perangkap", 5.18, 5.58), ("cicak,", 5.58, 5.94), ("perangkap", 6.00, 6.30), ("lipas.", 6.30, 6.90),
    ("Satu", 7.10, 7.38), ("kotak", 7.38, 7.68), ("ni", 7.68, 7.80), ("ada", 7.80, 7.96), ("banyak", 7.96, 8.28),
    ("tau.", 8.28, 8.46),
    ("Lepas", 8.88, 9.08), ("tu", 9.08, 9.24), ("kita", 9.30, 9.68), ("pasang", 10.56, 10.94), ("tu,", 10.94, 11.06),
    ("dia", 11.06, 11.18), ("ada", 11.18, 11.44), ("gam", 11.44, 11.68), ("kat", 11.68, 11.90), ("dalam", 11.90, 12.06),
    ("dia.", 12.06, 12.28),
    ("Tarik", 12.36, 12.64), ("gam", 12.64, 12.84), ("dia", 12.84, 13.02), ("tu,", 13.02, 13.22),
    ("tabur", 13.36, 13.68), ("dia", 13.68, 13.86), ("punya", 13.86, 14.18), ("umpan.", 14.32, 14.74),
    ("Nanti", 15.28, 15.66), ("cicak", 15.66, 16.00), ("dengan", 16.00, 16.14), ("lipas", 16.14, 16.54),
    ("main,", 16.48, 16.70), ("dia", 16.70, 16.90), ("lekat", 16.90, 17.16), ("kat", 17.16, 17.28), ("sini", 17.28, 17.44),
    ("lah.", 17.44, 17.60),
    ("Beli", 27.78, 28.08), ("yang", 28.08, 28.20), ("ni.", 28.20, 28.30),
]
BREAK_BEFORE = {3.84, 6.00, 11.06, 13.36, 16.70}   # forced caption chunk starts (source times)
KEYWORDS = {"CICAK", "LIPAS", "PERANGKAP", "PASANG", "TARIK", "TABUR", "GAM", "UMPAN", "LEKAT", "KOTAK"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hood box (incl. the face veil and glasses) read from a 1 fps gridded proxy sheet (work dir heads.jpg;
# fractions of the frame: x0, y0, x1, y1, already padded). The composition keeps every graphic HEAD_MARGIN px clear.
HEADS = [
    (0, (0.45, 0.00, 1.00, 0.36)), (1, (0.50, 0.00, 1.00, 0.36)), (2, (0.55, 0.00, 1.00, 0.30)),
    (3, (0.55, 0.00, 1.00, 0.30)), (4, (0.50, 0.00, 1.00, 0.33)), (5, (0.48, 0.06, 0.92, 0.40)),
    (6, (0.50, 0.10, 0.98, 0.42)), (7, (0.48, 0.10, 0.98, 0.42)), (8, (0.48, 0.08, 0.98, 0.44)),
    (9, (0.42, 0.10, 0.95, 0.44)), (10, (0.42, 0.14, 0.95, 0.47)), (11, (0.42, 0.17, 0.95, 0.50)),
    (12, (0.42, 0.18, 0.95, 0.50)), (13, (0.45, 0.15, 0.95, 0.48)), (14, (0.42, 0.18, 0.95, 0.50)),
    (15, (0.45, 0.15, 0.98, 0.48)), (16, (0.45, 0.15, 0.92, 0.48)), (17, (0.50, 0.13, 0.98, 0.45)),
    (18, (0.45, 0.10, 0.95, 0.43)), (19, (0.45, 0.10, 0.97, 0.45)), (20, (0.45, 0.10, 0.95, 0.45)),
    (21, (0.43, 0.12, 0.95, 0.45)), (22, (0.43, 0.12, 0.95, 0.47)), (23, (0.50, 0.10, 1.00, 0.45)),
    (24, (0.50, 0.08, 0.98, 0.43)), (25, (0.45, 0.03, 0.95, 0.38)), (26, (0.45, 0.05, 0.95, 0.40)),
    (27, (0.50, 0.10, 1.00, 0.43)), (28, (0.45, 0.08, 0.97, 0.43)), (29, (0.45, 0.06, 0.90, 0.40)),
    (30, (0.50, 0.06, 0.95, 0.40)),
]
HEAD_PAD = 0.75         # samples are 1s apart: look a little further either side
# preferred centres (px): bars in the top band (left of her head), ticker + captions in the low band
TOP_Y, TICKER_Y, CAP_Y = 250, 1344, 1434
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.32, 0.07   # music.wav gain alone / under her voice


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
    chunks = [ch for ch in chunks if ch[0]["s"] < BT["cta"]["t0"] - 0.1]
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
    """Few, compact labels (user rule), breaking-news language:
      - hook: breaking banner "AMARAN | ● LANGSUNG | Cicak banyak" (top band, left of her head)
      - "Tu dia, cicak banyak...": poll card "UNDIAN | Rumah anda? [Ya, banyak] [Tak]", "Ya" ticks on "banyak"
      - "Perangkap cicak, perangkap lipas": navy strap "JAWAPAN | Perangkap cicak & lipas"
      - "Satu kotak ni ada banyak": white strap "FAKTA | 1 kotak, banyak isi"
      - the set-up: tracker "3 LANGKAH | 1 Pasang 2 Tarik gam 3 Tabur umpan", each row lights on its verb
      - "...main, dia lekat": red flash strap "TERKINI | Cicak & lipas main..." -> "LEKAT!"
      - end card ("Beli yang ni"): strap (top band) + "SEKARANG | Tekan beg kuning" in the caption spot
    A news ticker with the progress line sits just above the captions the whole time; cuts get a glint along it.
    Nothing is drawn in the centre KEEP_OUT box."""
    labels, marks, sfx = [], [], []

    def lab(style, t0, t1, sound="swoosh", vol=0.22, **kw):
        labels.append(dict(style=style, t0=t0, t1=t1, heads=heads_for(t0, t1), **kw))
        if sound:
            sfx.append((sound, t0 - 0.03, vol))

    def mark(t, sound="swoosh", vol=0.14):
        marks.append(dict(t=t))
        sfx.append((sound, t - 0.04, vol))

    hk_end = bend("hook") - 0.05
    sfx.append(("sting", 0.0, 0.26))
    lab("brk", 0.08, hk_end, kicker="Amaran", live="Langsung", main="Cicak banyak", py=TOP_Y, sound=None)
    tick = tl(3.32) - 0.03
    lab("poll", tl(2.30) - 0.05, hk_end, kicker="Undian", q="Rumah anda?", opts=["Ya, banyak", "Tak"], tick=tick,
        py=TOP_Y + 150, sound="blip", vol=0.22)
    sfx.append(("blip", tick, 0.30))
    mark(BT["reveal"]["t0"])
    lab("strap", tl(5.18) - 0.05, tl(7.10) - 0.10, kicker="Jawapan", main="Perangkap cicak &amp; lipas",
        main2="Perangkap cicak<br>&amp; lipas", py=TOP_Y)
    lab("strap", tl(7.38) - 0.05, bend("reveal") + 0.40, variant="w", kicker="Fakta", main="1 kotak, banyak isi",
        main2="1 kotak,<br>banyak isi", py=TOP_Y)
    mark(BT["steps"]["t0"])
    at = [tl(10.56) - 0.04, tl(12.36) - 0.04, tl(13.36) - 0.04]
    lab("steps", at[0] - 0.14, bend("steps") - 0.05, kicker="3 langkah", rows=["Pasang", "Tarik gam", "Tabur umpan"],
        at=at, py=TOP_Y + 40)
    sfx += [("blip", t, 0.30) for t in at]
    mark(tl(10.53))
    mark(BT["lekat"]["t0"])
    sw = tl(16.90) - 0.04
    lab("flash", tl(15.30) - 0.05, bend("lekat") - 0.04, kicker="Terkini", main="Cicak &amp; lipas<br>main…",
        main_b="Lekat!", sw=sw, py=TOP_Y)
    sfx.append(("sting", sw, 0.16))
    e0 = BT["cta"]["t0"]
    end = dict(t0=e0, t1=TOTAL, kicker="Beli yang ni", main="Perangkap cicak &amp; lipas",
               main2="Perangkap cicak<br>&amp; lipas", cta_k="Sekarang", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), pulse=tl(27.78) - 0.04, pulse2=tl(28.20) - 0.04,
               ticker_y=TICKER_Y, top_y=TOP_Y, ticker_tag="Terkini",
               ticker=["Banyak tak cicak kat rumah?", "Perangkap cicak &amp; lipas", "Pasang", "Tarik gam",
                       "Tabur umpan", "Letak beberapa keping sekali: dapur, bilik air, tepi tingkap"])
    sfx += [("swoosh", e0 - 0.02, 0.22), ("ding", tl(28.20), 0.16)]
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
