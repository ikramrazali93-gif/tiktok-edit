"""Video infografik 'Ketiak Pedih Lepas Deodoran?' (gaya infografik rata, 9:16).

  python3 video.py --pratonton     # 540x960 -> build/pratonton-ketiak-pedih.mp4
  python3 video.py --sheet         # satu bingkai bagi setiap babak -> build/sheet.png
  python3 video.py --akhir [--audio FAIL]  # 1080x1920 -> output/ketiak-pedih.mp4
"""
import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import skia

ROOT = Path(__file__).parent
BUILD = ROOT / "build"
W, H, FPS = 1080, 1920, 30
DATA = json.loads((ROOT / "babak.json").read_text())
BABAK = DATA["babak"]
# animasi direka pada garis masa asal jadual pengguna (OLD); jika suara latar sudah dijana,
# setiap babak diregang/dimampat supaya selari dengan masa suara (build/masa.json)
OLD = [b["mula"] for b in BABAK] + [DATA["tempoh"]]
_masa = BUILD / "masa.json"
if _masa.exists():
    _m = json.loads(_masa.read_text())
    STARTS = [0.0] + [max(0.0, x["mula"] - 0.15) for x in _m["babak"][1:]]
    TEMPOH = _m["jumlah"]
else:
    STARTS = OLD[:-1]
    TEMPOH = DATA["tempoh"]
ENDS = STARTS[1:] + [TEMPOH]
NEW = STARTS + [TEMPOH]


def to_old(t):
    k = max(i for i, s in enumerate(STARTS) if s <= t)
    return OLD[k] + (t - NEW[k]) * (OLD[k + 1] - OLD[k]) / (NEW[k + 1] - NEW[k])


def to_new(t_old):
    k = max(i for i, s in enumerate(OLD[:-1]) if s <= t_old)
    return NEW[k] + (t_old - OLD[k]) * (NEW[k + 1] - NEW[k]) / (OLD[k + 1] - OLD[k])
FD = "/usr/share/fonts/truetype/montserrat/"
TF_BLACK = skia.Typeface.MakeFromFile(FD + "Montserrat-Black.ttf")
TF_XB = skia.Typeface.MakeFromFile(FD + "Montserrat-ExtraBold.ttf")
TF_SB = skia.Typeface.MakeFromFile(FD + "Montserrat-SemiBold.ttf")

INK = (31, 45, 61)
LIME = (200, 240, 60)
LIME_D = (150, 190, 30)
RED = (242, 84, 91)
YELLOW = (255, 201, 60)
WHITE = (255, 255, 255)
SKIN = (245, 201, 166)
SKIN_D = (226, 160, 128)
BLUE = (70, 140, 210)
BLUE_D = (43, 92, 138)
GREY = (205, 218, 228)
WATER = (90, 175, 240)
MINT = (215, 245, 235)
LW = 7  # tebal garis luar


# ------------------------------------------------------------------ alat asas

def col(c, a=1.0):
    return skia.ColorSetARGB(int(255 * max(0, min(1, a))), *c)


def paint(c, a=1.0, stroke=0, glow=0):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if glow:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, glow))
    return p


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def back(t):
    """Ease-out dengan sedikit 'lantun' (pop)."""
    t = clamp(t)
    c1 = 1.9
    return 1 + (c1 + 1) * (t - 1) ** 3 + c1 * (t - 1) ** 2


def shape(c, path, fill, stroke=INK, w=LW, a=1.0):
    if fill:
        c.drawPath(path, paint(fill, a))
    if stroke:
        c.drawPath(path, paint(stroke, a, stroke=w))


def rrect(x, y, w, h, r):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    return p


def circle(x, y, r):
    p = skia.Path()
    p.addCircle(x, y, r)
    return p


