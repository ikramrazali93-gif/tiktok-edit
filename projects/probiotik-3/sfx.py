"""Generated SFX + music bed for probiotik-3 ("calm trust seal" look). No licensed audio: everything is
synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  tick   - crisp short click (hook line flips, checklist row)
  pop    - short pop (product card, CTA)
  stamp  - soft rubber-stamp thud + paper tap (seal check on "halal", checklist ticks)
  boing / pow - spare (not used in this video)
  whoosh - quick filtered air swish for the seal marks on cuts and the end card
  ding   - light two-partial chime (hook badge, CTA)
  music  - calm bed, 84 bpm in D: I-vi-IV-V, warm sine pad, round bass on 1 and 3, soft glassy plucks on
           quarters, quiet shaker on 8ths
"""
import numpy as np, wave, sys, os

SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(44)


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


def ding(f0=1568, d=1.0):
    tt = t(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in [(1, 1, 4), (.5, 2.01, 6), (.3, 3.02, 9)])
    return x * np.minimum(1, tt * 400)


def pop(f0=900):
    tt = t(0.12)
    f = f0 * (1 + 1.4 * np.exp(-tt * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 38) * np.minimum(1, tt * 2000)


def boing():
    tt = t(0.55)
    f = 180 + 260 * np.exp(-tt * 5) * (1 + 0.18 * np.sin(2 * np.pi * 14 * tt))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6) * np.minimum(1, tt * 800)


def pow_():
    tt = t(0.32)
    body = np.sin(2 * np.pi * (70 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
    crack = hp(rng.standard_normal(len(tt)), 0.4) * np.exp(-tt * 55) * 0.7
    return body + crack


def whoosh():
    d = 0.32; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.sin(np.pi * tt / d) ** 2
    y = np.zeros_like(n); s = 0.0
    for i in range(len(n)):                      # sweeping one-pole low-pass (dark -> bright -> dark)
        a = 0.04 + 0.5 * np.sin(np.pi * i / len(n)) ** 2
        s += a * (n[i] - s); y[i] = s
    return hp(y, 0.02) * env


def chime():
    x = np.zeros(int(0.9 * SR)); a = ding(1175, 0.6) * 0.8; b = ding(1760, 0.7)
    x[:len(a)] += a; o = int(0.08 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def tick():
    tt = t(0.06)
    x = hp(rng.standard_normal(len(tt)), 0.5) * np.exp(-tt * 160) * 0.6
    return x + np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 90) * 0.8


def stamp():
    tt = t(0.22)
    body = np.sin(2 * np.pi * (95 + 60 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 22)
    tap = hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 90) * 0.35
    return (body + tap) * np.minimum(1, tt * 1500)


def music(d=26.0, bpm=84):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [130.81, 110.00, 174.61, 196.00]                     # C - Am - F - G, transposed to D below
    chords = [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]]
    arps = [[523.25, 659.25, 783.99, 659.25], [440.00, 523.25, 659.25, 523.25],
            [523.25, 698.46, 880.00, 698.46], [493.88, 587.33, 783.99, 587.33]]
    TR = 1.1225                                                  # probiotik-3: D major, 84 bpm (calm trust bed)
    roots = [r * TR for r in roots]; arps = [[f * TR for f in a] for a in arps]
    chords = [[f * TR for f in c] for c in chords]
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = int(b * bar * SR)
        r = roots[b % 4]
        pl = min(int(bar * 1.15 * SR), n - o)                                # warm pad, slow swell per bar
        if pl > 0:
            pt = np.arange(pl) / SR
            env = np.minimum(1, pt / 0.6) * np.exp(-pt * 0.5) * np.minimum(1, (pl / SR - pt) / 0.3)
            pad = sum(np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(2 * np.pi * 2 * f * pt + 0.3) for f in chords[b % 4])
            x[o:o + pl] += pad * env * 0.045
        for k, f in [(0, r / 2), (2, r / 2 * 1.4983)]:                       # round root / fifth on 1 and 3
            bo = o + int(k * beat * SR); bl = min(int(beat * 1.8 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                s = np.sin(2 * np.pi * f * bt) + 0.12 * np.sin(2 * np.pi * 2 * f * bt) * np.exp(-bt * 8)
                x[bo:bo + bl] += s * np.exp(-bt * 2.2) * np.minimum(1, bt * 200) * 0.28
        for k in range(4):                                                   # soft glassy plucks on quarters
            f = arps[b % 4][k] * (0.5 if k % 2 else 1)
            mo = o + int(k * beat * SR); ml = min(int(0.7 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                s = (np.sin(2 * np.pi * f * mt) + 0.25 * np.sin(2 * np.pi * 3.0 * f * mt) * np.exp(-mt * 25)) * np.exp(-mt * 5)
                x[mo:mo + ml] += s * np.minimum(1, mt * 600) * (0.07 if k == 0 else 0.045)
        for k in range(8):                                                   # quiet shaker on 8ths
            so = o + int(k * beat / 2 * SR); sl = min(int(0.07 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += hp(rng.standard_normal(sl), 0.6) * np.sin(np.pi * st / (sl / SR)) * (0.012 if k % 2 else 0.018)
    fade = np.minimum(1, tt_all / 0.4) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


save("tick", tick()); save("pop", pop()); save("boing", boing()); save("pow", pow_()); save("whoosh", whoosh())
save("ding", chime()); save("stamp", stamp()); save("music", music())
