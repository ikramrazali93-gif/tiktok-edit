"""SFX + generated music bed for go-smell-5 ("Stopwatch sporty" look). Everything is synthesised here: no licensed
audio. Usage: python3 sfx.py <out_dir>"""
import numpy as np, wave, sys, os
SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(11)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    w = wave.open(os.path.join(out, name + '.wav'), 'w')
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
    x = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt * k) for a, m, k in [(1, 1, 4), (.5, 2.01, 6), (.3, 3.02, 9), (.2, 4.2, 12)])
    return x * np.minimum(1, tt * 400)


def whoosh(d=0.5):
    tt = t(d); n = rng.standard_normal(len(tt))
    env = np.sin(np.pi * tt / d) ** 2
    cut = 0.02 + 0.33 * np.sin(np.pi * tt / d)
    return hp(lp(n, cut), 0.01) * env


def pop():
    tt = t(0.12); f = 900 * np.exp(-tt * 25) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)


def tick1():
    # one mechanical stopwatch tick: a bright click with a tiny metallic ring
    tt = t(0.05)
    return hp(rng.standard_normal(len(tt)), 0.5) * np.exp(-tt * 260) + 0.5 * np.sin(2 * np.pi * 4200 * tt) * np.exp(-tt * 180)


def ticks(n=6, gap=0.16):
    # "tik-tik-tik": a short run of stopwatch ticks (alternating level, like a real escapement)
    x = np.zeros(int((n * gap + 0.1) * SR))
    for i in range(n):
        s = tick1() * (1.0 if i % 2 == 0 else 0.7); o = int(i * gap * SR)
        x[o:o + len(s)] += s[:len(x) - o]
    return x


def stop():
    # stopwatch "stop": a firm double click plus a short bell
    x = np.zeros(int(0.9 * SR))
    for o, a in ((0.0, 1.0), (0.035, 0.8)):
        c = tick1() * a; i = int(o * SR); x[i:i + len(c)] += c[:len(x) - i]
    b = ding(2093, 0.7) * 0.55; i = int(0.06 * SR); x[i:i + len(b)] += b[:len(x) - i]
    return x


def slap():
    # sticker slapped on: low thump + papery smack
    tt = t(0.24)
    body = np.sin(2 * np.pi * np.cumsum(160 * np.exp(-tt * 20) + 60) / SR) * np.exp(-tt * 20)
    smack = hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 70) * 0.9
    return body + smack


def whistle():
    # short, soft two-pulse coach whistle (pea-whistle trill), kept quiet in the mix
    d = 0.42; tt = t(d)
    f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 34 * tt))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.04)
    env *= np.where((tt > 0.17) & (tt < 0.22), 0.15, 1.0)
    breath = hp(rng.standard_normal(len(tt)), 0.4) * 0.12
    return (tone * 0.8 + breath) * env


def meter():
    # gauge dropping: four descending blips
    x = np.zeros(int(0.7 * SR))
    for i, f in enumerate([1320, 1100, 880, 660]):
        tt = t(0.09); s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 30) * np.minimum(1, tt * 2000)
        o = int(i * 0.11 * SR); x[o:o + len(s)] += s[:len(x) - o]
    return x


def spray():
    d = 0.8; tt = t(d); n = rng.standard_normal(len(tt))
    env = np.minimum(1, tt / 0.02) * np.exp(-np.maximum(0, tt - 0.3) * 7)
    return hp(lp(n, 0.55), 0.28) * env


def bell():
    # end card: bright "ding-ding" (finish bell)
    x = np.zeros(int(1.3 * SR))
    for o in (0.0, 0.16):
        b = ding(1976, 1.0); i = int(o * SR); x[i:i + len(b)] += b[:len(x) - i]
    return x


save('tick', ticks()); save('stop', stop()); save('slap', slap()); save('whistle', whistle())
save('meter', meter()); save('spray', spray()); save('bell', bell()); save('pop', pop())
save('whoosh', whoosh()); save('swish', whoosh(0.28))


def music(d=28.0, bpm=112):
    # upbeat "game day" bed (generated): four-on-the-floor soft kick, claps on 2 and 4, offbeat closed hats,
    # plucky bass and short synth stabs. Chords Am - F - C - G, one bar each. Kept low under the voice.
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    chords = [[220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [261.63, 329.63, 392.00], [196.00, 246.94, 293.66]]
    roots = [55.00, 43.65, 65.41, 49.00]

    def put(o, s, g):
        o = int(o); L = min(len(s), n - o)
        if L > 0 and o >= 0:
            x[o:o + L] += s[:L] * g

    kt = t(0.22); kick = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-kt * 30) + 45) / SR) * np.exp(-kt * 14)
    ct = t(0.16); clap = hp(rng.standard_normal(len(ct)), 0.25) * (np.exp(-ct * 35) + 0.5 * np.exp(-np.maximum(0, ct - 0.012) * 45))
    ht = t(0.04); hat = hp(rng.standard_normal(len(ht)), 0.6) * np.exp(-ht * 150)

    def bass(f, dd):
        bt = t(dd); return (np.sin(2 * np.pi * f * bt) + 0.3 * np.sin(2 * np.pi * 2 * f * bt)) * np.exp(-bt * 5) * np.minimum(1, bt * 400)

    def stab(c, dd=0.16):
        st = t(dd); s = sum(np.sign(np.sin(2 * np.pi * f * st)) * 0.5 + np.sin(2 * np.pi * f * 2 * st) for f in c)
        return lp(s, 0.12) * np.exp(-st * 16) * np.minimum(1, st * 800)

    for b in range(int(np.ceil(d / bar))):
        o = b * bar * SR; c = chords[b % 4]; r = roots[b % 4]
        for k in range(4):
            put(o + k * beat * SR, kick, 0.30)
            put(o + (k + 0.5) * beat * SR, hat, 0.07)
            if k in (1, 3):
                put(o + k * beat * SR, clap, 0.10)
        for k, dd in ((0, 0.4), (1.5, 0.25), (2, 0.4), (3.5, 0.25)):
            put(o + k * beat * SR, bass(r * (2 if k == 1.5 else 1), dd), 0.22)
        for k in (0.5, 1.75, 2.5):
            put(o + k * beat * SR, stab(c), 0.05)
    fade = np.minimum(1, tt_all / 0.6) * np.minimum(1, (d - tt_all) / 1.5)
    return x * fade


save('music', music())
