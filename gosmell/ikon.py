"""Pustaka ikon + pemapar elemen deklaratif untuk siri GoSmell.

Setiap babak dalam babak.json boleh ada senarai "elemen":
  {"j": jenis, "x": 540, "y": 800, "s": 1.0, "bila": "perkataan" | saat, "hingga": "perkataan" | saat,
   "label": "TEKS", "tanda": "betul" | "salah", "rot": 0, ...pilihan jenis}
'bila'  : bila elemen 'pop' muncul (awalan perkataan dalam suara, atau saat relatif babak)
'hingga': bila elemen pudar keluar (pilihan)
"""
import math

import numpy as np
import skia

import enjin as E
from enjin import (BLUE, BLUE_D, GREY, INK, LIME, MINT, PINK, PURPLE, RED, SKIN, TF_BLACK, TF_SB, TF_XB, WATER,
                   WHITE, YELLOW, back, bob, circle, ease, line, oval, paint, pill, poly, rrect, shape, text)

GREEN = (90, 190, 110)
BROWN = (150, 100, 70)
ORANGE = (255, 160, 60)
WARNA = {"merah": RED, "kuning": YELLOW, "putih": WHITE, "hijau": GREEN, "limau": LIME, "biru": BLUE,
         "biru_tua": BLUE_D, "ungu": PURPLE, "merah_jambu": PINK, "oren": ORANGE, "kelabu": GREY, "pudina": MINT,
         "air": WATER, "coklat": BROWN, "hitam": INK}


def W_(e, key="warna", default=WHITE):
    v = e.get(key)
    return WARNA.get(v, default) if isinstance(v, str) else (tuple(v) if v else default)


# ------------------------------------------------------------------ ikon asas (pusat x,y; skala s)

def bakteria(c, x, y, s, e, S):
    colr = W_(e, "warna", GREEN)
    k = s * 60
    ph = S.lt * 3 + x * 0.01
    pts = []
    for i in range(14):
        a = i / 14 * 2 * math.pi
        r = k * (1 + 0.08 * math.sin(a * 3 + ph))
        pts.append((x + math.cos(a) * r * 1.2, y + math.sin(a) * r))
    body = poly(pts)
    for i in range(6):  # bulu
        a = i / 6 * 2 * math.pi + 0.3
        line(c, [(x + math.cos(a) * k * 1.15, y + math.sin(a) * k * 0.95),
                 (x + math.cos(a) * k * 1.55, y + math.sin(a) * k * 1.3 + 6 * math.sin(ph + i))], 5 * s + 1)
    shape(c, body, colr, w=6 * s + 1)
    mood = e.get("mood", "senyum")
    for sx in (-1, 1):
        c.drawCircle(x + sx * k * 0.35, y - k * 0.15, k * 0.16, paint(WHITE))
        c.drawCircle(x + sx * k * 0.35 + 2, y - k * 0.13, k * 0.08, paint(INK))
        if mood == "jahat":
            line(c, [(x + sx * k * 0.6, y - k * 0.45), (x + sx * k * 0.15, y - k * 0.3)], 5 * s + 1)
    p = skia.Path()
    if mood == "jahat":
        p.addArc(skia.Rect.MakeXYWH(x - k * 0.3, y + k * 0.15, k * 0.6, k * 0.4), 200, 140)
    else:
        p.addArc(skia.Rect.MakeXYWH(x - k * 0.3, y, k * 0.6, k * 0.4), 20, 140)
    c.drawPath(p, paint(INK, stroke=5 * s + 1))
    for dx, dy in ((-0.6, 0.35), (0.55, 0.4), (0.1, -0.6)):
        c.drawCircle(x + dx * k, y + dy * k, k * 0.08, paint(INK, 0.25))


def koloni(c, x, y, s, e, S):
    rng = np.random.default_rng(e.get("benih", 1))
    cols = e.get("warna_senarai", ["hijau", "ungu"])
    n = e.get("n", 7)
    r = e.get("jejari", 170) * s
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = r * math.sqrt(rng.uniform(0.05, 1))
        bx, by = x + math.cos(a) * d, y + math.sin(a) * d * 0.8
        kk = back(S.k(S.t0 + i * 0.08, 0.3))
        if kk > 0:
            bakteria(c, bx, by + bob(S.lt, 5, 2.5, i), s * 0.55 * kk, {"warna": cols[i % len(cols)],
                                                                        "mood": e.get("mood", "senyum")}, S)


def bau(c, x, y, s, e, S):
    colr = W_(e, "warna", (120, 180, 70))
    for i in range(3):
        k = (S.lt * 0.6 + i / 3) % 1
        p = skia.Path()
        x0 = x + (i - 1) * 50 * s
        y0 = y - k * 120 * s
        p.moveTo(x0, y0)
        for j in range(1, 5):
            p.quadTo(x0 + (18 if j % 2 else -18) * s, y0 - (j - 0.5) * 30 * s, x0, y0 - j * 30 * s)
        c.drawPath(p, paint(colr, 1 - k, stroke=9 * s))


def segar(c, x, y, s, e, S):
    for i in range(5):
        a = i * 1.26 + S.lt * 0.8
        r = 90 * s
        E.star(c, x + math.cos(a) * r, y + math.sin(a) * r * 0.8, (8 + 5 * math.sin(S.lt * 4 + i)) * s)


BENDERA = {
    "be": [((0, 0, 0), (0, 0, 1 / 3, 1)), ((253, 218, 36), (1 / 3, 0, 1 / 3, 1)), ((239, 51, 64), (2 / 3, 0, 1 / 3, 1))],
    "cz": [((255, 255, 255), (0, 0, 1, 0.5)), ((215, 20, 26), (0, 0.5, 1, 0.5))],
    "cn": [((222, 41, 16), (0, 0, 1, 1))],
    "us": [((255, 255, 255), (0, 0, 1, 1))],
    "eu": [((0, 51, 153), (0, 0, 1, 1))],
}


