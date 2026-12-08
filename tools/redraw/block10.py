"""Блок 10: ОГЭ №14–15 — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)): расположение, пропорции и подписи как в
оригинале; стыки ровные, стрелки кончаются точно в точке. Результат — tools/redraw/preview/ (имена как в images/).
Чистые векторные схемы в палитре ФИПИ (тёмно-синий + голубой) оставлены как есть.
Проверка наложением: REDRAW_EXACT=1.
"""
import math
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import Arc, Ellipse, FancyBboxPatch, Rectangle, Wedge  # noqa: E402,F401

import devices as dv  # noqa: E402
import px  # noqa: E402
from px import BLUE, D, GREY, arrow, ball, dash, line, tx  # noqa: E402
from style import save  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
ORIG = os.path.join(HERE, "orig")
GREEN = "#16a34a"
LGREEN = "#dcfce7"
RED = dv.RED
SBLUE = "#3b82f6"
LBLUE = "#bfdbfe"
GRID = "#c9cfd4"
RFILL = "#cbd2d9"
MARK = "#93c5fd"
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


def keep(name):
    """Рисованная иллюстрация: оставляем оригинал как есть."""
    shutil.copyfile(os.path.join(ORIG, name + ".png"), os.path.join(OUT, name + ".png"))


def K(w):
    return max(1.0, w / 1687)


def ticks_x(ax, xs, y, h, lw, up=True, down=True):
    for x in xs:
        line(ax, [(x, y - (h if up else 0)), (x, y + (h if down else 0))], lw=lw, z=3, cap="butt")


def ticks_y(ax, ys, x, h, lw, left=True, right=True):
    for y in ys:
        line(ax, [(x - (h if left else 0), y), (x + (h if right else 0), y)], lw=lw, z=3, cap="butt")


def axes(ax, O, xend, ytop, lw, ms, xbeg=None, ybot=None):
    arrow(ax, (O[0] if xbeg is None else xbeg, O[1]), (xend, O[1]), lw=lw, ms=ms, z=3)
    arrow(ax, (O[0], O[1] if ybot is None else ybot), (O[0], ytop), lw=lw, ms=ms, z=3)


def grid(ax, xs, ys, color=GRID, lw=1.0, z=1):
    for x in xs:
        line(ax, [(x, ys[0]), (x, ys[-1])], color=color, lw=lw, z=z, cap="butt")
    for y in ys:
        line(ax, [(xs[0], y), (xs[-1], y)], color=color, lw=lw, z=z, cap="butt")


def texts(ax, items, fs, color=D):
    for t in items:
        x, y, s = t[:3]
        tx(ax, (x, y), s, fs=fs, color=t[3] if len(t) > 3 else color, ha=t[4] if len(t) > 4 else "center")


def frac(ax, x, ytop, ybar, ybot, x0, x1, fs, top="м", bot="с", lw=1.0):
    """Дробь «м/с» в подписи оси: числитель, черта, знаменатель."""
    tx(ax, (x, ytop), top, fs=fs)
    line(ax, [(x0, ybar), (x1, ybar)], lw=lw, z=5, cap="butt")
    tx(ax, (x, ybot), bot, fs=fs)