def oval(x, y, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    return p


def poly(pts, closed=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def line(c, pts, w=LW, colr=INK, a=1.0):
    c.drawPath(poly(pts, closed=False), paint(colr, a, stroke=w))


def limb(c, pts, width, fill):
    """Anggota badan tebal dengan garis luar (dua lapis strok)."""
    p = poly(pts, closed=False)
    c.drawPath(p, paint(INK, stroke=width + 2 * LW))
    c.drawPath(p, paint(fill, stroke=width))


def text(c, s, x, y, size, tf=TF_BLACK, colr=INK, align="c", a=1.0):
    f = skia.Font(tf, size)
    w = f.measureText(s)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    c.drawString(s, x + dx, y, f, paint(colr, a))
    return w


def pill(c, s, cx, cy, size=34, fill=LIME, tc=INK, pad=22, a=1.0, tf=TF_XB):
    f = skia.Font(tf, size)
    w = f.measureText(s) + pad * 2
    h = size * 1.55
    shape(c, rrect(cx - w / 2, cy - h / 2, w, h, h / 2), fill, w=5, a=a)
    c.drawString(s, cx - w / 2 + pad, cy + size * 0.36, f, paint(tc, a))
    return w


def pop(c, t, t0, x, y, dur=0.4):
    """Mulakan transformasi 'pop' di sekitar (x, y). Pulangkan False jika belum muncul."""
    k = prog(t, t0, t0 + dur)
    if k <= 0:
        return False
    s = back(k)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.translate(-x, -y)
    return True


def bob(t, amp=8, sp=2.2, ph=0.0):
    return amp * math.sin(t * sp + ph)


# ------------------------------------------------------------------ ikon

def drop(c, x, y, s=1.0, fill=WATER):
    p = skia.Path()
    p.moveTo(x, y - 46 * s)
    p.cubicTo(x + 10 * s, y - 20 * s, x + 32 * s, y - 2 * s, x + 32 * s, y + 18 * s)
    p.cubicTo(x + 32 * s, y + 38 * s, x + 16 * s, y + 50 * s, x, y + 50 * s)
    p.cubicTo(x - 16 * s, y + 50 * s, x - 32 * s, y + 38 * s, x - 32 * s, y + 18 * s)
    p.cubicTo(x - 32 * s, y - 2 * s, x - 10 * s, y - 20 * s, x, y - 46 * s)
    shape(c, p, fill, w=5)
    c.drawPath(oval(x - 12 * s, y + 18 * s, 7 * s, 12 * s), paint(WHITE, 0.7))


def bolt(c, x, y, s=1.0, fill=YELLOW):
    pts = [(0, -60), (-30, 8), (-4, 8), (-16, 62), (32, -12), (6, -12), (20, -60)]
    shape(c, poly([(x + px * s, y + py * s) for px, py in pts]), fill, w=5)


def warn(c, x, y, s=1.0):
    p = poly([(x, y - 90 * s), (x + 100 * s, y + 80 * s), (x - 100 * s, y + 80 * s)])
    shape(c, p, YELLOW, w=8)
    c.drawPath(rrect(x - 9 * s, y - 35 * s, 18 * s, 70 * s, 9 * s), paint(INK))
    c.drawCircle(x, y + 55 * s, 11 * s, paint(INK))


def face(c, x, y, r, mood="pedih", t=0.0):
    shape(c, circle(x, y, r), SKIN)
    k = r / 100
    if mood == "pedih":  # mata >< dan mulut zigzag
        for sx in (-1, 1):
            ex = x + sx * 35 * k
            line(c, [(ex - 16 * k * sx, y - 28 * k), (ex + 6 * k * sx, y - 16 * k), (ex - 16 * k * sx, y - 4 * k)], 6 * k + 2)
        zz = [(x - 32 * k + i * 16 * k, y + 38 * k + (8 * k if i % 2 else -8 * k)) for i in range(5)]
        line(c, zz, 6 * k + 2)
        c.drawCircle(x - 58 * k, y + 14 * k, 14 * k, paint(RED, 0.35))
        c.drawCircle(x + 58 * k, y + 14 * k, 14 * k, paint(RED, 0.35))
    elif mood == "senyum":
        for sx in (-1, 1):
            c.drawCircle(x + sx * 34 * k, y - 18 * k, 9 * k, paint(INK))
        p = skia.Path()
        p.addArc(skia.Rect.MakeXYWH(x - 38 * k, y - 10 * k, 76 * k, 62 * k), 20, 140)
        c.drawPath(p, paint(INK, stroke=6 * k + 2))
    else:  # biasa
        for sx in (-1, 1):
            c.drawCircle(x + sx * 34 * k, y - 18 * k, 9 * k, paint(INK))
        line(c, [(x - 26 * k, y + 32 * k), (x + 26 * k, y + 32 * k)], 6 * k + 2)


def stick(c, x, y, s=1.0):        # deodoran batang
    shape(c, rrect(x - 55 * s, y - 70 * s, 110 * s, 200 * s, 18 * s), BLUE)
    shape(c, rrect(x - 55 * s, y - 150 * s, 110 * s, 90 * s, 18 * s), WHITE)
    c.drawPath(rrect(x - 35 * s, y - 20 * s, 70 * s, 90 * s, 10 * s), paint(WHITE, 0.85))


def rollon(c, x, y, s=1.0):
    p = skia.Path()
    p.moveTo(x - 50 * s, y + 130 * s)
    p.lineTo(x - 50 * s, y - 40 * s)
    p.cubicTo(x - 50 * s, y - 80 * s, x + 50 * s, y - 80 * s, x + 50 * s, y - 40 * s)
    p.lineTo(x + 50 * s, y + 130 * s)
    p.close()
    shape(c, p, MINT)
    shape(c, circle(x, y - 92 * s, 34 * s), GREY)
    c.drawCircle(x - 10 * s, y - 102 * s, 9 * s, paint(WHITE, 0.9))
    c.drawPath(rrect(x - 32 * s, y, 64 * s, 80 * s, 8 * s), paint(LIME, 0.9))


def aerosol(c, x, y, s=1.0):
    shape(c, rrect(x - 50 * s, y - 100 * s, 100 * s, 230 * s, 22 * s), RED)
    shape(c, rrect(x - 40 * s, y - 135 * s, 80 * s, 45 * s, 10 * s), GREY)
    shape(c, rrect(x - 12 * s, y - 160 * s, 30 * s, 28 * s, 6 * s), WHITE, w=5)
    c.drawPath(rrect(x - 30 * s, y - 40 * s, 60 * s, 110 * s, 8 * s), paint(WHITE, 0.85))


def gel(c, x, y, s=1.0):
    p = poly([(x - 55 * s, y - 120 * s), (x + 55 * s, y - 120 * s), (x + 38 * s, y + 100 * s), (x - 38 * s, y + 100 * s)])
    shape(c, p, (170, 220, 250))
    shape(c, rrect(x - 30 * s, y + 96 * s, 60 * s, 40 * s, 8 * s), BLUE_D)
    line(c, [(x - 55 * s, y - 120 * s), (x + 55 * s, y - 120 * s)], 10 * s + 4)
    c.drawPath(rrect(x - 28 * s, y - 70 * s, 56 * s, 100 * s, 8 * s), paint(WHITE, 0.8))


def magnifier(c, x, y, s=1.0):
    limb(c, [(x + 60 * s, y + 60 * s), (x + 130 * s, y + 130 * s)], 26 * s, BLUE_D)
    c.drawCircle(x, y, 85 * s, paint((210, 235, 255), 0.55))
    c.drawPath(circle(x, y, 85 * s), paint(INK, stroke=14 * s))
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(x - 60 * s, y - 60 * s, 120 * s, 120 * s), 200, 60)
    c.drawPath(p, paint(WHITE, 0.9, stroke=8 * s))


# ------------------------------------------------------------------ babak (koordinat 1080x1920)

def b_hook(c, t, lt):
    # orang dengan tangan diangkat, ketiak 'pedih'
    if pop(c, t, 0.15, 540, 900, 0.5):
        shape(c, rrect(330, 820, 420, 420, 90), BLUE)                    # baju
        limb(c, [(690, 870), (770, 720), (760, 540)], 92, SKIN)          # lengan diangkat
        shape(c, circle(760, 515, 52), SKIN)                             # tangan
        limb(c, [(390, 880), (330, 1060)], 92, SKIN)                     # lengan kiri
        face(c, 520, 690, 120, "pedih")
        hair = skia.Path()
        hair.addArc(skia.Rect.MakeXYWH(400, 570, 240, 200), 180, 180)
        hair.close()
        c.drawPath(hair, paint(INK))                                      # rambut
        # kawasan ketiak
        k = 0.5 + 0.5 * math.sin(lt * 8)
        c.drawCircle(700, 880, 70 + 12 * k, paint(RED, 0.35 + 0.2 * k, glow=18))
        for i in range(6):
            a = math.radians(-60 + i * 34)
            r0, r1 = 95, 140 + 10 * k
            zx, zy = 700 + math.cos(a) * r0, 880 + math.sin(a) * r0
            mx, my = 700 + math.cos(a + 0.12) * (r0 + r1) / 2, 880 + math.sin(a + 0.12) * (r0 + r1) / 2
            ex, ey = 700 + math.cos(a) * r1, 880 + math.sin(a) * r1
            line(c, [(zx, zy), (mx, my), (ex, ey)], 7, RED)
        c.restore()
    if pop(c, t, 0.6, 250, 1000, 0.4):                                   # deodoran
        c.save()
        c.translate(250, 1000 + bob(lt, 6))
        c.rotate(-14)
        aerosol(c, 0, 0, 0.9)
        c.restore()
        for i in range(4):  # semburan
            k = (lt * 1.5 + i * 0.25) % 1
            c.drawCircle(300 + k * 150, 840 + k * 20 - i * 6, 12 + 22 * k, paint(WHITE, 0.6 * (1 - k)))
        c.restore()
    if pop(c, t, 1.1, 880, 560, 0.45):                                   # tanda soal besar
        y = 560 + bob(lt, 14, 3)
        f = skia.Font(TF_BLACK, 260)
        c.drawString("?", 880 - f.measureText("?") / 2 + 8, y + 100, f, paint(INK))
        c.drawString("?", 880 - f.measureText("?") / 2, y + 92, f, paint(RED))
        c.restore()


def b_punca(c, t, lt):
    if pop(c, t, 4.15, 540, 900, 0.45):
        x, y = 480, 900 + bob(lt, 5)
        shape(c, rrect(x - 130, y - 160, 260, 380, 40), (225, 240, 250))    # botol
        shape(c, rrect(x - 55, y - 240, 110, 90, 14), (225, 240, 250))
        shape(c, rrect(x - 70, y - 300, 140, 70, 16), RED)
        shape(c, rrect(x - 105, y - 40, 210, 170, 14), WHITE)
        text(c, "ALKOHOL", x, y + 40, 40)
        f = skia.Font(TF_XB, 26)
        c.drawString("ETANOL", x - f.measureText("ETANOL") / 2, y + 90, f, paint(BLUE_D))
        for i in range(5):  # garis amaran
            line(c, [(x - 120 + i * 50, y + 210), (x - 90 + i * 50, y + 160)], 10, YELLOW)
        c.restore()
    if pop(c, t, 4.6, 780, 640, 0.4):
        warn(c, 780, 640 + bob(lt, 8, 3), 1.0)
        c.restore()
    if pop(c, t, 5.0, 790, 1010, 0.4):
        pill(c, "C2H5OH", 790, 1010, 38, WHITE)
        c.restore()
    # molekul terapung
    for i, (mx, my) in enumerate(((230, 650), (250, 1120), (840, 1210))):
        if pop(c, t, 5.2 + i * 0.15, mx, my, 0.35):
            yy = my + bob(lt, 10, 2, i)
            line(c, [(mx - 40, yy), (mx + 40, yy + 20)], 8)
            for dx, dy, r, cl in ((-40, 0, 26, RED), (40, 20, 20, WHITE), (0, -40, 16, WHITE)):
                if dy:
                    line(c, [(mx, yy), (mx + dx, yy + dy)], 6)
                shape(c, circle(mx + dx, yy + dy, r), cl, w=5)
            c.restore()


def b_kesan(c, t, lt):
    # keratan kulit
    if pop(c, t, 7.15, 540, 720, 0.45):
        shape(c, rrect(150, 640, 780, 230, 40), (243, 211, 192))
        c.save()
        c.clipPath(rrect(150, 640, 780, 230, 40))
        c.drawRect(skia.Rect.MakeXYWH(150, 640, 780, 70), paint((247, 183, 163)))
        line(c, [(150, 710), (930, 710)], 5)
        for hx in (260, 420, 640, 800):
            line(c, [(hx, 640), (hx + 10, 800)], 5, (150, 100, 80))
            c.drawPath(oval(hx + 10, 810, 16, 22), paint((200, 140, 110)))
        c.restore()
        shape(c, rrect(150, 640, 780, 230, 40), None)
        pill(c, "KULIT", 250, 640, 28, WHITE)
        c.restore()
    # titisan air keluar dari kulit
    if t > 7.6:
        for i in range(5):
            k = ((lt - 0.6) * 0.55 + i * 0.2) % 1
            x = 230 + i * 150
            y = 760 - k * 330
            a = clamp(1 - k * 1.2)
            c.saveLayerAlpha(None, int(255 * a))
            drop(c, x, y, 0.8)
            line(c, [(x, y - 70), (x, y - 120)], 6)
            line(c, [(x - 18, y - 102), (x, y - 122), (x + 18, y - 102)], 6)
            c.restore()
    # 3 kesan
    for i, (lab, x, kind) in enumerate((("PEDIH", 250, "bolt"), ("KERING", 540, "crack"), ("RUAM", 830, "dots"))):
        t0 = 8.6 + i * 0.7
        if pop(c, t, t0, x, 1060, 0.4):
            y = 1060 + bob(lt, 5, 2, i)
            shape(c, circle(x, y, 105), WHITE)
            if kind == "bolt":
                bolt(c, x, y, 1.15, RED)
            elif kind == "crack":
                shape(c, circle(x, y, 70), (230, 190, 150), w=5)
                line(c, [(x - 50, y - 20), (x - 10, y), (x - 20, y + 30), (x + 25, y + 45)], 6)
                line(c, [(x - 10, y), (x + 40, y - 30)], 6)
            else:
                shape(c, circle(x, y, 70), SKIN, w=5)
                for dx, dy, r in ((-28, -20, 13), (18, -30, 10), (30, 12, 14), (-14, 26, 11), (2, -2, 9)):
                    c.drawCircle(x + dx, y + dy, r, paint(RED))
            pill(c, lab, x, y + 140, 32, LIME)
            c.restore()


def b_produk(c, t, lt):
    items = (("DEODORAN", stick), ("ROLL-ON", rollon), ("AEROSOL", aerosol), ("GEL", gel))
    for i, (lab, fn) in enumerate(items):
        x = 175 + i * 243
        t0 = 12.2 + i * 0.55
        if pop(c, t, t0, x, 860, 0.4):
            y = 860 + bob(lt, 7, 2.2, i * 0.8)
            c.drawPath(oval(x, 1045, 80, 16), paint(INK, 0.15))
            fn(c, x, y, 0.95)
            pill(c, lab, x, 1110, 28, WHITE)
            c.restore()


def b_sensitif(c, t, lt):
    if pop(c, t, 16.15, 470, 820, 0.45):
        c.save()
        c.translate(470, 820)
        c.rotate(-4)
        shape(c, rrect(-250, -330, 500, 660, 30), WHITE)
        text(c, "BAHAN / INGREDIENTS", 0, -255, 30, TF_BLACK, INK)
        line(c, [(-210, -225), (210, -225)], 5)
        for i in range(9):
            w = [380, 300, 340, 260, 360, 220, 330, 280, 240][i]
            c.drawPath(rrect(-210, -190 + i * 52, w, 22, 11), paint(GREY))
        c.restore()
        c.restore()
    if t > 16.6:
        k = ease(prog(t, 16.6, 21.5))
        mx = 360 + 240 * math.sin(k * math.pi * 2.2)
        my = 640 + 380 * k
        magnifier(c, mx, my, 1.0)
    # 3 individu, kesan berbeza
    for i, mood in enumerate(("senyum", "biasa", "pedih")):
        x = 820
        y = 560 + i * 230
        if pop(c, t, 18.0 + i * 0.5, x, y, 0.4):
            face(c, x, y + bob(lt, 4, 2, i), 80, mood)
            c.restore()


def b_label(c, t, lt):
    if pop(c, t, 22.15, 540, 860, 0.45):
        shape(c, rrect(170, 480, 740, 760, 40), WHITE)
        text(c, "INGREDIENTS", 540, 575, 46)
        line(c, [(230, 610), (850, 610)], 5)
        rows = ["Aqua", "Alcohol Denat.", "Parfum", "Glycerin", "Aloe Vera"]
        for i, r in enumerate(rows):
            text(c, r, 250, 700 + i * 105, 50, TF_SB, INK, "l")
        c.restore()
    # bulatan merah dilukis pada 'Alcohol Denat.'
    k = ease(prog(t, 23.2, 24.2))
    if k > 0:
        p = oval(430, 790, 225, 62)
        pt = paint(RED, stroke=11)
        if k < 1:
            pt.setPathEffect(skia.TrimPathEffect.Make(0, k))
        c.drawPath(p, pt)
    if pop(c, t, 24.4, 830, 900, 0.35):
        c.save()
        c.translate(830, 900)
        c.rotate(14)
        pill(c, "ALKOHOL!", 0, 0, 40, RED, WHITE)
        c.restore()
        c.restore()
    if pop(c, t, 25.5, 800, 1250, 0.4):                      # cop 'baca dulu'
        c.save()
        c.translate(800, 1250)
        c.rotate(-10)
        shape(c, circle(0, 0, 120), LIME, w=9)
        line(c, [(-50, 0), (-12, 40), (58, -45)], 22)
        c.restore()
        c.restore()


BOTOL = {n: skia.Image.open(str(ROOT / "aset" / f"botol_{n}.png"))
         for n in ("original", "buzz-berry", "moon-melon", "lust-lime", "king-kiwi", "original-30ml")}
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def product(c, name, cx, bottom, height, rot=0.0, shadow=True):
    """Lukis botol GoSmell (potongan gambar sebenar) dengan dasar di (cx, bottom)."""
    img = BOTOL[name]
    w = img.width() * height / img.height()
    if shadow:
        c.drawPath(oval(cx, bottom, w * 0.55, w * 0.12), paint(INK, 0.22, glow=8))
    c.save()
    c.translate(cx, bottom)
    c.rotate(rot)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-w / 2, -height, w, height), SAMPLING)
    c.restore()