def bendera(c, x, y, s, e, S):
    w, h = 220 * s, 146 * s
    x0, y0 = x - w / 2, y - h / 2
    neg = e.get("negara", "be")
    c.save()
    c.clipPath(rrect(x0, y0, w, h, 12 * s))
    for colr, (rx, ry, rw, rh) in BENDERA[neg]:
        c.drawRect(skia.Rect.MakeXYWH(x0 + rx * w, y0 + ry * h, rw * w, rh * h), paint(colr))
    if neg == "cz":
        c.drawPath(poly([(x0, y0), (x0 + w * 0.5, y0 + h / 2), (x0, y0 + h)]), paint((17, 69, 126)))
    if neg == "us":
        for i in range(7):
            c.drawRect(skia.Rect.MakeXYWH(x0, y0 + i * h / 6.5, w, h / 13), paint(RED))
        c.drawRect(skia.Rect.MakeXYWH(x0, y0, w * 0.45, h * 0.54), paint(BLUE_D))
    if neg == "cn":
        E.star(c, x0 + w * 0.2, y0 + h * 0.3, 10 * s, YELLOW, 1)
        for i in range(4):
            E.star(c, x0 + w * 0.36 + (i % 2) * 14 * s, y0 + h * (0.12 + i * 0.12), 3.5 * s, YELLOW, 1)
    if neg == "eu":
        for i in range(12):
            a = i / 12 * 2 * math.pi
            E.star(c, x + math.cos(a) * h * 0.32, y + math.sin(a) * h * 0.32, 4 * s, YELLOW, 1)
    c.restore()
    shape(c, rrect(x0, y0, w, h, 12 * s), None, w=6 * s + 1)


def orang(c, x, y, s, e, S):
    colr = W_(e, "warna", BLUE)
    shape(c, rrect(x - 42 * s, y - 10 * s, 84 * s, 100 * s, 36 * s), colr, w=5 * s + 1)
    shape(c, circle(x, y - 48 * s, 34 * s), SKIN, w=5 * s + 1)
    c.drawPath(oval(x, y - 66 * s, 32 * s, 18 * s), paint(INK))


def orang_grid(c, x, y, s, e, S):
    n, cols = e.get("n", 9), e.get("lajur", 5)
    gap = e.get("jarak", 120) * s
    rows = math.ceil(n / cols)
    for i in range(n):
        r, cc = divmod(i, cols)
        cnt = min(cols, n - r * cols)
        px = x + (cc - (cnt - 1) / 2) * gap
        py = y + (r - (rows - 1) / 2) * gap * 1.2
        kk = back(S.k(S.t0 + i * 0.07, 0.3))
        if kk > 0:
            colrs = [BLUE, PINK, GREEN, ORANGE, PURPLE]
            orang(c, px, py + bob(S.lt, 4, 2.5, i), s * 0.8 * kk, {"warna": colrs[i % 5]}, S)


def kristal(c, x, y, s, e, S):
    pts = [(-110, 20), (-70, -70), (10, -100), (100, -50), (115, 40), (40, 95), (-60, 85)]
    p = poly([(x + px * s, y + py * s) for px, py in pts])
    shape(c, p, (240, 244, 248), w=7 * s + 1)
    for a, b in (((-70, -70), (-10, 10)), ((10, -100), (-10, 10)), ((100, -50), (-10, 10)), ((115, 40), (-10, 10)),
                 ((40, 95), (-10, 10)), ((-60, 85), (-10, 10))):
        line(c, [(x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)], 4 * s, (170, 185, 200))
    c.drawPath(poly([(x - 60 * s, y - 60 * s), (x, y - 85 * s), (x - 15 * s, y - 20 * s)]), paint(WHITE, 0.9))


def rumah(c, x, y, s, e, S):
    shape(c, rrect(x - 110 * s, y - 60 * s, 220 * s, 150 * s, 8 * s), (250, 230, 200), w=6 * s + 1)
    shape(c, poly([(x - 140 * s, y - 50 * s), (x, y - 160 * s), (x + 140 * s, y - 50 * s)]), (200, 90, 70), w=6 * s + 1)
    shape(c, rrect(x - 25 * s, y + 10 * s, 50 * s, 80 * s, 6 * s), BROWN, w=5 * s + 1)
    shape(c, rrect(x + 45 * s, y - 25 * s, 45 * s, 45 * s, 4 * s), (190, 225, 250), w=5 * s + 1)


def molekul(c, x, y, s, e, S):
    nodes = [(0, 0, 34, RED), (-80, -50, 24, WHITE), (80, -40, 24, YELLOW), (-60, 70, 22, BLUE), (70, 65, 26, WHITE)]
    for nx, ny, r, cl in nodes[1:]:
        line(c, [(x, y), (x + nx * s, y + ny * s)], 8 * s)
    for nx, ny, r, cl in nodes:
        shape(c, circle(x + nx * s, y + ny * s, r * s), cl, w=5 * s + 1)


def garam(c, x, y, s, e, S):
    shape(c, poly([(x - 60 * s, y - 60 * s), (x + 60 * s, y - 60 * s), (x + 75 * s, y + 90 * s), (x - 75 * s, y + 90 * s)]),
          WHITE, w=6 * s + 1)
    shape(c, rrect(x - 66 * s, y - 110 * s, 132 * s, 55 * s, 20 * s), GREY, w=6 * s + 1)
    for i in range(5):
        c.drawCircle(x - 40 * s + i * 20 * s, y - 85 * s, 4 * s, paint(INK))
    text(c, e.get("teks", "MINERAL"), x, y + 30 * s, 26 * s, TF_XB)


