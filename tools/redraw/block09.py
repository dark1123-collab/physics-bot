"""Блок 9: ОГЭ №7–13 — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)): расположение, пропорции и подписи как в
оригинале; стыки ровные, стрелки кончаются точно в точке. Неровные шкалы оригиналов выровнены (деления через
равные промежутки, кривые — по формуле из решения). Результат — tools/redraw/preview/ (имена как в images/).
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


# ═════════════ ОГЭ №7: графики свободного падения ═════════════

# v(t) на планете: 90 м/с за 10 с (g = 9 м/с²)
if want("graph80_vt_planet"):
    fig, ax = px.new((215, 30, 1160, 778))
    O = (379.5, 714.5)
    GX = [O[0] + 64 * i for i in range(11)]
    GY = [O[1] - 64 * i for i in range(10)]
    grid(ax, GX, GY[::-1])
    axes(ax, O, 1127, 37, 2.2, 22)
    line(ax, [O, (GX[10], GY[9])], color=SBLUE, lw=2.6, z=4)
    texts(ax, [(GX[2], 751, "2"), (GX[4], 751, "4"), (GX[6], 751, "6"), (GX[8], 751, "8"), (GX[10], 751, "10"),
               (351, 757, "0"), (1128, 751, "$t$, с")], 20)
    texts(ax, [(356, GY[k], str(10 * k), D, "right") for k in (2, 4, 6, 8)], 20)
    texts(ax, [(291, 57, "$v$, м/с")], 20)
    done(fig, "graph80_vt_planet")


def fall(name, box, O, H0, T, sx, sy, yt, ylab, xlab, axis_lab, fs):
    """h(t) = H0·(1 − (t/T)²): sx — пикселей на 1 с, sy — на 1 м; yt — засечки (м), ylab — подписи (м)."""
    fig, ax = px.new(box, k=K(2648))
    axes(ax, O, O[0] + 627, 89, 1.6, 22)
    ticks_x(ax, [O[0] + sx * t for t in range(1, 5)], O[1], 12, 1.6)
    ticks_y(ax, [O[1] - sy * h for h in yt], O[0], 12, 1.6)
    pts = curve(lambda t: (O[0] + sx * t, O[1] - sy * H0 * (1 - (t / T) ** 2)), 0, T)
    line(ax, pts, color=SBLUE, lw=2.4, z=4)
    for h in ylab:
        tx(ax, (O[0] - 36, O[1] - sy * h), str(h), fs=fs, ha="right")
    tx(ax, (O[0] - 10, 810), "0", fs=fs)
    for t in xlab:
        tx(ax, (O[0] + sx * t, 810), str(t), fs=fs)
    tx(ax, (O[0] + 585, 805), "$t$, с", fs=fs)
    tx(ax, (O[0] - 100, 98), axis_lab, fs=fs)
    done(fig, name)


# H(t): 40 м за 4 с (g = 5 м/с²)
if want("graph81_ht_planet1"):
    fall("graph81_ht_planet1", (925, 60, 1745, 845), (1105.5, 747.5), 40, 4, 109, 13.2, (10, 20, 30, 40), (20, 40),
         (2, 4), "$H$, м", 20)

# h(t): 9 м за 3 с (g = 2 м/с²)
if want("graph82_ht_planet2"):
    fall("graph82_ht_planet2", (905, 60, 1717, 850), (1077.5, 747.5), 9, 3, 109, 58.67, (3, 6, 9), (3, 6, 9),
         (1, 2, 3, 4), "$h$, м", 20)

# |v|(t) мяча, отскочившего от пола: четыре варианта графиков
if want("graph83_bounce_options"):
    fig, ax = px.new((310, 55, 2200, 1200), k=K(2648))
    P1 = [(0, 193), (204, 519), (408, 190)]
    P2 = [(0, 519), (211, 181), (421, 519)]
    P3 = [(0, 1138), (28, 1065), (53, 1025), (78, 997), (103, 976), (128, 961.5), (153, 952.5), (178, 947.5),
          (203, 947.5), (228, 952.5), (253, 961), (278, 975), (303, 995), (328, 1023), (353, 1062), (378, 1122),
          (383, 1138)]
    P4 = [(2, 950), (28, 1010), (53, 1052), (78, 1081), (103, 1102.5), (128, 1117), (153, 1127), (178, 1131),
          (203, 1131), (228, 1129), (253, 1120.5), (278, 1107), (303, 1087.5), (328, 1060), (353, 1022.5), (378, 963),
          (383, 950)]
    for (x0, y0, ytop), pts, sm, num, nl in (((495.5, 519, 102), P1, False, "1)", (352, 88)),
                                            ((1667.5, 519, 102), P2, False, "2)", (1523, 100)),
                                            ((495.5, 1138, 721), P3, True, "3)", (346, 719)),
                                            ((1667.5, 1138, 721), P4, True, "4)", (1516, 709))):
        axes(ax, (x0, y0), x0 + 506, ytop, 1.2, 18)
        q = [(x0 + dx, y) for dx, y in pts]
        line(ax, smooth(q, 6) if sm else q, color=SBLUE, lw=2.4, z=4)
        tx(ax, nl, num, fs=20)
        tx(ax, (x0 - 60, ytop + 3), "$V$", fs=20)
        tx(ax, (x0 + 519, y0 + 36), "$t$", fs=20)
    done(fig, "graph83_bounce_options")

# траектория камня: точки 1–4
if want("graph84_trajectory_points"):
    fig, ax = px.new((1110, 50, 1440, 1160), k=K(2648))
    C = 1278.75
    line(ax, curve(lambda x: (x, 140 + 0.0129 * (x - C) ** 2), 1199, 1358.5), lw=1.3, z=3)
    line(ax, [(1358.5, 222), (1358.5, 1131)], lw=1.3, z=3)
    for c in ((1199, 222), (C, 140), (1358.5, 222), (1358.5, 1131)):
        ball(ax, c, 15, fc="#9aa3ab", ec=D, lw=1.3, z=5)
    texts(ax, [(1285, 86, "2"), (1136, 222, "1"), (1409, 220, "3"), (1414, 1124, "4")], 20)
    done(fig, "graph84_trajectory_points")


# ═════════════ ОГЭ №8: тепловые графики и диаграммы ═════════════

def tq(name, W, box, O, xs, ys, pts, xl, yl, ylab, xlab, fs, xend, ytop, ylx, alw=1.4, ms=22):
    """t(Q) на клетке: xs/ys — линии сетки (первая — ось), pts — график; xl/yl — подписи [(px, текст)]."""
    fig, ax = px.new(box, k=K(W))
    grid(ax, xs, ys[::-1] if ys[0] > ys[-1] else ys)
    axes(ax, O, xend, ytop, alw, ms)
    line(ax, pts, color=SBLUE, lw=2.6, z=4)
    for x, s_ in xl:
        tx(ax, (x, xlab[1]), s_, fs=fs)
    for y, s_ in yl:
        tx(ax, (ylx, y), s_, fs=fs, ha="right")
    tx(ax, xlab[0], xlab[2], fs=fs)
    tx(ax, ylab[0], ylab[1], fs=fs)
    done(fig, name)


# нагревание: 100 → 400 °C за 300 кДж (m = 5 кг, c = 200)
if want("o8_graph_c"):
    Y = [610 - 114.6 * i for i in range(5)]
    tq("o8_graph_c", 2772, (850, 10, 1910, 710), (1030, 610), [1030, 1282, 1534], Y,
       [(1030, Y[1]), (1534, Y[4])], [(974, "0"), (1282, "150"), (1534, "300")], [(Y[k], str(100 * k)) for k in range(1, 5)],
       ((925, 46), "$t$, °C"), ((1790, 668), 666, "$Q$, кДж"), 20, 1809, 16, 989)

# остывание: 400 → 300 °C, отдано 200 кДж (c = 500, m = 4 кг)
if want("o8_graph_mass"):
    Y = [782 - 154.75 * i for i in range(5)]
    tq("o8_graph_mass", 2794, (810, 10, 2010, 885), (1009, 782), [1009, 1306.5, 1604], Y,
       [(1009, Y[4]), (1604, Y[3])], [(961, "0"), (1306.5, "100"), (1604, "200")], [(Y[k], str(100 * k)) for k in range(1, 5)],
       ((900, 47), "$t$, °C"), ((1870, 838), 833, "$Q$, кДж"), 22, 1894, 16, 978)

# 1 кг воды: 20 → 0 °C за 10 мин, кристаллизация до 50 мин, лёд до −20 °C к 55 мин
if want("o8_water_cooling"):
    fig, ax = px.new((55, 55, 1345, 510))
    O = (171.5, 297.5)
    sx, sy = 16.1, 8.0
    P = lambda t, T: (O[0] + sx * t, O[1] - sy * T)  # noqa: E731
    arrow(ax, O, (1271, O[1]), lw=1.6, ms=20, z=3)
    arrow(ax, (O[0], 502), (O[0], 61), lw=1.6, ms=20, z=3)
    ticks_x(ax, [O[0] + sx * 5 * i for i in range(1, 13)], O[1], 8, 1.4)
    ticks_y(ax, [O[1] - sy * T for T in (20, 10, -10, -20)], O[0], 8, 1.4)
    dash(ax, [P(0, -20), P(55, -20)], color=D, lw=1.2, on=6, off=5, z=2)
    dash(ax, [P(55, 0), P(55, -20)], color=D, lw=1.2, on=6, off=5, z=2)
    line(ax, [P(0, 20), P(10, 0), P(50, 0), P(55, -20)], color=SBLUE, lw=2.6, z=4)
    texts(ax, [(O[0] + sx * t, 335, str(t)) for t in (10, 20, 30, 40, 60)], 17)
    texts(ax, [(151, O[1] - sy * T, str(T).replace("-", "−"), D, "right") for T in (20, 0, -20)], 17)
    texts(ax, [(1265, 332, r"$\tau$, мин"), (102, 81, "$t$, °C")], 17)
    done(fig, "o8_water_cooling")

# кристаллическое тело 5 кг: 30 → 80 °C за 300 кДж, плавление до 1050 кДж, жидкость до 100 °C к 1250 кДж
if want("o8_graph_solid_c"):
    fig, ax = px.new((190, 50, 1500, 600))
    O = (276, 537)
    cx, cy = 40.46, 41.2
    GX = [O[0] + cx * i for i in range(27)]
    GY = [O[1] - cy * i for i in range(11)]
    for x in GX[1:]:
        line(ax, [(x, O[1] + 17), (x, GY[10] - 18)], color="#aab4be", lw=1.0, z=1, cap="butt")
    for y in GY[1:]:
        line(ax, [(O[0] - 17, y), (GX[26] + 4, y)], color="#aab4be", lw=1.0, z=1, cap="butt")
    arrow(ax, (O[0] - 17, O[1]), (1399, O[1]), lw=1.4, ms=18, z=3)
    arrow(ax, (O[0], O[1] + 17), (O[0], 62), lw=1.4, ms=18, z=3)
    P = lambda q, T: (O[0] + cx * q / 50, O[1] - cy * T / 10)  # noqa: E731
    line(ax, [P(0, 30), P(300, 80), P(1050, 80), P(1250, 100)], color=SBLUE, lw=2.4, z=4)
    texts(ax, [(O[0] + cx * 3 * k, 583, str(150 * k)) for k in range(1, 9)], 14)
    texts(ax, [(250, GY[10], "100", D, "right"), (250, GY[5], "50", D, "right"), (259, 562, "0"),
               (1438, 565, "$Q$, кДж"), (231, 70, "$t$, °C")], 14)
    done(fig, "o8_graph_solid_c")


def heat_t(name, O, ticks, labels, tl, xtl):
    """T(t) при нагревании с плавлением: площадка между 1-й и 3-й засечками."""
    fig, ax = px.new((O[0] - 92, 10, O[0] + 1150, 890), k=K(2606))
    X = [O[0] + 177.8 * i for i in range(6)]
    axes(ax, O, O[0] + 1040, 15, 1.6, 24)
    ticks_x(ax, X[1:], O[1], 10, 1.6)
    P = [(X[0], 579), (X[1], 371.5), (X[3], 371.5), (X[5], 166)]
    yat = lambda x: P[2][1] + (P[3][1] - P[2][1]) * (x - X[3]) / (X[5] - X[3])  # noqa: E731
    for x in X[1:]:
        dash(ax, [(x, O[1]), (x, 371.5 if x <= X[3] else yat(x))], color="#8a9399", lw=1.2, on=6, off=5, z=2)
    line(ax, P, color=SBLUE, lw=3.0, z=4)
    tx(ax, (O[0] - 42, 848), "0", fs=21)
    for x, s_ in zip(X[1:], labels):
        tx(ax, (x, 848), s_, fs=21)
    tx(ax, (O[0] - 53, 42), "$T$", fs=21)
    tx(ax, (X[5] + xtl, 850), "$t$, мин.", fs=21)
    done(fig, name)


# снег в котелке: плавление 5–15 мин (50 кДж/мин)
if want("o8_snow_kettle"):
    heat_t("o8_snow_kettle", (774.5, 787.5), 5, ["5", "10", "15", "20", "25"], None, 190)

# олово в тигле: плавление 1–3 мин (500 Дж/мин)
if want("o8_tin_crucible"):
    heat_t("o8_tin_crucible", (738.5, 787.5), 1, ["1", "2", "3", "4", "5"], None, 172)


def bars(ax, items, base, lw=2.2):
    for x0, x1, top, fc, ec in items:
        px.poly(ax, [(x0, base), (x0, top), (x1, top), (x1, base)], fc=fc, ec=ec, lw=lw, z=3, closed=False)
        px.rect(ax, x0, top, x1 - x0, base - top, fc=fc, ec="none", lw=0, z=2)


# Q для нагревания тел одинаковой массы: 3 и 6 кДж
if want("o8_diagram_c_ratio"):
    fig, ax = px.new((700, 5, 1930, 1120), k=K(2722))
    Y = [1038 - 151.17 * i for i in range(7)]
    line(ax, [(959.5, Y[6]), (927.5, Y[6]), (927.5, 1038), (1901.5, 1038), (1901.5, 1004)], lw=1.4, z=4)
    line(ax, [(1414.5, 1038), (1414.5, 1004)], lw=1.4, z=4)
    ticks_y(ax, Y[1:6], 927.5, 32, 1.4, left=False)
    bars(ax, [(1053.5, 1333.5, Y[3], LBLUE, SBLUE), (1514, 1793.5, Y[6], LGREEN, GREEN)], 1038, lw=2.6)
    texts(ax, [(857, Y[k], str(k)) for k in range(7)], 20)
    texts(ax, [(1197, 1089, "1"), (1655, 1089, "2"), (826, 42, "$Q$, кДж")], 20)
    done(fig, "o8_diagram_c_ratio")

# Q для испарения: 3 и 9 кДж
if want("o8_diagram_vapor"):
    fig, ax = px.new((590, 5, 1790, 1120), k=K(2342))
    Y = [1035 - 90.65 * i for i in range(11)]
    line(ax, [(803.5, Y[10]), (803.5, 1035), (1777, 1035)], lw=1.4, z=4)
    ticks_y(ax, Y[1:], 803.5, 33, 1.4, right=False)
    bars(ax, [(904.5, 1194.5, Y[3], LBLUE, SBLUE), (1383, 1673, Y[9], LGREEN, GREEN)], 1035, lw=1.8)
    texts(ax, [(749, Y[k], str(k), D, "right") for k in (2, 4, 6, 8, 10)], 22)
    texts(ax, [(739, 1087, "0"), (1044, 1088, "1"), (1531, 1088, "2"), (704, 40, "$Q$, кДж")], 22)
    done(fig, "o8_diagram_vapor")

# нагревание 1 кг на 10 °C и плавление 100 г: вещество 1 — 2 и 6 кДж, вещество 2 — 4 и 9 кДж
if want("o8_diagram_heat_melt"):
    fig, ax = px.new((150, 15, 1380, 690))
    Y = [637.5 - 55 * i for i in range(11)]
    for y in Y[1:10]:
        line(ax, [(249.5, y), (1005.5, y)], color=GRID, lw=1.0, z=1, cap="butt")
    px.rect(ax, 249.5, Y[10], 756, 550, fc="none", ec=D, lw=1.2, z=4)
    line(ax, [(249.5, 637.5), (1005.5, 637.5)], lw=1.8, z=4, cap="butt")
    HEAT, MELT = MARK, "#2563eb"
    for x0, x1, v, c in ((362, 444, 2, HEAT), (444, 526, 6, MELT), (690, 772, 4, HEAT), (772, 854, 9, MELT)):
        px.rect(ax, x0, Y[v], x1 - x0, 637.5 - Y[v], fc=c, ec=D, lw=1.2, z=3)
    for y, c, s_ in ((217, HEAT, "нагревание"), (300, MELT, "плавление")):
        px.rect(ax, 1073, y - 21, 73, 42, fc=c, ec=D, lw=1.2, z=3)
        tx(ax, (1179, y), s_, fs=17, ha="left")
    texts(ax, [(241, Y[k], str(k), D, "right") for k in range(1, 11)], 17)
    texts(ax, [(228, 658, "0"), (426, 662, "вещество №1"), (771, 666, "вещество №2"), (226, 38, "$Q$, кДж")], 17)
    done(fig, "o8_diagram_heat_melt")


# ═════════════ ОГЭ №9: шарики на ручке и на подставках ═════════════

def charged(ax, c, sign, r=46, lw=2.3):
    ball(ax, c, r, fc="white", ec=D, lw=lw, z=4)
    line(ax, [(c[0] - 21, c[1]), (c[0] + 21, c[1])], lw=lw * 1.6, z=5, cap="butt")
    if sign > 0:
        line(ax, [(c[0], c[1] - 21), (c[0], c[1] + 21)], lw=lw * 1.6, z=5, cap="butt")


def balls9(name, dy, charges, labels):
    fig, ax = px.new((440, 5 + dy, 2470, 320 + dy), k=K(2818))
    xs = (613 - 28, 1401 - 28, 2247 - 28) if dy else (613, 1401, 2247)
    y = 143 + dy
    for i, (x, q) in enumerate(zip(xs, charges)):
        charged(ax, (x, y), q)
        if i == 0:
            u = (-0.707, 0.707)
            line(ax, [(x + u[0] * 50, y + u[1] * 50), (x - 117, y + 121)], lw=4.6, z=3)
        else:
            line(ax, [(x - 2, y + 50), (x - 2, y + 157)], lw=4.6, z=3, cap="butt")
            px.poly(ax, [(x - 42, y + 149), (x + 38, y + 149), (x + 38, y + 165), (x - 42, y + 165)], fc=D, ec=D,
                    lw=1.5, z=3)
        tx(ax, (x - 2, y - 106), str(i + 1), fs=18)
    for (lx, s_) in labels:
        tx(ax, (lx, y + 36), s_, fs=18)
    done(fig, name)


if want("o9_balls"):
    balls9("o9_balls", 0, (1, -1, 1), [(745, "$+q$"), (1280, "$-q$"), (2110, "$+2q$")])
if want("o9_balls_ratio"):
    balls9("o9_balls_ratio", 4, (1, -1, 1), [(713, "$+2q$"), (1520, "$-4q$"), (2366, "$+2q$")])


# ═════════════ ОГЭ №10: магниты, стрелки, шкала волн ═════════════

def needle(ax, c, ang, half, w, axis_line=False, pivot=0, lw=1.6):
    """Магнитная стрелка: S-половина красная, N — синяя; ang — направление S→N (градусы, 0 — вправо, 90 — вверх)."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    n = (-u[1], u[0])
    S = (c[0] - u[0] * half, c[1] - u[1] * half)
    N = (c[0] + u[0] * half, c[1] + u[1] * half)
    s1 = (c[0] + n[0] * w, c[1] + n[1] * w)
    s2 = (c[0] - n[0] * w, c[1] - n[1] * w)
    px.poly(ax, [S, s1, s2], fc=RED, ec="none", lw=0, z=4)
    px.poly(ax, [N, s1, s2], fc=SBLUE, ec="none", lw=0, z=4)
    px.poly(ax, [S, s1, N, s2], fc="none", ec=D, lw=lw, z=5)
    if axis_line:
        line(ax, [S, N], lw=lw * 0.8, z=5)
    else:
        line(ax, [s1, s2], lw=lw * 0.8, z=5)
    if pivot:
        px.dot(ax, c, pivot, color=D, z=6)