def b_cta(c, t, lt):
    # perisa lain masuk dari tepi (di belakang)
    side = (("buzz-berry", 150, 1110, 470, -7, -1, 29.7), ("king-kiwi", 930, 1110, 470, 7, 1, 29.7),
            ("moon-melon", 300, 1150, 540, -4, -1, 30.0), ("lust-lime", 780, 1150, 540, 4, 1, 30.0))
    for name, x, btm, hgt, rot, d, t0 in side:
        k = ease(prog(t, t0, t0 + 0.45))
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k))
            product(c, name, x + d * 260 * (1 - k), btm + bob(lt, 5, 2, x), hgt, rot)
            c.restore()
    # bintang utama: Original 90ml
    if pop(c, t, 29.15, 540, 1000, 0.5):
        c.drawCircle(540, 850, 330, paint(WHITE, 0.45, glow=60))
        product(c, "original", 540, 1210 + bob(lt, 6), 720)
        c.restore()
    if pop(c, t, 30.3, 905, 1180, 0.4):                       # saiz kecil 30ml di depan
        product(c, "original-30ml", 905, 1240, 330, 3)
        pill(c, "30 ML", 905, 1265, 26, WHITE)
        c.restore()
    for i in range(6):  # kilauan
        if t < 29.4:
            break
        a = lt * 1.4 + i * 1.05
        sx, sy = 540 + math.cos(a) * 300, 820 + math.sin(a * 1.3) * 300
        sz = 10 + 7 * math.sin(lt * 4 + i)
        star = poly([(sx, sy - sz * 2), (sx + sz * 0.5, sy - sz * 0.5), (sx + sz * 2, sy), (sx + sz * 0.5, sy + sz * 0.5),
                     (sx, sy + sz * 2), (sx - sz * 0.5, sy + sz * 0.5), (sx - sz * 2, sy), (sx - sz * 0.5, sy - sz * 0.5)])
        c.drawPath(star, paint(WHITE, 0.95))