def kulit(c, x, y, s, e, S):
    w, h = 520 * s, 200 * s
    shape(c, rrect(x - w / 2, y - h / 2, w, h, 34 * s), (243, 211, 192), w=6 * s + 1)
    c.save()
    c.clipPath(rrect(x - w / 2, y - h / 2, w, h, 34 * s))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, 60 * s), paint((247, 183, 163)))
    line(c, [(x - w / 2, y - h / 2 + 60 * s), (x + w / 2, y - h / 2 + 60 * s)], 4 * s + 1)
    sq = ease(S.k(S.t0 + 0.6, 0.8)) if e.get("ketat") else 0
    for i in range(5):
        px = x - w / 2 + (i + 0.5) * w / 5
        pr = 16 * s * (1 - 0.6 * sq)
        shape(c, oval(px, y - h / 2 + 60 * s, pr, pr * 0.7), (150, 100, 80), w=3 * s + 1)
    if e.get("merah"):
        k = 0.5 + 0.5 * math.sin(S.lt * 6)
        c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), paint(RED, 0.15 + 0.15 * k))
        for i in range(9):
            c.drawCircle(x - w / 2 + 40 * s + i * 52 * s, y - h / 2 + (30 + (i % 3) * 14) * s, 7 * s, paint(RED))
    c.restore()
    shape(c, rrect(x - w / 2, y - h / 2, w, h, 34 * s), None, w=6 * s + 1)
    if sq > 0:
        for sx in (-1, 1):
            ax = x + sx * (w / 2 + 50 * s - 30 * s * sq)
            line(c, [(ax + sx * 50 * s, y), (ax, y)], 10 * s)
            line(c, [(ax + sx * 18 * s, y - 20 * s), (ax, y), (ax + sx * 18 * s, y + 20 * s)], 10 * s)


def jam(c, x, y, s, e, S):
    shape(c, circle(x, y, 110 * s), WHITE, w=8 * s + 1)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        line(c, [(x + math.cos(a) * 85 * s, y + math.sin(a) * 85 * s), (x + math.cos(a) * 98 * s, y + math.sin(a) * 98 * s)], 5 * s)
    a1 = S.lt * e.get("laju", 4.0)
    line(c, [(x, y), (x + math.sin(a1) * 70 * s, y - math.cos(a1) * 70 * s)], 9 * s)
    line(c, [(x, y), (x + math.sin(a1 / 12) * 45 * s, y - math.cos(a1 / 12) * 45 * s)], 12 * s)
    c.drawCircle(x, y, 10 * s, paint(INK))
    if e.get("teks"):
        pill(c, e["teks"], x, y + 150 * s, 40 * s, YELLOW)


def kalendar(c, x, y, s, e, S):
    shape(c, rrect(x - 120 * s, y - 110 * s, 240 * s, 230 * s, 22 * s), WHITE, w=7 * s + 1)
    c.drawPath(rrect(x - 116 * s, y - 106 * s, 232 * s, 60 * s, 18 * s), paint(RED))
    for sx in (-1, 1):
        shape(c, rrect(x + sx * 60 * s - 10 * s, y - 135 * s, 20 * s, 50 * s, 10 * s), GREY, w=5 * s + 1)
    text(c, e.get("atas", "HARI"), x, y - 62 * s, 30 * s, TF_XB, WHITE)
    text(c, e.get("teks", "1"), x, y + 80 * s, 110 * s)


def pisau_cukur(c, x, y, s, e, S):
    c.save()
    c.translate(x, y)
    c.rotate(e.get("rot", -30))
    shape(c, rrect(-20 * s, -20 * s, 40 * s, 230 * s, 18 * s), BLUE, w=6 * s + 1)
    shape(c, rrect(-90 * s, -70 * s, 180 * s, 60 * s, 14 * s), GREY, w=6 * s + 1)
    c.drawPath(rrect(-80 * s, -32 * s, 160 * s, 12 * s, 4 * s), paint(WHITE))
    for i in range(3):
        line(c, [(-80 * s, -56 * s + i * 10 * s), (80 * s, -56 * s + i * 10 * s)], 3 * s, (150, 160, 170))
    c.restore()


def stiptik(c, x, y, s, e, S):
    c.save()
    c.translate(x, y)
    c.rotate(e.get("rot", 25))
    shape(c, rrect(-28 * s, -130 * s, 56 * s, 260 * s, 26 * s), WHITE, w=6 * s + 1)
    shape(c, rrect(-28 * s, 30 * s, 56 * s, 100 * s, 14 * s), BLUE, w=6 * s + 1)
    text(c, "ALUM", 0, 92 * s, 18 * s, TF_XB, WHITE)
    c.restore()


def luka(c, x, y, s, e, S):
    k = ease(S.k(S.t0 + 0.8, 0.8))
    shape(c, oval(x, y, 160 * s, 70 * s), (243, 211, 192), w=6 * s + 1)
    line(c, [(x - 60 * s, y), (x + 60 * s, y - 8 * s)], 10 * s * (1 - k) + 1, RED)
    if k >= 1 and e.get("sembuh", True):
        E.tick(c, x + 130 * s, y - 60 * s, 34 * s)


def mikroskop(c, x, y, s, e, S):
    shape(c, rrect(x - 110 * s, y + 90 * s, 220 * s, 40 * s, 14 * s), BLUE_D, w=6 * s + 1)
    limb(c, [(x + 40 * s, y + 90 * s), (x + 60 * s, y - 20 * s), (x + 10 * s, y - 120 * s)], 34 * s, GREY)
    c.save()
    c.translate(x - 10 * s, y - 80 * s)
    c.rotate(-30)
    shape(c, rrect(-25 * s, -90 * s, 50 * s, 130 * s, 12 * s), WHITE, w=6 * s + 1)
    c.restore()
    shape(c, rrect(x - 80 * s, y + 20 * s, 130 * s, 18 * s, 6 * s), GREY, w=5 * s + 1)


def limb(c, pts, width, fill):
    E.limb(c, pts, width, fill)


def doktor(c, x, y, s, e, S):
    shape(c, rrect(x - 120 * s, y + 30 * s, 240 * s, 220 * s, 80 * s), WHITE, w=7 * s + 1)
    line(c, [(x, y + 40 * s), (x, y + 240 * s)], 5 * s, GREY)
    E.face(c, x, y - 60 * s, 95 * s, "senyum")
    c.drawPath(oval(x, y - 135 * s, 85 * s, 36 * s), paint(INK))
    p = skia.Path()
    p.moveTo(x - 50 * s, y + 40 * s)
    p.cubicTo(x - 60 * s, y + 140 * s, x + 20 * s, y + 160 * s, x + 30 * s, y + 110 * s)
    c.drawPath(p, paint(INK, stroke=8 * s))
    shape(c, circle(x + 30 * s, y + 100 * s, 16 * s), GREY, w=5 * s + 1)


