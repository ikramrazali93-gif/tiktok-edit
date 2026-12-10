"""Uji ejaan sebutan alternatif untuk perkataan yang sukar bagi model suara.

Bagi setiap perkataan, beberapa ejaan dicuba dengan 4 benih; kadar kejayaan = berapa kali Whisper
mendengar perkataan sasaran dengan betul. Hasil -> uji_sebutan.json
"""
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent / "bersedia"))
import suara_lelaki as sl  # noqa: E402

sl.CACHE = ROOT / "build_uji" / "tts"
sl.CACHE.mkdir(parents=True, exist_ok=True)

UJIAN = {
    "GoSmell": ("Anda boleh cuba {}, silakan klik link di bawah.",
                ["GoSmell", "Go Smell", "Go-Smell", "Gosmel", "Go Smel"], ["gosmell", "gosmel"]),
    "kanser": ("Benarkah deodoran boleh menyebabkan {}?",
               ["kanser", "kan-ser", "kenser", "cancer"], ["kanser", "cancer"]),
    "propylene glycol": ("Adakah ia mengandungi {}?",
                         ["propylene glycol", "propilin glaikol", "propilena glikol", "pro-pi-lin glai-kol"],
                         ["propyleneglycol", "propilinglaikol", "propilenaglikol", "propileneglikol"]),
    "antiperspiran": ("Deodoran dan {} sebenarnya bukan perkara yang sama.",
                      ["antiperspiran", "anti-perspiran", "antiperspirant", "anti perspiran"],
                      ["antiperspiran", "antiperspirant"]),
    "deodoran (awal ayat)": ("{} dan antiperspiran sebenarnya bukan perkara yang sama.",
                             ["Dio-doran", "Deodorant", "Deo-doran", "Di-o-do-ran"],
                             ["deodoran", "deodorant", "diodoran"]),
}


def hit(heard, targets):
    h = re.sub(r"[^a-z]", "", heard.lower())
    for tg in targets:
        if tg in h:
            return True
        # padanan kabur pada tetingkap sepanjang sasaran
        for i in range(0, max(1, len(h) - len(tg) + 1)):
            if difflib.SequenceMatcher(a=tg, b=h[i:i + len(tg)]).ratio() >= 0.86:
                return True
    return False


def main():
    from faster_whisper import WhisperModel
    w = WhisperModel("small", device="cpu", compute_type="int8")
    out = {}
    for word, (tmpl, variants, targets) in UJIAN.items():
        out[word] = {}
        for v in variants:
            res = []
            for seed in range(1, 5):
                p = sl.synth(tmpl.format(v), seed)
                _, heard = sl.score(w, p, tmpl.format(word))
                res.append({"benih": seed, "betul": hit(heard, targets), "dengar": heard})
            n = sum(r["betul"] for r in res)
            out[word][v] = {"kejayaan": n, "cubaan": res}
            print(f"{word:18s} {v:22s} {n}/4  | {' / '.join(r['dengar'] for r in res)}", flush=True)
    (ROOT / "uji_sebutan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