SCENES = {"hook": b_hook, "punca": b_punca, "kesan": b_kesan, "produk": b_produk, "sensitif": b_sensitif,
          "label": b_label, "cta": b_cta}


# ------------------------------------------------------------------ lapisan tetap

def checklist(c, t):
    """Cip kemajuan di atas: ??? -> label + ✓ apabila babaknya bermula."""
    items = DATA["senarai_semak"]
    f = skia.Font(TF_XB, 24)
    gap, y = 10, 120
    widths = [max(f.measureText(s), f.measureText("???")) + 52 for s in items]
    x = W / 2 - (sum(widths) + gap * (len(items) - 1)) / 2
    for i, (s, w) in enumerate(zip(items, widths)):
        start = STARTS[i + 1]
        done = t >= start
        k = back(prog(t, start, start + 0.35))
        cx = x + w / 2
        c.save()
        c.translate(cx, y)
        sc = 1 + 0.25 * math.sin(k * math.pi) if done and k < 1 else 1
        c.scale(sc, sc)
        shape(c, rrect(-w / 2, -24, w, 48, 24), LIME if done else (120, 160, 190), w=4)
        lab = s if done else "???"
        c.drawString(lab, -w / 2 + 16, 8, f, paint(INK if done else WHITE))
        if done:
            shape(c, circle(w / 2 - 14, -20, 13), WHITE, w=3)
            line(c, [(w / 2 - 20, -20), (w / 2 - 15, -15), (w / 2 - 8, -25)], 4)
        c.restore()
        x += w + gap