def smooth(pts, n=12):
    """Сглаживание Катмулла–Рома через точки pts."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    out.append(pts[-1])
    return out


def gsmooth(pts, sigma=14.0, step=3.0):
    """Гладкая кривая по обведённым точкам: равномерная перевыборка по длине и гауссово сглаживание
    (концы сохраняются: края дополняются линейным продолжением)."""
    import numpy as np
    P = np.array(pts, float)
    seg = np.hypot(*np.diff(P, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(s[-1] / step), 2)
    t = np.linspace(0, s[-1], n + 1)
    Q = np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)
    k = int(3 * sigma / step)
    d0, d1 = Q[1] - Q[0], Q[-1] - Q[-2]
    pad0 = Q[0] - d0 * np.arange(k, 0, -1)[:, None]
    pad1 = Q[-1] + d1 * np.arange(1, k + 1)[:, None]
    R = np.concatenate([pad0, Q, pad1])
    w = np.exp(-0.5 * (np.arange(-k, k + 1) * step / sigma) ** 2)
    w /= w.sum()
    out = np.stack([np.convolve(R[:, 0], w, "valid"), np.convolve(R[:, 1], w, "valid")], 1)
    return [tuple(p) for p in out]


def curve(f, t0, t1, n=80):
    return [f(t0 + (t1 - t0) * i / n) for i in range(n + 1)]



# ═════════════ оригиналы, уже чистые векторные схемы в палитре ФИПИ — оставляем ═════════════
for _n in ("o14_two_crystallize", "o15_air_resistance", "o15_ammeter_10a", "o15_av_meter_amp", "o15_av_meter_volt",
           "o15_dial_thermometer", "o15_hygro_thermometer", "o15_pendulum_length", "o15_ruler_block", "o15_spring_mass"):
    if want(_n):
        keep(_n)


# ═════════════ ОГЭ №14: графики t(τ) с точками 1–5 ═════════════

def phase_graph(name, box, O, xend, ytop, P, dots, t_ticks, nums, labels):
    """Ломаная P с точками dots; t_ticks — [(y, подпись, (x, y) подписи, штрих до x или None)]."""
    fig, ax = px.new(box)
    axes(ax, O, xend, ytop, 1.6, 22)
    for y, s_, at, dx in t_ticks:
        line(ax, [(O[0] - 22, y), (O[0], y)], lw=1.6, z=3, cap="butt")
        if dx:
            dash(ax, [(O[0], y), (dx, y)], color=D, lw=1.3, on=4.4, off=4.4, z=2)
        tx(ax, at, s_, fs=20)
    line(ax, P, lw=2.6, z=4)
    for p in dots:
        px.dot(ax, p, r=8, color=D, z=5)
    for x, y, s_ in nums:
        tx(ax, (x, y), s_, fs=20)
    for x, y, s_ in labels:
        tx(ax, (x, y), s_, fs=20)
    done(fig, name)


if want("o14_cooling_12345"):
    O = (395.5, 444.5)
    phase_graph("o14_cooling_12345", (285, 15, 1075, 520), O, 1039, 25,
                [(395.5, 101.5), (583.3, 228.6), (786.6, 228.6), (926, 364.5)],
                [(451.4, 139.4), (583.3, 228.6), (706.0, 228.6), (786.6, 228.6), (896.1, 335.0)],
                [(101.5, "$t_1$", (345, 111), None), (228.6, "$t_2$", (345, 239), 583.3)],
                [(474.5, 118.6, "1"), (581.5, 178.8, "2"), (708.8, 268.4, "3"), (777.9, 188.6, "4"), (930.3, 322.8, "5")],
                [(331, 40, "$t$, °C"), (1037, 493, "$t$, $c$")])

if want("o14_heating_12345"):
    O = (399.5, 436.5)
    phase_graph("o14_heating_12345", (290, 8, 1080, 512), O, 1043, 17,
                [(399.5, 356.5), (587.1, 220.6), (790.2, 220.6), (982, 134.5)],
                [(439.6, 327.5), (587.1, 220.6), (645.0, 220.6), (790.2, 220.6), (904.3, 170.3)],
                [(356.5, "$t_1$", (349, 365), None), (220.6, "$t_2$", (347, 231), 587.1)],
                [(458.5, 357.6, "1"), (585.5, 170.8, "2"), (636.8, 256.4, "3"), (781.9, 180.6, "4"), (922.3, 199.8, "5")],
                [(346, 48, "$T$, °C"), (1041, 486, "$t$, $c$")])


# ═════════════ ОГЭ №14: теплообмен ═════════════

# горячая и холодная вода: А (t₃) и В (t₁) сходятся в Б (t₂), дальше равновесие БГ
if want("o14_hot_cold_water"):
    fig, ax = px.new((630, 10, 1730, 800), k=K(2342))
    O = (807.5, 716.5)
    TX = [O[0] + 167.5 * i for i in range(1, 5)]
    A, B, V, G = (O[0], 226.5), (TX[2], 380.5), (O[0], 471.5), (1624, 380.5)
    axes(ax, O, 1712, 18, 1.6, 22)
    ticks_x(ax, TX, O[1], 14, 1.6)
    ticks_y(ax, (127.5, 556.5), O[0], 14, 1.6)
    ticks_y(ax, (A[1], B[1], V[1]), O[0], 18, 1.6, right=False)
    dash(ax, [(O[0], B[1]), B], color=D, lw=1.4, on=5, off=3.5, z=2)
    dash(ax, [B, (B[0], O[1])], color=D, lw=1.4, on=5, off=3.5, z=2)
    line(ax, [A, B, G], color=SBLUE, lw=3.2, z=4)
    line(ax, [V, B], color=SBLUE, lw=3.2, z=4)
    for p in (A, B, V, G):
        ball(ax, p, 13, fc=SBLUE, ec=D, lw=1.6, z=6)
    texts(ax, [(845, 182, "А"), (1310, 333, "Б"), (1622, 333, "Г"), (850, 522, "В")], 22, SBLUE)
    texts(ax, [(745, 238, "$t_3$"), (745, 390, "$t_2$"), (745, 508, "$t_1$"), (762, 765, "0"), (700, 50, "$t$, °C"),
               (1680, 765, r"$\tau$, с")], 22)
    done(fig, "o14_hot_cold_water")

# лёд (−10 °C) в жидкости (40 °C): II — A→D, I — B→C (нагрев льда), C→D (плавление при 0 °C)
if want("o14_ice_into_liquid"):
    fig, ax = px.new((590, 35, 2310, 1390), k=K(2898))
    GX = [803.5 + 152 * i for i in range(9)]
    GY = [167.5 + 152 * i for i in range(9)]
    O = (GX[0], GY[5])
    grid(ax, GX, GY)
    axes(ax, O, 2101, 80, 1.3, 22, ybot=GY[8])
    line(ax, [(GX[0], GY[1]), (GX[7], O[1])], color=SBLUE, lw=2.0, z=4)
    line(ax, [(GX[0], GY[5] + 152), (GX[4], O[1]), (GX[7], O[1])], color=SBLUE, lw=2.0, z=4)
    texts(ax, [(745, 332, "40"), (745, 635, "20"), (760, 943, "0"), (740, 1243, "−20")], 18)
    texts(ax, [(1332, 552, "$II$"), (1220, 1036, "$I$")], 24)
    texts(ax, [(845, 287, "$A$"), (1370, 892, "$C$"), (1905, 895, "$D$"), (888, 1007, "$B$"), (670, 75, "$t$,  °C"), (2205, 972, "$Q$,  Дж")], 18)
    done(fig, "o14_ice_into_liquid")

# свинец: 27 → 327 °C за 78 кДж, плавление до 128 кДж (масштаб по Q — равномерный)
if want("o14_lead_melting"):
    fig, ax = px.new((880, 35, 2020, 1260), k=K(2898))
    O = (1055.5, 1174)
    qx = lambda q: O[0] + 228 * q / 78  # noqa: E731
    y27, y327 = 1004.5, 319.5
    P1, P2, P3, P4 = (O[0], y27), (qx(78), y327), (qx(128), y327), (1632, 259)
    axes(ax, O, 1769, 70, 1.3, 22)
    ticks_y(ax, (y27, y327), O[0], 20, 1.3, right=False)
    for x in (P2[0], P3[0]):
        dash(ax, [(x, y327), (x, O[1])], color=D, lw=1.2, on=5, off=5, z=2)
    dash(ax, [(O[0], y327), P2], color=D, lw=1.2, on=5, off=5, z=2)
    line(ax, [P1, P2, P3, P4], color=SBLUE, lw=1.6, z=4)
    A_, B_ = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2), ((P2[0] + P3[0]) / 2, y327)
    for p in (A_, B_, P3):
        ball(ax, p, 13, fc=SBLUE, ec=D, lw=1.4, z=6)
    texts(ax, [(981, 1004, "27"), (978, 324, "327"), (1036, 1224, "0"), (1297, 1227, "78"), (qx(128) + 14, 1228, "128"),
               (A_[0] - 32, 617, "А"), (B_[0] + 2, 266, "Б"), (P3[0] + 46, 369, "В"), (955, 66, "$t$,  °C"),
               (1895, 1218, "$Q$,  кДж")], 18)
    done(fig, "o14_lead_melting")

# два вещества одинаковой массы: плавление 1 — от Q₁ до Q₃, плавление 2 — от Q₂ до Q₃ (выше по t)
if want("o14_two_substances_q"):
    fig, ax = px.new((600, 35, 2290, 890), k=K(2897))
    O = (787.5, 798)
    Q1, Q2, Q3 = 1091.5, 1215.5, 1403.5
    S0 = (O[0], 537)
    axes(ax, O, 2069, 62, 1.3, 22)
    for x, y in ((Q1, 462), (Q2, 252.5), (Q3, 252.5)):
        dash(ax, [(x, y), (x, O[1])], color=D, lw=1.2, on=5, off=5, z=2)
    line(ax, [S0, (Q2, 252.5), (Q3, 252.5), (1592, 187.5), (1814, 187.5)], color=SBLUE, lw=1.4, z=4)
    line(ax, [S0, (Q1, 462), (Q3, 462), (1546, 327.5), (1768, 327.5)], color=SBLUE, lw=1.4, z=4)
    texts(ax, [(1870, 190, "(2)"), (1821, 330, "(1)"), (759, 837, "0"), (690, 66, "$t$,  °C"),
               (2180, 855, "$Q$,  Дж")], 19)
    done(fig, "o14_two_substances_q")


# ═════════════ ОГЭ №14: колебания ═════════════

# два маятника: 1 — амплитуда 2 клетки, период 4 клетки; 2 — амплитуда 1 клетка, период 8 клеток
def two_pendulums(name):
    fig, ax = px.new((300, 40, 915, 455))
    c = 49.125
    GX = [315.5 + c * i for i in range(13)]
    GY = [51 + c * j for j in range(9)]
    O = (GX[1], GY[4])
    grid(ax, GX, GY, color="#b8bec4", lw=0.9)
    axes(ax, O, 874, 53, 1.2, 16, ybot=GY[8])
    f1 = lambda t: (O[0] + t, O[1] - 2 * c * math.cos(2 * math.pi * t / (4 * c)))  # noqa: E731
    f2 = lambda t: (O[0] + t, O[1] - c * math.sin(2 * math.pi * t / (8 * c)))  # noqa: E731
    line(ax, curve(f1, 0, 772 - O[0], 300), color=SBLUE, lw=1.7, z=4)
    line(ax, curve(f2, 0, 775 - O[0], 300), color=GREEN, lw=1.7, z=4)
    texts(ax, [(347, 262, "0"), (861, 275, "t"), (341.6, 67.7, "x")], 14)
    texts(ax, [(740, 139, "1"), (786, 226, "2")], 12)
    done(fig, name)


for _n in ("o14_two_pendulums", "o14_two_pendulums_b"):
    if want(_n):
        two_pendulums(_n)

# маятник: x = 0,05·sin(πt) м, период 2 с; А — максимум (0,5 с), Б — на спаде, В — x = 0 (1 с)
if want("o14_pendulum_abv"):
    fig, ax = px.new((640, 10, 1880, 1080), k=K(2524))
    O = (942, 591.5)
    s_ = 192.0                      # 1 с
    A0 = 384.0                      # 0,05 м
    f = lambda t: (O[0] + s_ * t, O[1] - A0 * math.sin(math.pi * t))  # noqa: E731
    axes(ax, O, 1851, 16, 1.4, 24, ybot=1071)
    ticks_x(ax, [O[0] + 96 * i for i in range(1, 9)], O[1], 11, 1.4)
    ticks_y(ax, [O[1] + 96 * j for j in range(-5, 5) if j], O[0], 11, 1.4)
    line(ax, curve(f, 0, 4, 400), color=SBLUE, lw=3.0, z=4)
    yb = 364.0
    tb = 1 - math.asin((O[1] - yb) / A0) / math.pi
    for p in (f(0.5), f(tb), f(1.0)):
        ball(ax, p, 15, fc=MARK, ec=SBLUE, lw=1.6, z=6)
    texts(ax, [(1038, 130, "А"), (1172, 321, "Б"), (1209, 528, "В")], 29, SBLUE)
    texts(ax, [(O[0] + 96 * i, 680, s) for i, s in ((1, "0,5"), (3, "1,5"), (5, "2,5"), (7, "3,5"))], 28)
    texts(ax, [(895, 212, "0,05", D, "right"), (895, 979, "−0,05", D, "right")], 28)
    texts(ax, [(826, 46, "$x$, м"), (1808, 681, "$t$, с")], 28)
    done(fig, "o14_pendulum_abv")


# ═════════════ ОГЭ №14: графики движения ═════════════

# v(t): A (0; 3) → B (2; 0) → C (5; 0) → D (6; 3) → E (8; 3), деления равномерные
if want("o14_v_graph_demo"):
    fig, ax = px.new((800, 55, 1950, 780), k=K(2648))
    O = (1067.5, 683.5)
    TX = [O[0] + 83.875 * i for i in range(9)]
    VY = [O[1] - 161.33 * j for j in range(4)]
    axes(ax, O, 1944, 73, 1.3, 22)
    ticks_x(ax, TX[1:8], O[1], 9, 1.3)
    ticks_y(ax, VY[1:3], O[0], 9, 1.3, left=False)
    dash(ax, [(O[0], VY[3]), (TX[6], VY[3])], color=D, lw=1.1, on=6, off=5, z=2)
    for x in (TX[6], TX[8]):
        dash(ax, [(x, VY[3]), (x, O[1])], color=D, lw=1.1, on=6, off=5, z=2)
    line(ax, [(O[0], VY[3]), (TX[2], O[1]), (TX[5], O[1]), (TX[6], VY[3]), (TX[8], VY[3])], lw=2.2, z=4)
    texts(ax, [(1056, 741, "0")] + [(TX[i], 741, str(i)) for i in range(1, 9)], 19)
    texts(ax, [(1014, VY[j] + 4, str(j)) for j in (1, 2, 3)], 19)
    texts(ax, [(1107, 154, "$A$"), (TX[2] + 18, 634, "$B$"), (TX[5] - 38, 635, "$C$"), (TX[6] + 4, 149, "$D$"),
               (TX[8] + 9, 150, "$E$")], 22)
    texts(ax, [(922, 95, "$v_x$,  м/с"), (1870, 745, "$t$,  с")], 19)
    done(fig, "o14_v_graph_demo")

# vx(t) тела 3 кг: O(0; 0) → A(2; 30) → Б(3; 20) → В(5; 20) → Г(6; 10)
if want("o14_vx_graph_3kg"):
    fig, ax = px.new((640, 40, 2240, 1140), k=K(2898))
    GX = [839.5 + 200 * i for i in range(7)]
    GY = [1046 - 200 * j for j in range(5)]
    O = (GX[0], GY[0])
    grid(ax, GX, GY[::-1])
    axes(ax, O, 2120, 112, 1.3, 22)
    P = [O, (GX[2], GY[3]), (GX[3], GY[2]), (GX[5], GY[2]), (GX[6], GY[1])]
    line(ax, P, color=SBLUE, lw=1.4, z=4)
    for p in P:
        ball(ax, p, 13, fc=SBLUE, ec=D, lw=1.4, z=6)
    texts(ax, [(822, GY[j] + 8, str(10 * j), D, "right") for j in range(1, 5)] + [(808, 1096, "0")]
          + [(GX[i], 1108, str(i)) for i in range(1, 7)], 19)
    texts(ax, [(1206, 409, "$A$"), (1467, 614, "Б"), (1886, 613, "В"), (2080, 854, "Г"), (2180, 1090, "$t$,  с"),
               (690, 124, "$v_x$,")], 19)
    frac(ax, 780, 71, 109.5, 160, 761, 799, 17)
    done(fig, "o14_vx_graph_3kg")

# vx(t) двух тел: прямые пересекаются в момент t₁, тело 1 проходит vx = 0 в момент t₂
if want("o14_vx_two_bodies"):
    fig, ax = px.new((960, 40, 1920, 700), k=K(2898))
    O = (1163, 594.5)
    l1 = lambda x: 263 + 0.7808 * (x - O[0])  # noqa: E731
    l2 = lambda x: 571 - 0.3774 * (x - O[0])  # noqa: E731
    xi = O[0] + 308 / 1.1582
    axes(ax, O, 1802, 107, 1.3, 22, ybot=689)
    dash(ax, [(xi, l1(xi)), (xi, O[1])], color=D, lw=1.2, on=5, off=5, z=2)
    line(ax, [(O[0], l1(O[0])), (1704, l1(1704))], color=SBLUE, lw=1.4, z=4)
    line(ax, [(O[0], l2(O[0])), (1643, l2(1643))], color=SBLUE, lw=1.4, z=4)
    texts(ax, [(1322, 329, "1"), (1686, 385, "2"), (1140, 596, "0"), (xi + 8, 648, "$t_1$"), (1575, 648, "$t_2$"),
               (1862, 637, "$t$,  с"), (1032, 116, "$v_x$,")], 19)
    frac(ax, 1112, 64.5, 102, 154, 1093, 1131, 17)
    done(fig, "o14_vx_two_bodies")

# |Aтр|(S): прямая |A| = 1 Дж/м · S, точки через 2 м
if want("o14_work_graph"):
    fig, ax = px.new((385, 15, 2265, 975), k=K(2694))
    GX = [737.5 + 104 * i for i in range(13)]
    GY = [855 - 104 * j for j in range(7)]
    O = (GX[0], GY[0])
    grid(ax, GX, GY[::-1])
    axes(ax, O, 2210, 35, 1.3, 24, xbeg=630, ybot=972)
    yS = lambda s: O[1] - 52 * s  # noqa: E731
    line(ax, [(890, yS((890 - O[0]) / 104)), (GX[12], yS(12))], color=SBLUE, lw=2.4, z=4)
    for s in range(2, 13, 2):
        ball(ax, (GX[s], yS(s)), 13, fc=SBLUE, ec=D, lw=1.4, z=6)
    texts(ax, [(722, GY[j] + 6, str(2 * j), D, "right") for j in range(1, 7)], 23)
    texts(ax, [(684, 911, "0")] + [(GX[s], 911, str(s)) for s in range(2, 13, 2)], 23)
    texts(ax, [(553, 64, r"$|A_{\rm тр}|$, Дж"), (2190, 915, "$S$, м")], 23)
    done(fig, "o14_work_graph")

# x(t) четырёх тел: 1 — разгон из 0, 2 — прямая через Б (x = 0) и В, 3 и 4 — покой
if want("o14_x_four_bodies"):
    fig, ax = px.new((500, 15, 1680, 940), k=K(2234))
    O = (722.5, 594)
    y3, y4 = 356.5, 841.5
    l2 = lambda y: O[0] + (y4 - y) / 1.149  # noqa: E731  x на прямой 2 при данном y
    axes(ax, O, 1612, 40, 1.2, 22, ybot=935)
    line(ax, [(O[0], y3), (1454, y3)], lw=2.6, z=4)
    line(ax, [(O[0], y4), (1454, y4)], lw=2.6, z=4)
    line(ax, [(l2(y4), y4), (l2(93), 93)], lw=2.6, z=4)
    tr = [(722.5, 594), (745, 587.5), (765, 577.5), (790, 560), (812, 540), (830.5, 520), (845.5, 500), (859, 480),
          (871, 460), (882.5, 440), (893, 420), (902.5, 400), (911.5, 380), (922.9, 356.8), (933, 330), (944, 300),
          (955.5, 260), (966.5, 220), (976.5, 180), (984.5, 140), (990.5, 100), (993, 80)]
    c1 = gsmooth(tr, sigma=6, step=2)
    c1 = [(722.5 + (x - c1[0][0]) if i < 3 else x, y) for i, (x, y) in enumerate(c1)]
    line(ax, c1, lw=2.6, z=4)
    xa = min(c1, key=lambda p: abs(p[1] - y3))[0]
    for p in ((xa, y3), (l2(y3), y3), (l2(O[1]), O[1])):
        px.dot(ax, p, r=15, color=D, z=6)
    texts(ax, [(1037, 58, "1"), (1327, 64, "2"), (1464, 296, "3"), (1513, 843, "4"), (878, 307, "А"), (1192, 427, "В"),
               (964, 668, "Б"), (666, 597, "0"), (595, 72, "$x$, м"), (1610, 668, "$t$, с")], 30)
    done(fig, "o14_x_four_bodies")

# x(t): разгон O→A, стоянка A→B, обратно B→C (x = 0 в момент t₃) и дальше
if want("o14_x_graph_abc"):
    fig, ax = px.new((680, 40, 2200, 640), k=K(2898))
    O = (843.5, 535.5)
    A, B, C = (1175.6, 197), (1699.5, 197), (1883.5, O[1])
    E = (1937, O[1] + (1937 - C[0]) * (C[1] - B[1]) / (C[0] - B[0]))
    axes(ax, O, 2070, 68, 1.3, 22)
    yOA = lambda x: O[1] + (x - O[0]) * (A[1] - O[1]) / (A[0] - O[0])  # noqa: E731
    for x, y in ((955.5, yOA(955.5)), (1299.5, A[1])):
        dash(ax, [(x, y), (x, O[1])], color=D, lw=1.2, on=5, off=5, z=2)
    line(ax, [O, A, B, C, E], color=SBLUE, lw=1.4, z=4)
    for p in (A, B, C):
        ball(ax, p, 13, fc=SBLUE, ec=D, lw=1.3, z=6)
    texts(ax, [(1177, 145, "А"), (1696, 141, "В"), (1906, 496, "$C$"), (804, 572, "0"), (960, 607, "$t_1$"),
               (1302, 607, "$t_2$"), (1865, 607, "$t_3$"), (2130, 577, "$t$,  с"), (752, 77, "$x$,  м")], 19)
    done(fig, "o14_x_graph_abc")


# ═════════════ ОГЭ №14: фрагменты таблицы Менделеева ═════════════

def cells(ax, XS, y0, y1, lw=1.6):
    px.rect(ax, XS[0], y0, XS[-1] - XS[0], y1 - y0, fc="none", ec=D, lw=lw, z=3)
    for x in XS[1:-1]:
        line(ax, [(x, y0), (x, y1)], lw=lw, z=3, cap="butt")


# Li … F (как в ОГЭ №11; «Берилий» → «Бериллий»)
if want("o14_periodic_light"):
    fig, ax = px.new((90, 15, 2750, 285), k=K(2842))
    XS = [103.5 + 375.71 * i for i in range(8)]
    cells(ax, XS, 24.5, 275.5)
    EL = [("Li", 3, "Литий", "6,94"), ("Be", 4, "Бериллий", "9,013"), ("B", 5, "Бор", "10,82"),
          ("C", 6, "Углерод", "12,011"), ("N", 7, "Азот", "14,008"), ("O", 8, "Кислород", "16"),
          ("F", 9, "Фтор", "19")]
    for i, (sym, z, nm, m) in enumerate(EL):
        a, b = XS[i] + 36, XS[i + 1] - 31
        if i < 2:
            ax.text(a, 75, sym, ha="left", va="center", fontsize=17, fontweight="bold", color=D, zorder=8)
            tx(ax, (b, 75), str(z), fs=17, ha="right")
            tx(ax, (a, 150), nm, fs=17, ha="left")
        else:
            tx(ax, (a, 75), str(z), fs=17, ha="left")
            ax.text(b, 75, sym, ha="right", va="center", fontsize=17, fontweight="bold", color=D, zorder=8)
            tx(ax, (b, 150), nm, fs=17, ha="right")
        tx(ax, (a, 222), m, fs=17, ha="left")
    done(fig, "o14_periodic_light")

# Au … Rn (в оригинале у таллия символ «Ta» — исправлено на Tl)
if want("o14_periodic_heavy"):
    fig, ax = px.new((15, 8, 3050, 282), k=K(3072))
    XS = [29.5 + 375.75 * i for i in range(9)]
    cells(ax, XS, 19.5, 270)
    EL = [("Au", 79, "Золото", "197"), ("Hg", 80, "Ртуть", "200,61"), ("Tl", 81, "Таллий", "204,39"),
          ("Pb", 82, "Свинец", "207,21"), ("Bi", 83, "Висмут", "209"), ("Po", 84, "Полоний", "[210]"),
          ("At", 85, "Астатин", "[210]"), ("Rn", 86, "Радон", "[222]")]
    for i, (sym, z, nm, m) in enumerate(EL):
        a, b = XS[i] + 37, XS[i + 1] - 24
        ax.text(a, 86, str(z), ha="left", va="center", fontsize=20, fontweight="bold", color=D, zorder=8)
        ax.text(b, 86, sym, ha="right", va="center", fontsize=20, fontweight="bold", color=D, zorder=8)
        ax.text(b, 166, nm, ha="right", va="center", fontsize=14, fontweight="bold", color=D, zorder=8)
        ax.text(a, 223, m, ha="left", va="center", fontsize=12, fontweight="bold", color=D, zorder=8)
    done(fig, "o14_periodic_heavy")


# ═════════════ ОГЭ №14: шкала электромагнитных волн (как в ОГЭ №10, с названиями диапазонов) ═════════════
if want("o14_em_scale"):
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap
    fig, ax = px.new((240, 20, 2300, 735), k=K(2588))
    lim = (ax.get_xlim(), ax.get_ylim())
    X0, X1, Y0, Y1 = 281, 2035, 39, 134.5
    prof = [(281, 0), (393, 105), (400, 128), (1120, 74), (1420, 254), (1480, 255), (1500, 252), (1920, 30),
            (1945, 25), (2035, 25)]
    xs = np.linspace(X0, X1, 900)
    v = np.interp(xs, [p[0] for p in prof], [p[1] for p in prof]) / 255.0
    cmap = LinearSegmentedColormap.from_list("ink", [D, "#ffffff"])
    ax.imshow(v[None, :], extent=(X0, X1, Y1, Y0), cmap=cmap, vmin=0, vmax=1, aspect="auto", zorder=1,
              interpolation="bilinear")
    ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1])  # noqa: E702
    DIV = [X0] + [396.5 + 108.6 * k for k in range(15)] + [X1]
    for x in DIV[1:-1]:
        line(ax, [(x, Y0), (x, Y1)], lw=2.2, z=3, cap="butt")
    px.rect(ax, X0, Y0, X1 - X0, Y1 - Y0, fc="none", ec=D, lw=2.4, z=4)
    labs = ["30 кГц", "300 кГц", "3 МГц", "30 МГц", "300 МГц", "3 ГГц", "30 ГГц", "300 ГГц"] + \
        [r"$3\cdot10^{%d}$ ГГц" % p for p in (3, 4, 5, 6)]
    for k, s_ in enumerate(labs):
        ax.text(DIV[k] + (8 if k == 0 else -6), 150, s_, rotation=90, ha="center", va="top", fontsize=13, color=D,
                zorder=8)
    ax.text(DIV[14] - 10, 150, r"$3\cdot10^{9}$ ГГц", rotation=90, ha="center", va="top", fontsize=13, color=D, zorder=8)
    BL = 1.1

    def bracket(xa, xb, y, xn, h):
        line(ax, [(xa, y), (xn - h, y), (xn, y + h), (xn + h, y), (xb, y)], lw=BL, z=3, cap="butt")

    for x, yb in ((1197.5, 418.5), (1101.5, 530.5), (1401.5, 530.5), (1445.5, 530.5), (1633.5, 530.5),
                  (1545.5, 430.5), (1967.5, 430.5), (1855.5, 226.5)):
        line(ax, [(x, Y1 + 1), (x, yb)], lw=BL, z=3, cap="butt")
    bracket(X0, 1197.5, 418.5, 701.5, 24)
    bracket(1101.5, 1401.5, 530.5, 1229.5, 20)
    bracket(1401.5, 1445.5, 530.5, 1425.5, 8)
    line(ax, [(1425.5, 539), (1425.5, 664)], lw=BL, z=3, cap="butt")
    bracket(1445.5, 1633.5, 530.5, 1537.5, 20)
    bracket(1545.5, 1967.5, 430.5, 1738.5, 25)
    bracket(1855.5, 2139, 226.5, 2003.5, 16)
    texts(ax, [(706.5, 483, "Радиоизлучение"), (1092, 579, "Инфракрасное"), (1080, 641, "излучение"),
               (1470, 700, "Видимый свет"), (1697, 586, "Ультрафиолетовое"), (1701, 648, "излучение"),
               (1844, 480, "Рентгеновское"), (1841, 524, "излучение")], 14)
    texts(ax, [(1966, 274, "Гамма", D, "left"), (1966, 324, "излучение", D, "left"), (2069, 86, "частота", D, "left")],
          14)
    done(fig, "o14_em_scale")


# ═════════════ ОГЭ №14: механика ═════════════

# динамометр тянет брусок: шкала 0–4 Н, цена деления 0,25 Н, указатель на 1,75 Н
if want("o14_dynamometer"):
    fig, ax = px.new((670, 35, 1910, 430), k=K(2648))
    LW_ = 1.3
    px.rect(ax, 851.5, 67.5, 1369 - 851.5, 395.5 - 67.5, fc="none", ec=D, lw=LW_, z=3)
    line(ax, [(875.5, 67.5), (875.5, 395.5)], lw=LW_, z=3, cap="butt")
    line(ax, [(1368.5, 69), (1350, 92), (1350, 374), (1368.5, 394)], lw=LW_, z=3)
    line(ax, [(851.5, 152), (814, 212), (814, 255), (851.5, 312)], lw=LW_, z=3)
    ball(ax, (832.5, 232), 10, fc="white", ec=D, lw=LW_, z=4)
    arrow(ax, (822, 232), (679, 232), lw=LW_, ms=26, z=4)
    X0, U = 931.5, 99.0                       # 0 Н и 1 Н
    for i in range(17):
        x = X0 + U * i / 4
        line(ax, [(x, 395.5), (x, 356 if i % 2 == 0 else 373)], lw=LW_, z=3, cap="butt")
    zz = [(875.5, 232), (918, 232)] + [(926 + 18.5 * j, 188 if j % 2 == 0 else 276) for j in range(8)] + [(1063, 232)]
    line(ax, zz, lw=LW_, z=3)
    xp = X0 + 1.75 * U
    line(ax, [(1063, 232), (1449, 232)], lw=LW_, z=3)
    line(ax, [(xp, 164), (xp, 294)], lw=LW_, z=3, cap="butt")  # не заходит на подпись «2»
    ax.add_patch(Arc((1463, 236), 30, 30, theta1=-60, theta2=170, color=D, lw=LW_ * 1.57, zorder=3))
    line(ax, [(1477, 232), (1527.5, 232)], lw=LW_, z=3)
    px.rect(ax, 1527.5, 47.5, 1869.5 - 1527.5, 389 - 47.5, fc="none", ec=D, lw=LW_, z=3)
    px.hatch(ax, 1470, 1905, 389, step=32, L=32, lw=LW_, hlw=LW_)
    texts(ax, [(X0 + U * i, 321, str(i)) for i in range(5)], 21)
    tx(ax, (760, 172), "$F$", fs=23)
    done(fig, "o14_dynamometer")

# неподвижный блок A и подвижный Б, груз 10 кг; блоки круглые, верёвки на прежних местах
if want("o14_pulleys"):
    fig, ax = px.new((1040, 50, 1680, 820), k=K(2648))
    LW_ = 1.3
    A, rA = (1255.5, 235.5), 95.5
    B, rB = (1453, 480), 101.75
    px.hatch(ax, 1115, 1592, 110.5, below=False, step=32, L=36, lw=LW_, hlw=LW_)
    line(ax, [(A[0], 110.5), A], lw=LW_, z=3, cap="butt")
    ball(ax, A, rA, fc="none", ec=D, lw=LW_, z=3)
    ball(ax, B, rB, fc="none", ec=D, lw=LW_, z=3)
    line(ax, [(A[0] + rA, A[1]), (B[0] - rB, B[1])], lw=LW_, z=3, cap="butt")
    line(ax, [(B[0] + rB, B[1]), (B[0] + rB, 110.5)], lw=LW_, z=3, cap="butt")
    arrow(ax, (A[0] - rA, A[1]), (A[0] - rA, 543), lw=LW_, ms=26, z=4, style="->")
    line(ax, [B, (B[0], 640)], lw=LW_, z=3, cap="butt")
    px.rect(ax, 1418.5, 640, 74, 164.5, fc="none", ec=D, lw=LW_, z=3)
    for c in (A, B):
        ball(ax, c, 11, fc="#9aa3ab", ec=D, lw=LW_, z=5)
    texts(ax, [(1101, 219, "$A$"), (1078, 470, r"$\vec{F}$"), (1590, 504, "Б")], 26)
    tx(ax, (1510, 727), "10 кг", fs=22, ha="left")
    done(fig, "o14_pulleys")

# положения тележки на линейках: (1) 1 см за 1 с, (2) 2 см за 1 с, (3) 1 см за 2 с, (4) 2 см за 2 с
if want("o14_rulers_cart"):
    fig, ax = px.new((600, 5, 2140, 985), k=K(2724))
    LW_ = 1.2
    for i, (T, dx, t, dots, nt) in enumerate(((16.5, 0, "1 с", range(1, 11), 10), (284.5, 0, "1 с", range(1, 12, 2), 11),
                                               (542.5, 2, "2 с", range(1, 11), 10), (798.5, 0, "2 с", range(1, 12, 2), 11))):
        B_ = T + 112
        X = lambda n: 783.5 + dx + 114.4 * (n - 1)  # noqa: E731,B023
        left = smooth([(759.5 + dx, T), (760.5 + dx, T + 40), (755 + dx, T + 59), (747.5 + dx, T + 74),
                       (746 + dx, T + 86), (746 + dx, B_)], 10)
        right = smooth([(1968.5 + dx, B_), (1968.5 + dx, T + 80), (1970.5 + dx, T + 67), (1977.5 + dx, T + 53),
                        (1980.5 + dx, T + 36), (1980.5 + dx, T)], 10)
        line(ax, left + right + [left[0]], lw=LW_, z=3)
        for n in range(1, nt + 1):
            line(ax, [(X(n), T + 85), (X(n), B_)], lw=LW_, z=3, cap="butt")
        for n in dots:
            px.dot(ax, (X(n), T + 56), r=12, color=D, z=5)
        texts(ax, [(X(n), T + 163, str(n)) for n in range(1, 11)], 20)
        texts(ax, [(1930 + dx if nt == 10 else 1952, T + 170, "см"), (662, T + 70, t), (2084 + dx, T + 73, f"({i + 1})")],
              20)
    done(fig, "o14_rulers_cart")


# ═════════════ ОГЭ №15: приборы ═════════════
WATER = "#dbeafe"


def beaker(name, box, k, xl, xr, ytop, xsp, ysp, ybend, ybot, xbl, xbr, y120, step, level, xlong, xshort,
           lab_x, lab_dy, ml_at, fs=28):
    """Мензурка: стенки xl/xr, носик (xsp, ytop)–(xr, ysp), основание-трапеция; отметки 30…120 мл через 10 мл
    (шаг step пикселей, длинные у 30/60/90/120), вода до уровня level мл."""
    fig, ax = px.new(box, k=k)
    LW_ = 1.3
    my = lambda v: y120 + (120 - v) / 10 * step  # noqa: E731
    out = [(xl, ytop), (xsp, ytop), (xr, ysp), (xr, ybend), (xbr, ybot), (xbl, ybot), (xl, ybend)]
    wy = my(level)
    px.poly(ax, [(xl, wy), (xr, wy), (xr, ybend), (xbr, ybot), (xbl, ybot), (xl, ybend)], fc=WATER, ec="none",
            lw=0, z=1)
    line(ax, [(xl if level % 30 else xlong, wy), (xr, wy)], color=MARK, lw=2.0, z=2, cap="butt")  # подпись не пересекаем
    px.poly(ax, out, fc="none", ec=D, lw=LW_, z=4)
    for v in range(30, 121, 10):
        line(ax, [(xlong if v % 30 == 0 else xshort, my(v)), (xr, my(v))], lw=LW_, z=3, cap="butt")
        if v % 30 == 0:
            tx(ax, (lab_x, my(v) + lab_dy), str(v), fs=fs, ha="right")
    tx(ax, ml_at, "мл", fs=fs * 0.8)
    done(fig, name)


if want("o15_beaker_100"):
    beaker("o15_beaker_100", (845, 8, 1400, 765), K(2242), 932.5, 1301, 18.5, 1388, 93, 672.5, 755.5, 859, 1375,
           167.5, 49.22, 100, 1156, 1231, 1135, 0, (1205, 71))

if want("o15_beaker_60"):
    beaker("o15_beaker_60", (805, 18, 1365, 806), K(2190), 898.5, 1278.5, 28.5, 1350, 92.5, 725, 796.5, 818, 1355,
           184.5, 52.0, 60, 1132, 1208, 1103, 0, (1203, 75))


def arc_pts(c, rx, ry, t0, t1, n=60):
    """Дуга в экранных координатах (y вниз): угол 0 — вправо, 90 — вниз."""
    return [(c[0] + rx * math.cos(math.radians(t0 + (t1 - t0) * i / n)),
             c[1] + ry * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]


# динамометр 0–4 Н: между числами 2 деления — цена деления 0,5 Н, предел 4 Н
if want("o15_dynamometer_4n"):
    fig, ax = px.new((975, 5, 1378, 1345), k=K(2342))
    LW_ = 1.3
    X = 1172.5
    yN = lambda f: 461.5 + 149.75 * f  # noqa: E731
    xl, xr, yt, yb = 991.5, 1360.5, 14.5, 1134.5
    notch = arc_pts((X, yb), 41, 25, 180, 360)
    line(ax, [(xl, yb), (xl, yt), (xr, yt), (xr, yb), notch[-1]] + notch[::-1] + [(xl, yb)], lw=LW_, z=3)
    line(ax, [(1165, yt), (1165, 41.5)], lw=LW_, z=3, cap="butt")
    for k_ in range(12):
        px.ellipse(ax, (1165, 51.5 + 32 * k_), 100, 20, ec=D, lw=LW_, z=3)
    line(ax, smooth([(1215, 403.5), (1208, 428), (X + 2, 445)], 8), lw=LW_, z=3)
    line(ax, [(X, yN(0)), (X, 1250)], lw=LW_, z=3, cap="butt")
    line(ax, arc_pts((X, 1290), 40, 40, -90, 120), lw=LW_, z=3)
    for j in range(1, 9):
        f = j / 2
        a_, b_ = (1083, 1262) if j % 2 == 0 else (1123, 1218)
        line(ax, [(a_, yN(f)), (b_, yN(f))], lw=LW_, z=3, cap="butt")
    px.poly(ax, [(1083, yN(0)), (X + 2, 445), (1265, yN(0)), (X + 2, 479)], fc=SBLUE, ec=D, lw=LW_, z=5)
    for f in range(5):
        tx(ax, (1048, yN(f)), str(f), fs=26)
        tx(ax, (1306, yN(f)), str(f), fs=26)
    tx(ax, (1073, 85), "Н", fs=26)
    done(fig, "o15_dynamometer_4n")

# динамометр с грузом: цена деления 0,1 Н, указатель на 4,8 Н; справа — увеличенный фрагмент шкалы
if want("o15_dynamometer_weight"):
    from matplotlib.patches import Circle
    fig, ax = px.new((610, 10, 1520, 985))
    LW_ = 1.3
    # подвес
    px.rect(ax, 671.5, 24, 810 - 671.5, 70.5, fc="none", ec=D, lw=LW_, z=3)
    ball(ax, (740, 80), 41, fc="white", ec=D, lw=LW_, z=4)
    ball(ax, (740, 80), 31, fc="white", ec=D, lw=LW_, z=4)
    px.rect(ax, 735, 39, 10, 33, fc="white", ec=D, lw=LW_, z=5)
    px.rect(ax, 733, 121, 14, 12, fc="white", ec=D, lw=LW_, z=3)
    # корпус и шкала (0 — y 208,5, 70 px на 1 Н)
    xc = 740.5
    yN = lambda f: 208.5 + 70 * f  # noqa: E731
    px.rect(ax, 620, 133, 861 - 620, 621 - 133, fc="white", ec=D, lw=LW_, z=2)
    line(ax, smooth([(620, 160), (680, 177), (740.5, 183), (801, 177), (861, 160)], 10), lw=LW_, z=3)
    tx(ax, (740, 160), "Н", fs=12)
    px.rect(ax, xc - 9, 200, 18, 375, fc=D, ec="none", lw=0, z=3)
    for j in range(51):
        h = 55 if j % 10 == 0 else (41 if j % 5 == 0 else 17)
        line(ax, [(xc - h, yN(j / 10)), (xc + h, yN(j / 10))], lw=0.9 if h == 17 else LW_, z=4, cap="butt")
    for f in range(6):
        tx(ax, (663, yN(f)), str(f), fs=13)
    px.poly(ax, [(xc - 25, yN(4.8)), (xc, yN(4.8) - 5), (xc + 25, yN(4.8)), (xc, yN(4.8) + 5)], fc="white", ec=D,
            lw=1.0, z=5)
    # крючок, стержень и груз
    px.rect(ax, 711.5, 609.5, 58, 11.5, fc="white", ec=D, lw=LW_, z=3)
    line(ax, [(732.5, 621), (732.5, 828), (740.5, 856), (749, 828), (749, 621)], lw=LW_, z=3)
    px.rect(ax, 704, 859.5, 73, 114.5, fc="none", ec=D, lw=LW_, z=3)
    arrow(ax, (878, 446), (960, 483), lw=1.4, ms=18, z=4)
    # увеличенный фрагмент: 133,75 px на 1 Н, 3 Н — y 441
    C0, R0 = (1226, 644.7), 281.5
    clip = Circle(C0, R0, transform=ax.transData)
    Y = lambda f: 441 + 133.75 * (f - 3)  # noqa: E731
    X2 = 1228
    arts = []
    arts += ax.plot([997, 997, 1458.5, 1458.5], [300, 826.5, 826.5, 300], color=D, lw=2.4, zorder=3)
    arts.append(ax.add_patch(Rectangle((1172.5, 806), 110.5, 20.5, fc="white", ec=D, lw=2.4, zorder=3)))
    arts.append(ax.add_patch(Rectangle((X2 - 22, 340), 44, 399, fc=D, ec="none", zorder=3)))
    for j in range(20, 51):
        f = j / 10
        h = 104.5 if j % 10 == 0 else (78.5 if j % 5 == 0 else 43)
        arts += ax.plot([X2 - h, X2 + h], [Y(f), Y(f)], color=D, lw=2.4 if h > 43 else 1.6, zorder=4,
                        solid_capstyle="butt")
    for a_ in arts:
        if a_ is not None:
            a_.set_clip_path(clip)
    yp = Y(4.8)
    px.poly(ax, [(X2 - 48, yp), (X2, yp - 10), (X2 + 48, yp), (X2, yp + 10)], fc="white", ec=D, lw=1.6, z=5)
    for f in (3, 4, 5):
        tx(ax, (1089, Y(f)), str(f), fs=30)
    ball(ax, C0, R0, fc="none", ec=D, lw=2.6, z=6)
    done(fig, "o15_dynamometer_weight")

# две линейки: 100 см на 10 делений (10 см) и 10 мм на 10 делений (1 мм)
if want("o15_two_rulers"):
    fig, ax = px.new((195, 8, 2125, 375), k=K(2338))
    LW_ = 1.3
    for x0, x1, t0, st, n, ylong, yshort, ybot, labs in (
            (211.5, 1087.5, 271.5, 59.6, 13, 151, 192, 246, ((272.8, 108.5, "0"), (855, 110, "100 см"))),
            (1231.5, 2107.5, 1288.5, 71.2, 11, 127, 168, 222, ((1289, 84.5, "0"), (1982, 87, "10 мм")))):
        px.rect(ax, x0, 19.5, x1 - x0, 235, fc="none", ec=D, lw=LW_, z=3)
        for i in range(n + 1):
            line(ax, [(t0 + st * i, ylong if i % 10 == 0 else yshort), (t0 + st * i, ybot)], lw=LW_, z=3, cap="butt")
        for x, y, s_ in labs:
            ax.text(x, y, s_, ha="center", va="center", fontsize=23, fontweight="bold", color=D, zorder=8)
    texts(ax, [(640, 346, "Рис. 1"), (1690, 346, "Рис. 2")], 19)
    done(fig, "o15_two_rulers")


def cyl(ax, x0, x1, ytop, ybot, ry, fc, lw=1.3):
    """Цилиндр: верхний эллипс в ytop, нижняя дуга — низ на ybot."""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    yb = ybot - ry
    side = [(x0, ytop), (x0, yb)] + arc_pts((cx, yb), rx, ry, 180, 0) + [(x1, yb), (x1, ytop)]
    px.poly(ax, side, fc=fc, ec=D, lw=lw, z=3, closed=False)
    ax.fill([p[0] for p in side], [p[1] for p in side], color=fc, zorder=2, lw=0)
    px.ellipse(ax, (cx, ytop), 2 * rx, 2 * ry, fc=fc, ec=D, lw=lw, z=4)


# наборы цилиндров: А — Al и Cu одного объёма; Б — Al разного объёма; В — Al и Cu разного объёма
if want("o15_archimedes_density"):
    fig, ax = px.new((575, 5, 2215, 660), k=K(2802))
    CU = RFILL
    for x0, x1, top, ry, fc in ((592.5, 737, 129.5, 12, "white"), (812.5, 957, 129.5, 12, CU),
                                (1256.5, 1401, 129.5, 12, "white"), (1475.5, 1566.5, 290, 8, "white"),
                                (1880.5, 2025, 129.5, 12, "white"), (2103.5, 2194.5, 290, 8, CU)):
        cyl(ax, x0, x1, top, 557, ry, fc)
    for x, s_ in ((788, "А"), (1427, "Б"), (2052, "В")):
        ax.text(x, 40, s_, ha="center", va="center", fontsize=19, fontweight="bold", color=D, zorder=8)
    for x, s_ in ((665, "Al"), (885, "Cu"), (1329, "Al"), (1521, "Al"), (1953, "Al"), (2149, "Cu")):
        ax.text(x, 628, s_, ha="center", va="center", fontsize=19, fontweight="bold", color=D, zorder=8)
    done(fig, "o15_archimedes_density")

# стержни: А и В — медь одной длины, разное сечение (ответ «А и В»); Б — алюминий той же длины, Г — короче
if want("o15_rods_area"):
    fig, ax = px.new((800, 5, 2060, 1180), k=K(2862))
    CU, AL = "#fbdba7", RFILL
    for x0, x1, top, ry, bot, fc in ((859.5, 930.5, 160.5, 18, 1039.5, CU), (1203.5, 1274.5, 160.5, 18, 1039.5, AL),
                                     (1542.5, 1705, 181.5, 42, 1036.5, CU), (1946.5, 2017, 158, 18, 570.5, AL)):
        cyl(ax, x0, x1, top, bot, ry, fc)
    texts(ax, [(908, 64, "А"), (1239, 64, "Б"), (1622, 64, "В"), (1978, 64, "Г")], 30)
    texts(ax, [(868, 1138, r"$Cu$"), (1238, 1136, r"$Al$"), (1622, 1138, r"$Cu$"), (1970, 1136, r"$Al$")], 32)
    done(fig, "o15_rods_area")

# вольтметр 0–150 В: между 0 и 50 — 10 делений (цена деления 5 В), стрелка на нуле
if want("o15_voltmeter_150"):
    fig, ax = px.new((850, 10, 1920, 1075), k=K(2752))
    LW_ = 1.3
    SIDE, FRAME = "#4b5563", "#9ca3af"
    px.poly(ax, [(866, 22), (1826, 22), (1885, 73), (925, 73)], fc=SIDE, ec=D, lw=LW_, z=2)
    px.poly(ax, [(866, 22), (925, 73), (925, 1020), (866, 968)], fc=SIDE, ec=D, lw=LW_, z=2)
    px.rect(ax, 925, 73, 980, 988, fc=FRAME, ec=D, lw=LW_, z=3)
    px.rect(ax, 966, 126, 886, 886, fc="white", ec=D, lw=LW_, z=4)
    C, R = (1672, 828), 652.6
    a0, a1 = 180.0, 91.0
    P = lambda ang, r: (C[0] + r * math.cos(math.radians(ang)), C[1] - r * math.sin(math.radians(ang)))  # noqa: E731
    line(ax, [P(a0 + (a1 - a0) * i / 200, R) for i in range(201)], lw=LW_, z=5)
    for j in range(31):
        ang = a0 + (a1 - a0) * j / 30
        h = 78 if j % 10 == 0 else (46 if j % 2 == 0 else 25)
        line(ax, [P(ang, R), P(ang, R - h)], lw=LW_, z=5, cap="butt")
    # стрелка на нуле и ось
    px.poly(ax, [(1172, 824), (1250, 806), (1250, 842)], fc=D, ec=D, lw=0.8, z=6)
    line(ax, [(1245, 824), (1640, 824)], lw=3.6, z=6, cap="butt")
    ball(ax, (1665, 823), 48, fc=SIDE, ec=D, lw=LW_, z=7)
    px.rrect(ax, (1690, 849), 82, 48, -45, fc="#9aa3ab", ec=D, lw=LW_, z=8)
    ball(ax, (1717, 875), 24, fc="#e5e7eb", ec=D, lw=LW_, z=9)
    texts(ax, [(1680, 320, "150"), (1420, 403, "100"), (1245, 573, "50"), (1135, 800, "0")], 28)
    tx(ax, (1080, 245), "$V$", fs=30)
    done(fig, "o15_voltmeter_150")
