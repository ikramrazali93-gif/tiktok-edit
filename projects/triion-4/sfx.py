"""Generated SFX + music bed for triion-4 ("car dashboard HUD" look). No licensed audio: everything is
synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  blip    - short rising HUD beep (panels power on, hook display, end card)
  count   - fast accelerating ticks (speedo needle revs, WANGI meter bars)
  scan    - rising sine sweep (scan beams on the jump cuts, gauge sweep, product card, lights-off scan)
  warn    - soft two-tone dashboard chime (amber warning lights)
  tick    - crisp short click (LEDs, chip, check)
  whoosh  - quick filtered air swish (end card)
  ding    - light two-partial chime (fresh, berguna, CTA)
  pop / squeak / bubbles / stamp / shutter / boing / pow - spare (not used in this video)
  music   - night-drive synth bed, 100 bpm in A minor: i-VI-III-VII, airy pad, pulsing 8th-note bass, soft
            square-ish arp on 8ths, round kick on 1 and 3, light closed-hat ticks on the off-beats
"""
import numpy as np, wave, sys, os

SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(136)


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


def shutter():
    tt = t(0.30)
    click = lambda o, g: np.where(tt >= o, hp(rng.standard_normal(len(tt)), 0.45) * np.exp(-np.maximum(tt - o, 0) * 260), 0) * g
    body = np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 120) * 0.25
    w0 = 0.09; wt = np.maximum(tt - w0, 0)
    whirr = np.where(tt >= w0, np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 34 * wt)) * wt) * np.sin(np.pi * np.minimum(wt / 0.18, 1)) * 0.22, 0)
    return (click(0.0, 0.9) + click(0.055, 0.55) + body + whirr) * np.minimum(1, tt * 3000)


def music(d=27.5, bpm=100):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [110.00, 174.61, 130.81, 196.00]                     # Am - F - C - G (vi-IV-I-V), transposed to A below
    chords = [[220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [261.63, 329.63, 392.00], [196.00, 246.94, 293.66]]
    arps = [[440.00, 523.25, 659.25, 523.25], [440.00, 523.25, 698.46, 523.25],
            [523.25, 659.25, 783.99, 659.25], [493.88, 587.33, 783.99, 587.33]]
    TR = 1.0                                                     # triion-4: A minor, 100 bpm, night-drive bed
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
            x[o:o + pl] += pad * env * 0.030
        for k in range(8):                                                   # soft square-ish arp on 8ths
            f = arps[b % 4][k % 4] * (2 if k in (3, 6) else 1)
            mo = o + int(k * beat / 2 * SR); ml = min(int(0.32 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                ph = 2 * np.pi * f * mt
                s = np.sin(ph) + np.sin(3 * ph) / 3 * np.exp(-mt * 18) + np.sin(5 * ph) / 5 * np.exp(-mt * 30)
                x[mo:mo + ml] += s * np.exp(-mt * 9) * np.minimum(1, mt * 600) * (0.034 if k % 2 == 0 else 0.024)
        for k in range(8):                                                   # pulsing 8th-note bass (ducked attack)
            bo = o + int(k * beat / 2 * SR); bl = min(int(beat / 2 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                f = r / 2
                s = np.sin(2 * np.pi * f * bt) + 0.35 * np.sin(4 * np.pi * f * bt) + 0.12 * np.sin(6 * np.pi * f * bt)
                x[bo:bo + bl] += s * np.minimum(1, bt / 0.05) * np.exp(-bt * 3.5) * 0.11
        for k in (0, 2):                                                     # soft round kick on 1 and 3
            ko = o + int(k * beat * SR); kl = min(int(0.22 * SR), n - ko)
            if kl > 0:
                kt = np.arange(kl) / SR
                x[ko:ko + kl] += np.sin(2 * np.pi * (52 + 70 * np.exp(-kt * 35)) * kt) * np.exp(-kt * 16) * 0.20
        for k in range(4):                                                   # light closed hats on the off-beats
            so = o + int((k + 0.5) * beat * SR); sl = min(int(0.05 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                x[so:so + sl] += hp(rng.standard_normal(sl), 0.75) * np.exp(-st * 90) * 0.020
    fade = np.minimum(1, tt_all / 0.4) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


def blip():
    tt = t(0.16)
    f = 1320 + 520 * np.minimum(1, tt / 0.05)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)
    return x * np.exp(-tt * 26) * np.minimum(1, tt * 1500)


def count():
    x = np.zeros(int(1.3 * SR))
    for i in range(30):
        o = int(1.1 * (i / 30) ** 0.85 * SR)
        tt = t(0.03)
        k = np.sin(2 * np.pi * (2600 + 25 * i) * tt) * np.exp(-tt * 220)
        x[o:o + len(k)] += k * (0.55 + 0.45 * i / 29)
    return x


def scan():
    d = 0.42; tt = t(d)
    f = 500 * 2 ** (tt / d * 1.6)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + 0.25 * np.sin(2 * np.pi * np.cumsum(2.01 * f) / SR)) * np.sin(np.pi * tt / d) ** 2


def squeak():
    d = 0.30; tt = t(d)
    f = 980 + 420 * np.sin(np.pi * tt / d) + 70 * np.sin(2 * np.pi * 37 * tt)       # arched pitch + chatter
    ph = 2 * np.pi * np.cumsum(f) / SR
    slip = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 52 * tt)) * np.exp(-tt * 2)       # stick-slip buzz
    x = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * slip
    return hp(x, 0.2) * np.sin(np.pi * tt / d) ** 0.7


def bubbles():
    x = np.zeros(int(0.65 * SR))
    for i in range(7):
        o = int((0.04 + 0.075 * i + rng.uniform(0, 0.03)) * SR)
        f0 = rng.uniform(520, 1250); d = rng.uniform(0.045, 0.075); tt = t(d)
        f = f0 * (1 + 0.9 * np.minimum(1, tt / d))
        b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45) * np.minimum(1, tt * 1500)
        x[o:o + len(b)] += b * rng.uniform(0.5, 1.0)
    return x


def warn():
    x = np.zeros(int(0.5 * SR))
    for o, f in [(0.0, 1046.5), (0.14, 784.0)]:
        tt = t(0.34)
        k = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 9) * np.minimum(1, tt * 800)
        i = int(o * SR); x[i:i + len(k)] += k[:len(x) - i]
    return x * 0.8


save("warn", warn()); save("blip", blip()); save("count", count()); save("scan", scan())
save("tick", tick()); save("pop", pop()); save("boing", boing()); save("pow", pow_()); save("whoosh", whoosh())
save("ding", chime()); save("stamp", stamp()); save("shutter", shutter()); save("music", music()); save("squeak", squeak()); save("bubbles", bubbles())