def headline(c, b, lt):
    lines = b["teks"]
    y = 1450 - (len(lines) - 1) * 60
    n = 0
    for ln in lines:
        # segmen ganjil di antara '*' ialah kata kunci; satu segmen = satu blok (satu kotak)
        parts = [(seg.strip(), i % 2 == 1) for i, seg in enumerate(ln.split("*")) if seg.strip()]
        size = 82
        f = skia.Font(TF_BLACK, size)
        sp = 24
        total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
        if total > 960:
            size = 82 * 960 / total
            f = skia.Font(TF_BLACK, size)
            total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
        widths = [f.measureText(p) for p, _ in parts]
        x = W / 2 - total / 2
        for (p, k), wd in zip(parts, widths):
            kk = back(prog(lt, 0.15 + n * 0.12, 0.5 + n * 0.12))
            if kk > 0:
                c.save()
                c.translate(x + wd / 2, y - 30)
                c.scale(kk, kk)
                c.translate(-(x + wd / 2), -(y - 30))
                if k:
                    shape(c, rrect(x - 14, y - size * 0.9, wd + 28, size * 1.17, 18), LIME, w=6)
                    c.drawString(p, x, y, f, paint(INK))
                else:
                    c.drawString(p, x, y, f, paint(INK, stroke=16))
                    c.drawString(p, x, y, f, paint(WHITE))
                c.restore()
            x += wd + sp
            n += 1
        y += 120
    if b.get("kecil"):
        k = prog(lt, 1.0, 1.4)
        text(c, b["kecil"], W / 2, y - 20, 40, TF_XB, WHITE, a=k)