def magnet(ax, x0, x1, y0, y1, xm, left, fs, lw=1.8, lab_y=None):
    """Полосовой магнит; left — полюс слева ('N' или 'S')."""
    cl, cr = (SBLUE, RED) if left == "N" else (RED, SBLUE)
    px.rect(ax, x0, y0, xm - x0, y1 - y0, fc=cl, ec="none", lw=0, z=6)
    px.rect(ax, xm, y0, x1 - xm, y1 - y0, fc=cr, ec="none", lw=0, z=6)
    px.rect(ax, x0, y0, x1 - x0, y1 - y0, fc="none", ec=D, lw=lw, z=7)
    line(ax, [(xm, y0), (xm, y1)], lw=lw, z=7, cap="butt")
    if lab_y is not None:
        right = "S" if left == "N" else "N"
        tx(ax, ((x0 + xm) / 2, lab_y), f"${left}$", fs=fs, z=9)
        tx(ax, ((xm + x1) / 2, lab_y), f"${right}$", fs=fs, z=9)


# стрелки вокруг полосового магнита (S слева, N справа); неверно стоит стрелка 3
if want("o10_magnet_needles"):
    fig, ax = px.new((370, 10, 2170, 875), k=K(2550))
    magnet(ax, 940, 1596, 443, 511, 1267.5, "S", 21)
    for c, ang, hf in (((693, 136), -45.5, 160), ((575, 477), 0, 161), ((1951, 477), 0, 161),
                       ((1281, 742.5), 0, 162)):
        needle(ax, c, ang, hf, 36, axis_line=True, pivot=10, lw=1.4)
    texts(ax, [(1026, 400, "$S$"), (1495, 399, "$N$"), (528, 61, "$S$"), (744, 66, "1"), (852, 231, "$N$"),
               (401, 429, "$S$"), (751, 428, "$N$"), (576.5, 578, "2"), (1777, 429, "$S$"), (2127, 428, "$N$"),
               (1966.5, 580, "4"), (1105, 695, "$S$"), (1455, 694, "$N$"), (1278, 841.5, "3")], 21)
    done(fig, "o10_magnet_needles")


