"""Thumbnail (cover) TikTok 1080x1920 untuk video 02-14, dalam gaya yang sama seperti thumbnail #01/#15.

Setiap thumbnail: lencana nombor, pil soalan, tajuk hook (kata kunci dalam kotak hijau), visual daripada
satu babak video (keadaan akhir), pelekat fakta utama dan botol GoSmell kecil.
Teks penting dalam zon tengah 3:4 (y 240-1680) untuk grid profil TikTok.

  python3 thumbnail.py            -> jenama/thumbnail-02.png ... thumbnail-14.png (+ .jpg)
"""
import json
import sys
from pathlib import Path

import enjin as E
import ikon
import jenama as J

ROOT = Path(__file__).parent

# video -> (babak visual, pelekat, warna pelekat, anjakan-y visual, skala visual)
SPEK = {
    "v02": ("hasil", "KAJIAN BELGIUM 2014", "kuning", 330, 1.0),
    "v03": ("fakta", "POTASSIUM ALUM", "kuning", 330, 1.0),
    "v04": ("hook", "PELUH ATAU BAU?", "kuning", 300, 1.0),
    "v05": ("hook", "SCCS 2020", "kuning", 320, 1.0),
    "v06": ("fakta", "FAKTA NCI", "limau", 300, 1.0),
    "v07": ("intro", "SEMAK SEBELUM BELI", "kuning", 250, 1.0),
    "v08": ("gen", "GEN ABCC11", "kuning", 300, 1.0),
    "v09": ("dapatan", "26 ATLET DIKAJI", "kuning", 330, 1.0),
    "v10": ("fizikal", "KAJIAN PELAJAR UNIVERSITI", "kuning", 330, 1.0),
    "v11": ("hook", "BERMULA UMUR 8-9", "kuning", 300, 1.0),
    "v12": ("senaman", "PELUH STRES LEBIH PEKAT", "kuning", 320, 1.0),
    "v13": ("hook", "KAJIAN 17 LELAKI", "kuning", 300, 1.0),
    "v14": ("kajian", "CUKUR + SABUN", "kuning", 300, 1.0),
}
TANPA_PIL = {"v02", "v03", "v07"}  # elak pil visual yang mengulang pelekat


class StatikS(E.Babak):
    """Keadaan babak 'beku' pada penghujung: semua elemen sudah muncul, animasi pegun."""

    def __init__(self, c):
        super().__init__(c, 100.0, 0.0, 100.0, [])

    def w(self, prefix, nth=0, default=None):
        return 1.0


def thumb(v):
    babak_id, pelekat, warna, dy, sk = SPEK[v]
    d = json.loads((ROOT / v / "babak.json").read_text())
    hook = d["babak"][0]
    babak = next(b for b in d["babak"] if b["id"] == babak_id)
    buf, c = J.canvas(1080, 1920)
    J.bg(c, 1080, 1920)
    J.confetti(c, 1080, 1920, int(v[1:]))
    J.badge(c, v[1:])
    E.pill(c, hook["pil"], 620, 330, 44, E.WHITE)
    J.headline(c, [t.replace("*", "*") for t in hook["teks"]], 560, 118)
    # visual babak (tanpa elemen yang pudar keluar)
    elems = [e for e in babak.get("elemen", []) if "hingga" not in e and e["j"] not in ("cta", "butang")
             and not (v in TANPA_PIL and e["j"] == "pil")]
    S = StatikS(c)
    c.save()
    c.translate(540, 900 + dy)
    c.scale(sk, sk)
    c.translate(-540, -900)
    ikon.render_elemen(c, S, elems)
    c.restore()
    J.sticker(c, pelekat, 560, 1560, -4, ikon.WARNA[warna], E.WHITE if warna == "merah" else E.INK, 50)
    E.product(c, "original", 985, 1690, 300, 6)
    J.save(buf, f"thumbnail-{v[1:]}")


if __name__ == "__main__":
    for v in sys.argv[1:] or SPEK:
        thumb(v)
