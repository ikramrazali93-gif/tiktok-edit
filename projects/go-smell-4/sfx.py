"""SFX + music bed for the deodorant spray, GoSmell series video 4 ("Diary notes" look). Everything is generated here
(numpy), no licensed audio: pencil scribble / tick, paper page flip, washi-tape pull, soft paper pop, a soft bell,
and a warm acoustic-pluck music bed (G - Em7 - Cmaj7 - D, 90 bpm, brushed shaker). The user can swap the bed for a
trending sound in TikTok.

Usage: python3 sfx.py <sfx_dir>
"""
import numpy as np, wave, sys, os

SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(11)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    w = wave.open(os.path.join(out, name + ".wav"), "w")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


def t(d):
    return np.arange(int(d * SR)) / SR


def lp(x, a):  # one-pole lowpass (vectorised via cumulative filter on short signals)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y


def hp(x, a):
    return x - lp(x, a)


def bell(f0=1318.5, d=0.9):
    tt = t(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in
            [(1, 1, 5), (.35, 2.0, 8), (.2, 3.01, 12)])
    return x * np.minimum(1, tt * 500)


def scribble(d=0.55):
    """pencil scribble: band-passed noise with a fast jittery stroke envelope"""
    tt = t(d); n = rng.standard_normal(len(tt))
    strokes = 0.55 + 0.45 * np.sin(2 * np.pi * 14 * tt + 2 * np.sin(2 * np.pi * 3 * tt)) ** 2
    env = np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.08)
    return hp(lp(n, 0.5), 0.12) * strokes * env


def tick():
    """quick pen tick (checkbox): two short scratches, second one longer"""
    x = np.zeros(int(0.26 * SR))
    for o, d in ((0.0, 0.05), (0.06, 0.12)):
        n = int(d * SR); s = hp(lp(rng.standard_normal(n), 0.55), 0.15) * np.sin(np.pi * np.arange(n) / n)
        i = int(o * SR); x[i:i + n] += s
    return x


def page():
    """paper page flick"""
    tt = t(0.4); n = rng.standard_normal(len(tt))
    env = np.exp(-((tt - 0.09) / 0.06) ** 2) + 0.55 * np.exp(-((tt - 0.2) / 0.05) ** 2)
    return hp(lp(n, 0.25), 0.03) * env


def tape():
    """washi tape pulled off the roll: crackly rising noise"""
    d = 0.32; tt = t(d); n = rng.standard_normal(len(tt))
    crack = (rng.random(len(tt)) < 0.02) * rng.standard_normal(len(tt)) * 3
    env = np.sin(np.pi * tt / d) ** 1.5
    return (hp(lp(n, 0.3 + 0.4 * 0), 0.1) * 0.6 + crack) * env


def pop():
    """soft paper pop"""
    tt = t(0.12); f = 700 * np.exp(-tt * 28) + 160
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 32)


def thump():
    """soft book-close thump for the hook card"""
    tt = t(0.35); body = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 10) + 55) / SR) * np.exp(-tt * 12)
    air = lp(rng.standard_normal(len(tt)), 0.1) * np.exp(-tt * 20) * 1.2
    return body + air


def chime():
    """two-bell end-card chime"""
    x = np.zeros(int(1.2 * SR)); a = bell(1046.5, 0.9) * 0.8; b = bell(1568, 1.0)
    x[:len(a)] += a; o = int(0.12 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def pluck(f, d):
    """acoustic-ish pluck: harmonics that decay faster the higher they are"""
    tt = t(d)
    x = sum((0.9 / m) * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * (2.2 + 1.6 * m)) for m in range(1, 7))
    return x * np.minimum(1, tt * 900)


def music(d=34.0, bpm=90):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    # G, Em7, Cmaj7, D  (voicings around the guitar middle register)
    chords = [[196.00, 246.94, 293.66, 392.00], [164.81, 246.94, 293.66, 392.00],
              [130.81, 246.94, 329.63, 392.00], [146.83, 220.00, 293.66, 369.99]]
    roots = [98.00, 82.41, 65.41, 73.42]
    patt = [0, 2, 1, 3, 2, 1, 3, 2]   # finger-picking order (8ths)
    for b in range(int(np.ceil(d / bar))):
        c = chords[b % 4]; r = roots[b % 4]; o = int(b * bar * SR)
        if o >= n:
            break
        for k in range(8):
            po = o + int(k * beat / 2 * SR)
            s = pluck(c[patt[k]], 1.4) * (0.16 if k % 2 == 0 else 0.11)
            L = min(len(s), n - po)
            if L > 0:
                x[po:po + L] += s[:L]
        for k in (0, 2):                                 # soft bass
            bo = o + int(k * beat * SR); bl = min(int(beat * 1.8 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                x[bo:bo + bl] += np.sin(2 * np.pi * r * bt) * np.exp(-bt * 2.0) * np.minimum(1, bt * 200) * 0.2
        for k in range(8):                               # brushed shaker
            so = o + int(k * beat / 2 * SR); sl = min(int(0.08 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * (45 if k % 2 else 70)) * \
                    (0.045 if k % 2 else 0.025)
    fade = np.minimum(1, tt_all / 0.8) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save("scribble", scribble()); save("tick", tick()); save("page", page()); save("tape", tape())
save("pop", pop()); save("thump", thump()); save("chime", chime()); save("bell", bell())
save("music", music())