def field(name, box, W, mag, pts, labels, fs, arrows=False):
    import json
    data = json.load(open(os.path.join(HERE, "data", "o10_field_lines.json"), encoding="utf-8"))
    fig, ax = px.new(box, k=K(W))
    x0, x1, y0, y1, xm = mag

    def near_mag(p):
        return x0 - 30 <= p[0] <= x1 + 30 and y0 - 30 <= p[1] <= y1 + 30

    for L in data[name]:
        L = [tuple(p) for p in L]
        # концы у магнита продлеваем внутрь (магнит рисуется поверх)
        for end in (0, -1):
            p, q = L[end], L[end + 1 if end == 0 else end - 1]
            if near_mag(p):
                d = math.dist(p, q)
                ext = (p[0] + (p[0] - q[0]) / d * 25, p[1] + (p[1] - q[1]) / d * 25)
                L = [ext] + L if end == 0 else L + [ext]
        sm = gsmooth(L)
        line(ax, sm, lw=1.25, z=3)
        if arrows:
            # ориентация: от N к S (снаружи магнита)
            a_n = near_mag(L[0]) and L[0][0] < xm
            b_s = near_mag(L[-1]) and L[-1][0] > xm
            a_s = near_mag(L[0]) and L[0][0] > xm
            fwd = a_n or b_s or not a_s
            for h in data[name + "_heads"]:
                ds = [math.dist(h, p) for p in sm]
                i = min(range(len(sm)), key=ds.__getitem__)
                if ds[i] > 12:
                    continue
                j0, j1 = max(0, i - 4), min(len(sm) - 1, i + 4)
                v = (sm[j1][0] - sm[j0][0], sm[j1][1] - sm[j0][1])
                if not fwd:
                    v = (-v[0], -v[1])
                n_ = math.hypot(*v)
                u = (v[0] / n_, v[1] / n_)
                arrow(ax, (sm[i][0] - u[0] * 14, sm[i][1] - u[1] * 14), (sm[i][0] + u[0] * 16, sm[i][1] + u[1] * 16),
                      lw=1.2, ms=26, z=4)
    magnet(ax, x0, x1, y0, y1, xm, "N", fs, lab_y=(y0 + y1) / 2 + 2)
    for p in pts:
        ball(ax, p, 12, fc="#9aa3ab", ec=D, lw=1.2, z=8)
    texts(ax, labels, fs)
    done(fig, name)


