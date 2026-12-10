"""Enjin infografik siri GoSmell (gaya infografik rata 9:16, rujukan ../konsep/rujukan-explainer.md).

Setiap video ialah satu folder (cth. v01/) dengan:
  babak.json : tajuk, senarai_semak, babak[] {id, pil, teks[], suara, sebutan?, benih?}
  babak.py   : fungsi lukisan setiap babak  def nama(c, S)  (S = keadaan babak, lihat class Babak)

Guna:  python3 buat.py v01 --suara | --pratonton | --sheet | --akhir
"""
import importlib.util
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import skia

ROOT = Path(__file__).parent
W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/truetype/montserrat/"
TF_BLACK = skia.Typeface.MakeFromFile(FD + "Montserrat-Black.ttf")
TF_XB = skia.Typeface.MakeFromFile(FD + "Montserrat-ExtraBold.ttf")
TF_SB = skia.Typeface.MakeFromFile(FD + "Montserrat-SemiBold.ttf")

INK = (31, 45, 61)
LIME = (200, 240, 60)
RED = (242, 84, 91)
YELLOW = (255, 201, 60)
WHITE = (255, 255, 255)
SKIN = (245, 201, 166)
BLUE = (70, 140, 210)
BLUE_D = (43, 92, 138)
GREY = (205, 218, 228)
WATER = (90, 175, 240)
MINT = (215, 245, 235)
PINK = (245, 160, 190)
PURPLE = (160, 130, 220)
LW = 7

POPS = set()  # masa (saat, mutlak) setiap elemen 'pop' — untuk bunyi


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
    t = clamp(t)
    c1 = 1.9
    return 1 + (c1 + 1) * (t - 1) ** 3 + c1 * (t - 1) ** 2


def bob(t, amp=8, sp=2.2, ph=0.0):
    return amp * math.sin(t * sp + ph)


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
    p = poly(pts, closed=False)
    c.drawPath(p, paint(INK, stroke=width + 2 * LW))
    c.drawPath(p, paint(fill, stroke=width))


def text(c, s, x, y, size, tf=TF_BLACK, colr=INK, align="c", a=1.0):
    f = skia.Font(tf, size)
    w = f.measureText(s)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    c.drawString(s, x + dx, y, f, paint(colr, a))
    return w


def outline_text(c, s, x, y, size, fill=WHITE, tf=TF_BLACK, align="c", a=1.0, sw=14):
    f = skia.Font(tf, size)
    w = f.measureText(s)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    c.drawString(s, x + dx, y, f, paint(INK, a, stroke=sw))
    c.drawString(s, x + dx, y, f, paint(fill, a))
    return w


def pill(c, s, cx, cy, size=34, fill=LIME, tc=INK, pad=22, a=1.0, tf=TF_XB):
    f = skia.Font(tf, size)
    w = f.measureText(s) + pad * 2
    h = size * 1.55
    shape(c, rrect(cx - w / 2, cy - h / 2, w, h, h / 2), fill, w=5, a=a)
    c.drawString(s, cx - w / 2 + pad, cy + size * 0.36, f, paint(tc, a))
    return w


def star(c, x, y, sz, colr=WHITE, a=0.95):
    p = poly([(x, y - sz * 2), (x + sz * 0.5, y - sz * 0.5), (x + sz * 2, y), (x + sz * 0.5, y + sz * 0.5),
              (x, y + sz * 2), (x - sz * 0.5, y + sz * 0.5), (x - sz * 2, y), (x - sz * 0.5, y - sz * 0.5)])
    c.drawPath(p, paint(colr, a))


def tick(c, x, y, r=40, fill=LIME):
    shape(c, circle(x, y, r), fill, w=6)
    line(c, [(x - r * 0.5, y), (x - r * 0.12, y + r * 0.4), (x + r * 0.55, y - r * 0.4)], r * 0.22)


def cross(c, x, y, r=40, fill=RED):
    shape(c, circle(x, y, r), fill, w=6)
    for s in (1, -1):
        line(c, [(x - r * 0.4, y - s * r * 0.4), (x + r * 0.4, y + s * r * 0.4)], r * 0.22, WHITE)