def gelembung(c, x, y, s, e, S):
    w, h = e.get("w", 460) * s, e.get("h", 200) * s
    p = rrect(x - w / 2, y - h / 2, w, h, 40 * s)
    tx = e.get("ekor", -1)
    p.addPath(poly([(x + tx * w * 0.25, y + h / 2 - 4), (x + tx * w * 0.38, y + h / 2 + 60 * s),
                    (x + tx * w * 0.1, y + h / 2 - 4)]))
    shape(c, p, W_(e, "warna", WHITE), w=7 * s + 1)
    rows = e.get("teks", "").split("|")
    for i, r in enumerate(rows):
        text(c, r, x, y + (i - (len(rows) - 1) / 2) * 52 * s + 16 * s, e.get("saiz", 40) * s, TF_BLACK)


def tin(c, x, y, s, e, S):
    colr = W_(e, "warna", RED)
    shape(c, rrect(x - 75 * s, y - 170 * s, 150 * s, 340 * s, 30 * s), colr, w=7 * s + 1)
    shape(c, rrect(x - 60 * s, y - 220 * s, 120 * s, 58 * s, 14 * s), GREY, w=6 * s + 1)
    shape(c, rrect(x - 16 * s, y - 255 * s, 38 * s, 36 * s, 8 * s), WHITE, w=5 * s + 1)
    shape(c, rrect(x - 58 * s, y - 90 * s, 116 * s, 190 * s, 14 * s), WHITE, w=5 * s + 1)
    lab = e.get("teks", "DEO")
    text(c, lab, x, y + 10 * s, min(46, 260 / max(1, len(lab))) * s * 1.6 / 1.6 * (1 if len(lab) < 6 else 0.75), TF_BLACK)
    if e.get("sembur"):
        for i in range(5):
            k = (S.lt * 1.6 + i * 0.2) % 1
            c.drawCircle(x + 20 * s + k * 200 * s * e.get("arah", 1), y - 240 * s - k * 20 * s, (10 + 26 * k) * s,
                         paint(WHITE, 0.7 * (1 - k)))


def titis(c, x, y, s, e, S):
    E.drop(c, x, y, s, W_(e, "warna", WATER))


def badan(c, x, y, s, e, S):
    shape(c, circle(x, y - 230 * s, 70 * s), SKIN, w=6 * s + 1)
    shape(c, rrect(x - 110 * s, y - 150 * s, 220 * s, 300 * s, 70 * s), BLUE, w=6 * s + 1)
    for sx in (-1, 1):
        E.limb(c, [(x + sx * 100 * s, y - 110 * s), (x + sx * 150 * s, y + 60 * s)], 50 * s, SKIN)
        E.limb(c, [(x + sx * 50 * s, y + 140 * s), (x + sx * 60 * s, y + 300 * s)], 56 * s, BLUE_D)
    for i, (dx, dy) in enumerate(((-170, -120), (160, -60), (-30, -330), (120, 120), (-150, 80))):
        E.drop(c, x + dx * s, y + dy * s + ((S.lt * 40 + i * 30) % 60) * s, 0.45 * s)


def termometer(c, x, y, s, e, S):
    shape(c, rrect(x - 30 * s, y - 160 * s, 60 * s, 260 * s, 30 * s), WHITE, w=7 * s + 1)
    shape(c, circle(x, y + 120 * s, 52 * s), RED, w=7 * s + 1)
    lvl = 0.4 + 0.3 * math.sin(S.lt * 2)
    c.drawPath(rrect(x - 14 * s, y + 90 * s - 220 * s * lvl, 28 * s, 220 * s * lvl + 10 * s, 14 * s), paint(RED))


def dna(c, x, y, s, e, S):
    h = 520 * s
    for i in range(22):
        t = i / 21
        yy = y - h / 2 + t * h
        a = t * 4 * math.pi + S.lt * 2
        x1, x2 = x + math.sin(a) * 90 * s, x - math.sin(a) * 90 * s
        line(c, [(x1, yy), (x2, yy)], 6 * s, (160, 180, 200))
        for xx, cl in ((x1, BLUE), (x2, PINK)):
            shape(c, circle(xx, yy, 16 * s), cl, w=4 * s + 1)


def telinga(c, x, y, s, e, S):
    p = skia.Path()
    p.moveTo(x + 40 * s, y + 140 * s)
    p.cubicTo(x - 140 * s, y + 160 * s, x - 150 * s, y - 170 * s, x + 20 * s, y - 150 * s)
    p.cubicTo(x + 130 * s, y - 140 * s, x + 120 * s, y + 10 * s, x + 50 * s, y + 40 * s)
    p.cubicTo(x + 20 * s, y + 60 * s, x + 70 * s, y + 120 * s, x + 40 * s, y + 140 * s)
    shape(c, p, SKIN, w=7 * s + 1)
    q = skia.Path()
    q.moveTo(x - 10 * s, y + 60 * s)
    q.cubicTo(x - 70 * s, y + 20 * s, x - 60 * s, y - 90 * s, x + 20 * s, y - 90 * s)
    c.drawPath(q, paint(INK, stroke=6 * s))


def sabun(c, x, y, s, e, S):
    shape(c, rrect(x - 130 * s, y - 70 * s, 260 * s, 140 * s, 50 * s), (170, 220, 250), w=7 * s + 1)
    c.drawPath(rrect(x - 90 * s, y - 45 * s, 120 * s, 22 * s, 11 * s), paint(WHITE, 0.8))
    for i in range(6):
        k = (S.lt * 0.7 + i / 6) % 1
        bx = x - 100 * s + i * 40 * s + 10 * math.sin(S.lt * 3 + i)
        c.drawPath(circle(bx, y - 80 * s - k * 160 * s, (10 + 14 * (i % 3)) * s), paint(WHITE, 0.9 * (1 - k), stroke=4 * s))


def perisai(c, x, y, s, e, S):
    p = skia.Path()
    p.moveTo(x, y - 140 * s)
    p.lineTo(x + 120 * s, y - 95 * s)
    p.cubicTo(x + 120 * s, y + 40 * s, x + 60 * s, y + 120 * s, x, y + 150 * s)
    p.cubicTo(x - 60 * s, y + 120 * s, x - 120 * s, y + 40 * s, x - 120 * s, y - 95 * s)
    p.close()
    shape(c, p, W_(e, "warna", LIME), w=8 * s + 1)
    line(c, [(x - 45 * s, y), (x - 10 * s, y + 40 * s), (x + 55 * s, y - 40 * s)], 18 * s)