def cta_button(c, t):
    k = back(prog(t, 30.8, 31.2))
    if k <= 0:
        return
    y = 1700 + 10 * math.sin(t * 6)
    c.save()
    c.translate(W / 2, y)
    c.scale(k, k)
    pill(c, "KLIK LINK DI BAWAH", 0, 0, 44, YELLOW)
    c.restore()
    ay = 1800 + 14 * abs(math.sin(t * 5))
    shape(c, poly([(W / 2 - 40, ay - 20), (W / 2 + 40, ay - 20), (W / 2, ay + 30)]), WHITE, w=6, a=k)
    if t > 32.5:
        text(c, "Follow untuk tips seterusnya", W / 2, 1890, 34, TF_XB, WHITE, a=prog(t, 32.5, 33.0))


BG = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col((118, 190, 236)), col((178, 220, 246))]))


def wipe(c, t):
    """Peralihan sapuan diagonal hijau limau di sempadan babak."""
    for s in STARTS[1:]:
        u = (t - (s - 0.22)) / 0.44
        if 0 <= u <= 1:
            x = -700 + u * (W + 1400)
            p = poly([(x - 500, 0), (x + 300, 0), (x - 100, H), (x - 900, H)])
            c.drawPath(p, paint(LIME))
            c.drawPath(poly([(x + 300, 0), (x + 340, 0), (x - 60, H), (x - 100, H)]), paint(INK))


