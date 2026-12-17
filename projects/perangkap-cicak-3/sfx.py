"""SFX + music bed for the gecko & cockroach glue trap, video 3 ("Packing list" look). Everything is generated here
(numpy), no licensed audio: a rubber-stamp thunk, a pen tick for the checklist, a packing-tape rip for the slip
coming in, a soft paper slide, a typewriter key click, a service-bell end ding, and a light plucked-string bed
(Karplus-Strong pluck, F - Dm - Bb - C at 96 bpm, brushed snare + shaker). The user can swap the bed for a trending
sound in TikTok.

Usage: python3 sfx.py <sfx_dir>
"""
import numpy as np, wave, sys, os

SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(31)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    w = wave.open(os.path.join(out, name + ".wav"), "w")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


def t(d):
    return np.arange(int(d * SR)) / SR


def lp(x, a):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y


def hp(x, a):
    return x - lp(x, a)


def stamp():
    """rubber stamp hitting paper on a desk: a dull low thud + a short papery slap"""
    tt = t(0.32)
    thud = np.sin(2 * np.pi * np.cumsum(150 * np.exp(-tt * 25) + 55) / SR) * np.exp(-tt * 22)
    slap = lp(rng.standard_normal(len(tt)), 0.35) * np.exp(-tt * 60) * 0.9
    return thud + slap


def tick():
    """pen tick on paper: two quick scratchy strokes"""
    x = np.zeros(int(0.22 * SR))
    for o, d in ((0.0, 0.05), (0.06, 0.09)):
        tt = t(d)
        s = hp(rng.standard_normal(len(tt)), 0.25) * np.sin(np.pi * tt / d) * 0.6
        i = int(o * SR); x[i:i + len(s)] += s
    return x


def tape(d=0.42):
    """packing tape pulled off the roll: a rising crackly rip"""
    tt = t(d)
    cr = rng.standard_normal(len(tt)) * (rng.random(len(tt)) < 0.25)
    y = hp(lp(cr, 0.5), 0.05)
    am = np.sin(np.pi * tt / d) ** 0.7 * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt))
    return y * am


def slide(d=0.3):
    """paper slip sliding on a table"""
    tt = t(d)
    return lp(hp(rng.standard_normal(len(tt)), 0.08), 0.3) * np.sin(np.pi * tt / d) ** 1.5


def key():
    """typewriter key click"""
    tt = t(0.07)
    return (np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 140) + hp(rng.standard_normal(len(tt)), 0.4) * np.exp(-tt * 90) * 0.5)


def bell():
    """service-desk bell: bright partials with a long ring"""
    tt = t(1.4)
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * k) for a, f, k in
            [(1, 2093, 2.6), (.5, 2093 * 2.76, 4.5), (.3, 2093 * 5.4, 7), (.25, 1046.5, 3.2)])
    return x * np.minimum(1, tt * 900)


def pluck(f, d=0.9, bright=0.5):
    """Karplus-Strong plucked string"""
    n = int(d * SR); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p) * 0.8
    buf = lp(buf, bright)
    y = np.zeros(n)
    idx = 0
    prev = 0.0
    for i in range(n):
        v = buf[idx]
        nv = 0.996 * 0.5 * (v + prev)
        prev = v
        buf[idx] = nv
        y[i] = v
        idx = (idx + 1) % p
    return y * np.minimum(1, np.arange(n) / (0.002 * SR))


def music(d=24.0, bpm=96):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    # F, Dm, Bb, C: plucked arpeggio (mid register) + plucked bass
    chords = [[349.23, 440.00, 523.25], [293.66, 349.23, 440.00], [233.08, 293.66, 349.23], [261.63, 329.63, 392.00]]
    roots = [87.31, 73.42, 58.27, 65.41]
    cache = {}

    def note(f, dur, br):
        k = (round(f, 2), dur, br)
        if k not in cache:
            cache[k] = pluck(f, dur, br)
        return cache[k]

    patt = [0, 1, 2, 1, 0, 2, 1, 2]
    for b in range(int(np.ceil(d / bar))):
        c = chords[b % 4]; r = roots[b % 4]; o = int(b * bar * SR)
        if o >= n:
            break
        for k in range(8):
            po = o + int(k * beat / 2 * SR)
            s = note(c[patt[k]], 0.7, 0.55) * (0.16 if k % 2 == 0 else 0.11)
            L = min(len(s), n - po)
            if L > 0:
                x[po:po + L] += s[:L]
        for k in (0, 2.5):                                  # plucked bass
            bo = o + int(k * beat * SR)
            s = note(r * 2, 1.0, 0.35) * 0.26
            L = min(len(s), n - bo)
            if L > 0:
                x[bo:bo + L] += s[:L]
        for k in (1, 3):                                    # brushed snare
            so = o + int(k * beat * SR); sl = min(int(0.22 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += lp(rng.standard_normal(sl), 0.5) * np.exp(-st * 16) * 0.07
        for k in range(8):                                  # shaker on the off-beats
            so = o + int((k + 0.5) * beat / 2 * SR); sl = min(int(0.06 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += hp(rng.standard_normal(sl), 0.5) * np.sin(np.pi * st / 0.06) * 0.035
    fade = np.minimum(1, tt_all / 0.5) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save("stamp", stamp()); save("tick", tick()); save("tape", tape()); save("slide", slide()); save("key", key())
save("bell", bell())
save("music", music())