def baju(c, x, y, s, e, S):
    colr = W_(e, "warna", BLUE)
    pts = [(-70, -150), (-150, -100), (-200, -10), (-140, 20), (-110, -30), (-110, 160), (110, 160), (110, -30),
           (140, 20), (200, -10), (150, -100), (70, -150), (40, -120), (-40, -120)]
    shape(c, poly([(x + px * s, y + py * s) for px, py in pts]), colr, w=7 * s + 1)
    if e.get("teks"):
        text(c, e["teks"], x, y + 50 * s, 34 * s, TF_BLACK, WHITE)
    if e.get("nombor"):
        text(c, e["nombor"], x, y + 30 * s, 110 * s, TF_BLACK, WHITE)


def basikal(c, x, y, s, e, S):
    for sx in (-1, 1):
        c.save()
        c.translate(x + sx * 130 * s, y + 40 * s)
        c.rotate(S.lt * 200)
        shape(c, circle(0, 0, 85 * s), None, w=9 * s + 1)
        for i in range(4):
            a = i * math.pi / 4
            line(c, [(-math.cos(a) * 80 * s, -math.sin(a) * 80 * s), (math.cos(a) * 80 * s, math.sin(a) * 80 * s)], 3 * s)
        c.restore()
    line(c, [(x - 130 * s, y + 40 * s), (x - 30 * s, y - 70 * s), (x + 70 * s, y - 70 * s), (x + 130 * s, y + 40 * s)], 10 * s, RED)
    line(c, [(x - 30 * s, y - 70 * s), (x + 10 * s, y + 40 * s), (x + 70 * s, y - 70 * s)], 10 * s, RED)
    line(c, [(x - 130 * s, y + 40 * s), (x + 10 * s, y + 40 * s)], 10 * s, RED)
    line(c, [(x - 50 * s, y - 100 * s), (x - 10 * s, y - 100 * s)], 12 * s)
    line(c, [(x + 60 * s, y - 110 * s), (x + 90 * s, y - 120 * s)], 10 * s)


def telefon(c, x, y, s, e, S):
    shape(c, rrect(x - 150 * s, y - 280 * s, 300 * s, 560 * s, 44 * s), INK, w=6 * s + 1)
    c.drawPath(rrect(x - 130 * s, y - 250 * s, 260 * s, 490 * s, 26 * s), paint(WHITE))
    for i, (txt, cl) in enumerate(e.get("chat", [["TULAR!", RED], ["KANSER?!", YELLOW], ["SHARE >>", LIME]])):
        kk = back(S.k(S.t0 + 0.3 + i * 0.35, 0.3))
        if kk > 0:
            yy = y - 170 * s + i * 120 * s
            c.save()
            c.translate(x, yy)
            c.scale(kk, kk)
            pill(c, txt, (-30 if i % 2 else 25) * s, 0, 32 * s, WARNA.get(cl, cl) if isinstance(cl, str) else tuple(cl))
            c.restore()


def dokumen(c, x, y, s, e, S):
    shape(c, rrect(x - 170 * s, y - 220 * s, 340 * s, 440 * s, 20 * s), WHITE, w=7 * s + 1)
    text(c, e.get("tajuk", "LAPORAN"), x, y - 150 * s, 40 * s, TF_BLACK)
    for i in range(6):
        c.drawPath(rrect(x - 120 * s, y - 100 * s + i * 42 * s, [240, 200, 220, 180, 230, 160][i] * s, 16 * s, 8 * s), paint(GREY))


def cop(c, x, y, s, e, S):
    colr = W_(e, "warna", RED)
    c.save()
    c.translate(x, y)
    c.rotate(e.get("rot", -12))
    f = skia.Font(TF_BLACK, 52 * s)
    w = f.measureText(e.get("teks", "")) + 50 * s
    c.drawPath(rrect(-w / 2, -48 * s, w, 96 * s, 16 * s), paint(colr, stroke=9 * s))
    c.drawString(e.get("teks", ""), -w / 2 + 25 * s, 18 * s, f, paint(colr))
    c.restore()


def hati(c, x, y, s, e, S):
    p = skia.Path()
    p.moveTo(x, y + 110 * s)
    p.cubicTo(x - 180 * s, y - 10 * s, x - 110 * s, y - 160 * s, x, y - 70 * s)
    p.cubicTo(x + 110 * s, y - 160 * s, x + 180 * s, y - 10 * s, x, y + 110 * s)
    beat = 1 + 0.06 * max(0, math.sin(S.lt * 6)) ** 6
    c.save()
    c.translate(x, y)
    c.scale(beat, beat)
    c.translate(-x, -y)
    shape(c, p, W_(e, "warna", RED), w=8 * s + 1)
    if e.get("pecah"):
        line(c, [(x, y - 70 * s), (x - 20 * s, y - 20 * s), (x + 20 * s, y + 20 * s), (x, y + 105 * s)], 9 * s)
    c.restore()


def muka(c, x, y, s, e, S):
    E.face(c, x, y, 100 * s, e.get("mood", "senyum"))
    if e.get("peluh"):
        for i in range(3):
            k = (S.lt * 0.8 + i / 3) % 1
            E.drop(c, x + (70 + i * 25) * s, y - 60 * s + k * 120 * s, 0.35 * s)


def mata(c, x, y, s, e, S):
    shape(c, oval(x, y, 90 * s, 55 * s), WHITE, w=7 * s + 1)
    dx = 25 * s * math.sin(S.lt * 1.5 + x)
    c.drawCircle(x + dx, y, 30 * s, paint(INK))
    c.drawCircle(x + dx + 8 * s, y - 8 * s, 9 * s, paint(WHITE))


