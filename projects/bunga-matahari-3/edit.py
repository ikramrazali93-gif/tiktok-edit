#!/usr/bin/env python3
"""Edit for the sunflower cushions (two sizes, 37cm & 47cm), take 3 of 3 (IMG_3088), "Taman lebah" (bee garden) look.
Hook: her own opening "Stop, stop, scroll. Ni, comel macam ni." is already a strong scroll-stopper, so it stays at
the front; the car line, "Confirm lah. Wah hampa. Ni ni ni" right after it is cut. Caption angle: a desk / office
chair corner (seat cushion + back cushion) + the two materials (fluffy centre, smooth petals). Take 1 used the
sofa / TV angle and take 2 the gift / car angle, so the sofa and car lines are cut here.
The graphics layer is a HyperFrames (HTML + GSAP) composition in a bee-garden look: honeycomb cards (cream card,
honey rim, a thin bee-stripe band, a hex badge), elongated-hexagon tags, captions on a cream pill where the spoken
word turns honey under a tiny buzzing hex, a little bee flying along the top band / down the left margin at each
section change with honey drips at the top corners, a honeycomb progress bar with a bee riding it, and a compact
honeycomb end card. Buzzy, bouncy easing.
Series rules: keep the CENTRE of the frame (x 160-920, y 480-1340) free of text and animation; few, compact labels
only in the top band / the lower band above the captions / the sides; never on her face; no full-screen wipes.

Pipeline (all times in BLOCKS are source times of the original clip, same timeline as the proxy):
  1. base.mp4      - cut/zoomed video + cleaned voice (v2 chain, -11.5 LUFS) + bouncy bee-garden bed + SFX
  2. comp/data.js  - captions, labels, edge accents, end card + her head boxes for each of them (this script)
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
# One 37.2s handheld shot outdoors (a porch / building and parked cars behind her): she holds the big (47cm) and the
# small (37cm) sunflower cushion in front of her, head top-centre; 4-11s she points at the big one, 12-16s shows both
# side by side, 17-31s hugs the big one with the small one hanging below, 32-37s holds both up again. Her face is
# covered by the niqab, so cuts inside a line never show a lip mismatch.
# Cut: "Letak dalam kereta. Confirm lah. Wah hampa. Ni ni ni ni ni" (car angle = take 2, then filler), "Letak dekat
# sofa tengok TV sambil peluk ni" (sofa angle = take 1), the unclear "Insya Allah" (?) before "letak dekat kerusi
# ofis", "Okey, letak dalam kereta pun sesuai amat ni" (car again), all pauses.
# v: list of (src_in, src_out, speed, zoom); a: 'same' (follow v at 1x), None (silence) or list of (src_in, src_out)
BLOCKS = [
    # HOOK: "Stop, stop, scroll. Ni, comel macam ni."
    dict(name="hook", a="same", v=[(0.20, 3.80, 1, 1.0)]),
    # "Best pula material dia jenis yang bulu-bulu dengan yang tepi ni bahagian yang | kelopak ni material jenis tak
    #  berbulu. Akhirnya ada dua jenis material lah."  (punch-in at "kelopak", one audio clip)
    dict(name="bahan", a=[(8.36, 17.10)], v=[(8.36, 13.46, 1, 1.05), (13.46, 17.10, 1, 1.0)]),
    # "Sedap aje peluk."
    dict(name="sedap", a="same", v=[(17.16, 18.44, 1, 1.05)]),
    # "Confirm selesa lah."
    dict(name="selesa", a="same", v=[(21.32, 22.63, 1, 1.0)]),
    # "letak dekat kerusi ofis. Boleh buat alas duduk, alas belakang. | Nak buat peluk pun boleh~"
    dict(name="ofis", a=[(23.13, 28.18)], v=[(23.13, 25.82, 1, 1.05), (25.82, 28.18, 1, 1.0)]),
    # "Ada dua saiz 47cm dengan 37cm."
    dict(name="saiz", a="same", v=[(31.57, 36.05, 1, 1.05)]),
    # end card over her holding both cushions up, gentle slow-mo (silent)
    dict(name="end", a=None, v=[(36.05, 37.12, 0.6, 1.0)]),
]

FIX = {"ini": "ni", "kursi": "kerusi", "reta": "kereta", "size": "saiz"}


def _w(*ws):
    return [dict(w=w, s=s, e=e) for w, s, e in ws]


# hand-checked words (per-chunk re-transcription + the loudness envelope)
OVERRIDE = {
    23.13: _w(("letak", 23.17, 23.36), ("dekat", 23.36, 23.52), ("kerusi", 23.52, 23.74), ("ofis.", 23.74, 24.08),
              ("Boleh", 24.14, 24.30), ("buat", 24.30, 24.40), ("alas", 24.40, 24.64), ("duduk,", 24.64, 24.88),
              ("alas", 24.90, 25.12), ("belakang.", 25.12, 25.76), ("Nak", 25.85, 26.32), ("buat", 26.32, 26.46),
              ("peluk", 26.46, 26.68), ("pun", 26.68, 26.86), ("boleh!", 26.86, 27.70)),
    31.57: _w(("Ada", 31.60, 31.74), ("dua", 31.74, 31.96), ("saiz", 31.96, 32.72), ("47cm", 32.72, 33.58),
              ("dengan", 33.58, 33.88), ("37cm.", 33.88, 35.90)),
}
DROP = []
BREAK_BEFORE = {10.72, 12.46, 14.02, 24.90, 32.72}   # forced caption chunk starts
KEYWORDS = {"STOP", "SCROLL", "COMEL", "MATERIAL", "BULU-BULU", "KELOPAK", "BERBULU", "DUA", "PELUK", "SELESA",
            "KERUSI", "OFIS", "ALAS", "DUDUK", "BELAKANG", "SAIZ", "47CM", "37CM"}

# ---------------------------------------------------------------- her head (face avoidance)
# Head + hijab + niqab + glasses box from gridded proxy frames every 1s (fractions of the source frame, x0, y0, x1,
# y1). edit.py turns these into px boxes (zoom applied) for each graphic's time window; the composition keeps every
# graphic HEAD_MARGIN px clear of all of them (check.py sheet).
HEADS = [
    (0, (0.34, 0.22, 0.60, 0.42)), (1, (0.26, 0.22, 0.57, 0.42)), (2, (0.29, 0.24, 0.57, 0.44)),
    (3, (0.24, 0.24, 0.50, 0.43)), (4, (0.24, 0.27, 0.52, 0.46)), (5, (0.24, 0.29, 0.52, 0.47)),
    (6, (0.22, 0.29, 0.50, 0.49)), (7, (0.20, 0.30, 0.48, 0.50)), (8, (0.20, 0.30, 0.46, 0.50)),
    (9, (0.20, 0.31, 0.48, 0.50)), (10, (0.26, 0.30, 0.52, 0.50)), (11, (0.22, 0.32, 0.50, 0.51)),
    (12, (0.22, 0.31, 0.48, 0.50)), (13, (0.20, 0.30, 0.48, 0.49)), (14, (0.28, 0.29, 0.54, 0.48)),
    (15, (0.29, 0.30, 0.55, 0.49)), (16, (0.35, 0.30, 0.61, 0.50)), (17, (0.41, 0.31, 0.70, 0.50)),
    (18, (0.39, 0.30, 0.65, 0.48)), (19, (0.37, 0.28, 0.63, 0.46)), (20, (0.33, 0.27, 0.59, 0.45)),
    (21, (0.37, 0.24, 0.65, 0.42)), (22, (0.41, 0.23, 0.67, 0.42)), (23, (0.37, 0.24, 0.63, 0.43)),
    (24, (0.33, 0.23, 0.61, 0.41)), (25, (0.35, 0.27, 0.61, 0.45)), (26, (0.44, 0.25, 0.70, 0.45)),
    (27, (0.37, 0.25, 0.61, 0.44)), (28, (0.31, 0.26, 0.58, 0.45)), (29, (0.31, 0.23, 0.59, 0.43)),
    (30, (0.29, 0.23, 0.58, 0.42)), (31, (0.39, 0.22, 0.65, 0.42)), (32, (0.46, 0.19, 0.74, 0.40)),
    (33, (0.31, 0.20, 0.59, 0.42)), (34, (0.44, 0.21, 0.74, 0.41)), (35, (0.50, 0.21, 0.83, 0.45)),
    (36, (0.59, 0.23, 0.92, 0.47)), (37, (0.59, 0.23, 0.92, 0.47)),
]
# no faces on the cushions (they are plain sunflowers); kept for the shared placement code
FACES = []
HEAD_PAD = 0.8          # samples are 1s apart: look a little further either side
# preferred centres (px): cards and tags in the top band (porch roof above her head), captions low
TOP_Y, LOW_Y, CAP_Y = 262, 1360, 1448
# centre keep-out (user rule: "kurangkan text dan animation bahagian tengah video")
KEEP_OUT = (160, 480, 920, 1340)
MUSIC_VOL, MUSIC_DUCK = 0.24, 0.05    # bee-garden bed alone / under her voice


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
    """Soft-avoid points (px) shown in timeline window [t0, t1] (close-ups only, see FACES)."""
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
        for st, (x0, y0, x1, y1) in HEADS:
            if s0 - HEAD_PAD <= st <= s1 + HEAD_PAD:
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
                    out.append(dict(w=txt, s=s, e=e, clip=id(c), src=w["s"]))
    out.sort(key=lambda w: w["s"])
    return out


def caption_chunks(words):
    chunks, cur = [], []
    for w in words:
        tail = w["w"].lower().strip(",.?!") in ("ni", "kan", "dia", "lah", "ke") and w["e"] - w["s"] < 0.6   # joins
        chars = sum(len(x["w"]) for x in cur) + len(w["w"])
        if cur and (((len(cur) >= 5 or chars > 28) and not tail) or w.get("src") in BREAK_BEFORE
                    or w["s"] - cur[-1]["e"] > 0.35
                    or w["clip"] != cur[-1]["clip"] or cur[-1]["w"][-1] in ".?!"):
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
        out.append(dict(t0=ch[0]["s"], t1=end, y=CAP_Y, heads=heads_for(ch[0]["s"], end), faces=faces_for(ch[0]["s"], end),
                        words=[dict(w=x["w"].strip(",."), s=x["s"], e=x["e"],
                                    key=x["w"].upper().strip(",.?!") in KEYWORDS) for x in ch]))
    return out


# ---------------------------------------------------------------- graphics (data for comp/index.html)
def graphics():
    """Few, compact labels (user rule): 2 honeycomb cards ("head") and 5 hex tags ("line"), preferring the top band
    (porch roof above her head; they drop to the slim gap just above the captions when her head fills the top band).
    Nothing is drawn in the centre KEEP_OUT box; section changes are an edge-only accent (a bee buzzing along the top
    band / down the left margin + honey drips at the top corners), no wipes."""
    labels, turns, sfx = [], [], []

    def lab(t0, t1, text, kick="", style="head", emoji="", sound=None, vol=0.30, block=None):
        """style 'head': honeycomb card (small kicker + Sniglet headline), prefers the top band.
        style 'line': elongated-hexagon tag with a hex badge, prefers the top band too."""
        if block:
            t0, t1 = BT[block]["t0"] + t0, BT[block]["t0"] + t1
        labels.append(dict(t0=t0, t1=t1, html=text, kick=kick, emoji=emoji, style=style,
                           py=TOP_Y if style == "head" else TOP_Y + 10,
                           heads=heads_for(t0, t1), faces=faces_for(t0, t1)))
        sfx.append((sound or ("drip" if style == "head" else "hexpop"), t0 - 0.03, vol))

    def turn(block, vol=0.16):
        t = BT[block]["t0"]
        turns.append(dict(t=t))
        sfx.append(("buzz", t - 0.20, vol))

    # hook: "Stop, stop, scroll. Ni, comel macam ni."
    lab(0.10, BT["hook"]["dur"] - 0.05, "Kerusi ofis <b>berbunga!</b>", "stop, stop, scroll", emoji="🐝",
        block="hook", sound="honey", vol=0.24)
    turn("bahan")
    # "...jenis yang bulu-bulu..."
    lab(tl(10.72) - 0.04, tl(12.44), "Tengah: <b>bulu-bulu</b>", emoji="☁️", style="line", vol=0.30)
    # "...bahagian yang kelopak ni material jenis tak berbulu."
    lab(tl(13.46) - 0.04, tl(15.22), "Kelopak: <b>tak berbulu</b>", emoji="🌼", style="line", vol=0.30)
    # "Sedap aje peluk. Confirm selesa lah."
    lab(0.06, BT["sedap"]["dur"] + BT["selesa"]["dur"] - 0.06, "Sedap peluk · <b>selesa</b>", emoji="🤗",
        style="line", block="sedap", vol=0.30)
    turn("ofis")
    # "letak dekat kerusi ofis. Boleh buat alas duduk, alas belakang."
    lab(tl(23.17) - 0.04, tl(25.78), "Alas duduk · <b>alas belakang</b>", "untuk kerusi ofis", emoji="💺",
        block=None, vol=0.28)
    # "Nak buat peluk pun boleh"
    lab(tl(25.85) - 0.04, tl(28.10), "Nak peluk pun <b>boleh</b>", emoji="💛", style="line", vol=0.30)
    turn("saiz")
    # "Ada dua saiz 47cm dengan 37cm."
    lab(tl(31.60) - 0.04, tl(35.95), "2 saiz · <b>47cm</b> &amp; <b>37cm</b>", emoji="📏", style="line", vol=0.30)
    e0 = BT["end"]["t0"]
    end = dict(t0=e0, t1=TOTAL, title="Bantal <b>Bunga Matahari</b>", script="alas duduk · alas belakang",
               lines="2 saiz · 37cm · 47cm", cta="Tekan beg kuning 🛒",
               heads=heads_for(e0, TOTAL), faces=faces_for(e0, TOTAL))
    sfx.append(("honey", e0 - 0.02, 0.24))
    sfx.append(("hexpop", e0 + 0.30, 0.20))
    return labels, turns, end, sfx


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
    labels, turns, end, sfx = graphics()
    data = dict(total=TOTAL, fps=FPS, w=CW, h=CH,
                safe=dict(l=SAFE_L, r=CW - SAFE_R, t=SAFE_T, b=CH - SAFE_B), cap_y=CAP_Y, keep_out=KEEP_OUT,
                captions=caption_chunks(words), labels=labels, turns=turns, end=end,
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
