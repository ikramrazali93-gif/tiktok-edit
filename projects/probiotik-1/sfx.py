"""Generated SFX + music bed for probiotik-1 ("Persiapan raya" look). No licensed audio: everything is synthesised
here with numpy. Usage: python3 sfx.py <sfx_dir>
  tick   - crisp short click (cards placing, list rows, slot word)
  pop    - short pop (spare)
  boing / pow - spare (not used in this video)
  whoosh - quick filtered air swish for the section marks on cuts, the hook line swap and the end card
  ding   - soft bonang-like two-gong chime (hook card, pelita lamps, tick, CTA)
  music  - light raya bed, 100 bpm in D major: round bass on 1 and 3, bonang-like bell plucks on quarters,
           kompang (frame drum) dum/tak pattern on 8ths, a soft shaker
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


def gong(f0, d):
    tt = t(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in [(1, 1, 3.5), (.35, 2.76, 7), (.18, 5.40, 12)])
    return x * np.minimum(1, tt * 500)


def chime():
    x = np.zeros(int(0.9 * SR)); a = gong(1175, 0.7) * 0.8; b = gong(1568, 0.8)
    x[:len(a)] += a; o = int(0.08 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def tick():
    tt = t(0.06)
    x = hp(rng.standard_normal(len(tt)), 0.5) * np.exp(-tt * 160) * 0.6
    return x + np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 90) * 0.8


def music(d=24.0, bpm=100):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [130.81, 174.61, 196.00, 130.81]                    # C - F - G - C, transposed to D below
    arps = [[523.25, 659.25, 783.99, 659.25], [523.25, 698.46, 880.00, 698.46],
            [493.88, 587.33, 783.99, 587.33], [523.25, 659.25, 783.99, 1046.5]]
    TR = 1.1225                                                  # probiotik-1: D major, 100 bpm (raya bed)
    roots = [r * TR for r in roots]; arps = [[f * TR for f in a] for a in arps]
    nb = int(np.ceil(d / bar))
    kom = [(0, "dum"), (2, "tak"), (3, "tak"), (4, "dum"), (6, "tak"), (7, "dum")]    # kompang on 8ths
    for b in range(nb):
        o = int(b * bar * SR)
        r = roots[b % 4]
        for k, f in [(0, r / 2), (2, r / 2 * 1.4983)]:                       # round root / fifth on 1 and 3
            bo = o + int(k * beat * SR); bl = min(int(beat * 1.6 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                s = np.sin(2 * np.pi * f * bt) + 0.15 * np.sin(2 * np.pi * 2 * f * bt) * np.exp(-bt * 8)
                x[bo:bo + bl] += s * np.exp(-bt * 2.5) * np.minimum(1, bt * 200) * 0.28
        for k in range(4):                                                   # bonang-like bell plucks on quarters
            f = arps[b % 4][k] * (0.5 if k % 2 else 1)
            mo = o + int(k * beat * SR); ml = min(int(0.7 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                s = (np.sin(2 * np.pi * f * mt) + 0.25 * np.sin(2 * np.pi * 2.76 * f * mt) * np.exp(-mt * 18)) * np.exp(-mt * 5)
                x[mo:mo + ml] += s * np.minimum(1, mt * 900) * (0.075 if k == 0 else 0.05)
        for k, kind in kom:                                                  # kompang dum / tak
            co = o + int(k * beat / 2 * SR); cl = min(int(0.18 * SR), n - co)
            if cl > 0:
                ct = np.arange(cl) / SR
                if kind == "dum":
                    s = np.sin(2 * np.pi * (120 + 60 * np.exp(-ct * 40)) * ct) * np.exp(-ct * 22) * 0.16
                else:
                    s = hp(rng.standard_normal(cl), 0.35) * np.exp(-ct * 55) * 0.07 + np.sin(2 * np.pi * 380 * ct) * np.exp(-ct * 45) * 0.05
                x[co:co + cl] += s
        for k in range(8):                                                   # soft shaker on 8ths
            so = o + int(k * beat / 2 * SR); sl = min(int(0.06 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * 60) * (0.015 if k % 2 else 0.022)
    fade = np.minimum(1, tt_all / 0.4) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


save("tick", tick()); save("pop", pop()); save("boing", boing()); save("pow", pow_()); save("whoosh", whoosh())
save("ding", chime()); save("music", music())