if want("o10_magnet_points"):
    field("o10_magnet_points", (790, 10, 1840, 765), 2658, (1136, 1604, 323, 444, 1370),
          [(850, 383.5), (1377, 100), (1377, 583.5)], [(849, 328, "1"), (1431, 104, "2"), (1328, 575, "3")], 22)
if want("o10_magnet_points_sol"):
    field("o10_magnet_points_sol", (480, 8, 1620, 800), 2282, (876, 1376, 337, 468, 1126),
          [(571.5, 401), (1136.6, 102), (1134, 615.5)], [(512.6, 403, "1"), (1193.5, 99, "2"), (1080, 615, "3")], 22,
          arrows=True)


def dashed_circle(ax, c, r, lw, on, off, color=D):
    pts = [(c[0] + r * math.cos(t * math.pi / 180), c[1] + r * math.sin(t * math.pi / 180)) for t in range(0, 361, 2)]
    dash(ax, pts, color=color, lw=lw, on=on, off=off, z=2)


def wire_dot(ax, c, r, lw):
    ball(ax, c, r, fc="white", ec=D, lw=lw, z=4)
    px.dot(ax, c, r * 0.2, color=D, z=5)


# проводник с током к нам и четыре стрелки на окружности; верно стоит стрелка 4
if want("o10_wire_needles"):
    fig, ax = px.new((715, 0, 1850, 1120), k=K(2550))
    C = (1259.5, 568.5)
    dashed_circle(ax, C, 412, 1.0, 7, 8)
    wire_dot(ax, C, 54, 1.4)
    needle(ax, (1265.6, 158.5), -90, 129, 43, lw=1.4)       # S вверху
    needle(ax, (847, 571.5), -90, 129, 43, lw=1.4)          # S вверху, N вниз
    needle(ax, (1671.5, 566.5), 0, 129, 43, lw=1.4)         # S слева
    needle(ax, (1250, 980.5), 180, 129, 43, lw=1.4)         # S справа
    texts(ax, [(1201, 39, "$S$"), (1360, 87, "1"), (1335, 264.6, "$N$"), (784.6, 458, "$S$"), (754.5, 570, "4"),
               (927, 661, "$N$"), (1716, 459, "2"), (1537, 628.6, "$S$"), (1794, 627, "$N$"), (1114, 1045, "$N$"),
               (1251, 1080, "3"), (1371.5, 1047, "$S$"), (1152, 486, "$I$")], 24)
    done(fig, "o10_wire_needles")