# ------------------------------------------------------------------ ikon umum

def drop(c, x, y, s=1.0, fill=WATER):
    p = skia.Path()
    p.moveTo(x, y - 46 * s)
    p.cubicTo(x + 10 * s, y - 20 * s, x + 32 * s, y - 2 * s, x + 32 * s, y + 18 * s)
    p.cubicTo(x + 32 * s, y + 38 * s, x + 16 * s, y + 50 * s, x, y + 50 * s)
    p.cubicTo(x - 16 * s, y + 50 * s, x - 32 * s, y + 38 * s, x - 32 * s, y + 18 * s)
    p.cubicTo(x - 32 * s, y - 2 * s, x - 10 * s, y - 20 * s, x, y - 46 * s)
    shape(c, p, fill, w=5)
    c.drawPath(oval(x - 12 * s, y + 18 * s, 7 * s, 12 * s), paint(WHITE, 0.7))


def warn(c, x, y, s=1.0):
    shape(c, poly([(x, y - 90 * s), (x + 100 * s, y + 80 * s), (x - 100 * s, y + 80 * s)]), YELLOW, w=8)
    c.drawPath(rrect(x - 9 * s, y - 35 * s, 18 * s, 70 * s, 9 * s), paint(INK))
    c.drawCircle(x, y + 55 * s, 11 * s, paint(INK))


def face(c, x, y, r, mood="pedih"):
    shape(c, circle(x, y, r), SKIN)
    k = r / 100
    if mood == "pedih":
        for sx in (-1, 1):
            ex = x + sx * 35 * k
            line(c, [(ex - 16 * k * sx, y - 28 * k), (ex + 6 * k * sx, y - 16 * k), (ex - 16 * k * sx, y - 4 * k)], 6 * k + 2)
        line(c, [(x - 32 * k + i * 16 * k, y + 38 * k + (8 * k if i % 2 else -8 * k)) for i in range(5)], 6 * k + 2)
        for sx in (-1, 1):
            c.drawCircle(x + sx * 58 * k, y + 14 * k, 14 * k, paint(RED, 0.35))
    elif mood == "senyum":
        for sx in (-1, 1):
            c.drawCircle(x + sx * 34 * k, y - 18 * k, 9 * k, paint(INK))
        p = skia.Path()
        p.addArc(skia.Rect.MakeXYWH(x - 38 * k, y - 10 * k, 76 * k, 62 * k), 20, 140)
        c.drawPath(p, paint(INK, stroke=6 * k + 2))
    elif mood == "fikir":
        for sx in (-1, 1):
            c.drawCircle(x + sx * 34 * k, y - 18 * k, 9 * k, paint(INK))
        line(c, [(x - 20 * k, y + 34 * k), (x + 26 * k, y + 26 * k)], 6 * k + 2)
        line(c, [(x - 52 * k, y - 48 * k), (x - 20 * k, y - 58 * k)], 5 * k + 2)
    else:
        for sx in (-1, 1):
            c.drawCircle(x + sx * 34 * k, y - 18 * k, 9 * k, paint(INK))
        line(c, [(x - 26 * k, y + 32 * k), (x + 26 * k, y + 32 * k)], 6 * k + 2)


def magnifier(c, x, y, s=1.0):
    limb(c, [(x + 60 * s, y + 60 * s), (x + 130 * s, y + 130 * s)], 26 * s, BLUE_D)
    c.drawCircle(x, y, 85 * s, paint((210, 235, 255), 0.55))
    c.drawPath(circle(x, y, 85 * s), paint(INK, stroke=14 * s))
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(x - 60 * s, y - 60 * s, 120 * s, 120 * s), 200, 60)
    c.drawPath(p, paint(WHITE, 0.9, stroke=8 * s))


