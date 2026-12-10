"""Audio sementara untuk pratonton: muzik latar ceria + bunyi 'pop' & 'whoosh' (bebas hak cipta).

Output: build/audio.wav. Suara latar sebenar (klip IMG_6970) dicampur semasa render akhir.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent / "karung-beras"))
from muzik import SR, add, hz, pad, pluck, reverb, write_wav  # noqa: E402

BUILD = ROOT / "build"
BPM = 112
BEAT = 60 / BPM
KORD = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
rng = np.random.default_rng(3)


def blip(f0=900, dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.8 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)).astype(np.float32)


def whoosh(dur=0.45):
    n = int(dur * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    spec[(fr < 400) | (fr > 6000)] = 0
    x = np.fft.irfft(spec, n).astype(np.float32)
    return x / np.abs(x).max() * np.sin(np.linspace(0, np.pi, n)) ** 2


def kick():
    t = np.arange(int(0.3 * SR)) / SR
    return (np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 35)) / SR) * np.exp(-t * 12)).astype(np.float32)


def main():
    data = json.loads((ROOT / "babak.json").read_text())
    masa = BUILD / "masa.json"
    dur = json.loads(masa.read_text())["jumlah"] if masa.exists() else data["tempoh"]
    n = int(dur * SR)
    mus = np.zeros(n + SR * 3, np.float32)
    bar = 4 * BEAT
    for b in range(int(dur / bar) + 2):
        t0 = b * bar
        ch = KORD[b % 4]
        for m in ch:
            add(mus, 0.10 * pad(hz(m - 12), bar + 1), t0)
        for i in range(8):  # petikan 1/8 ala marimba
            note = ch[[0, 1, 2, 1, 0, 2, 1, 2][i]] + 12
            add(mus, 0.10 * pluck(hz(note), 0.6), t0 + i * BEAT / 2)
        for k in range(4):
            add(mus, 0.22 * kick(), t0 + k * BEAT)
    mus = reverb(mus, 1.5, 0.25)[:n]
    t = np.arange(n) / SR
    mus *= np.clip(t / 0.5, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    mus *= 0.25 / (np.abs(mus).max() + 1e-6)
    sfx = np.zeros(n + SR, np.float32)
    pops = json.loads((BUILD / "pops.json").read_text())
    starts = json.loads((BUILD / "starts.json").read_text())[1:]
    for i, p in enumerate(pops):
        if any(abs(p - s) < 1e-6 for s in starts):
            add(sfx, 0.25 * whoosh(), p - 0.25)
        else:
            add(sfx, 0.18 * blip(700 + 150 * (i % 4)), p + 0.05)
    voice_f = BUILD / "narasi.wav"
    if voice_f.exists():  # suara latar + muzik merendah ketika bercakap
        import wave
        with wave.open(str(voice_f)) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        voice = np.zeros(n, np.float32)
        voice[: min(n, len(v))] = v[:n]
        hop = SR // 100
        rms = np.sqrt(np.convolve(voice ** 2, np.ones(hop * 5) / (hop * 5), "same"))
        talk = np.convolve(np.clip(rms / 0.04, 0, 1), np.ones(SR // 4) / (SR // 4), "same")
        mus *= 1 - 0.55 * np.clip(talk, 0, 1)
        mix = 0.8 * mus + 0.8 * sfx[:n] + voice
    else:
        mix = mus + sfx[:n]
    write_wav(BUILD / "audio.wav", mix * (0.9 / max(1e-6, np.abs(mix).max())))
    print("build/audio.wav", dur, "s")


if __name__ == "__main__":
    main()