def topi_grad(c, x, y, s, e, S):
    shape(c, poly([(x - 170 * s, y - 20 * s), (x, y - 100 * s), (x + 170 * s, y - 20 * s), (x, y + 60 * s)]), INK, w=4)
    shape(c, rrect(x - 90 * s, y + 10 * s, 180 * s, 90 * s, 20 * s), INK, w=4)
    line(c, [(x + 120 * s, y - 10 * s), (x + 130 * s, y + 110 * s)], 6 * s, YELLOW)
    c.drawCircle(x + 130 * s, y + 120 * s, 14 * s, paint(YELLOW))


def figura(c, x, y, s, e, S):
    """Watak penuh (budak/remaja) dengan kepala & badan; s mengawal saiz."""
    colr = W_(e, "warna", ORANGE)
    for sx in (-1, 1):
        E.limb(c, [(x + sx * 40 * s, y + 120 * s), (x + sx * 46 * s, y + 280 * s)], 52 * s, BLUE_D)
        E.limb(c, [(x + sx * 85 * s, y - 40 * s), (x + sx * 120 * s, y + 110 * s)], 44 * s, SKIN)
    shape(c, rrect(x - 100 * s, y - 80 * s, 200 * s, 230 * s, 60 * s), colr, w=7 * s + 1)
    E.face(c, x, y - 170 * s, 95 * s, e.get("mood", "senyum"))
    hair = skia.Path()
    hair.addArc(skia.Rect.MakeXYWH(x - 95 * s, y - 270 * s, 190 * s, 150 * s), 180, 180)
    hair.close()
    c.drawPath(hair, paint(INK))


def minyak(c, x, y, s, e, S):
    E.drop(c, x, y, s, (250, 200, 60))


def kelenjar(c, x, y, s, e, S):
    shape(c, circle(x, y, 70 * s), (250, 190, 170), w=7 * s + 1)
    p = skia.Path()
    for i in range(4):
        a = i * 1.6
        p.addCircle(x + math.cos(a) * 30 * s, y + math.sin(a) * 30 * s, 16 * s)
    c.drawPath(p, paint((220, 140, 120)))
    line(c, [(x, y - 70 * s), (x, y - 140 * s)], 12 * s, (220, 140, 120))


def bawang(c, x, y, s, e, S):
    putih = e.get("putih", False)
    colr = (245, 240, 230) if putih else (190, 120, 200)
    p = skia.Path()
    p.moveTo(x, y - 140 * s)
    p.cubicTo(x + 30 * s, y - 90 * s, x + 130 * s, y - 50 * s, x + 120 * s, y + 40 * s)
    p.cubicTo(x + 110 * s, y + 120 * s, x - 110 * s, y + 120 * s, x - 120 * s, y + 40 * s)
    p.cubicTo(x - 130 * s, y - 50 * s, x - 30 * s, y - 90 * s, x, y - 140 * s)
    shape(c, p, colr, w=7 * s + 1)
    for dx in (-50, 0, 50):
        q = skia.Path()
        q.moveTo(x + dx * 0.3 * s, y - 120 * s)
        q.quadTo(x + dx * 1.4 * s, y - 10 * s, x + dx * 0.6 * s, y + 95 * s)
        c.drawPath(q, paint(INK, 0.5, stroke=4 * s))
    for i in range(3):
        line(c, [(x - 20 * s + i * 20 * s, y + 100 * s), (x - 30 * s + i * 30 * s, y + 130 * s)], 4 * s)


def daging(c, x, y, s, e, S):
    p = skia.Path()
    p.moveTo(x - 150 * s, y)
    p.cubicTo(x - 160 * s, y - 110 * s, x + 60 * s, y - 130 * s, x + 140 * s, y - 50 * s)
    p.cubicTo(x + 200 * s, y + 20 * s, x + 120 * s, y + 110 * s, x, y + 100 * s)
    p.cubicTo(x - 90 * s, y + 95 * s, x - 145 * s, y + 70 * s, x - 150 * s, y)
    shape(c, p, (200, 70, 70), w=8 * s + 1)
    for dx, dy in ((-60, -20), (20, 30), (60, -40)):
        c.drawPath(oval(x + dx * s, y + dy * s, 30 * s, 10 * s), paint(WHITE, 0.6))
    shape(c, circle(x + 90 * s, y - 20 * s, 26 * s), (250, 240, 230), w=5 * s + 1)


def periodik(c, x, y, s, e, S):
    shape(c, rrect(x - 120 * s, y - 140 * s, 240 * s, 280 * s, 20 * s), (200, 215, 235), w=8 * s + 1)
    text(c, e.get("no", "13"), x - 80 * s, y - 90 * s, 36 * s, TF_XB, INK, "l")
    text(c, e.get("simbol", "Al"), x, y + 40 * s, 130 * s)
    text(c, e.get("nama", "Aluminium"), x, y + 105 * s, 30 * s, TF_XB)


def tolok(c, x, y, s, e, S):
    r = 170 * s
    rect = skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r)
    for a0, sw, cl in ((180, 60, GREEN), (240, 60, YELLOW), (300, 60, RED)):
        p = skia.Path()
        p.addArc(rect, a0, sw)
        c.drawPath(p, paint(cl, stroke=40 * s))
    v = e.get("nilai", 0.2) * ease(S.k(S.t0 + 0.4, 1.0))
    a = math.radians(180 + 180 * v)
    line(c, [(x, y), (x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85)], 12 * s)
    c.drawCircle(x, y, 18 * s, paint(INK))
    if e.get("teks"):
        pill(c, e["teks"], x, y + 70 * s, 34 * s, WHITE)


def dumbbell(c, x, y, s, e, S):
    line(c, [(x - 120 * s, y), (x + 120 * s, y)], 22 * s, GREY)
    for sx in (-1, 1):
        shape(c, rrect(x + sx * 120 * s - 30 * s, y - 80 * s, 60 * s, 160 * s, 16 * s), INK, w=4)
        shape(c, rrect(x + sx * 165 * s - 18 * s, y - 55 * s, 36 * s, 110 * s, 12 * s), INK, w=4)


