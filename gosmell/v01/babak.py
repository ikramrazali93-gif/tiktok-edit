"""Babak video 01: Apa ada dalam deodoran?"""
import math

import skia

from enjin import (BLUE, BLUE_D, GREY, INK, LIME, MINT, PINK, PURPLE, RED, SKIN, TF_BLACK, TF_XB, WHITE, YELLOW,
                   back, bob, circle, cta_botol, cta_button, ease, face, flask, flower, label_card, limb, line,
                   magnifier, oval, paint, pill, poly, rollon, rrect, shape, star, stick, text, aerosol)


def can(c, x, y, s, turn):
    """Tin deodoran yang berpusing: turn 0 = depan, 1 = belakang (label bahan)."""
    sx = abs(math.cos(math.pi * turn))
    back_side = turn > 0.5
    c.save()
    c.translate(x, y)
    c.scale(max(0.04, sx) * s, s)
    shape(c, rrect(-110, -250, 220, 500, 44), RED, w=7 / max(0.2, sx))
    shape(c, rrect(-88, -320, 176, 84, 18), GREY, w=7 / max(0.2, sx))
    shape(c, rrect(-24, -370, 56, 52, 10), WHITE, w=6 / max(0.2, sx))
    shape(c, rrect(-86, -150, 172, 300, 18), WHITE, w=6 / max(0.2, sx))
    if not back_side:
        text(c, "DEO", 0, -40, 66)
        text(c, "SPRAY", 0, 20, 34, TF_XB, BLUE_D)
        c.drawPath(rrect(-50, 60, 100, 14, 7), paint(RED, 0.8))
    else:
        text(c, "INGREDIENTS", 0, -112, 19, TF_XB)
        for i in range(9):
            wd = [140, 110, 130, 90, 140, 100, 120, 80, 110][i]
            c.drawPath(rrect(-70, -90 + i * 25, wd, 11, 5), paint(GREY))
    c.restore()


def hook(c, S):
    if S.pop(0.05, 540, 440, 0.4):
        pill(c, "Assalamualaikum", 540, 440, 40, LIME)
        S.done()
    t_turn = S.w("lihat", default=S.dur * 0.6) - 0.1
    turn = ease(S.k(t_turn, 0.7))
    if S.pop(0.35, 480, 900, 0.5):
        can(c, 470, 960 + bob(S.lt, 6), 1.0, turn)
        S.done()
    if S.pop(S.w("terfikir", default=1.5) - 0.1, 840, 620, 0.45):
        y = 620 + bob(S.lt, 14, 3)
        f = skia.Font(TF_BLACK, 260)
        c.drawString("?", 840 - f.measureText("?") / 2 + 8, y + 100, f, paint(INK))
        c.drawString("?", 840 - f.measureText("?") / 2, y + 92, f, paint(RED))
        S.done()
    if turn >= 1:
        k = ease(S.k(t_turn + 0.7, 0.6))
        magnifier(c, 640 - 120 * k, 1180 - 260 * k + bob(S.lt, 6, 2.5), 1.0)


def kajian(c, S):
    # rak farmasi
    if S.pop(0.05, 540, 820, 0.4):
        shape(c, rrect(150, 520, 780, 640, 30), (250, 246, 238))
        for y in (680, 840, 1000):
            line(c, [(150, y), (930, y)], 8)
        shape(c, rrect(330, 440, 420, 110, 26), (60, 170, 110))
        c.drawPath(rrect(372, 470, 52, 52, 6), paint(WHITE))
        c.drawPath(rrect(386, 456, 24, 80, 6), paint(WHITE))
        c.drawPath(rrect(358, 484, 80, 24, 6), paint(WHITE))
        text(c, "FARMASI", 590, 512, 44, TF_BLACK, WHITE)
        S.done()
    cols = (RED, BLUE, (255, 170, 60), PURPLE, (60, 170, 110), PINK)
    n = 0
    for row, ybase in enumerate((670, 830, 990, 1150)):
        for i in range(7):
            x = 215 + i * 108
            t0 = 0.3 + n * 0.045
            n += 1
            kk = back(S.k(t0, 0.3))
            if kk <= 0:
                continue
            c.save()
            c.translate(x, ybase)
            c.scale(kk, kk)
            kind = (i + row) % 3
            colr = cols[(i * 2 + row) % len(cols)]
            if kind == 0:
                aerosol(c, 0, -52, 0.4, colr)
            elif kind == 1:
                stick(c, 0, -52, 0.38, colr)
            else:
                rollon(c, 0, -52, 0.38, colr)
            c.restore()
    # lencana kaunter 0 -> 107
    t107 = S.w("107", default=S.dur * 0.7)
    if S.pop(t107 - 0.9, 870, 500, 0.4):
        shape(c, circle(870, 500, 110), YELLOW, w=8)
        val = int(round(107 * ease(S.k(t107 - 0.9, 1.1))))
        text(c, str(val), 870, 525, 82)
        text(c, "JENIS", 870, 575, 26, TF_XB)
        S.done()
    # bendera AS kecil
    if S.pop(S.w("amerika", default=1.0), 230, 470, 0.4):
        shape(c, rrect(170, 430, 130, 84, 8), WHITE, w=5)
        for i in range(4):
            c.drawRect(skia.Rect.MakeXYWH(172, 434 + i * 21, 126, 10), paint(RED))
        c.drawRect(skia.Rect.MakeXYWH(172, 432, 56, 42), paint(BLUE_D))
        S.done()