def render(t, scale=1.0, buf=None):
    w, h = int(W * scale), int(H * scale)
    if buf is None:
        buf = np.zeros((h, w, 4), np.uint8)
    surf = skia.Surface(buf)
    c = surf.getCanvas()
    c.scale(scale, scale)
    c.drawRect(skia.Rect.MakeWH(W, H), BG)
    # tanah/awan halus
    for i, (cx, cy, r) in enumerate(((140, 330, 60), (930, 420, 50), (820, 1600, 70))):
        c.drawCircle(cx + 20 * math.sin(t * 0.3 + i), cy, r, paint(WHITE, 0.25))
    k = max(i for i, s in enumerate(STARTS) if s <= t)
    b = BABAK[k]
    lt = t - STARTS[k]
    t_old = to_old(t)
    c.save()
    pill(c, b["pil"], W / 2, 300, 36, WHITE) if prog(lt, 0.05, 0.3) > 0 else None
    SCENES[b["id"]](c, t_old, t_old - OLD[k])
    c.restore()
    headline(c, b, lt)
    checklist(c, t)
    if b["id"] == "cta":
        cta_button(c, t_old)
    wipe(c, t)
    return buf


POPS = sorted([round(to_new(p), 3) for p in (0.15, 0.6, 1.1, 4.15, 4.6, 5.0, 7.15, 8.6, 9.3, 10.0, 12.2, 12.75, 13.3,
                                              13.85, 16.15, 18.0, 18.5, 19.0, 22.15, 24.4, 25.5, 29.15, 29.7, 30.0,
                                              30.3, 30.8)] + STARTS[1:])


