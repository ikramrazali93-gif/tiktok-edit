"""Generated SFX + music bed for perangkap-cicak-8 ("8-bit arcade" look). No licensed audio: everything is
synthesised here with numpy (square / pulse / triangle waves + noise, chiptune style). Usage: python3 sfx.py <sfx_dir>
  blip    - tiny square tick (typed title letters, x10 counter, HUD flash on cuts)
  coin    - two-note coin pickup (score ticks)
  hit     - 8-bit noise thud + down-sweep (title box, sprites spawning)
  power   - rising pulse arpeggio (ITEM BARU, BONUS slots)
  levelup - short major fanfare (LEVEL UP!)
  select  - confirm jingle (end card)
  music   - chiptune bed, 124 bpm: triangle bass (C-Am-F-G), 25% pulse arps on 16ths, noise hats, soft kick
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


def sq(f, tt, duty=0.5):
    return np.where((f * tt) % 1.0 < duty, 1.0, -1.0)


def sqf(fv, duty=0.5):                        # square with a time-varying frequency array
    ph = np.cumsum(fv) / SR
    return np.where(ph % 1.0 < duty, 1.0, -1.0)


def tri(f, tt):
    return 2 * np.abs(2 * ((f * tt) % 1.0) - 1) - 1


def env(tt, a=0.003, d=0.1):
    return np.minimum(1, tt / a) * np.exp(-tt / d)


def blip():
    tt = t(0.05)
    return sq(1760, tt, 0.25) * env(tt, 0.001, 0.025) * 0.6


def coin():
    a = t(0.07); b = t(0.32)
    return np.concatenate([sq(988, a, 0.5) * 0.5, sq(1319, b, 0.5) * 0.5 * np.exp(-b * 9)])


def hit():
    tt = t(0.22)
    n = rng.choice([-1.0, 1.0], len(tt))
    n = np.repeat(n[::12], 12)[:len(tt)]          # crunchy 8-bit noise (sample-and-hold)
    sweep = sqf(420 * np.exp(-tt * 14) + 60, 0.5)
    return (n * 0.5 + sweep * 0.6) * env(tt, 0.002, 0.06)


def power():
    notes = [523.25, 659.25, 783.99, 1046.5, 1318.5]
    x = []
    for i, f in enumerate(notes):
        tt = t(0.05 if i < len(notes) - 1 else 0.22)
        x.append(sq(f, tt, 0.25) * (0.5 if i < len(notes) - 1 else 0.5 * np.exp(-tt * 10)))
    return np.concatenate(x)


def levelup():
    seq = [(523.25, 0.08), (659.25, 0.08), (783.99, 0.08), (1046.5, 0.08), (783.99, 0.08), (1046.5, 0.36)]
    x = []
    for f, d in seq:
        tt = t(d)
        x.append((sq(f, tt, 0.5) * 0.4 + sq(f / 2, tt, 0.25) * 0.25) * np.minimum(1, (d - tt) / 0.01 + 0.0)
                 * (np.exp(-tt * 5) if d > 0.1 else 1))
    return np.concatenate(x)


def select():
    a = t(0.09); b = t(0.4)
    return np.concatenate([sq(784, a, 0.25) * 0.5, (sq(1568, b, 0.25) * 0.4 + tri(392, b) * 0.4) * np.exp(-b * 6)])


def music(d=26.0, bpm=124):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    roots = [130.81, 110.00, 87.31, 98.00]                          # C - Am - F - G
    chords = [[523.25, 659.25, 783.99], [440.00, 523.25, 659.25], [349.23, 440.00, 523.25], [392.00, 493.88, 587.33]]
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = int(b * bar * SR); r = roots[b % 4]
        for k in range(8):                                          # triangle bass on 8ths, octave bounce
            f = r if k % 2 == 0 else r * 2
            bo = o + int(k * beat / 2 * SR); bl = min(int(beat / 2 * 0.9 * SR), n - bo)
            if bl > 0:
                bt = np.arange(bl) / SR
                x[bo:bo + bl] += tri(f, bt) * np.minimum(1, (bl / SR - bt) / 0.01) * 0.22
        ch = chords[b % 4]
        for k in range(16):                                         # 25% pulse arps on 16ths
            f = ch[k % 3] * (2 if k % 8 == 7 else 1)
            mo = o + int(k * beat / 4 * SR); ml = min(int(beat / 4 * 0.8 * SR), n - mo)
            if ml > 0:
                mt = np.arange(ml) / SR
                x[mo:mo + ml] += sq(f, mt, 0.25) * np.exp(-mt * 18) * 0.045
        for k in range(8):                                          # noise hats on 8ths
            so = o + int(k * beat / 2 * SR); sl = min(int(0.03 * SR), n - so)
            if sl > 0:
                st = np.arange(sl) / SR
                hn = rng.choice([-1.0, 1.0], sl)
                x[so:so + sl] += hn * np.exp(-st * 120) * (0.03 if k % 2 else 0.02)
        for k in (0, 2):                                            # soft kick on 1 and 3
            ko = o + int(k * beat * SR); kl = min(int(0.12 * SR), n - ko)
            if kl > 0:
                kt = np.arange(kl) / SR
                x[ko:ko + kl] += np.sin(2 * np.pi * np.cumsum(55 + 140 * np.exp(-kt * 40)) / SR) * np.exp(-kt * 22) * 0.28
    x = lp(x, 0.55)                                                  # take the harsh edge off the squares
    fade = np.minimum(1, tt_all / 0.4) * np.minimum(1, (d - tt_all) / 1.2)
    return x * fade


save("blip", blip()); save("coin", coin()); save("hit", hit()); save("power", power())
save("levelup", levelup()); save("select", select()); save("music", music())