# проводник 1 и стрелка 2 (N вниз); при токе к нам стрелка развернётся на 180°
if want("o10_wire_turn"):
    fig, ax = px.new((395, 20, 830, 335))
    C = (560.5, 176.5)
    dashed_circle(ax, C, 149, 1.5, 7, 7)
    ball(ax, C, 26, fc="white", ec=D, lw=1.6, z=4)
    needle(ax, (733, 177), -90, 95, 23, lw=1.5)
    texts(ax, [(585, 121, "1"), (771, 69, "$S$"), (792, 178, "2"), (772, 279, "$N$")], 24)
    done(fig, "o10_wire_turn")


# шкала электромагнитных волн: 1 — радио, 2 — ИК, видимый свет, 3 — УФ, 4 — рентген, 5 — гамма
if want("o10_em_scale"):
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap
    fig, ax = px.new((420, 10, 2560, 720), k=K(2982))
    lim = (ax.get_xlim(), ax.get_ylim())
    X0, X1, Y0, Y1 = 461, 2215, 26.5, 122.5
    prof = [(461, 15), (573, 105), (577, 128), (1300, 74), (1341, 80), (1557, 225), (1600, 255), (1665, 255),
            (1777, 180), (1885, 105), (2101, 30), (2215, 25)]
    xs = np.linspace(X0, X1, 900)
    v = np.interp(xs, [p[0] for p in prof], [p[1] for p in prof]) / 255.0
    cmap = LinearSegmentedColormap.from_list("ink", [D, "#ffffff"])
    ax.imshow(v[None, :], extent=(X0, X1, Y1, Y0), cmap=cmap, vmin=0, vmax=1, aspect="auto", zorder=1,
              interpolation="bilinear")
    ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1])  # noqa: E702
    DIV = [X0 + (X1 - X0) / 16 * k for k in range(17)]
    for x in DIV[1:-1]:
        line(ax, [(x, Y0), (x, Y1)], lw=2.2, z=3, cap="butt")
    px.rect(ax, X0, Y0, X1 - X0, Y1 - Y0, fc="none", ec=D, lw=2.4, z=4)
    labs = ["30 кГц", "300 кГц", "3 МГц", "30 МГц", "300 МГц", "3 ГГц", "30 ГГц", "300 ГГц"] + \
        [r"$3\cdot10^{%d}$ ГГц" % p for p in (3, 4, 5, 6)]
    for k, s_ in enumerate(labs):
        ax.text(DIV[k], 138, s_, rotation=90, ha="center", va="top", fontsize=13, color=D, zorder=8)
    ax.text(DIV[14], 138, r"$3\cdot10^{9}$ ГГц", rotation=90, ha="center", va="top", fontsize=13, color=D, zorder=8)
    BL = 1.1

    def bracket(xa, xb, y, xn, h, lab=None, ly=None):
        d = h * 1.0
        line(ax, [(xa, y), (xn - h, y), (xn, y + d), (xn + h, y), (xb, y)], lw=BL, z=3, cap="butt")
        if lab:
            tx(ax, (xn, ly), lab, fs=14)

    for x, yb in ((1377, 406.5), (1281.5, 518), (1581.5, 518), (1625.5, 518), (1813.5, 518), (1725.5, 418.5),
                  (2147.5, 418.5), (2035.5, 214)):
        line(ax, [(x, Y1 + 1), (x, yb)], lw=BL, z=3, cap="butt")
    bracket(461, 1377, 406.5, 881, 26, "1", 482)
    bracket(1281.5, 1581.5, 518, 1409, 18, "2", 577.6)
    bracket(1581.5, 1625.5, 518, 1606.5, 8)
    line(ax, [(1606.5, 531), (1606.5, 658)], lw=BL, z=3, cap="butt")
    bracket(1625.5, 1813.5, 518, 1718, 18, "3", 580.7)
    bracket(1725.5, 2147.5, 418.5, 1918, 23, "4", 480.5)
    bracket(2035.5, 2319, 214, 2183, 14, "5", 264)
    tx(ax, (1616, 690), "Видимый свет", fs=14)
    tx(ax, (2249, 118), r"частота $\nu$", fs=14, ha="left")
    done(fig, "o10_em_scale")