def awan(c, x, y, s, e, S):
    p = skia.Path()
    for dx, dy, r in ((-90, 10, 70), (0, -40, 90), (95, 5, 70), (0, 40, 70)):
        p.addCircle(x + dx * s, y + dy * s, r * s)
    shape(c, p, W_(e, "warna", WHITE), w=7 * s + 1)
    c.drawPath(p, paint(W_(e, "warna", WHITE)))
    for i, r in enumerate((22, 14)):
        shape(c, circle(x - 120 * s - i * 50 * s, y + 110 * s + i * 40 * s, r * s), W_(e, "warna", WHITE), w=5 * s + 1)
    if e.get("teks"):
        text(c, e["teks"], x, y + 14 * s, 44 * s)


def pinggan(c, x, y, s, e, S):
    shape(c, oval(x, y, 200 * s, 70 * s), WHITE, w=7 * s + 1)
    shape(c, oval(x, y, 140 * s, 45 * s), (240, 244, 248), w=4 * s + 1)
    for dx, cl in ((-50, GREEN), (10, ORANGE), (60, (200, 70, 70))):
        shape(c, circle(x + dx * s, y - 12 * s, 28 * s), cl, w=4 * s + 1)


def rantai(c, x, y, s, e, S):
    for dx in (-50, 50):
        c.drawPath(rrect(x + dx * s - 70 * s, y - 35 * s, 140 * s, 70 * s, 35 * s), paint(INK, stroke=16 * s))
        c.drawPath(rrect(x + dx * s - 70 * s, y - 35 * s, 140 * s, 70 * s, 35 * s), paint(GREY, stroke=8 * s))


def henti(c, x, y, s, e, S):
    pts = [(x + math.cos(math.radians(22.5 + i * 45)) * 130 * s, y + math.sin(math.radians(22.5 + i * 45)) * 130 * s) for i in range(8)]
    shape(c, poly(pts), RED, w=8 * s + 1)
    text(c, e.get("teks", "HENTI"), x, y + 22 * s, 58 * s, TF_BLACK, WHITE)


def teka(c, x, y, s, e, S):
    f = skia.Font(TF_BLACK, 260 * s)
    w = f.measureText("?")
    yy = y + bob(S.lt, 12, 3) + 90 * s
    c.drawString("?", x - w / 2 + 8 * s, yy + 8 * s, f, paint(INK))
    c.drawString("?", x - w / 2, yy, f, paint(W_(e, "warna", RED)))


def amaran(c, x, y, s, e, S):
    E.warn(c, x, y, s)


def tanda(c, x, y, s, e, S):
    (E.tick if e.get("jenis", "betul") == "betul" else E.cross)(c, x, y, 70 * s)


def simbol(c, x, y, s, e, S):
    outline = e.get("teks", "+")
    E.outline_text(c, outline, x, y + 40 * s, 150 * s, W_(e, "warna", WHITE), sw=16 * s)


def nombor(c, x, y, s, e, S):
    shape(c, circle(x, y, 120 * s), W_(e, "warna", YELLOW), w=9 * s + 1)
    text(c, str(e.get("teks", "1")), x, y + 52 * s, 150 * s)


def vs(c, x, y, s, e, S):
    shape(c, poly([(x - 20 * s, y - 120 * s), (x + 60 * s, y - 20 * s), (x + 10 * s, y - 10 * s), (x + 30 * s, y + 120 * s),
                   (x - 60 * s, y + 10 * s), (x - 10 * s, y), (x - 40 * s, y - 120 * s)]), YELLOW, w=7 * s + 1)
    E.outline_text(c, "VS", x, y + 30 * s, 90 * s, WHITE, sw=14 * s)


def panah(c, x, y, s, e, S):
    x2, y2 = e.get("ke", [x + 200, y])
    k = ease(S.k(S.t0, e.get("tempoh", 0.6)))
    mx, my = x + (x2 - x) * k, y + (y2 - y) * k
    pt = paint(W_(e, "warna", INK), stroke=10 * s)
    if e.get("putus", True):
        pt.setPathEffect(skia.DashPathEffect.Make([24, 16], -S.lt * 60))
    c.drawPath(poly([(x, y), (mx, my)], closed=False), pt)
    if k > 0.95:
        a = math.atan2(y2 - y, x2 - x)
        for d in (2.5, -2.5):
            line(c, [(x2, y2), (x2 - math.cos(a + d / 6) * 40 * s, y2 - math.sin(a + d / 6) * 40 * s)], 10 * s,
                 W_(e, "warna", INK))


def kira(c, x, y, s, e, S):
    k = ease(S.k(S.t0, e.get("tempoh", 1.0)))
    a, b = e.get("dari", 0), e.get("ke", 100)
    v = a + (b - a) * k
    d = e.get("perpuluhan", 0)
    txt = f"{v:.{d}f}" if d else str(int(round(v)))
    txt = e.get("awalan", "") + txt + e.get("akhiran", "")
    if e.get("bulat", True):
        shape(c, circle(x, y, 150 * s), W_(e, "warna", YELLOW), w=9 * s + 1)
    size = e.get("saiz", 110) * s
    f = skia.Font(TF_BLACK, size)
    while f.measureText(txt) > 260 * s and size > 30:
        size *= 0.9
        f = skia.Font(TF_BLACK, size)
    text(c, txt, x, y + size * 0.36, size)
    if e.get("bawah"):
        text(c, e["bawah"], x, y + 95 * s, 30 * s, TF_XB)


def bar(c, x, y, s, e, S):
    w = e.get("lebar", 700) * s
    k = ease(S.k(S.t0 + 0.2, e.get("tempoh", 1.0)))
    v = e.get("nilai", 0.5) * k
    shape(c, rrect(x - w / 2, y - 28 * s, w, 56 * s, 28 * s), WHITE, w=6 * s + 1)
    if v > 0:
        c.drawPath(rrect(x - w / 2 + 4, y - 24 * s, (w - 8) * v, 48 * s, 24 * s), paint(W_(e, "warna", LIME)))
    if e.get("teks"):
        text(c, e["teks"], x - w / 2, y - 48 * s, 36 * s, TF_XB, INK, "l")
    if e.get("kanan"):
        text(c, e["kanan"], x + w / 2, y - 48 * s, 36 * s, TF_BLACK, INK, "r")


