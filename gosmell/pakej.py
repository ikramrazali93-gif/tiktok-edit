"""Kumpulkan semua video siri GoSmell (01-15) dalam satu pakej.

Setiap video satu folder: video, thumbnail (cover) dan caption.txt (caption + description).
Juga SEMUA-CAPTION.txt, gambar profil dan wallpaper. Hasil: pakej/GoSmell-Siri-01-15.zip

  python3 pakej.py
"""
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "pakej"
NAMA = "GoSmell-Siri-01-15"

TAJUK = {
    1: "Apa ada dalam deodoran?", 2: "Deodoran boleh ubah bakteria ketiak", 3: "Apa itu tawas?",
    4: "Deodoran vs antiperspiran", 5: "Tawas ada aluminium. Selamatkah?", 6: "Mitos deodoran dan kanser",
    7: "5 perkara sebelum membeli deodoran", 8: "Berpeluh tetapi tidak berbau?",
    9: "Kenapa baju sukan cepat berbau?", 10: "Bau badan dan perasaan", 11: "Budak kecil vs remaja",
    12: "Stres buat bau badan lebih busuk?", 13: "Makan bawang, ketiak berbau?", 14: "Bulu ketiak dan bau",
    15: "Ketiak pedih lepas deodoran?",
}
CAPTION_01_15 = {1: "Apa sebenarnya ada dalam deodoran anda? 🔍", 15: "Ketiak pedih lepas deodoran? Ini puncanya 😣"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def descriptions():
    """{nombor: (caption, description)} daripada fail deskripsi."""
    out = {}
    for f in (ROOT / "jenama" / "deskripsi.md", ROOT / "jenama" / "deskripsi-02-14.md"):
        txt = f.read_text()
        for m in re.finditer(r"^## (?:Video )?(\d+):.*?$(.*?)(?=^## |\Z)", txt, re.S | re.M):
            n = int(m.group(1))
            body = m.group(2)
            cap = re.search(r"\*\*Caption:\*\*\s*(.+)", body)
            desc = re.search(r"```\n(.*?)\n```", body, re.S)
            if desc:
                out[n] = (cap.group(1).strip() if cap else CAPTION_01_15.get(n, TAJUK[n]), desc.group(1).strip())
    return out


def video_path(n):
    if n == 15:
        return ROOT.parent / "ketiak-pedih" / "output" / "ketiak-pedih.mp4"
    return ROOT / f"v{n:02d}" / "output" / f"gosmell-v{n:02d}.mp4"


def main():
    d = descriptions()
    base = OUT / NAMA
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    semua = [f"SIRI GOSMELL 01-15: CAPTION & DESCRIPTION\n{'=' * 44}\n"]
    for n in range(1, 16):
        cap, desc = d[n]
        folder = base / f"{n:02d}-{slug(TAJUK[n])}"
        folder.mkdir()
        shutil.copy(video_path(n), folder / f"GoSmell-{n:02d}.mp4")
        shutil.copy(ROOT / "jenama" / f"thumbnail-{n:02d}.jpg", folder / f"GoSmell-{n:02d}-thumbnail.jpg")
        teks = f"VIDEO {n:02d}: {TAJUK[n]}\n\nCAPTION:\n{cap}\n\nDESCRIPTION:\n{desc}\n"
        (folder / "caption.txt").write_text(teks)
        semua.append(f"\n{teks}\n{'-' * 44}")
    (base / "SEMUA-CAPTION.txt").write_text("\n".join(semua))
    for f in ("profil.png", "wallpaper.png"):
        shutil.copy(ROOT / "jenama" / f, base / f"GoSmell-{f}")
    zp = OUT / f"{NAMA}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:  # video sudah dimampatkan
        for p in sorted(base.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(OUT))
    print(zp, f"{zp.stat().st_size / 1e6:.1f} MB")
    for p in sorted(base.iterdir()):
        print(" ", p.name, "/" if p.is_dir() else "")


if __name__ == "__main__":
    main()