# ═════════════ ОГЭ №11: фрагмент таблицы Менделеева ═════════════

if want("o11_table"):
    fig, ax = px.new((40, 15, 2695, 285), k=K(2746))
    XS = [51.5 + 375.71 * i for i in range(8)]
    px.rect(ax, XS[0], 24.5, XS[7] - XS[0], 251, fc="none", ec=D, lw=1.6, z=3)
    for x in XS[1:-1]:
        line(ax, [(x, 24.5), (x, 275.5)], lw=1.6, z=3, cap="butt")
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
    done(fig, "o11_table")


# ═════════════ ОГЭ №12: механика ═════════════

def along(c, ang, L):
    """Точка на расстоянии L от c в направлении ang (градусы экрана как в математике: 0 — вправо, 90 — вверх)."""
    a = math.radians(ang)
    return (c[0] + L * math.cos(a), c[1] - L * math.sin(a))


# брусок скользит с ускорением вниз; силы N, mg, Fтр (вверх по склону), ускорение a
if want("o12_block_down_friction"):
    fig, ax = px.new((540, 10, 1150, 500))
    A = math.degrees(math.atan2(344, 571))
    px.poly(ax, [(557, 480), (1128, 136), (1128, 480)], fc="none", ec=D, lw=1.5, z=2)
    C = (857.1, 231.7)
    px.rrect(ax, C, 172, 114, A, fc=MARK, ec=D, lw=1.5, z=3)
    arrow(ax, C, along(C, 90 + A, 195), lw=2.4, ms=34, z=6)
    arrow(ax, C, (C[0], 441), lw=2.4, ms=34, z=6)
    arrow(ax, C, along(C, A, 92), lw=2.4, ms=34, z=6)
    arrow(ax, (737, 324), along((737, 324), 180 + A, 152), lw=2.4, ms=34, z=6)
    px.dot(ax, C, 7)
    texts(ax, [(825, 55, r"$\vec{N}$"), (972, 122, r"$\vec{F}_{\mathrm{тр}}$"), (660, 318, r"$\vec{a}$"),
               (933, 398, r"$m\vec{g}$")], 28)
    done(fig, "o12_block_down_friction")

# брусок скользит вверх по склону: v0 вверх, Fтр вниз по склону
if want("o12_block_up"):
    fig, ax = px.new((445, 15, 960, 365))
    A = -math.degrees(math.atan2(290.5, 488.5))
    px.poly(ax, [(459.5, 62), (459.5, 352.5), (948, 352.5)], fc="none", ec=D, lw=1.4, z=2)
    C = (644.6, 137.75)
    px.rrect(ax, C, 98, 59, A, fc=RFILL, ec=D, lw=1.4, z=3)
    arrow(ax, C, along(C, 90 + A, 95), lw=1.8, ms=22, z=6)
    arrow(ax, C, along(C, A, 96), lw=1.8, ms=22, z=6)
    arrow(ax, C, (C[0], 262), lw=1.8, ms=22, z=6)
    arrow(ax, (908, 272), along((908, 272), 180 + A, 68), lw=1.8, ms=22, z=6)
    px.dot(ax, C, 5)
    texts(ax, [(722, 52, r"$\vec{N}$"), (762, 163, r"$\vec{F}_{\mathrm{тр}}$"), (676, 288, r"$m\vec{g}$"),
               (897, 238, r"$\vec{v}_0$")], 19)
    done(fig, "o12_block_up")

# вращающийся диск: A дальше от оси, чем B
if want("o12_disk"):
    fig, ax = px.new((570, 5, 1080, 492))
    O = (833.5, 246.6)
    ball(ax, O, 233.5, fc="none", ec=D, lw=1.5, z=2)
    pts = [(O[0] + 260 * math.cos(math.radians(t)), O[1] + 260 * math.sin(math.radians(t)))
           for t in [196.3 + (240.5 - 196.3) * i / 40 for i in range(41)]]
    line(ax, pts, color=SBLUE, lw=1.6, z=3)
    end = (O[0] + 260 * math.cos(math.radians(244.5)), O[1] + 260 * math.sin(math.radians(244.5)))
    arrow(ax, pts[-1], end, color=SBLUE, lw=1.6, ms=24, z=3)
    for c in (O, (886.4, 187), (973.5, 380)):
        ball(ax, c, 9.5, fc=SBLUE, ec=D, lw=1.2, z=5)
    texts(ax, [(789.6, 247, "$O$"), (845.5, 183, "$B$"), (934, 384.7, "$A$")], 24, color=SBLUE)
    done(fig, "o12_disk")


