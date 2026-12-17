#!/usr/bin/env python3
"""Generated SFX + music bed for perangkap-cicak-6 ("Breaking news TV" look). No licensed audio: everything is
synthesised here with numpy. Usage: python3 sfx.py <sfx_dir>
  sting  - breaking-news stinger (low hit + bright minor stab) under the hook banner
  swoosh - short noise swoosh for straps sliding in / the ticker glint on cuts
  blip   - two-tone UI blip for the poll tick and each step lighting up
  ding   - light two-partial chime for the CTA
  music  - quiet news-desk bed: 16th-note synth pulse over Am-F-C-G, bass on the beat, soft kick on 1 and 3,
           light hats, 116 bpm
"""
import numpy as np, wave, sys, os
SR = 48000
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(66)


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = np.stack([x, x], 1)
    w = wave.open(os.path.join(out, name + ".wav"), "w")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


def t(d):
    return np.arange(int(d * SR)) / SR


def env(tt, a=0.004, dec=6.0):
    return np.minimum(1, tt / a) * np.exp(-tt * dec)


def smooth(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def sting():
    tt = t(1.3)
    hit = np.sin(2 * np.pi * (52 + 40 * np.exp(-tt * 18)) * tt) * env(tt, 0.002, 4.0)
    chord = sum(np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt) + 0.2 * np.sin(2 * np.pi * 3 * f * tt)
                for f in (440.0, 523.25, 659.25, 880.0))
    noise = smooth(rng.standard_normal(len(tt)), 6) * env(tt, 0.001, 30)
    return hit * 0.9 + chord * env(tt, 0.006, 3.2) * 0.2 + noise * 0.4


def swoosh():
    d = 0.45; tt = t(d); n = rng.standard_normal(len(tt)); p = tt / d
    lo = smooth(n, 28); hi = n - smooth(n, 5)
    return (lo * 2.2 * (1 - p) + hi * 0.5 * p) * np.sin(np.pi * p) ** 2


def blip():
    tt = t(0.16)
    f = np.where(tt < 0.06, 1318.5, 1760.0)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.003) * np.exp(-tt * 22)


def ding(f0=1568, d=1.0):
    tt = t(d)
    return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.01 * tt) * np.exp(-tt * 6)) * env(tt, 0.003, 4)


def music(d=30.0, bpm=116):
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); ta = np.arange(n) / SR
    chords = [(110.00, 220.00, 261.63, 329.63), (87.31, 174.61, 220.00, 261.63),
              (130.81, 196.00, 261.63, 329.63), (98.00, 196.00, 246.94, 293.66)]
    s16 = beat / 4

    def add(at, dur, fn):
        so = int(at * SR); sl = min(int(dur * SR), n - so)
        if sl > 0:
            x[so:so + sl] += fn(np.arange(sl) / SR)

    for b in range(int(np.ceil(d / bar))):
        o = b * bar; root, *tones = chords[b % 4]
        for k in range(16):                                   # synth pulse
            f = root * 2 if k % 4 == 0 else tones[k % 3]
            g = 0.10 if k % 4 == 0 else 0.06
            add(o + k * s16, s16 * 0.9, lambda st, f=f, g=g: (np.sin(2 * np.pi * f * st) + 0.3 * np.sin(4 * np.pi * f * st)
                                                              + 0.12 * np.sin(6 * np.pi * f * st)) * env(st, 0.003, 14) * g)
        for k in range(4):                                    # bass on the beat
            add(o + k * beat, beat * 0.9, lambda st: np.sin(2 * np.pi * root * st) * env(st, 0.005, 5) * 0.22)
        for k in (0, 2):                                      # soft kick
            add(o + k * beat, 0.25, lambda st: np.sin(2 * np.pi * (48 + 70 * np.exp(-st * 30)) * st) * np.exp(-st * 12) * 0.35)
        for k in range(8):                                    # hats
            add(o + k * beat / 2, 0.05, lambda st, k=k: np.diff(rng.standard_normal(len(st) + 1)) * np.exp(-st * 60)
                * (0.03 if k % 2 else 0.018))
    fade = np.minimum(1, ta / 0.5) * np.minimum(1, (d - ta) / 1.5)
    return x * fade


save("sting", sting()); save("swoosh", swoosh()); save("blip", blip()); save("ding", ding()); save("music", music())
