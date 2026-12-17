"""Generated SFX + music bed for perangkap-cicak-2 ("Blueprint" look). No licensed audio: everything is synthesised
here with numpy. Usage: python3 sfx.py <sfx_dir>
  tick  - drafting-pen tick for each step that lights up
  click - small ruler click for the corner crosshairs on cuts
  pop   - soft pop under a step
  draw  - quick pencil/pen stroke for a card drawing in
  ding  - light two-partial chime for the recap formula / end card
  music - calm "workshop" bed: muted marimba-like plucks over a soft pad, light shaker, 100 bpm, Am-F-C-G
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


def lp(x, a):
    y = np.zeros_like(x); s = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y


def hp(x, a):
    return x - lp(x, a)


def ding(f0=1568, d=1.0):
    tt = t(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in [(1, 1, 4), (.5, 2.01, 6), (.3, 3.02, 9)])
    return x * np.minimum(1, tt * 400)


def tick():
    tt = t(0.05)
    return hp(rng.standard_normal(len(tt)), 0.5) * np.exp(-tt * 260) + 0.6 * np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 180)


def click():
    x = np.zeros(int(0.12 * SR))
    for o, a in ((0.0, 1.0), (0.05, 0.6)):
        tt = t(0.03); c = hp(rng.standard_normal(len(tt)), 0.4) * np.exp(-tt * 220) * a
        i = int(o * SR); x[i:i + len(c)] += c
    return x


def pop():
    tt = t(0.12); f = 900 * np.exp(-tt * 25) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)


def draw():
    # pen stroke: band-passed noise with a scratchy amplitude flutter
    d = 0.32; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.sin(np.pi * tt / d) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 38 * tt))
    return hp(lp(n, 0.45), 0.12) * env


def chime():
    x = np.zeros(int(0.9 * SR)); a = ding(1319, 0.6) * 0.8; b = ding(1976, 0.7)
    x[:len(a)] += a; o = int(0.08 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def music(d=30.0, bpm=100):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    chords = [[220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [261.63, 329.63, 392.00], [196.00, 246.94, 293.66]]
    roots = [110.00, 87.31, 130.81, 98.00]
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        c = chords[b % 4]; r = roots[b % 4]; o = int(b * bar * SR); L = min(int(bar * SR), n - o)
        if L <= 0:
            break
        tt = np.arange(L) / SR
        env = np.minimum(1, tt / 0.5) * np.minimum(1, (bar - tt) / 0.4)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.004 * tt) for f in c)
        x[o:o + L] += pad * env * 0.035
        for k in (0, 2.5):                                   # soft bass
            bo = o + int(k * beat * SR); bl = min(int(beat * 1.5 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                x[bo:bo + bl] += np.sin(2 * np.pi * r * bt) * np.exp(-bt * 3) * np.minimum(1, bt * 200) * 0.2
        pat = [c[0] * 2, c[2] * 2, c[1] * 2, c[2] * 2, c[0] * 2, c[1] * 2, c[2] * 2, c[1] * 4]
        for k, f in enumerate(pat):                          # muted marimba plucks (8ths)
            ao = o + int(k * beat / 2 * SR); dl = int(0.35 * SR); al = min(dl, n - ao)
            if al > 0:
                pt = np.arange(al) / SR
                s = (np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(2 * np.pi * f * 4 * pt) * np.exp(-pt * 40)) * np.exp(-pt * 11)
                x[ao:ao + al] += s * np.minimum(1, pt * 600) * (0.14 if k % 2 == 0 else 0.10)
        for k in range(8):                                   # shaker on the off-8ths
            if k % 2 == 1:
                so = o + int(k * beat / 2 * SR); sl = min(int(0.05 * SR), n - so)
                if sl > 0:
                    st = np.arange(sl) / SR
                    x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * 80) * 0.04
    fade = np.minimum(1, tt_all / 0.8) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save("tick", tick()); save("click", click()); save("pop", pop()); save("draw", draw())
save("ding", chime()); save("music", music())