def dyn_water(name, dx, up):
    """Груз на динамометре наполовину в воде; стрелка — направление движения."""
    fig, ax = px.new((930 + dx, 5, 1500 + dx, 1225), k=K(2494))
    xc = 1214.5 + dx
    px.rect(ax, 1173 + dx, 13.5, 83, 387, fc="white", ec=D, lw=1.4, z=3)
    zz = [(xc, 13.5), (xc, 32)]
    ys = [47, 65, 88, 106, 130, 150, 170, 189, 210, 228]
    for i, y in enumerate(ys):
        zz.append((1188.6 + dx if i % 2 == 0 else 1244.5 + dx, y))
    zz += [(xc, 265), (xc, 658.5)]
    line(ax, zz, lw=1.4, z=4)
    px.rect(ax, 1099.5 + dx, 752.5, 233, 429, fc="#dbeafe", ec="none", lw=0, z=1)
    px.rect(ax, 1173 + dx, 658.5, 83, 293.5, fc="white", ec=D, lw=1.4, z=4)
    px.rect(ax, 1173 + dx, 752.5, 83, 199.5, fc="#bfdbfe", ec="none", lw=0, z=4)
    px.rect(ax, 1173 + dx, 658.5, 83, 293.5, fc="none", ec=D, lw=1.4, z=5)
    line(ax, [(1099.5 + dx, 752.5), (1332.5 + dx, 752.5)], color=SBLUE, lw=1.2, z=2, cap="butt")
    line(ax, [(1099.5 + dx, 685), (1099.5 + dx, 1181.5), (1332.5 + dx, 1181.5), (1332.5 + dx, 685)], lw=1.4, z=3)
    for x, y in ((1116, 791), (1276, 823), (1116, 887), (1286, 925.5), (1118, 971.5), (1267, 999), (1198, 1051.5),
                 (1123, 1088.5), (1278, 1131.5), (1196, 1141.5)):
        if 1173 - 30 < x < 1256 and y < 952:
            continue
        line(ax, [(x + dx, y), (x + 30 + dx, y)], color=SBLUE, lw=1.1, z=2, cap="butt")
        line(ax, [(x + 7 + dx, y + 12.5), (x + 37 + dx, y + 12.5)], color=SBLUE, lw=1.1, z=2, cap="butt")
    px.hatch(ax, 946 + dx, 1486 + dx, 1181.5, below=True, step=45, L=30, lw=1.4, hlw=1.2)
    x = 1397 + dx
    arrow(ax, (x, 622) if up else (x, 397), (x, 397) if up else (x, 622), lw=1.2, ms=22, z=5)
    done(fig, name)


if want("o12_dyn_lift"):
    dyn_water("o12_dyn_lift", 0, True)
if want("o12_dyn_lower"):
    dyn_water("o12_dyn_lower", 8, False)

# маятник: груз в точке А (ниже), Б — дальше от равновесия и выше
if want("o12_pendulum_ab"):
    fig, ax = px.new((770, 5, 1930, 1105), k=K(2776))
    P = (1301.5, 22)
    R = 1000
    arc = [(P[0] + R * math.sin(math.radians(t)), P[1] + R * math.cos(math.radians(t)))
           for t in [-30.9 + (30.0 + 30.9) * i / 120 for i in range(121)]]
    dash(ax, arc, color="#8a9399", lw=1.2, on=8, off=6, z=1)
    dash(ax, [P, (P[0], P[1] + R)], color="#8a9399", lw=1.2, on=8, off=6, z=1)
    B = (1802, 889)
    A_ = (1553.5, 989)
    dash(ax, [P, B], color="#8a9399", lw=1.2, on=8, off=6, z=2)
    line(ax, [P, A_], lw=1.3, z=3)
    ball(ax, B, 47, fc="#e2e8f0", ec="#8a9399", lw=1.3, z=4)
    ball(ax, A_, 50, fc="#64748b", ec=D, lw=1.4, z=4)
    px.dot(ax, P, 7)
    texts(ax, [(1599, 1078, "А"), (1886, 948, "Б")], 22)
    done(fig, "o12_pendulum_ab")

# сосуд 1 (прямой) и сосуд 2 (сужается кверху), площади дна одинаковы
if want("o12_two_vessels"):
    fig, ax = px.new((375, 10, 2380, 800), k=K(2842))
    px.rect(ax, 398, 343.5, 514, 345.5, fc="#dbeafe", ec="none", lw=0, z=1)
    line(ax, [(398, 343.5), (912, 343.5)], color=SBLUE, lw=1.2, z=2, cap="butt")
    line(ax, [(398, 18), (398, 689), (912, 689), (912, 18)], lw=1.5, z=3)
    c2, hb, ht = 2093.5, 257, 95
    k = (hb - ht) / 671
    wl = hb - k * (689 - 239.5)
    px.poly(ax, [(c2 - hb, 689), (c2 - wl, 239.5), (c2 + wl, 239.5), (c2 + hb, 689)], fc="#dbeafe", ec="none", lw=0,
            z=1)
    line(ax, [(c2 - wl, 239.5), (c2 + wl, 239.5)], color=SBLUE, lw=1.2, z=2, cap="butt")
    line(ax, [(c2 - ht, 18), (c2 - hb, 689), (c2 + hb, 689), (c2 + ht, 18)], lw=1.5, z=3)
    texts(ax, [(655, 760, "сосуд 1"), (2090, 760, "сосуд 2")], 22)
    done(fig, "o12_two_vessels")


# ═════════════ ОГЭ №13: цепи ═════════════

def wires(ax, *paths, lw=1.4):
    for p in paths:
        line(ax, p, lw=lw, z=2)


def resistor(ax, x0, y0, x1, y1, lw=1.4, fc="white", ec=D, label=None, fs=None):
    px.rect(ax, x0, y0, x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, z=4)
    if label:
        tx(ax, ((x0 + x1) / 2, (y0 + y1) / 2), label, fs=fs)


def battery(ax, x_long, y0l, y1l, x_short, y0s, y1s, lw=1.4):
    line(ax, [(x_long, y0l), (x_long, y1l)], lw=lw, z=4, cap="butt")
    line(ax, [(x_short, y0s), (x_short, y1s)], lw=lw * 3.2, z=4, cap="butt")


def key(ax, p0, p1, lw=1.4):
    line(ax, [p0, p1], lw=lw, z=4)
    px.dot(ax, p0, 3 + lw * 2)