def stat_card(c, S, y, icon, num, label, t_pop, t_fill):
    if not S.pop(t_pop, 540, y + 140, 0.45):
        return
    shape(c, rrect(110, y, 860, 280, 36), WHITE)
    icon(c, 250, y + 140, 1.15)
    k = ease(S.k(t_fill, 1.0))
    val = int(round(num * k))
    w = text(c, str(val), 380, y + 150, 120, TF_BLACK, INK, "l")
    text(c, "/ 107", 390 + w, y + 150, 44, TF_XB, BLUE_D, "l")
    text(c, label, 380, y + 215, 34, TF_XB, INK, "l")
    shape(c, rrect(380, y + 236, 540, 26, 13), (225, 233, 240), w=4)
    if k > 0:
        c.drawPath(rrect(382, y + 238, 536 * num / 107 * k, 22, 11), paint(LIME))
    S.done()


def dapatan(c, S):
    t97 = S.w("97", default=1.0)
    t51 = S.w("51", default=S.dur * 0.6)
    stat_card(c, S, 470, flower, 97, "MENGANDUNGI WANGIAN", 0.1, t97 - 0.2)
    stat_card(c, S, 820, flask, 51, "PROPYLENE GLYCOL", t51 - 0.4, t51 - 0.2)


def person(c):
    shape(c, rrect(330, 820, 420, 420, 90), BLUE)
    limb(c, [(690, 870), (770, 720), (760, 540)], 92, SKIN)
    shape(c, circle(760, 515, 52), SKIN)
    limb(c, [(390, 880), (330, 1060)], 92, SKIN)
    face(c, 520, 690, 120, "pedih")
    hair = skia.Path()
    hair.addArc(skia.Rect.MakeXYWH(400, 570, 240, 200), 180, 180)
    hair.close()
    c.drawPath(hair, paint(INK))


def kesan(c, S):
    if S.pop(0.1, 540, 900, 0.45):
        person(c)
        S.done()
    ta = S.w("alahan", default=S.dur * 0.6)
    glow = ease(S.k(ta - 0.3, 0.6))
    if glow > 0:
        pk = 0.5 + 0.5 * math.sin(S.lt * 8)
        c.drawCircle(700, 885, (70 + 12 * pk) * glow, paint(RED, 0.4 + 0.2 * pk, glow=18))
        for dx, dy, r in ((-20, -10, 10), (15, -30, 8), (30, 10, 11), (-5, 25, 9), (40, -12, 7)):
            c.drawCircle(700 + dx, 885 + dy, r * glow, paint(RED))
    for i, (icon, x, y) in enumerate(((flower, 190, 600), (flask, 920, 760))):
        if S.pop(0.35 + i * 0.25, x, y, 0.4):
            shape(c, circle(x, y, 95), WHITE)
            icon(c, x, y + (10 if icon is flask else 0), 0.95)
            S.done()
        k = ease(S.k(0.9 + i * 0.25, 0.5))
        if k > 0:
            sx, sy = (x + 70, y + 70) if i == 0 else (x - 60, y + 80)
            ex, ey = 650, 860
            mx, my = sx + (ex - sx) * k, sy + (ey - sy) * k
            pt = paint(INK, stroke=8)
            pt.setPathEffect(skia.DashPathEffect.Make([22, 16], -S.lt * 60))
            c.drawPath(poly([(sx, sy), (mx, my)], closed=False), pt)
    if S.pop(ta, 760, 1110, 0.4):
        pill(c, "ALAHAN KULIT", 760, 1110, 38, RED, WHITE)
        S.done()


def tips(c, S):
    tm = S.w("merah", default=S.dur * 0.45)
    fade = ease(S.k(tm - 0.4, 0.35))
    if fade < 1:
        c.saveLayerAlpha(None, int(255 * (1 - fade)))
        for i, mood in enumerate(("senyum", "biasa", "pedih")):
            x = 250 + i * 290
            if S.pop(0.15 + i * 0.25, x, 820, 0.4):
                face(c, x, 820 + bob(S.lt, 5, 2, i), 110, mood)
                tick(c, x + 85, 720, 30) if mood != "pedih" else cross(c, x + 85, 720, 30)
                S.done()
        c.restore()
    if S.lt > tm - 0.4:
        if S.pop(tm - 0.4, 540, 900, 0.45):
            kc = ease(S.k(S.w("semak", default=S.dur * 0.7), 0.8))
            label_card(c, 540, 900, ["Aqua", "Alcohol Denat.", "Parfum", "Propylene Glycol", "Aloe Vera"],
                       highlight=(2, 3), k_circle=kc)
            S.done()
        if S.pop(tm, 300, 440, 0.35):
            pill(c, "MERAH?", 300, 440, 36, RED, WHITE)
            S.done()
        if S.pop(S.w("gatal", default=tm + 0.5), 780, 440, 0.35):
            pill(c, "GATAL?", 780, 440, 36, YELLOW)
            S.done()
        k = ease(S.k(S.w("semak", default=S.dur * 0.7) - 0.3, 1.2))
        if k > 0:
            magnifier(c, 930 - 70 * k, 1250 - 290 * k + bob(S.lt, 5, 2.4), 0.8)


def cta(c, S):
    cta_botol(c, S, 0.15)
    cta_button(c, S, S.w("silakan", default=S.dur - 2.2) - 0.2)


from enjin import cross, tick  # noqa: E402  (digunakan dalam tips)
