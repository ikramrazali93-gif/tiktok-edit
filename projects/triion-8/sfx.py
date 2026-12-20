"""Generated SFX + music bed for triion-6 ("hanging air-freshener tag" look). No licensed audio: everything
is synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  tick   - crisp short click (product pill, charm string)
  pop    - short pop (tags / pills landing, bubbles, CTA)
  pow    - spare (not used by default)
  boing  - spare (not used by default)
  whoosh - quick filtered air swish (tags swinging in, end card)
  ding   - light two-partial chime (semerbak, sparkles, CTA)
  psst   - short spray mist burst (cold-open sprays, pill puffs)
  beep   - spare (not used by default)
  shine  - glossy rising sparkle (cut sparkles, hook, CTA)
  music  - glossy pop bed, 118 bpm in A major (A - F#m - D - E): soft four-on-the-floor kick, pumping offbeat bass,
           side-chained pad, bright bell arpeggio on 8ths, snaps on 2 and 4, light 16th shaker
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


def shine():
    x = np.zeros(int(0.75 * SR))
    for i, f in enumerate((2093.0, 2637.0, 3136.0, 3951.0, 4699.0)):
        tt = t(0.32)
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-tt * 16) * np.minimum(1, tt * 900)
        o = int(i * 0.055 * SR); x[o:o + len(s)] += s * (0.55 + 0.1 * i)
    tt = t(0.75)
    x += hp(rng.standard_normal(len(tt)), 0.7) * np.sin(np.pi * np.minimum(1, tt / 0.5)) ** 2 * 0.12
    return x


def music(d=24.0, bpm=118):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [110.00, 92.50, 73.42, 82.41]                                       # A - F#m - D - E
    chords = [[440.00, 554.37, 659.25], [369.99, 440.00, 554.37], [293.66, 369.99, 440.00], [329.63, 415.30, 493.88]]
    arps = [[880.00, 1108.73, 1318.51, 1108.73], [739.99, 880.00, 1108.73, 880.00],
            [739.99, 880.00, 1174.66, 880.00], [830.61, 987.77, 1318.51, 987.77]]
    pump = 1 - 0.62 * np.exp(-(tt_all % beat) * 9)                              # side-chain feel on the pad
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = int(b * bar * SR)
        r = roots[b % 4]
        bl = min(int(bar * SR), n - o)
        if bl > 0:                                                              # pad: soft saw-ish chord, pumped
            bt = np.arange(bl) / SR
            pad = sum(sum(np.sin(2 * np.pi * f * h * bt + h) / h ** 1.6 for h in (1, 2, 3, 4)) for f in chords[b % 4])
            x[o:o + bl] += pad * pump[o:o + bl] * np.minimum(1, bt / 0.05) * 0.018
        for k in range(4):                                                      # kick on every beat
            ko = o + int(k * beat * SR); kl = min(int(0.28 * SR), n - ko)
            if kl > 0:
                kt = np.arange(kl) / SR
                f = 46 + 70 * np.exp(-kt * 32)
                x[ko:ko + kl] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-kt * 11) * 0.30
            bo = o + int((k + 0.5) * beat * SR); bl2 = min(int(beat * 0.42 * SR), n - bo)   # offbeat bass
            if bl2 > 0:
                bt2 = np.arange(bl2) / SR
                s = np.sin(2 * np.pi * r * bt2) + 0.35 * np.sin(2 * np.pi * 2 * r * bt2) + 0.12 * np.sin(2 * np.pi * 3 * r * bt2)
                x[bo:bo + bl2] += s * np.exp(-bt2 * 6) * np.minimum(1, bt2 * 400) * 0.16
        for k in range(8):                                                      # bell arpeggio on 8ths
            f = arps[b % 4][k % 4] * (1 if (k // 4) % 2 == 0 else 1.5)
            mo = o + int(k * beat / 2 * SR); ml = min(int(0.4 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                s = (np.sin(2 * np.pi * f * mt) + 0.25 * np.sin(2 * np.pi * 4.0 * f * mt) * np.exp(-mt * 30)) * np.exp(-mt * 8)
                x[mo:mo + ml] += s * np.minimum(1, mt * 900) * (0.05 if k % 2 == 0 else 0.032)
        for k in (1, 3):                                                        # snaps on 2 and 4
            co = o + int(k * beat * SR); cl = min(int(0.12 * SR), n - co)
            if cl > 0:
                ct = np.arange(cl) / SR
                x[co:co + cl] += hp(rng.standard_normal(cl), 0.45) * np.exp(-ct * 70) * 0.07
        for k in range(16):                                                     # light 16th shaker
            so = o + int(k * beat / 4 * SR); sl = min(int(0.05 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += np.diff(rng.standard_normal(sl + 1)) * np.exp(-st * 70) * (0.016 if k % 2 else 0.009)
    fade = np.minimum(1, tt_all / 0.25) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


save("tick", tick()); save("pop", pop()); save("boing", boing()); save("pow", pow_()); save("whoosh", whoosh())
save("ding", chime()); save("psst", psst()); save("beep", beep()); save("shine", shine()); save("music", music())