def terminal(ax, c, r=12, lw=1.4):
    ball(ax, c, r, fc="white", ec=D, lw=lw, z=5)
    line(ax, [(c[0] - 1.6 * r, c[1] + 1.4 * r), (c[0] + 1.6 * r, c[1] - 1.4 * r)], lw=lw, z=6)


def ammeter(ax, c, r, label, fs, lw=1.4):
    ball(ax, c, r, fc="white", ec=D, lw=lw, z=4)
    tx(ax, c, label, fs=fs)


# участок AB: A2, R, параллельно (R + A1) и ключ К
if want("o13_ammeters_key"):
    fig, ax = px.new((550, 45, 2090, 545), k=K(2646))
    Y = 311.5
    wires(ax, [(677, Y), (806, Y)], [(924, Y), (1053.5, Y)], [(1221.5, Y), (1347.5, Y)],
          [(1847.5, Y), (2009, Y)], [(1347.5, 173.5), (1347.5, 449.5), (1628, 449.5)],
          [(1347.5, 173.5), (1437.5, 173.5)], [(1605.5, 173.5), (1663, 173.5)], [(1781, 173.5), (1847.5, 173.5),
                                                                              (1847.5, 449.5), (1712, 449.5)])
    resistor(ax, 1053.5, 269.5, 1221.5, 357.5)
    resistor(ax, 1437.5, 125.5, 1605.5, 213.5)
    ammeter(ax, (865, Y), 59, "$A_2$", 22)
    ammeter(ax, (1722, 173.5), 59, "$A_1$", 22)
    key(ax, (1628, 449.5), (1700, 400))
    for p in ((1347.5, Y), (1847.5, Y)):
        px.dot(ax, p, 9)
    terminal(ax, (677, Y))
    terminal(ax, (2009, Y))
    texts(ax, [(1137, 228, "$R$"), (1521, 84, "$R$"), (592.5, 311, "$A$"), (2057, 309, "$B$"), (1675, 513, "К")],
          22)
    done(fig, "o13_ammeters_key")

# источник, резисторы 1 и 2, ключ К параллельно резистору 2
if want("o13_key_short"):
    fig, ax = px.new((975, 5, 1925, 640), k=K(2902))
    Y = 379.5
    wires(ax, [(1315.5, 87.5), (995.5, 87.5), (995.5, Y), (1110.5, Y)], [(1359.5, 87.5), (1903.5, 87.5),
                                                                          (1903.5, 579.5), (1745, 579.5)],
          [(1343.5, Y), (1567.5, Y)], [(1800.5, Y), (1903.5, Y)], [(1449.5, Y), (1449.5, 579.5), (1622, 579.5)])
    battery(ax, 1359.5, 13, 162, 1315.5, 57, 122)
    resistor(ax, 1110.5, 335.5, 1343.5, 424.5, fc=LBLUE, ec=SBLUE, lw=1.6, label="1", fs=24)
    resistor(ax, 1567.5, 335.5, 1800.5, 424.5, fc=LBLUE, ec=SBLUE, lw=1.6, label="2", fs=24)
    key(ax, (1622, 579.5), (1725, 528))
    for p in ((1449.5, Y), (1903.5, Y)):
        px.dot(ax, p, 9)
    tx(ax, (1684, 604), "К", fs=24)
    done(fig, "o13_key_short")

# резистор 1, реостат (левый конец и ползунок); резистор 2 подключают параллельно резистору 1
if want("o13_parallel_add"):
    fig, ax = px.new((425, 40, 935, 380))
    Y = 237.5
    wires(ax, [(666, 85.5), (441.5, 85.5), (441.5, Y), (529.5, Y)], [(692.5, 85.5), (918.5, 85.5), (918.5, 230.5),
                                                                       (864.5, 230.5), (864.5, 141.5), (777, 141.5),
                                                                       (777, 175)],
          [(648, Y), (700.5, Y)], lw=1.8)
    arrow(ax, (777, 170), (777, 213), lw=1.8, ms=18, z=5)
    battery(ax, 666, 51, 122, 692.5, 64, 106, lw=1.8)
    resistor(ax, 529.5, 213, 648, 262, lw=1.8, label="1", fs=17)
    resistor(ax, 700.5, 213, 818.5, 262, lw=1.8)
    resistor(ax, 529.5, 321.5, 648, 367.5, lw=1.8, label="2", fs=17)
    for xa, xr in ((503.5, 529.5), (674.5, 648)):
        line(ax, [(xr, 344.5), (xa, 344.5), (xa, 312)], lw=1.4, z=2)
        arrow(ax, (xa, 312), (xa, 283), lw=1.4, ms=16, z=5)
        dash(ax, [(xa, Y), (xa, 276)], color=D, lw=1.2, on=5, off=4, z=2)
    texts(ax, [(494, 203, "A"), (673, 208, "B")], 20)
    done(fig, "o13_parallel_add")

# резистор 1 и реостат 2: ток идёт от левого конца реостата к ползунку
if want("o13_rheostat_left"):
    fig, ax = px.new((625, 0, 1810, 520), k=K(2430))
    Y = 453.5
    wires(ax, [(1167.5, 123), (646.5, 123), (646.5, Y), (750, Y)], [(1215.5, 123), (1789.5, 123), (1789.5, Y),
                                                                      (1705.5, Y), (1705.5, 280.5), (1377.5, 280.5),
                                                                      (1377.5, 350)],
          [(1062, Y), (1220, Y)])
    arrow(ax, (1377.5, 340), (1377.5, 403), lw=1.4, ms=26, z=5)
    battery(ax, 1167.5, 9, 238, 1215.5, 73, 174)
    resistor(ax, 750, 403, 1062, 505, fc=LBLUE, ec=SBLUE, lw=2.2, label="1", fs=25)
    resistor(ax, 1220, 403, 1532, 505, fc=LBLUE, ec=SBLUE, lw=2.2, label="2", fs=25)
    done(fig, "o13_rheostat_left")

# электромагнит с рукой, аккумулятором и реостатом — рисованная иллюстрация, оставляем
if want("o13_electromagnet"):
    keep("o13_electromagnet")