def stick(c, x, y, s=1.0, fill=BLUE):
    shape(c, rrect(x - 55 * s, y - 70 * s, 110 * s, 200 * s, 18 * s), fill)
    shape(c, rrect(x - 55 * s, y - 150 * s, 110 * s, 90 * s, 18 * s), WHITE)
    c.drawPath(rrect(x - 35 * s, y - 20 * s, 70 * s, 90 * s, 10 * s), paint(WHITE, 0.85))


def rollon(c, x, y, s=1.0, fill=MINT):
    p = skia.Path()
    p.moveTo(x - 50 * s, y + 130 * s)
    p.lineTo(x - 50 * s, y - 40 * s)
    p.cubicTo(x - 50 * s, y - 80 * s, x + 50 * s, y - 80 * s, x + 50 * s, y - 40 * s)
    p.lineTo(x + 50 * s, y + 130 * s)
    p.close()
    shape(c, p, fill)
    shape(c, circle(x, y - 92 * s, 34 * s), GREY)
    c.drawPath(rrect(x - 32 * s, y, 64 * s, 80 * s, 8 * s), paint(LIME, 0.9))


def aerosol(c, x, y, s=1.0, fill=RED):
    shape(c, rrect(x - 50 * s, y - 100 * s, 100 * s, 230 * s, 22 * s), fill)
    shape(c, rrect(x - 40 * s, y - 135 * s, 80 * s, 45 * s, 10 * s), GREY)
    shape(c, rrect(x - 12 * s, y - 160 * s, 30 * s, 28 * s, 6 * s), WHITE, w=5)
    c.drawPath(rrect(x - 30 * s, y - 40 * s, 60 * s, 110 * s, 8 * s), paint(WHITE, 0.85))


def flower(c, x, y, s=1.0, fill=PINK):
    for i in range(6):
        a = i * math.pi / 3
        shape(c, circle(x + math.cos(a) * 34 * s, y + math.sin(a) * 34 * s, 26 * s), fill, w=5)
    shape(c, circle(x, y, 24 * s), YELLOW, w=5)


def flask(c, x, y, s=1.0, fill=PURPLE):
    p = poly([(x - 22 * s, y - 80 * s), (x + 22 * s, y - 80 * s), (x + 22 * s, y - 30 * s), (x + 70 * s, y + 60 * s),
              (x - 70 * s, y + 60 * s), (x - 22 * s, y - 30 * s)])
    shape(c, p, WHITE)
    c.save()
    c.clipPath(p)
    c.drawRect(skia.Rect.MakeLTRB(x - 80 * s, y + 5 * s, x + 80 * s, y + 70 * s), paint(fill))
    c.restore()
    shape(c, p, None)
    line(c, [(x - 32 * s, y - 80 * s), (x + 32 * s, y - 80 * s)], 8 * s + 2)
    for i, (dx, dy) in enumerate(((-20, 30), (14, 44), (30, 20))):
        c.drawCircle(x + dx * s, y + dy * s, 7 * s, paint(WHITE, 0.8))


def label_card(c, cx, cy, rows, w=620, h=None, highlight=(), k_circle=1.0, title="INGREDIENTS", rot=0.0):
    """Kad label bahan; 'highlight' = indeks baris yang dibulatkan merah (dilukis ikut k_circle)."""
    h = h or 170 + len(rows) * 92
    c.save()
    c.translate(cx, cy)
    c.rotate(rot)
    shape(c, rrect(-w / 2, -h / 2, w, h, 36), WHITE)
    text(c, title, 0, -h / 2 + 80, 42)
    line(c, [(-w / 2 + 50, -h / 2 + 112), (w / 2 - 50, -h / 2 + 112)], 5)
    for i, r in enumerate(rows):
        y = -h / 2 + 190 + i * 92
        wd = text(c, r, -w / 2 + 70, y, 46, TF_SB, INK, "l")
        if i in highlight and k_circle > 0:
            p = oval(-w / 2 + 70 + wd / 2, y - 15, wd / 2 + 34, 46)
            pt = paint(RED, stroke=10)
            if k_circle < 1:
                pt.setPathEffect(skia.TrimPathEffect.Make(0, k_circle))
            c.drawPath(p, pt)
    c.restore()


