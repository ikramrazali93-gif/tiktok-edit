"""Generated SFX + music bed for triion-5 ("road trip" look). No licensed audio: everything
is synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  tick   - crisp short click (counter chips, route dots)
  pop    - short pop (cards / pills landing, CTA)
  pow    - soft thud (map pin landing)
  boing  - spare (not used by default)
  whoosh - quick filtered air swish for the map-pin marks on cuts and the end card
  ding   - light two-partial chime (sun rising, sparkles, CTA)
  psst   - short spray mist burst (spray pill puffs)
  beep   - soft two-tone car horn "beep-beep" (little car arriving, end card)
  music  - sunny road-trip bed, 112 bpm in D major (D - A - Bm - G): driving eighth-note bass, light clap on
           2 and 4, open hi-hat offbeats, bright plucked arpeggio on 8ths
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


def psst():
    d = 0.42; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.minimum(1, tt * 120) * np.exp(-tt * 7)
    return hp(hp(n, 0.55), 0.55) * env


def beep():
    x = np.zeros(int(0.5 * SR))
    for o in (0.0, 0.2):
        tt = t(0.14)
        s = sum(np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt) for f in (440, 554))
        s = lp(s, 0.18) * np.minimum(1, tt * 300) * np.minimum(1, (0.14 - tt) * 200)
        i = int(o * SR); x[i:i + len(s)] += s
    return x


def music(d=26.0, bpm=112):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [146.83, 110.00, 123.47, 98.00]                     # D - A - Bm - G
    arps = [[587.33, 739.99, 880.00, 739.99], [554.37, 659.25, 880.00, 659.25],
            [587.33, 739.99, 987.77, 739.99], [587.33, 783.99, 987.77, 783.99]]
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = int(b * bar * SR)
        r = roots[b % 4]
        for k in range(8):                                                   # driving root eighths (octave on offbeats)
            f = r / 2 if k % 2 == 0 else r
            bo = o + int(k * beat / 2 * SR); bl = min(int(beat * 0.45 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                s = np.sin(2 * np.pi * f * bt) + 0.2 * np.sin(2 * np.pi * 2 * f * bt) * np.exp(-bt * 10)
                x[bo:bo + bl] += s * np.exp(-bt * 7) * np.minimum(1, bt * 300) * (0.26 if k % 2 == 0 else 0.13)
        for k in range(8):                                                   # bright plucked arpeggio on 8ths
            f = arps[b % 4][k % 4] * (1 if k < 4 else 0.5)
            mo = o + int(k * beat / 2 * SR); ml = min(int(0.32 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                s = (np.sin(2 * np.pi * f * mt) + 0.35 * np.sin(2 * np.pi * 3.0 * f * mt) * np.exp(-mt * 18)) * np.exp(-mt * 9)
                x[mo:mo + ml] += s * np.minimum(1, mt * 900) * (0.06 if k % 4 == 0 else 0.04)
        for k in (1, 3):                                                     # light clap on 2 and 4
            co = o + int(k * beat * SR); cl = min(int(0.18 * SR), n - co)
            if cl > 0:
                ct = np.arange(cl) / SR
                nz = hp(rng.standard_normal(cl), 0.3)
                env = sum(np.exp(-np.maximum(0, ct - dd) * 60) * (ct >= dd) for dd in (0, 0.012, 0.024))
                x[co:co + cl] += nz * env * 0.045
        for k in range(8):                                                   # hats: closed on 8ths, open on offbeats
            so = o + int(k * beat / 2 * SR); sl = min(int((0.12 if k % 2 else 0.04) * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * (25 if k % 2 else 80)) * (0.022 if k % 2 else 0.018)
    fade = np.minimum(1, tt_all / 0.4) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


save("tick", tick()); save("pop", pop()); save("boing", boing()); save("pow", pow_()); save("whoosh", whoosh())
save("ding", chime()); save("psst", psst()); save("beep", beep()); save("music", music())
