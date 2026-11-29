"""Sound effects + music bed for the beg selimut roti short teaser ("Kedai roti bakar" look). All synthesised here
(no licensed audio). Usage: python3 sfx.py <out_dir>"""
import numpy as np, wave, sys, os
SR = 48000; out = sys.argv[1]; rng = np.random.default_rng(11)
os.makedirs(out, exist_ok=True)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    w = wave.open(os.path.join(out, name + '.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


def t(d): return np.arange(int(d * SR)) / SR


def lp(x, a):  # time-varying one-pole lowpass, a in (0,1]
    y = np.zeros_like(x); s = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y


def hp(x, a): return x - lp(x, a)


def ding(f0=1568, d=1.0):
    tt = t(d); x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in [(1, 1, 4), (.5, 2.01, 6), (.3, 3.02, 9), (.2, 4.2, 12)])
    return x * np.minimum(1, tt * 400)


def click():
    tt = t(0.04); return hp(rng.standard_normal(len(tt)), 0.4) * np.exp(-tt * 200) + np.sin(2 * np.pi * 2500 * tt) * np.exp(-tt * 150)


def toast():
    """Toaster pop: lever click, a springy 'boing' as the slice jumps, and a tiny ding - for the bread tags."""
    x = np.zeros(int(0.6 * SR)); c = click(); x[:len(c)] += c
    tt = t(0.42); f = 300 + 220 * np.exp(-tt * 12) * np.cos(2 * np.pi * 14 * tt)
    spring = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.7
    o = int(0.03 * SR); x[o:o + len(spring)] += spring[:len(x) - o]
    d = ding(2093, 0.4) * 0.35; o = int(0.1 * SR); x[o:o + len(d)] += d[:len(x) - o]
    return x


def butter():
    """Butter knife spreading: a short soft scrape with a squishy tail - for the butter-pat badges."""
    tt = t(0.32); n = rng.standard_normal(len(tt))
    scrape = hp(lp(n, 0.18 + 0.2 * tt / 0.32), 0.05) * np.sin(np.pi * tt / 0.32) ** 2
    squish = lp(rng.standard_normal(len(tt)), 0.06) * np.exp(-tt * 14) * 1.4
    return scrape + squish


def bell():
    """Bakery door bell for the end card: two bright bell strikes."""
    x = np.zeros(int(1.2 * SR))
    for o, f, a in ((0.0, 2349, 1.0), (0.14, 2793, 0.8)):
        s = ding(f, 1.0) * a; i = int(o * SR); x[i:i + len(s)] += s[:len(x) - i]
    return x


def jam():
    """Jam drip 'blop' for the edge drips at the section change."""
    tt = t(0.2); f = 700 * np.exp(-tt * 18) + 160
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 20) * np.minimum(1, tt * 800)


def music(d=10.0, bpm=112):
    """Warm 'morning bakery' bed: plucked ukulele-like chords (Karplus-Strong), soft bass and a light shaker,
    chords C-Am-F-G, one per half bar. The user can swap it for a trending sound in TikTok."""
    beat = 60 / bpm; n = int(d * SR); x = np.zeros(n); ta = np.arange(n) / SR
    chords = [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]]
    roots = [130.81, 110.00, 87.31, 98.00]

    def pluck(f, dur=0.9):
        N = int(SR / f); buf = rng.uniform(-1, 1, N); L = int(dur * SR); y = np.zeros(L)
        for i in range(L):
            y[i] = buf[i % N]; buf[i % N] = 0.497 * (buf[i % N] + buf[(i + 1) % N])
        return y * np.exp(-np.arange(L) / SR * 3)
    k = 0; tb = 0.0
    while tb < d:
        c = chords[k % 4]; r = roots[k % 4]
        for j, f in enumerate(c):                      # strum: three strings, 15ms apart
            p = pluck(f * 2); o = int((tb + j * 0.015) * SR); L = min(len(p), n - o)
            if L > 0: x[o:o + L] += p[:L] * 0.35
        for off in (0, beat):                          # off-beat second strum, softer
            o = int((tb + off + beat * 0.5) * SR)
            for j, f in enumerate(c):
                p = pluck(f * 2, 0.5); oo = o + int(j * 0.012 * SR); L = min(len(p), n - oo)
                if L > 0: x[oo:oo + L] += p[:L] * 0.18
        o = int(tb * SR); L = min(int(beat * 1.8 * SR), n - o)
        if L > 0:
            bt = np.arange(L) / SR; x[o:o + L] += np.sin(2 * np.pi * r * bt) * np.exp(-bt * 2.5) * np.minimum(1, bt * 200) * 0.3
        for s in range(4):                             # shaker 8ths
            o = int((tb + s * beat / 2 + beat / 4) * SR); L = min(int(0.05 * SR), n - o)
            if L > 0:
                st = np.arange(L) / SR; x[o:o + L] += np.diff(rng.standard_normal(L + 1)) * np.exp(-st * 80) * 0.04
        tb += 2 * beat; k += 1
    return x * np.minimum(1, ta / 0.4) * np.minimum(1, (d - ta) / 1.0)


save('toast', toast()); save('butter', butter()); save('bell', bell()); save('jam', jam()); save('click', click())
save('music', music(10.0, 112))