# ------------------------------------------------------------------ botol GoSmell (potongan gambar sebenar)
BOTOL = {n: skia.Image.open(str(ROOT / "aset" / f"botol_{n}.png"))
         for n in ("original", "buzz-berry", "moon-melon", "lust-lime", "king-kiwi", "original-30ml")}
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def product(c, name, cx, bottom, height, rot=0.0, shadow=True):
    img = BOTOL[name]
    w = img.width() * height / img.height()
    if shadow:
        c.drawPath(oval(cx, bottom, w * 0.55, w * 0.12), paint(INK, 0.22, glow=8))
    c.save()
    c.translate(cx, bottom)
    c.rotate(rot)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-w / 2, -height, w, height), SAMPLING)
    c.restore()


# ------------------------------------------------------------------ keadaan babak

class Babak:
    """Keadaan satu babak semasa render.

    S.lt   : saat sejak babak bermula      S.dur : tempoh babak
    S.t    : saat mutlak                   S.w('perkataan') : masa (relatif) perkataan itu disebut
    S.pop(t0, x, y) : mula transformasi 'pop' pada masa relatif t0 (pulang False jika belum muncul)
    """

    def __init__(self, c, t, start, dur, kata):
        self.c, self.t, self.start, self.dur = c, t, start, dur
        self.lt = t - start
        self.kata = kata
        self.t0 = 0.0

    def w(self, prefix, nth=0, default=None):
        prefix = prefix.lower()
        hits = [k["mula"] - self.start for k in self.kata if k["k"].lower().strip(".,?!:;\"'()").startswith(prefix)]
        if hits:
            return hits[min(nth, len(hits) - 1)]
        return default if default is not None else self.dur * 0.5

    def when(self, v):
        """'bila' boleh jadi saat (nombor) atau awalan perkataan (str, pilihan '+0.3' / '-0.2' di hujung)."""
        if isinstance(v, (int, float)):
            return float(v)
        off = 0.0
        for sep in ("+", "-"):
            if sep in v[1:]:
                i = v.rindex(sep)
                try:
                    off = float(v[i:])
                    v = v[:i]
                except ValueError:
                    pass
                break
        if v == "akhir":
            return self.dur + off
        return self.w(v) + off

    def k(self, t0, dur=0.4):
        return prog(self.lt, t0, t0 + dur)

    def pop(self, t0, x, y, dur=0.4):
        POPS.add(round(self.start + t0, 2))
        kk = prog(self.lt, t0, t0 + dur)
        if kk <= 0:
            return False
        s = back(kk)
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(s, s)
        self.c.translate(-x, -y)
        return True

    def done(self):
        self.c.restore()


# ------------------------------------------------------------------ babak CTA umum

def cta_botol(c, S, t0=0.15):
    side = (("buzz-berry", 150, 1110, 470, -7, -1, t0 + 0.55), ("king-kiwi", 930, 1110, 470, 7, 1, t0 + 0.55),
            ("moon-melon", 300, 1150, 540, -4, -1, t0 + 0.85), ("lust-lime", 780, 1150, 540, 4, 1, t0 + 0.85))
    for name, x, btm, hgt, rot, d, tt in side:
        POPS.add(round(S.start + tt, 2))
        k = ease(S.k(tt, 0.45))
        if k > 0:
            c.saveLayerAlpha(None, int(255 * k))
            product(c, name, x + d * 260 * (1 - k), btm + bob(S.lt, 5, 2, x), hgt, rot)
            c.restore()
    if S.pop(t0, 540, 1000, 0.5):
        c.drawCircle(540, 850, 330, paint(WHITE, 0.45, glow=60))
        product(c, "original", 540, 1210 + bob(S.lt, 6), 720)
        S.done()
    if S.pop(t0 + 1.15, 905, 1180, 0.4):
        product(c, "original-30ml", 905, 1240, 330, 3)
        pill(c, "30 ML", 905, 1265, 26, WHITE)
        S.done()
    if S.lt > t0 + 0.3:
        for i in range(6):
            a = S.lt * 1.4 + i * 1.05
            star(c, 540 + math.cos(a) * 300, 820 + math.sin(a * 1.3) * 300, 10 + 7 * math.sin(S.lt * 4 + i))


