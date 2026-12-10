"""Aset jenama siri GoSmell: gambar profil, wallpaper, dan thumbnail (cover) TikTok setiap video.

  python3 jenama.py   ->  jenama/profil.png, jenama/wallpaper.png, jenama/thumbnail-01.png, jenama/thumbnail-15.png

Thumbnail 1080x1920. Teks penting diletak dalam zon tengah 3:4 (y 240-1680) kerana grid profil
TikTok memotong cover kepada nisbah itu.
"""
import importlib.util
import math
from pathlib import Path

import numpy as np
import skia
from PIL import Image

import enjin as E
from enjin import (INK, LIME, RED, WHITE, YELLOW, BLUE_D, TF_BLACK, TF_XB, circle, paint, pill, product, rrect,
                   shape, star, text)

ROOT = Path(__file__).parent
OUT = ROOT / "jenama"
_spec = importlib.util.spec_from_file_location("b01", ROOT / "v01" / "babak.py")
B01 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B01)


def canvas(w, h):
    buf = np.zeros((h, w, 4), np.uint8)
    surf = skia.Surface(buf)
    return buf, surf.getCanvas()


def save(buf, name):
    OUT.mkdir(exist_ok=True)
    im = Image.fromarray(buf[:, :, :3])
    im.save(OUT / f"{name}.png")
    im.save(OUT / f"{name}.jpg", quality=92)
    print(OUT / f"{name}.png", im.size)


def bg(c, w, h, top=(118, 190, 236), bottom=(178, 220, 246)):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, h)], [E.col(top), E.col(bottom)]))
    c.drawRect(skia.Rect.MakeWH(w, h), p)


def confetti(c, w, h, seed=1, n=26):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(16, 60)
        c.drawCircle(x, y, r, paint(WHITE, rng.uniform(0.12, 0.28)))


def headline(c, lines, y, size=120, gap=None, maxw=980):
    """Tajuk statik: segmen *...* dalam kotak hijau limau, selebihnya putih bergaris tebal."""
    gap = gap or size * 1.32
    for ln in lines:
        parts = [(seg.strip(), i % 2 == 1) for i, seg in enumerate(ln.split("*")) if seg.strip()]
        sz = size
        f = skia.Font(TF_BLACK, sz)
        sp = sz * 0.28
        total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
        if total > maxw:
            sz = size * maxw / total
            f = skia.Font(TF_BLACK, sz)
            sp = sz * 0.28
            total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
        x = E.W / 2 - total / 2
        for p, key in parts:
            wd = f.measureText(p)
            if key:
                shape(c, rrect(x - sz * 0.17, y - sz * 0.9, wd + sz * 0.34, sz * 1.17, sz * 0.22), LIME, w=8)
                c.drawString(p, x, y, f, paint(INK))
            else:
                c.drawString(p, x, y, f, paint(INK, stroke=sz * 0.2))
                c.drawString(p, x, y, f, paint(WHITE))
            x += wd + sp
        y += gap
    return y


def badge(c, num, x=170, y=330):
    shape(c, circle(x, y, 92), YELLOW, w=9)
    text(c, f"#{num}", x, y + 26, 74)


def sticker(c, txt, x, y, rot=-8, fill=RED, tc=WHITE, size=48):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    pill(c, txt, 0, 0, size, fill, tc)
    c.restore()


# ------------------------------------------------------------------ gambar profil (bulat)

def profil():
    buf, c = canvas(1080, 1080)
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 470), 760, [E.col((150, 210, 245)), E.col((70, 145, 215))]))
    c.drawRect(skia.Rect.MakeWH(1080, 1080), p)
    c.drawCircle(540, 540, 500, paint(LIME, stroke=26))
    c.drawCircle(540, 520, 330, paint(WHITE, 0.55, glow=70))
    product(c, "original", 540, 1000, 880, rot=0)
    for i, (x, y, s) in enumerate(((290, 330, 16), (800, 300, 20), (820, 700, 13), (260, 720, 11))):
        star(c, x, y, s)
    save(buf, "profil")


# ------------------------------------------------------------------ wallpaper

