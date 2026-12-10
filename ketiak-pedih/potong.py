"""Potong setiap botol GoSmell daripada gambar promosi dan buang latar oren.

Output: aset/botol_<nama>.png (RGBA, latar lutsinar)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).parent
SRC = ROOT / "aset" / "gosmell-promo.jpg"
# (nama, x0, y0, x1, y1) dalam koordinat gambar asal 1440x3120
BOTOL = [
    ("original", 108, 1075, 398, 2132),
    ("buzz-berry", 388, 1052, 637, 2035),
    ("moon-melon", 624, 1036, 860, 1955),
    ("lust-lime", 843, 1018, 1062, 1875),
    ("king-kiwi", 1044, 1008, 1247, 1785),
    ("original-30ml", 1213, 1556, 1382, 2160),
]


def bottle_mask(rgb):
    """Topeng botol simetri: paksi tengah daripada muncung penyembur hitam, lebar setiap baris
    daripada sisi yang lebih sempit (elak botol jiran & lubang warna oren pada label)."""
    hsv = np.asarray(Image.fromarray(rgb).convert("HSV")).astype(int)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    bg = (h >= 6) & (h <= 48) & (s > 100) & (v > 45)       # oren, kuning & bayang perang
    keep = ~bg
    rows, cols = keep.shape
    top = rgb[: int(rows * 0.3)]
    dark = top.max(axis=2) < 70
    ys, xs = np.where(dark)
    cx = float(np.median(xs)) if len(xs) else cols / 2
    half = np.full(rows, np.nan)
    for y in range(rows):
        xk = np.where(keep[y])[0]
        if len(xk) < 4:
            continue
        lft = cx - xk.min()
        rgt = xk.max() - cx
        if lft > 3 and rgt > 3:
            half[y] = min(lft, rgt)
    ok = ~np.isnan(half)
    yy = np.arange(rows)
    if ok.sum() < 10:
        return np.zeros_like(keep, np.uint8)
    first, last = yy[ok][0], yy[ok][-1]
    hw = np.interp(yy, yy[ok], half[ok])
    # median bergerak: buang lonjakan/lekuk sempit
    win = 15
    pad = np.pad(hw, win // 2, mode="edge")
    hw = np.array([np.median(pad[i:i + win]) for i in range(rows)])
    # bucu bawah dibulatkan (bentuk dasar botol)
    r = max(4, int(hw[last] * 0.45))
    for y in range(max(first, last - r), last + 1):
        u = (y - (last - r)) / r
        hw[y] = hw[y] * np.sqrt(max(0.0, 1 - u * u)) ** 0.6
    hw = hw * 0.97  # cukur tepi sedikit (sisa label botol jiran)
    m = np.zeros_like(keep, np.uint8)
    for y in range(first, last + 1):
        m[y, max(0, int(round(cx - hw[y]))):min(cols, int(round(cx + hw[y])) + 1)] = 255
    return m


def main():
    im = Image.open(SRC).convert("RGB")
    for name, x0, y0, x1, y1 in BOTOL:
        crop = np.asarray(im.crop((x0, y0, x1, y1)))
        m = Image.fromarray(bottle_mask(crop)).filter(ImageFilter.GaussianBlur(1.2))
        rgba = Image.fromarray(crop).convert("RGBA")
        rgba.putalpha(m)
        bbox = m.getbbox()
        out = rgba.crop(bbox) if bbox else rgba
        out.save(ROOT / "aset" / f"botol_{name}.png")
        print(name, out.size)


if __name__ == "__main__":
    main()