def cta_button(c, S, t0):
    k = back(S.k(t0, 0.4))
    if k <= 0:
        return
    POPS.add(round(S.start + t0, 2))
    y = 1700 + 10 * math.sin(S.t * 6)
    c.save()
    c.translate(W / 2, y)
    c.scale(k, k)
    pill(c, "KLIK LINK DI BAWAH", 0, 0, 44, YELLOW)
    c.restore()
    ay = 1800 + 14 * abs(math.sin(S.t * 5))
    shape(c, poly([(W / 2 - 40, ay - 20), (W / 2 + 40, ay - 20), (W / 2, ay + 30)]), WHITE, w=6, a=k)
    if S.lt > t0 + 1.5:
        text(c, "Follow untuk tips seterusnya", W / 2, 1890, 34, TF_XB, WHITE, a=S.k(t0 + 1.5, 0.5))


# ------------------------------------------------------------------ video

BG = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col((118, 190, 236)), col((178, 220, 246))]))


class Video:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        self.build = self.dir / "build"
        self.data = json.loads((self.dir / "babak.json").read_text())
        self.mod = None
        if (self.dir / "babak.py").exists():
            spec = importlib.util.spec_from_file_location(f"babak_{self.dir.name}", self.dir / "babak.py")
            self.mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.mod)
        self.babak = self.data["babak"]
        masa = self.build / "masa.json"
        if masa.exists():
            m = json.loads(masa.read_text())
            self.starts = [0.0] + [max(0.0, x["mula"] - 0.15) for x in m["babak"][1:]]
            self.total = m["jumlah"]
            self.kata = [x["kata"] for x in m["babak"]]
        else:  # anggaran sebelum suara dijana: 2.6 perkataan/saat
            self.starts, t = [], 0.0
            for b in self.babak:
                self.starts.append(t)
                t += len(b["suara"].split()) / 2.6 + 0.4
            self.total = t + 1.5
            self.kata = [[] for _ in self.babak]
        self.ends = self.starts[1:] + [self.total]

    # --- lapisan tetap
    def checklist(self, c, t):
        items = self.data["senarai_semak"]
        f = skia.Font(TF_XB, 24)
        gap, y = 10, 120
        widths = [max(f.measureText(s), f.measureText("???")) + 52 for s in items]
        x = W / 2 - (sum(widths) + gap * (len(items) - 1)) / 2
        for i, (s, w) in enumerate(zip(items, widths)):
            start = self.starts[min(i + 1, len(self.starts) - 1)]
            done = t >= start
            k = back(prog(t, start, start + 0.35))
            c.save()
            c.translate(x + w / 2, y)
            sc = 1 + 0.25 * math.sin(k * math.pi) if done and k < 1 else 1
            c.scale(sc, sc)
            shape(c, rrect(-w / 2, -24, w, 48, 24), LIME if done else (120, 160, 190), w=4)
            c.drawString(s if done else "???", -w / 2 + 16, 8, f, paint(INK if done else WHITE))
            if done:
                shape(c, circle(w / 2 - 14, -20, 13), WHITE, w=3)
                line(c, [(w / 2 - 20, -20), (w / 2 - 15, -15), (w / 2 - 8, -25)], 4)
            c.restore()
            x += w + gap

    def headline(self, c, b, lt):
        lines = b["teks"]
        y = 1450 - (len(lines) - 1) * 60
        n = 0
        for ln in lines:
            parts = [(seg.strip(), i % 2 == 1) for i, seg in enumerate(ln.split("*")) if seg.strip()]
            size = 82
            f = skia.Font(TF_BLACK, size)
            sp = 24
            total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
            if total > 960:
                size = 82 * 960 / total
                f = skia.Font(TF_BLACK, size)
                total = sum(f.measureText(p) for p, _ in parts) + sp * (len(parts) - 1)
            x = W / 2 - total / 2
            for p, k in parts:
                wd = f.measureText(p)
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
            text(c, b["kecil"], W / 2, y - 20, 40, TF_XB, WHITE, a=prog(lt, 1.0, 1.4))

    def wipe(self, c, t):
        for s in self.starts[1:]:
            u = (t - (s - 0.22)) / 0.44
            if 0 <= u <= 1:
                x = -700 + u * (W + 1400)
                c.drawPath(poly([(x - 500, 0), (x + 300, 0), (x - 100, H), (x - 900, H)]), paint(LIME))
                c.drawPath(poly([(x + 300, 0), (x + 340, 0), (x - 60, H), (x - 100, H)]), paint(INK))

    def render(self, t, scale=1.0, buf=None):
        w, h = int(W * scale), int(H * scale)
        if buf is None:
            buf = np.zeros((h, w, 4), np.uint8)
        c = skia.Surface(buf).getCanvas()
        c.scale(scale, scale)
        c.drawRect(skia.Rect.MakeWH(W, H), BG)
        for i, (cx, cy, r) in enumerate(((140, 330, 60), (930, 420, 50), (820, 1600, 70))):
            c.drawCircle(cx + 20 * math.sin(t * 0.3 + i), cy, r, paint(WHITE, 0.25))
        k = max(i for i, s in enumerate(self.starts) if s <= t)
        b = self.babak[k]
        S = Babak(c, t, self.starts[k], self.ends[k] - self.starts[k], self.kata[k])
        if S.lt > 0.05:
            pill(c, b["pil"], W / 2, 300, 36, WHITE)
        c.save()
        if self.mod is not None and hasattr(self.mod, b["id"]):
            getattr(self.mod, b["id"])(c, S)
        else:
            import ikon
            ikon.render_elemen(c, S, b.get("elemen", []))
        c.restore()
        self.headline(c, b, S.lt)
        self.checklist(c, t)
        self.wipe(c, t)
        return buf

    def collect_pops(self):
        POPS.clear()
        for i in range(int(self.total * 10)):
            self.render(i / 10, 0.05)
        for s in self.starts[1:]:
            POPS.discard(round(s, 2))
        return sorted(POPS)

    def encode(self, path, scale, audio=None, crf="23"):
        w, h = int(W * scale), int(H * scale)
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"]
        if audio:
            cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        buf = np.zeros((h, w, 4), np.uint8)
        for i in range(int(self.total * FPS)):
            proc.stdin.write(self.render(i / FPS, scale, buf).tobytes())
        proc.stdin.close()
        proc.wait()


