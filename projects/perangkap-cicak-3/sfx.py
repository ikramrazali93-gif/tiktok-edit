"""SFX + music bed for the gecko & cockroach glue trap, video 1 ("Surprise gift box" look). Everything is generated
here (numpy), no licensed audio: a party-popper pop, a confetti rustle, a fast-forward whoosh, a gift-reveal ding with
sparkle, a chip tick, a soft bubble pop, a two-note end chime, and a bouncy marimba music bed (C - Am - F - G,
112 bpm, soft kick + finger-snap). The user can swap the bed for a trending sound in TikTok.

Usage: python3 sfx.py <sfx_dir>
"""
import numpy as np, wave, sys, os

SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(23)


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


def bell(f0, d=0.9, k=5):
    tt = t(d)
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k * kk) for a, m, kk in
            [(1, 1, 1), (.35, 2.0, 1.6), (.18, 3.01, 2.4)])
    return x * np.minimum(1, tt * 500)


def popper():
    """party popper: a sharp low crack + a burst of bright noise"""
    tt = t(0.45)
    crack = np.sin(2 * np.pi * np.cumsum(260 * np.exp(-tt * 40) + 70) / SR) * np.exp(-tt * 30)
    burst = hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 18) * 0.7
    return crack + burst


def confetti():
    """paper confetti rustle: sparse crackles falling off"""
    d = 0.9; tt = t(d)
    cr = (rng.random(len(tt)) < 0.012) * rng.standard_normal(len(tt))
    cr = hp(lp(cr, 0.6), 0.2)
    return cr * np.exp(-tt * 3.2) * np.minimum(1, tt / 0.02)


def whoosh(d=0.55, up=True):
    """fast-forward whoosh: band-passed noise sweeping up"""
    tt = t(d); n = rng.standard_normal(len(tt))
    a = np.linspace(0.04, 0.5, len(tt)) if up else np.linspace(0.5, 0.04, len(tt))
    y = np.zeros_like(n); s = 0.0
    for i in range(len(n)):
        s += a[i] * (n[i] - s); y[i] = s
    return hp(y, 0.02) * np.sin(np.pi * tt / d) ** 1.4


def ding():
    """gift reveal: a bright bell pair + sparkle glints"""
    x = np.zeros(int(1.3 * SR))
    a = bell(1318.5, 1.1) * 0.8; b = bell(1975.5, 1.0) * 0.7
    x[:len(a)] += a; o = int(0.09 * SR); x[o:o + len(b)] += b[:len(x) - o]
    for k in range(6):
        g = bell(2637 + 420 * k, 0.25, 18) * 0.18; o = int((0.15 + 0.07 * k) * SR)
        x[o:o + len(g)] += g[:len(x) - o]
    return x


def tick():
    """chip tick: tiny wooden tock"""
    tt = t(0.12)
    return np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 70) + 0.5 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 50)


def pop():
    """soft bubble pop"""
    tt = t(0.12); f = 420 * np.exp(-tt * 10) + 380
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 35)


def chime():
    """two-note end-card chime"""
    x = np.zeros(int(1.3 * SR)); a = bell(1046.5, 0.9) * 0.8; b = bell(1568, 1.1)
    x[:len(a)] += a; o = int(0.14 * SR); x[o:o + len(b)] += b[:len(x) - o]
    return x


def marimba(f, d=0.6):
    tt = t(d)
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6) + 0.25 * np.sin(2 * np.pi * f * 3.9 * tt) * np.exp(-tt * 22)
    return x * np.minimum(1, tt * 1500)


def music(d=36.0, bpm=112):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    # C, Am, F, G (marimba arpeggios, mid register)
    chords = [[261.63, 329.63, 392.00, 523.25], [220.00, 261.63, 329.63, 440.00],
              [174.61, 220.00, 261.63, 349.23], [196.00, 246.94, 293.66, 392.00]]
    roots = [65.41, 55.00, 43.65, 49.00]
    patt = [0, 2, 1, 3, 2, 1, 3, 2]
    for b in range(int(np.ceil(d / bar))):
        c = chords[b % 4]; r = roots[b % 4] * 2; o = int(b * bar * SR)
        if o >= n:
            break
        for k in range(8):
            po = o + int(k * beat / 2 * SR)
            s = marimba(c[patt[k]], 0.5) * (0.15 if k % 2 == 0 else 0.10)
            L = min(len(s), n - po)
            if L > 0:
                x[po:po + L] += s[:L]
        for k in (0, 2):                                   # bouncy bass + soft kick
            bo = o + int(k * beat * SR); bl = min(int(beat * 0.9 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                x[bo:bo + bl] += np.sin(2 * np.pi * r * bt) * np.exp(-bt * 5.0) * np.minimum(1, bt * 300) * 0.22
                kick = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-bt * 30) + 45) / SR) * np.exp(-bt * 18)
                x[bo:bo + bl] += kick * 0.18
        for k in (1, 3):                                   # finger snap
            so = o + int(k * beat * SR); sl = min(int(0.09 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += hp(rng.standard_normal(sl), 0.35) * np.exp(-st * 60) * 0.09
    fade = np.minimum(1, tt_all / 0.6) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save("popper", popper()); save("confetti", confetti()); save("whoosh", whoosh()); save("ding", ding())
save("tick", tick()); save("pop", pop()); save("chime", chime())
save("music", music())