def kad_label(c, x, y, s, e, S):
    hl = e.get("bulat", [])
    kc = ease(S.k(S.when(e.get("bulat_bila", 1.0)), 0.8)) if hl else 0
    E.label_card(c, x, y, e.get("baris", ["Aqua", "Parfum"]), highlight=tuple(hl), k_circle=kc,
                 title=e.get("tajuk", "INGREDIENTS"), rot=e.get("rot", 0))


def senarai(c, x, y, s, e, S):
    rows = e.get("baris", [])
    for i, r in enumerate(rows):
        t0 = S.when(r.get("bila", S.t0 + i * 0.5)) if isinstance(r, dict) else S.t0 + i * 0.5
        lab = r["teks"] if isinstance(r, dict) else r
        kk = back(S.k(t0, 0.35))
        if kk <= 0:
            continue
        yy = y + i * 110 * s
        c.save()
        c.translate(x, yy)
        c.scale(kk, kk)
        shape(c, rrect(-380 * s, -45 * s, 760 * s, 90 * s, 45 * s), WHITE, w=6 * s + 1)
        E.tick(c, -320 * s, 0, 32 * s) if not (isinstance(r, dict) and r.get("salah")) else E.cross(c, -320 * s, 0, 32 * s)
        text(c, lab, -270 * s, 14 * s, 38 * s, TF_XB, INK, "l")
        c.restore()


def botol(c, x, y, s, e, S):
    E.product(c, e.get("nama", "original"), x, y, e.get("tinggi", 500) * s, e.get("rot", 0))


def pil_el(c, x, y, s, e, S):
    pill(c, e.get("teks", ""), x, y, e.get("saiz", 40) * s, W_(e, "warna", LIME),
         WHITE if e.get("warna") in ("merah", "hitam", "biru_tua", "ungu") else INK)


def teks_el(c, x, y, s, e, S):
    if e.get("garis", True):
        E.outline_text(c, e.get("teks", ""), x, y, e.get("saiz", 80) * s, W_(e, "warna", WHITE), sw=e.get("saiz", 80) * s * 0.18)
    else:
        text(c, e.get("teks", ""), x, y, e.get("saiz", 80) * s, TF_BLACK, W_(e, "warna", INK))


def tin_lama(c, x, y, s, e, S):
    tin(c, x, y, s, e, S)


JENIS = {
    "bakteria": bakteria, "koloni": koloni, "bau": bau, "segar": segar, "bendera": bendera, "orang": orang,
    "orang_grid": orang_grid, "kristal": kristal, "rumah": rumah, "molekul": molekul, "garam": garam, "kulit": kulit,
    "jam": jam, "kalendar": kalendar, "pisau_cukur": pisau_cukur, "stiptik": stiptik, "luka": luka,
    "mikroskop": mikroskop, "doktor": doktor, "gelembung": gelembung, "tin": tin, "titis": titis, "badan": badan,
    "termometer": termometer, "dna": dna, "telinga": telinga, "sabun": sabun, "perisai": perisai, "baju": baju,
    "basikal": basikal, "telefon": telefon, "dokumen": dokumen, "cop": cop, "hati": hati, "muka": muka, "mata": mata,
    "topi_grad": topi_grad, "figura": figura, "minyak": minyak, "kelenjar": kelenjar, "bawang": bawang,
    "daging": daging, "periodik": periodik, "tolok": tolok, "dumbbell": dumbbell, "awan": awan, "pinggan": pinggan,
    "rantai": rantai, "henti": henti, "teka": teka, "amaran": amaran, "tanda": tanda, "simbol": simbol,
    "nombor": nombor, "vs": vs, "panah": panah, "kira": kira, "bar": bar, "kad_label": kad_label, "senarai": senarai,
    "botol": botol, "pil": pil_el, "teks": teks_el,
    "bunga": lambda c, x, y, s, e, S: E.flower(c, x, y, s, W_(e, "warna", PINK)),
    "kelalang": lambda c, x, y, s, e, S: E.flask(c, x, y, s, W_(e, "warna", PURPLE)),
    "kanta": lambda c, x, y, s, e, S: E.magnifier(c, x, y, s),
    "tin_berpusing": tin_lama,
}
NO_POP = {"koloni", "orang_grid", "panah", "senarai"}  # mengurus animasi masuk sendiri


def render_elemen(c, S, elems):
    for i, e in enumerate(elems):
        j = e["j"]
        if j == "cta":
            E.cta_botol(c, S, S.when(e.get("bila", 0.15)))
            continue
        if j == "butang":
            E.cta_button(c, S, S.when(e.get("bila", max(0.5, S.dur - 2.2))))
            continue
        t0 = S.when(e.get("bila", 0.15 + i * 0.25))
        t0 = min(t0, max(0.1, S.dur - 1.2))  # pastikan elemen kelihatan sekurang-kurangnya ~1.2s sebelum babak tamat
        x, y, s = e.get("x", 540), e.get("y", 850), e.get("s", 1.0)
        a = 1.0
        if "hingga" in e:
            a = 1 - ease(S.k(S.when(e["hingga"]) - 0.1, 0.35))
            if a <= 0:
                continue
        if a < 1:
            c.saveLayerAlpha(None, int(255 * a))
        S.t0 = t0
        yb = y + (bob(S.lt, e.get("goyang", 6), 2.2, i) if e.get("goyang", 6) else 0)
        if j in NO_POP:
            JENIS[j](c, x, yb, s, e, S)
        elif S.pop(t0, x, y, 0.4):
            c.save()
            if e.get("rot") and j not in ("pisau_cukur", "stiptik", "cop", "kad_label"):
                c.translate(x, yb)
                c.rotate(e["rot"])
                c.translate(-x, -yb)
            JENIS[j](c, x, yb, s, e, S)
            c.restore()
            if e.get("label"):
                pill(c, e["label"], x, yb + e.get("label_dy", 150) * s, e.get("label_saiz", 34),
                     W_(e, "label_warna", WHITE), WHITE if e.get("label_warna") in ("merah", "biru_tua", "ungu") else INK)
            if e.get("tanda"):
                (E.tick if e["tanda"] == "betul" else E.cross)(c, x + e.get("tanda_dx", 110) * s,
                                                               yb - e.get("tanda_dy", 100) * s, 44)
            S.done()
        if a < 1:
            c.restore()