def wallpaper():
    buf, c = canvas(1080, 1920)
    bg(c, 1080, 1920)
    confetti(c, 1080, 1920, 7, 30)
    # ikon latar pudar
    c.saveLayerAlpha(None, 50)
    for i in range(10):
        x, y = 120 + (i % 4) * 280, 1450 + (i // 4) * 170
        (E.flower if i % 2 else E.drop)(c, x, y, 0.8)
    c.restore()
    E.outline_text(c, "NATURAL DEODORANT", 540, 330, 66, WHITE, sw=12)
    pill(c, "SPRAY", 540, 420, 54, LIME)
    c.drawCircle(540, 900, 380, paint(WHITE, 0.45, glow=80))
    for name, x, btm, hgt, rot in (("buzz-berry", 150, 1130, 470, -7), ("king-kiwi", 930, 1130, 470, 7),
                                   ("moon-melon", 300, 1170, 540, -4), ("lust-lime", 780, 1170, 540, 4)):
        product(c, name, x, btm, hgt, rot)
    product(c, "original", 540, 1240, 740)
    product(c, "original-30ml", 905, 1270, 330, 3)
    for x, y, s in ((300, 560, 14), (800, 540, 18), (200, 900, 10), (900, 860, 12)):
        star(c, x, y, s)
    headline(c, ["BAHAN *RINGKAS*", "TAK *MENGELIRUKAN*"], 1420, 92)
    for s, cx in zip(("ALL SKIN TYPE", "90 ML · 30 ML", "5 PERISA"), (215, 540, 865)):
        pill(c, s, cx, 1720, 32, WHITE)
    save(buf, "wallpaper")


# ------------------------------------------------------------------ thumbnail

def thumb01():
    buf, c = canvas(1080, 1920)
    bg(c, 1080, 1920)
    confetti(c, 1080, 1920, 3)
    badge(c, "01")
    pill(c, "TAHUKAH ANDA?", 620, 330, 44, WHITE)
    headline(c, ["APA ADA DALAM", "*DEODORAN*", "ANDA?"], 560, 128)
    B01.can(c, 360, 1350, 0.95, 1.0)
    E.magnifier(c, 430, 1260, 1.1)
    # pelekat statistik
    c.save()
    c.translate(790, 1140)
    c.rotate(7)
    shape(c, rrect(-190, -150, 380, 300, 40), WHITE, w=9)
    text(c, "97", -10, 30, 150)
    text(c, "/107", 130, 30, 40, TF_XB, BLUE_D)
    text(c, "ADA WANGIAN", 0, 105, 40, TF_XB)
    c.restore()
    sticker(c, "SEMAK LABEL!", 735, 1410, -6, LIME, INK, 48)
    product(c, "original", 985, 1675, 320, 6)
    save(buf, "thumbnail-01")


def thumb15():
    buf, c = canvas(1080, 1920)
    bg(c, 1080, 1920)
    confetti(c, 1080, 1920, 5)
    badge(c, "15")
    pill(c, "PERNAH RASA?", 600, 330, 44, WHITE)
    headline(c, ["KETIAK *PEDIH*", "LEPAS DEODORAN?"], 520, 112)
    pill(c, "INI PUNCANYA", 540, 790, 56, YELLOW)
    # watak dengan ketiak merah (sama seperti video)
    c.save()
    c.translate(-60, 400)
    B01.person(c)
    for i in range(7):
        a = math.radians(-70 + i * 28)
        r0, r1 = 95, 150
        E.line(c, [(700 + math.cos(a) * r0, 885 + math.sin(a) * r0),
                   (700 + math.cos(a + 0.12) * (r0 + r1) / 2, 885 + math.sin(a + 0.12) * (r0 + r1) / 2),
                   (700 + math.cos(a) * r1, 885 + math.sin(a) * r1)], 8, RED)
    c.drawCircle(700, 885, 80, paint(RED, 0.5, glow=20))
    c.restore()
    E.warn(c, 900, 1290, 0.85)
    sticker(c, "ALKOHOL?", 870, 1470, 8, RED, WHITE, 52)
    save(buf, "thumbnail-15")


if __name__ == "__main__":
    profil()
    wallpaper()
    thumb01()
    thumb15()
