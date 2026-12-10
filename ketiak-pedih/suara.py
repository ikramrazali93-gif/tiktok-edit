"""Suara latar lelaki (Bahasa Melayu Malaysia) bagi setiap babak + masa perkataan.

Guna enjin ../bersedia/suara_lelaki.py (Malaysian-TTS, penutur 'husein'). Output:
  build/narasi.wav, build/masa.json  (masa mula setiap babak ikut suara)
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent / "bersedia"))
import suara_lelaki as sl  # noqa: E402

BUILD = ROOT / "build"
sl.CACHE = BUILD / "tts_lelaki"
sl.CUBAAN = 12
sl.LAJU = 1.0      # nada explainer: jelas, tak meleret
sl.PIC = 0.97
MULA = 0.35
JEDA_BABAK = 0.35


def main():
    from faster_whisper import WhisperModel

    BUILD.mkdir(exist_ok=True)
    sl.CACHE.mkdir(parents=True, exist_ok=True)
    whisper = WhisperModel("small", device="cpu", compute_type="int8")
    data = json.loads((ROOT / "babak.json").read_text())
    pot = [np.zeros(int(MULA * sl.SR), np.float32)]
    t = MULA
    out = []
    for b in data["babak"]:
        teks = b["suara"]
        sebut = b.get("sebutan", teks)
        kata_masa, bahagian, off = [], [], 0.0
        for s_teks, s_sebut in zip(sl.ayat(teks), sl.ayat(sebut)):
            best = None
            # 'benih' dalam babak.json: cubaan yang telah disemak & dipilih secara manual
            seeds = [b["benih"][s_sebut]] if s_sebut in b.get("benih", {}) else range(1, sl.CUBAAN + 1)
            for seed in seeds:
                p = sl.synth(s_sebut, seed)
                err, heard = sl.score(whisper, p, s_sebut)
                if best is None or err < best[0]:
                    best = (err, p, heard)
                if err == 0:
                    break
            print(f"  ralat {best[0]:.2f}  {s_sebut}  [{best[2]}]", flush=True)
            wav = sl.CACHE / (best[1].stem + "_p.wav")
            sl.polish(best[1], wav)
            a = sl.suara.baca_wav(wav)
            for k, (s0, e0) in zip(s_teks.split(), sl.suara.masa_perkataan(whisper, a, s_teks.split())):
                kata_masa.append({"k": k, "mula": round(t + off + s0, 3), "tamat": round(t + off + e0, 3)})
            bahagian += [a, np.zeros(int(0.22 * sl.SR), np.float32)]
            off += len(a) / sl.SR + 0.22
        a = np.concatenate(bahagian[:-1])
        out.append({"id": b["id"], "mula": round(t, 3), "tamat": round(t + len(a) / sl.SR, 3), "kata": kata_masa})
        print(f"{b['id']:9s} {t:5.2f}s  +{len(a) / sl.SR:.2f}s", flush=True)
        pot += [a, np.zeros(int(JEDA_BABAK * sl.SR), np.float32)]
        t += len(a) / sl.SR + JEDA_BABAK
    pot.append(np.zeros(int(1.6 * sl.SR), np.float32))
    v = np.concatenate(pot)
    sl.suara.tulis_wav(BUILD / "narasi.wav", v * (0.9 / max(1e-6, np.abs(v).max())))
    (BUILD / "masa.json").write_text(json.dumps({"jumlah": round(len(v) / sl.SR, 3), "babak": out}, ensure_ascii=False, indent=1))
    print(f"Jumlah {len(v) / sl.SR:.2f}s")


if __name__ == "__main__":
    main()