# ------------------------------------------------------------------ suara & audio

_SKOR = {}  # cache transkripsi: laluan cubaan -> teks didengar (disimpan dalam build/skor.json)


def fuzzy_score(sl, whisper, path, teks):
    """Ralat perkataan berbanding teks paparan; perkataan yang hampir sama bunyi (>=75%) dikira betul."""
    import difflib
    key = str(path)
    if key in _SKOR:
        heard = _SKOR[key]
    else:
        _, heard = sl.score(whisper, path, teks)
        _SKOR[key] = heard
    want = sl.norm_words(teks)
    got = []
    for h in heard.split():
        best = max(want, key=lambda w_: difflib.SequenceMatcher(a=w_, b=h).ratio()) if want else h
        got.append(best if difflib.SequenceMatcher(a=best, b=h).ratio() >= 0.75 else h)
    sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
    return 1 - sum(b.size for b in sm.get_matching_blocks()) / max(1, len(want), len(got)), heard


# Perkataan penting: cubaan hanya diterima jika perkataan ini benar-benar kedengaran (disemak dengan Whisper).
# kunci = awalan dalam teks paparan (huruf kecil); nilai = bentuk yang diterima selepas dinormalkan (tanpa ruang).
WAJIB = {
    "gosmell": ["gosmell", "gosmel"],
    "kanser": ["kanser", "cancer"],
    "propylene": ["propyleneglycol", "propilenaglikol", "propileneglikol", "propilinglaikol", "propyleneglikol"],
    "deodoran": ["deodoran", "deodorant", "diodoran"],
    "antiperspiran": ["antiperspiran", "antiperspirant"],
    "0.00052": ["000052", "00052", "limadua"],
}
CUBAAN_WAJIB = 6