def encode(path, scale, audio=None, crf="24"):
    w, h = int(W * scale), int(H * scale)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    buf = np.zeros((h, w, 4), np.uint8)
    for i in range(int(TEMPOH * FPS)):
        proc.stdin.write(render(i / FPS, scale, buf).tobytes())
    proc.stdin.close()
    proc.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pratonton", action="store_true")
    ap.add_argument("--akhir", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--audio", type=Path)
    a = ap.parse_args()
    BUILD.mkdir(exist_ok=True)
    (BUILD / "pops.json").write_text(json.dumps(POPS))
    (BUILD / "starts.json").write_text(json.dumps(STARTS))
    if a.sheet:
        from PIL import Image
        times = [s + (e - s) * 0.75 for s, e in zip(STARTS, ENDS)]
        sheet = Image.new("RGB", (270 * len(times), 480))
        for i, t in enumerate(times):
            sheet.paste(Image.fromarray(render(t, 0.25)[:, :, :3]), (i * 270, 0))
        sheet.save(BUILD / "sheet.png")
        return
    if a.pratonton:
        audio = a.audio or (BUILD / "audio.wav" if (BUILD / "audio.wav").exists() else None)
        out = BUILD / "pratonton-ketiak-pedih.mp4"
        encode(out, 0.5, audio, "23")
    else:
        (ROOT / "output").mkdir(exist_ok=True)
        out = ROOT / "output" / "ketiak-pedih.mp4"
        encode(out, 1.0, a.audio, "18")
    print("->", out)


if __name__ == "__main__":
    main()
