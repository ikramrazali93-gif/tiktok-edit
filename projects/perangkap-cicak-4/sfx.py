"""Generated SFX + music bed for perangkap-cicak-4 ("Detective case file" look). No licensed audio: everything is
synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  shutter - evidence-camera shutter click for the corner photo brackets on cuts
  paper   - manila card / folder tab sliding in
  pen     - short red-pen scribble (hook counter ticks, the case note)
  stamp   - soft ink-stamp thud
  ding    - light two-partial chime for the CTA
  music   - quiet "investigation" bed: plucked minor bass walk (Dm-Bb-Gm-A), soft brushed hat, light vibes-like
            mallet notes, 92 bpm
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


def shutter():
    # two quick mechanical clicks (curtain open / close) with a tiny spring ring
    x = np.zeros(int(0.16 * SR))
    for o, a in ((0.0, 1.0), (0.075, 0.75)):
        tt = t(0.035)
        c = hp(rng.standard_normal(len(tt)), 0.35) * np.exp(-tt * 180) * a
        c += 0.25 * a * np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 120)
        i = int(o * SR); x[i:i + len(c)] += c
    return x


def paper():
    d = 0.26; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.sin(np.pi * tt / d) ** 2
    return hp(lp(n, 0.35), 0.05) * env


def pen():
    d = 0.22; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.sin(np.pi * tt / d) ** 1.2 * (0.6 + 0.4 * np.sin(2 * np.pi * 26 * tt) ** 2)
    return hp(lp(n, 0.55), 0.2) * env


def stamp():
    tt = t(0.22)
    body = np.sin(2 * np.pi * (95 + 60 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 22)
    slap = hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 90) * 0.5
    return body + slap


def chime():
    x = np.zeros(int(0.9 * SR)); a = ding(1175, 0.6) * 0.8; b = ding(1760, 0.7)
    x[:len(a)] += a; o = int(0.08 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def music(d=30.0, bpm=92):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    # Dm - Bb - Gm - A (walking bass, 4 notes per bar)
    walks = [[73.42, 87.31, 110.00, 98.00], [58.27, 73.42, 87.31, 77.78],
             [98.00, 87.31, 73.42, 65.41], [55.00, 69.30, 82.41, 69.30]]
    mallet = [[587.33, 698.46], [466.16, 587.33], [392.00, 466.16], [554.37, 659.25]]
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = int(b * bar * SR)
        for k, f in enumerate(walks[b % 4]):                 # plucked upright-ish bass
            bo = o + int(k * beat * SR); bl = min(int(beat * 0.95 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                s = (np.sin(2 * np.pi * f * bt) + 0.35 * np.sin(2 * np.pi * 2 * f * bt) * np.exp(-bt * 8))
                x[bo:bo + bl] += s * np.exp(-bt * 4.5) * np.minimum(1, bt * 300) * 0.30
        for k in range(8):                                   # brushed hat on 8ths, swung a touch
            so = o + int((k * beat / 2 + (0.06 * beat if k % 2 else 0)) * SR); sl = min(int(0.09 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * (45 if k % 2 else 30)) * (0.030 if k % 2 else 0.045)
        for k, f in ((0, mallet[b % 4][0]), (2.5, mallet[b % 4][1])):   # soft vibes-like mallet notes
            mo = o + int(k * beat * SR); ml = min(int(1.4 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                trem = 1 + 0.25 * np.sin(2 * np.pi * 5.5 * mt)
                s = (np.sin(2 * np.pi * f * mt) + 0.2 * np.sin(2 * np.pi * 4 * f * mt) * np.exp(-mt * 12)) * np.exp(-mt * 2.2)
                x[mo:mo + ml] += s * trem * np.minimum(1, mt * 500) * 0.07
    fade = np.minimum(1, tt_all / 0.6) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save("shutter", shutter()); save("paper", paper()); save("pen", pen()); save("stamp", stamp())
save("ding", chime()); save("music", music())