def ayat(teks):
    """Pecah kepada ayat pada . ? ! yang diikuti ruang/hujung (bukan titik perpuluhan seperti 0.00052% atau 57.3%)."""
    import re
    return [p.strip() for p in re.split(r"(?<=[.?!])\s+", teks.strip()) if p.strip()]


def dengar_ada(heard, forms):
    import difflib
    import re
    h = re.sub(r"[^a-z0-9]", "", heard.lower())
    for f in forms:
        if f in h:
            return True
        for i in range(0, max(1, len(h) - len(f) + 1)):
            if difflib.SequenceMatcher(a=f, b=h[i:i + len(f)]).ratio() >= (0.80 if len(f) >= 10 else 0.86):
                return True
    return False


def gen_suara(v):
    """Suara latar lelaki BM Malaysia (Malaysian-TTS 'husein') bagi setiap babak."""
    sys.path.insert(0, str(ROOT.parent / "bersedia"))
    import suara_lelaki as sl
    from faster_whisper import WhisperModel

    sl.CACHE = v.build / "tts_lelaki"
    sl.CUBAAN, sl.LAJU, sl.PIC = 5, 1.0, 0.97
    v.build.mkdir(exist_ok=True)
    sl.CACHE.mkdir(parents=True, exist_ok=True)
    whisper = WhisperModel("small", device="cpu", compute_type="int8")
    skor_f = v.build / "skor.json"
    if skor_f.exists():
        _SKOR.update(json.loads(skor_f.read_text()))
    pot = [np.zeros(int(0.35 * sl.SR), np.float32)]
    t = 0.35
    out = []
    for b in v.babak:
        teks, sebut = b["suara"], b.get("sebutan", b["suara"])
        kata_masa, bahagian, off = [], [], 0.0
        ayat_t, ayat_s = ayat(teks), ayat(sebut)
        if len(ayat_t) != len(ayat_s):
            raise ValueError(f"{v.dir.name}/{b['id']}: bilangan ayat 'suara' ({len(ayat_t)}) != 'sebutan' ({len(ayat_s)})")
        for s_teks, s_sebut in zip(ayat_t, ayat_s):
            req = [k for k in WAJIB if k in s_teks.lower()]
            n_try = CUBAAN_WAJIB if req else sl.CUBAAN
            seeds = [b["benih"][s_sebut]] if s_sebut in b.get("benih", {}) else range(1, n_try + 1)
            best = None
            for seed in seeds:
                p = sl.synth(s_sebut, seed)
                err, heard = fuzzy_score(sl, whisper, p, s_teks)
                skor_f.write_text(json.dumps(_SKOR, ensure_ascii=False))
                miss = sum(not dengar_ada(heard, WAJIB[k]) for k in req)
                if best is None or (miss, err) < (best[4], best[0]):
                    best = (err, p, heard, seed, miss)
                if miss == 0 and err <= (0.18 if req else 0.12):  # cukup baik - jimat masa CPU
                    break
            nota = f" WAJIB-TERLEPAS:{best[4]}" if best[4] else ""
            print(f"  ralat {best[0]:.2f} benih {best[3]:2d}{nota}  {s_sebut}  [{best[2]}]", flush=True)
            wav = sl.CACHE / (best[1].stem + "_p.wav")
            sl.polish(best[1], wav)
            a = sl.suara.baca_wav(wav)
            for kk, (s0, e0) in zip(s_teks.split(), sl.suara.masa_perkataan(whisper, a, s_teks.split())):
                kata_masa.append({"k": kk, "mula": round(t + off + s0, 3), "tamat": round(t + off + e0, 3)})
            bahagian += [a, np.zeros(int(0.22 * sl.SR), np.float32)]
            off += len(a) / sl.SR + 0.22
        a = np.concatenate(bahagian[:-1])
        out.append({"id": b["id"], "mula": round(t, 3), "tamat": round(t + len(a) / sl.SR, 3), "kata": kata_masa})
        print(f"{b['id']:10s} {t:5.2f}s +{len(a) / sl.SR:.2f}s", flush=True)
        pot += [a, np.zeros(int(0.35 * sl.SR), np.float32)]
        t += len(a) / sl.SR + 0.35
    pot.append(np.zeros(int(2.2 * sl.SR), np.float32))  # ruang untuk butang CTA
    vv = np.concatenate(pot)
    sl.suara.tulis_wav(v.build / "narasi.wav", vv * (0.9 / max(1e-6, np.abs(vv).max())))
    (v.build / "masa.json").write_text(json.dumps({"jumlah": round(len(vv) / sl.SR, 3), "babak": out}, ensure_ascii=False, indent=1))
    print(f"Jumlah {len(vv) / sl.SR:.2f}s")


def gen_audio(v, pops):
    sys.path.insert(0, str(ROOT.parent / "karung-beras"))
    from muzik import SR, add, hz, pad, pluck, reverb, write_wav
    rng = np.random.default_rng(3)
    beat = 60 / 112
    bar = 4 * beat
    kord = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    n = int(v.total * SR)
    mus = np.zeros(n + SR * 3, np.float32)

    def kick():
        t = np.arange(int(0.3 * SR)) / SR
        return (np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 35)) / SR) * np.exp(-t * 12)).astype(np.float32)

    def blip(f0):
        t = np.arange(int(0.09 * SR)) / SR
        return (np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * np.exp(-t * 40))) / SR) * np.exp(-t * 35)).astype(np.float32)

    def whoosh(d=0.45):
        m = int(d * SR)
        spec = np.fft.rfft(rng.standard_normal(m))
        fr = np.fft.rfftfreq(m, 1 / SR)
        spec[(fr < 400) | (fr > 6000)] = 0
        x = np.fft.irfft(spec, m).astype(np.float32)
        return x / np.abs(x).max() * np.sin(np.linspace(0, np.pi, m)) ** 2

    for b in range(int(v.total / bar) + 2):
        t0, ch = b * bar, kord[b % 4]
        for m in ch:
            add(mus, 0.10 * pad(hz(m - 12), bar + 1), t0)
        for i in range(8):
            add(mus, 0.10 * pluck(hz(ch[[0, 1, 2, 1, 0, 2, 1, 2][i]] + 12), 0.6), t0 + i * beat / 2)
        for k in range(4):
            add(mus, 0.22 * kick(), t0 + k * beat)
    mus = reverb(mus, 1.5, 0.25)[:n]
    tt = np.arange(n) / SR
    mus *= np.clip(tt / 0.5, 0, 1) * np.clip((v.total - tt) / 1.5, 0, 1)
    mus *= 0.25 / (np.abs(mus).max() + 1e-6)
    sfx = np.zeros(n + SR, np.float32)
    for s in v.starts[1:]:
        add(sfx, 0.25 * whoosh(), s - 0.25)
    for i, p in enumerate(pops):
        add(sfx, 0.16 * blip(700 + 150 * (i % 4)), p + 0.05)
    mix = mus + sfx[:n]
    nar = v.build / "narasi.wav"
    if nar.exists():
        with wave.open(str(nar)) as wf:
            vo = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
        voice = np.zeros(n, np.float32)
        voice[: min(n, len(vo))] = vo[:n]
        def purata(x, k):  # purata bergerak O(N) (np.convolve terlalu perlahan untuk tetingkap besar)
            c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.zeros(k)]))
            return ((c[k:k + len(x)] - c[:len(x)]) / k).astype(np.float32)

        rms = np.sqrt(np.maximum(purata(voice ** 2, SR // 20), 0))
        talk = purata(np.clip(rms / 0.04, 0, 1), SR // 4)
        mus *= 1 - 0.55 * np.clip(talk, 0, 1)
        mix = 0.8 * mus + 0.8 * sfx[:n] + voice
    write_wav(v.build / "audio.wav", mix * (0.9 / max(1e-6, np.abs(mix).max())))
