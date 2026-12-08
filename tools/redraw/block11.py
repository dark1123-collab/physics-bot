"""Блок 11: ОГЭ №16–18 — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)): расположение, пропорции и подписи как в
оригинале. Результат — tools/redraw/preview/ (имена как в images/).
Чистые векторные схемы в палитре ФИПИ и рисованные иллюстрации оставлены как есть.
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



# ═════════════ оригиналы: чистые векторные схемы в палитре ФИПИ и рисованные иллюстрации — оставляем ═════════════
for _n in ("o16_electroscope", "o16_induction", "o16_oersted", "o16_two_liquids",
           "o17_archimedes", "o17_current_work", "o17_density", "o17_fixed_pulley", "o17_friction_coef",
           "o17_friction_work", "o17_lens_power", "o17_lever", "o17_moving_pulley", "o17_ohm_law", "o17_power",
           "o17_resistance", "o17_spring_stiffness", "o18_paper_blow", "o18_tube_dynamometer"):
    if want(_n):
        keep(_n)


# ═════════════ ОГЭ №18: графики ═════════════

# охлаждение железа: площадки 1539, 1392, 911, 768 °C — шкала температур равномерная от 0
if want("o18_iron_cooling"):
    fig, ax = px.new((540, 10, 1130, 615))
    O = (669, 555)
    s = (O[1] - 104.5) / 1539

    def Y(t):
        return O[1] - s * t
    axes(ax, O, 1083, 16, 1.5, 22)
    T = (1539, 1392, 911, 768)
    X = ((709, 757), (766, 837), (872, 923), (943, 1010))
    for t, (x0, _) in zip(T, X):
        line(ax, [(O[0] - 12, Y(t)), (O[0], Y(t))], lw=1.5, z=3, cap="butt")
        dash(ax, [(O[0], Y(t)), (x0, Y(t))], color=D, lw=1.2, on=3.5, off=3, z=2)
        tx(ax, (657, Y(t) + 1), str(t), fs=18.5, ha="right")
    P = [(691, 48)]
    for t, (x0, x1) in zip(T, X):
        P += [(x0, Y(t)), (x1, Y(t))]
    P.append((1034, 505))
    line(ax, P, lw=2.0, z=4)
    texts(ax, [(612, 42, "$t$, °C"), (648, 587, "0"), (1060, 585, r"$\tau$, мин")], 18.5)
    done(fig, "o18_iron_cooling")

# нагревание четырёх веществ: 1, 2 — с площадкой плавления, 3 — аморфное (без площадки), 4 — площадка в начале
if want("o18_amorphous_graph"):
    k = K(2898)
    fig, ax = px.new((860, 30, 2040, 910), k=k)
    O = (1058, 826)
    axes(ax, O, 1805, 83, 1.1, 18)
    lw = 1.5
    line(ax, [(1060, 764), (1188, 594), (1375, 594)], color=SBLUE, lw=lw, z=4)
    line(ax, [(1060, 652), (1192, 514), (1291, 514), (1364, 414)], color=SBLUE, lw=lw, z=4)
    line(ax, smooth([(1060, 534), (1150, 497), (1215, 461), (1282, 388), (1343, 295)]), color=SBLUE, lw=lw, z=4)
    line(ax, [(1060, 348), (1223, 348)] + smooth([(1223, 348), (1258, 322), (1280, 282), (1286, 233)])[1:],
         color=SBLUE, lw=lw, z=4)
    texts(ax, [(1311, 199, "(4)"), (1387, 290, "(3)"), (1407, 410, "(2)"), (1422, 598, "(1)")], 14.5)
    texts(ax, [(955, 70, "$t$, °C"), (1915, 866, r"$\tau$, мин")], 16.5)
    done(fig, "o18_amorphous_graph")

# скорости сейсмических волн по глубине: шкалы равномерные, правый край рамки — центр Земли (6371 км),
# граница ядра — 2900 км (там P-волна резко замедляется, S-волна обрывается)
if want("o18_seismic_core"):
    k = K(2778)
    fig, ax = px.new((450, 0, 2190, 1231), k=k)
    L, R, T, B = 832.5, 2071, 59.5, 854.5
    sx, sv = (R - L) / 6371, 55.0

    def P(d, v):
        return (L + sx * d, B - sv * v)
    px.rect(ax, L, T, R - L, B - T, fc="none", lw=1.2, z=3)
    for v in (4, 8, 12):
        y = B - sv * v
        line(ax, [(812, y), (854, y)], lw=1.2, z=3, cap="butt")
        tx(ax, (790, y + 3), str(v), fs=17.5, ha="right")
    for d in (2000, 4000, 6000):
        x = L + sx * d
        line(ax, [(x, 833), (x, 875)], lw=1.2, z=3, cap="butt")
        tx(ax, (x, 914), str(d), fs=17.5)
    tx(ax, (774, 914), "0", fs=17.5)
    CORE = 2900
    pw = smooth([P(*q) for q in ((0, 8.0), (250, 8.2), (550, 8.9), (950, 10.1), (1450, 11.6), (2000, 12.6),
                                 (2500, 13.1), (CORE, 13.2))], 10)
    pw += [P(CORE, 7.95)]
    pw += smooth([P(*q) for q in ((CORE, 7.95), (3500, 9.0), (4200, 9.85), (4800, 10.4), (5150, 10.6))], 10)[1:]
    pw += [P(6371, 10.6)]
    line(ax, pw, color=SBLUE, lw=1.8, z=4, cap="butt")
    sw = smooth([P(*q) for q in ((0, 4.65), (300, 4.95), (550, 5.5), (800, 5.95), (1200, 6.15), (2000, 6.4),
                                 (CORE, 6.7))], 10) + [P(CORE, 0)]
    dash(ax, sw, color=SBLUE, lw=1.8, on=2.5, off=1.5, z=4)
    tx(ax, (1052, 194), "$P$-волна", fs=17.5, color=SBLUE, rotation=34)
    tx(ax, (1132, 458), "$S$-волна", fs=17.5, color=SBLUE, rotation=3)
    # мантия, ядро, кора
    xc = L + sx * CORE
    line(ax, [(865.5, 707), (865.5, 790)], lw=1.0, z=3, cap="butt")
    for a, b in ((974, 866), (1270, xc - 12), (1612, xc + 12), (1847, 2048)):
        arrow(ax, (a, 742), (b, 742), lw=1.0, ms=16, z=4, style="->")
    tx(ax, (1114, 744), "Мантия", fs=17.5)
    tx(ax, (1723, 744), "Ядро", fs=17.5)
    tx(ax, (967, 811), "Кора", fs=17.5)
    arrow(ax, (884, 820), (852, 798), lw=1.0, ms=12, z=4, style="->")
    # подписи осей
    tx(ax, (577, 600), "Скорость сейсмической волны,", fs=17.5, rotation=90)
    tx(ax, (536, 48), "км", fs=17.5, rotation=90)
    line(ax, [(580.5, 11), (580.5, 86)], lw=1.2, z=4, cap="butt")
    tx(ax, (640, 46), "с", fs=17.5, rotation=90)
    arrow(ax, (675.5, 638), (675.5, 404), lw=1.2, ms=18, z=4)
    tx(ax, (1076, 1098), "Глубина в км", fs=17.5)
    arrow(ax, (1318, 1100.5), (1562, 1100.5), lw=1.2, ms=18, z=4)
    arrow(ax, (R, 1061), (R, 952), lw=1.2, ms=18, z=4)
    tx(ax, (2062, 1111), "Центр", fs=17.5)
    tx(ax, (2062, 1192), "Земли", fs=17.5)
    done(fig, "o18_seismic_core")

# спектр сварочной дуги: ступенчатая кривая обведена по оригиналу (tools/redraw/data/o18_welding_arc.json —
# для каждого столбца пикселей верх и низ кривой); там, где мощность быстро колеблется, — сплошная полоса
if want("o18_welding_arc"):
    import json
    fig, ax = px.new((400, 0, 1290, 543))
    O = (554, 439)
    sy, sx = (439 - 118.5) / 50, (1223 - 554) / 1200
    cols = json.load(open(os.path.join(HERE, "data", "o18_welding_arc.json")))
    # ступенчатая верхняя граница
    top = [(556, 436)]
    cur = None
    for x, t, b in cols:
        if cur is None or abs(t - cur) > 2:
            top += [(x, top[-1][1]), (x, t)]
            cur = t
    top.append((1222, top[-1][1]))
    line(ax, top, lw=1.4, z=4, cap="butt")
    # полосы быстрых колебаний
    run = []
    for x, t, b in cols + [[0, 0, 0]]:
        if b - t > 7:
            run.append((x, t, b))
        elif run:
            if len(run) > 1:
                px.poly(ax, [(x_ + 0.5 * (i == len(run) - 1), t_) for i, (x_, t_, _) in enumerate(run)]
                        + [(x_, b_) for x_, _, b_ in reversed(run)], fc=D, ec=D, lw=0.4, z=4)
            run = []
    line(ax, [(O[0], 117), O, (1224, O[1])], lw=1.4, z=3, cap="butt")
    for v in range(0, 51, 10):
        y = O[1] - sy * v
        line(ax, [(545, y), (O[0], y)], lw=1.2, z=3, cap="butt")
        tx(ax, (527, y), str(v), fs=14.5, ha="right")
    for lam in range(200, 1401, 200):
        x = O[0] + sx * (lam - 200)
        line(ax, [(x, O[1]), (x, 448)], lw=1.2, z=3, cap="butt")
        tx(ax, (x, 471), str(lam), fs=14.5)
    tx(ax, (425, 20), "Мощность излучения,", fs=16, ha="left")
    tx(ax, (425, 64), r"Вт/см$^2$ $\cdot$ 10$^{-6}$", fs=16, ha="left")
    tx(ax, (980, 182), "Спектр сварочного", fs=17)
    tx(ax, (980, 229), "излучения", fs=17)
    tx(ax, (888, 522), "Длина волны (нм)", fs=17)
    done(fig, "o18_welding_arc")


# ═════════════ ОГЭ №18: сосуды, слои, рефракция ═════════════

def qarc(c, rx, ry, a0, a1, n=16):
    """Дуга эллипса (экранные координаты, угол от оси x по часовой — вниз)."""
    return [(c[0] + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# вода и ртуть: ртуть не смачивает стекло — мениск выпуклый (1), вода смачивает — вогнутый (2)
if want("o18_mercury_vessel"):
    fig, ax = px.new((600, 10, 1500, 705), k=K(2138))
    MERC, WAT = "#9aa3ae", "#dbeafe"
    for x0, x1, surf, fc in ((675.5, 992, "convex", MERC), (1105.5, 1422, "concave", WAT)):
        r = 45
        bottom = qarc((x1 - r, 617 - r), r, r, 0, 90) + qarc((x0 + r, 617 - r), r, r, 90, 180)
        if surf == "convex":
            top = qarc((x0 + 45, 265), 45, 45, 180, 270) + qarc((x1 - 45, 265), 45, 45, 270, 360)
        else:
            top = qarc((x0 + 45, 200), 45, 32, 180, 90) + qarc((x1 - 45, 200), 45, 32, 90, 0)
        px.poly(ax, top + bottom, fc=fc, ec="none", lw=0, z=2)
        line(ax, top, color=D, lw=1.2, z=3)
        line(ax, [(x0, 18)] + bottom[::-1][:0] + [(x0, 617 - r)] + bottom[::-1] + [(x1, 617 - r), (x1, 18)],
             lw=1.6, z=4, cap="butt")
    texts(ax, [(831, 666, "1"), (1255, 666, "2")], 24)
    done(fig, "o18_mercury_vessel")


# ═════════════ ОГЭ №16: опыты ═════════════

# вода и эфир в одинаковых сосудах; стрелки — испарение
if want("o16_evaporation_ether"):
    fig, ax = px.new((880, 0, 2020, 844), k=K(2902))
    for dx, name, fc, ec in ((0, "Вода", LBLUE, SBLUE), (592, "Эфир", "#fef3a6", "#eab308")):
        x0, x1 = 971.5 + dx, 1323.5 + dx
        px.rect(ax, x0, 304, x1 - x0, 808.5 - 304, fc=fc, ec="none", lw=0, z=1)
        line(ax, [(x0, 304), (x1, 304)], color=ec, lw=1.2, z=2, cap="butt")
        px.poly(ax, [(x0, 63.5), (932 + dx, 19.5), (1365 + dx, 19.5), (x1, 63.5)], fc="none", lw=1.3, z=3, closed=True)
        line(ax, [(x0, 63.5), (x0, 808.5), (x1, 808.5), (x1, 63.5)], lw=1.3, z=4, cap="butt")
        for x in (1003.5, 1063.5, 1123.5, 1183.5, 1243.5, 1295.5):
            arrow(ax, (x + dx, 303), (x + dx, 207), lw=1.1, ms=20, z=4)
        tx(ax, (1137 + dx, 538), name, fs=21)
    done(fig, "o16_evaporation_ether")

# диффузия медного купороса: рис. 1 — чёткая граница, рис. 2 (комната) — перемешано полностью,
# рис. 3 (холодильник) — граница размыта частично
if want("o16_diffusion_fridge"):
    import matplotlib.colors as mcolors
    fig, ax = px.new((180, 5, 2185, 1310), k=K(2382))
    WAT_C, SULF, MIX = "#eef6ff", "#5b9ef0", "#9cc5f5"
    lw = 1.0
    Y_TOP, Y_BOT, RY_B = 320, 723, 39

    def mix(c0, c1, f):
        a, b = mcolors.to_rgb(c0), mcolors.to_rgb(c1)
        return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))

    def cylinder(cx, layers, surf_fc, iface=None):
        x0, x1 = cx - 84.75, cx + 84.75
        # подставка
        foot = [(x0, 720), (cx - 119.5, 760)] + qarc((cx, 760), 119.5, 48, 180, 0, 40)[::-1][::-1]
        foot = [(x0, 720), (cx - 119.5, 760)] + [(cx + 119.5 * math.cos(math.radians(a)), 760 + 48 * math.sin(math.radians(a)))
                                                 for a in range(180, -1, -5)] + [(x1, 720)]
        px.poly(ax, foot, fc="white", ec=D, lw=lw, z=1, closed=False)
        # жидкость: горизонтальные полосы снизу вверх
        for y0, y1, c0, c1 in layers:
            n = max(1, int((y1 - y0) / 2))
            for i in range(n):
                ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                c = mix(c0, c1, (i + 0.5) / n)
                ax.add_patch(Rectangle((x0, ya), x1 - x0, yb - ya + 0.6, fc=c, ec="none", zorder=2))
        px.ellipse(ax, (cx, Y_BOT), 169.5, 2 * RY_B, fc=layers[-1][3], ec=D, lw=lw, z=2)
        if iface:
            px.ellipse(ax, (cx, iface[0]), 169.5, iface[1], fc=iface[2], ec=D, lw=lw, z=3)
        px.ellipse(ax, (cx, Y_TOP), 169.5, 32, fc=surf_fc, ec=D, lw=lw, z=3)
        # стенки и раструб
        line(ax, [(x0, 165), (x0, Y_BOT)], lw=lw, z=4, cap="butt")
        line(ax, [(x1, 165), (x1, Y_BOT)], lw=lw, z=4, cap="butt")
        px.ellipse(ax, (cx, 165), 169.5, 23, fc="none", ec=D, lw=lw, z=4)
        px.ellipse(ax, (cx, 112.5), 223, 33, fc="none", ec=D, lw=lw, z=4)
        line(ax, [(cx - 111.5, 112.5), (x0, 165)], lw=lw, z=4)
        line(ax, [(cx + 111.5, 112.5), (x1, 165)], lw=lw, z=4)

    cylinder(357.5, [(Y_TOP, 600.5, WAT_C, WAT_C), (600.5, Y_BOT, SULF, SULF)], "#f8fbff",
             iface=(600.5, 48, "#a9cdf6"))
    cylinder(1176.5, [(Y_TOP, Y_BOT, MIX, MIX)], "#b8d6f8")
    cylinder(1846.5, [(Y_TOP, 430, WAT_C, WAT_C), (430, 640, WAT_C, SULF), (640, Y_BOT, SULF, SULF)], "#f8fbff")
    # подписи-выноски
    line(ax, [(408, 483), (551, 405)], lw=lw, z=5)
    line(ax, [(395, 676), (512, 632)], lw=lw, z=5)
    tx(ax, (571, 393), "Вода", fs=19, ha="left")
    tx(ax, (544, 620), "Медный", fs=19, ha="left")
    tx(ax, (544, 700), "купорос", fs=19, ha="left")
    # таблица
    px.rect(ax, 193.5, 16.5, 2170 - 193.5, 1297 - 16.5, fc="none", lw=1.4, z=6)
    for x in (837.5, 1541.5):
        line(ax, [(x, 16.5), (x, 1297)], lw=1.4, z=6, cap="butt")
    line(ax, [(193.5, 860.5), (2170, 860.5)], lw=1.4, z=6, cap="butt")
    caps = ((220, ["Рис. 1", "Граница жидкостей", "в исходном состоянии"]),
            (877, ["Рис. 2", "Перемешивание", "жидкостей в сосуде,", "находившемся при", "комнатной температуре"]),
            (1580, ["Рис. 3", "Перемешивание", "жидкостей в сосуде,", "находившемся", "в холодильнике"]))
    for x, ls_ in caps:
        for i, s_ in enumerate(ls_):
            tx(ax, (x, 935 + 77 * i), s_, fs=17, ha="left")
    done(fig, "o16_diffusion_fridge")

# параллельные провода: опыт 1 — токи в одном направлении (притягиваются), опыт 2 — навстречу (отталкиваются)
if want("o16_parallel_wires"):
    k = K(2718)
    fig, ax = px.new((0, 0, 2718, 2138), k=k)
    lw = 1.2
    s = 1.2514

    def S_(pts):
        return [(x * s, y * s) for x, y in pts]
    # ── схемы сверху
    for dx, left_top in ((0, True), (621, False)):
        xa, xb = 949.5 + dx, 1129.5 + dx
        for y0 in (18, 632):
            ax.add_patch(Rectangle((898 + dx, y0), 296, 63, fc="#e5e7eb", ec="none", zorder=1))
        line(ax, [(xa, 50), (xa, 664)], lw=lw, z=3)
        line(ax, [(xb, 50), (xb, 664)], lw=lw, z=3)
        line(ax, [(xa, 50), (xb, 50)], lw=lw, z=3)
        bat_l, bat_s = 1034.5 + dx * 1.0 - (0 if left_top else 0), 1070.5 + dx
        ybat = 790
        if left_top:
            line(ax, [(xa, 664), (xb, 664)], lw=lw, z=3)
            line(ax, [(xa, 50), (796, 50), (796, ybat), (1034.5, ybat)], lw=lw, z=3)
            xr = 1248.5
            line(ax, [(xb, 664), (xr, 664), (xr, ybat), (1191, ybat)], lw=lw, z=3)
            piv, end = (1124, ybat), (1191, 830)
        else:
            line(ax, [(xa, 664), (1416.5, 664), (1416.5, ybat), (1655, ybat)], lw=lw, z=3)
            xr = 1868.5
            line(ax, [(xb, 664), (xr, 664), (xr, ybat), (1812, ybat)], lw=lw, z=3)
            piv, end = (1743, ybat), (1812, 831)
        xl = 1034.5 if left_top else 1655
        line(ax, [(xl, 727), (xl, 852)], lw=lw, z=3, cap="butt")
        line(ax, [(xl + 36, 758), (xl + 36, 821)], lw=lw, z=3, cap="butt")
        line(ax, [(xl + 36, ybat), piv, end], lw=lw, z=3)
        for p in ((xa, 50), (xb, 50), (xa, 664), (xb, 664)):
            ball(ax, p, 11, fc="#9ca3af", ec=D, lw=lw, z=5)
    # ── таблица
    px.rect(ax, 29.5, 922.5, 2675.5 - 29.5, 2102.5 - 922.5, fc="none", lw=lw, z=6)
    line(ax, [(1352.5, 922.5), (1352.5, 2102.5)], lw=lw, z=6, cap="butt")
    line(ax, [(29.5, 1750.5), (2675.5, 1750.5)], lw=lw, z=6, cap="butt")

    def clamp(dx, top, bottom_leads):
        # планка с двумя зажимами
        if top:
            ax.add_patch(Rectangle((577 + dx, 1031), 198, 41, fc="white", ec=D, lw=lw, zorder=4))
            for x0 in (603, 711):
                ax.add_patch(Rectangle((x0 + dx, 1015), 41, 16, fc=D, ec="none", zorder=4))
            line(ax, [(p[0] + dx, p[1]) for p in smooth([(644, 1031), (662, 1000), (676, 985), (690, 1000), (711, 1031)])],
                 lw=lw, z=4)
            line(ax, [(p[0] + dx, p[1]) for p in smooth([(775, 1031), (805, 1031), (842, 1039)])], lw=lw, z=4)
        else:
            ax.add_patch(Rectangle((577 + dx, 1608), 198, 40, fc="white", ec=D, lw=lw, zorder=4))
            for x0 in (599, 713):
                ax.add_patch(Rectangle((x0 + dx, 1648), 42, 16, fc=D, ec="none", zorder=4))
            if bottom_leads:
                line(ax, [(p[0] + dx, p[1]) for p in smooth([(601, 1664), (590, 1672), (575, 1680)])], lw=lw, z=4)
                line(ax, [(p[0] + dx, p[1]) for p in smooth([(753, 1664), (765, 1673), (778, 1683)])], lw=lw, z=4)
            else:
                line(ax, [(p[0] + dx, p[1]) for p in smooth([(641, 1664), (660, 1680), (676, 1690), (692, 1680), (713, 1664)])],
                     lw=lw, z=4)
                line(ax, [(p[0] + dx, p[1]) for p in smooth([(775, 1648), (805, 1643), (836, 1638)])], lw=lw, z=4)

    for dx, bl in ((0, False), (1362.8, True)):
        clamp(dx, True, bl)
        clamp(dx, False, bl)
    w1 = S_([(487, 857), (505, 940), (514, 1010), (516, 1060), (513, 1150), (505, 1230), (494, 1285)])
    w2 = S_([(589, 857), (575, 930), (567, 1000), (565, 1060), (568, 1150), (578, 1230), (590, 1285)])
    w3 = S_([(1576, 857), (1560, 930), (1551, 1000), (1549, 1060), (1553, 1150), (1565, 1230), (1583, 1285)])
    w4 = S_([(1679, 857), (1690, 930), (1697, 1000), (1699, 1060), (1697, 1150), (1690, 1230), (1679, 1285)])
    for w in (w1, w2, w3, w4):
        line(ax, smooth(w), lw=lw, z=3)

    def on_curve(w, y):
        c = smooth(w)
        for (xa, ya), (xb, yb) in zip(c, c[1:]):
            if ya <= y <= yb:
                return (xa + (xb - xa) * (y - ya) / (yb - ya), y)
    for w, ya, yb in ((w1, 1310, 1368), (w2, 1310, 1368), (w3, 1310, 1368), (w4, 1365, 1305)):
        arrow(ax, on_curve(w, ya), on_curve(w, yb), lw=lw, ms=30, z=5)
    caps = ((717, "в одном направлении"), (2017, "в противоположных направлениях"))
    for i, (x, tail) in enumerate(caps):
        for j, s_ in enumerate([f"Опыт {i + 1}", "Взаимодействие проводников", "при пропускании через них электрического",
                                f"тока $I_1$ {tail}"]):
            tx(ax, (x, 1811 + 75 * j), s_, fs=15)
    done(fig, "o16_parallel_wires")

# атмосферная рефракция: луч от звезды S₁ искривляется в слоях атмосферы, глаз видит звезду в S₁'
if want("o18_star_refraction_s0"):
    k = K(2278)
    fig, ax = px.new((560, 0, 1720, 756), k=k)
    O = (795.5, 501.5)

    def arc3(xl, apex, pr, n=90):
        """Дуга окружности: верхняя точка apex, проходит через правый конец pr; от x = xl до pr."""
        xa, ya = apex
        r = ((pr[0] - xa) ** 2 + (pr[1] - ya) ** 2) / (2 * (pr[1] - ya))
        c = (xa, ya + r)
        a0 = math.atan2(-math.sqrt(max(r * r - (xl - xa) ** 2, 0)), xl - xa)
        a1 = math.atan2(pr[1] - c[1], pr[0] - c[0])
        return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n))
                for i in range(n + 1)]
    for xl, apex, pr in ((601, (815, 190), (1328, 470)), (628, (818, 276), (1255, 517)), (644, (813, 353), (1194, 551)),
                         (674, (800, 435), (1137, 597))):
        line(ax, arc3(xl, apex, pr), lw=1.1, z=2)
    line(ax, arc3(610, (797, 499), (1090, 735)), lw=2.6, z=3)
    line(ax, [(O[0], 112), O, (1669, O[1])], lw=1.1, z=3, cap="butt")
    dash(ax, [O, (1206, 106)], color=D, lw=1.1, on=5, off=3.5, z=3)
    line(ax, smooth([O, (950, 378), (1105, 265), (1200, 206), (1264, 170)]), lw=1.1, z=3)

    def star(c, r):
        pts = [(c[0] + (r if i % 2 == 0 else 0.5 * r) * math.cos(math.pi * i / 8),
                c[1] + (r if i % 2 == 0 else 0.5 * r) * math.sin(math.pi * i / 8)) for i in range(16)]
        px.poly(ax, pts, fc="white", ec=D, lw=1.1, z=5)
    star((1227, 82), 31)
    star((1288, 154), 29)
    tx(ax, (1300, 40), r"$S_1'$", fs=22)
    tx(ax, (1370, 140), "$S_1$", fs=22)
    tx(ax, (1538, 452), "Горизонт", fs=21)
    done(fig, "o18_star_refraction_s0")

# сейсмическая волна: очаг в слое А, на границе с Б угол преломления больше угла падения (в Б волна быстрее).
# Границы слоёв обведены по оригиналу (tools/redraw/data/o18_seismic_layers.json: x, поверхность, верх и низ слоя А)
if want("o18_seismic_layers"):
    import json
    k = K(2898)
    fig, ax = px.new((880, 10, 2135, 962), k=k)
    L, R, T, B = 893, 2122.5, 24.5, 948.5
    LB, LA = "#eef2f7", "#b4c0cf"
    rows = [r for r in json.load(open(os.path.join(HERE, "data", "o18_seismic_layers.json"))) if r[0] > 900]
    surf = gsmooth([(L, 245)] + [(x, t) for x, t, _, _ in rows if x < 2100] + [(R, 181)], sigma=10)
    J1 = min(surf, key=lambda p: abs(p[0] - 1352))
    J2 = min(surf, key=lambda p: abs(p[0] - 1632))
    left_b = gsmooth([(L, 380)] + [(x, y1) for x, _, y1, _ in rows if x < 1316] + [J1], sigma=10)
    right_b = gsmooth([J2] + [(x, y1) for x, _, y1, _ in rows if x > 1668 and not 1760 < x < 1880 and x < 2110]
                      + [(R, 451)], sigma=10)
    upper = left_b + [p for p in surf if J1[0] < p[0] < J2[0]] + right_b
    lower = gsmooth([(L, 730)] + [(x, y2) for x, _, _, y2 in rows if not 1500 < x < 1640 and x < 2110] + [(R, 857)],
                    sigma=16)
    ax.add_patch(Rectangle((L, T), R - L, B - T, fc=LB, ec="none", zorder=1))
    px.poly(ax, upper + lower[::-1], fc=LA, ec="none", lw=0, z=2)
    px.poly(ax, [(L, T)] + surf + [(R, T)], fc="white", ec="none", lw=0, z=3)
    lw = 1.6
    line(ax, surf, lw=lw, z=4)
    line(ax, lower, lw=lw, z=4)
    # границы Б/А у поверхности — только там, где слой Б есть
    line(ax, left_b, lw=lw, z=4)
    line(ax, right_b, lw=lw, z=4)
    px.rect(ax, L, T, R - L, B - T, fc="none", lw=0.9, z=6)
    # волны из очага
    F, rF = (1534.5, 523), 56
    s = 1.125

    def P(x, y):
        return (x * s, y * s)
    alw, ams = 0.9, 18
    for (p0, p1) in (((1328, 420), (1226, 290)), ((1354, 413), (1312, 226)), ((1312, 226), (1220, 247)),
                     ((1383, 413), (1410, 210)), ((1410, 210), (1470, 243)), ((1410, 437), (1603, 293)),
                     ((1603, 293), (1730, 291)), ((1603, 293), (1603, 370)), ((1322, 497), (1213, 570)),
                     ((1364, 515), (1364, 730)), ((1364, 730), (1424, 665)), ((1364, 730), (1413, 808))):
        arrow(ax, P(*p0), P(*p1), lw=alw, ms=ams, z=5)
    ball(ax, F, rF, fc="white", ec=D, lw=1.1, z=6)
    line(ax, smooth([(1509, 538), (1517, 528), (1524, 531), (1531, 512), (1538, 498), (1543, 520), (1546, 508),
                     (1550, 498), (1556, 520), (1561, 538)], 6), lw=0.9, z=7)
    texts(ax, [(1088, 226, "Б"), (1980, 262, "Б"), (960, 652, "А"), (967, 852, "Б")], 20)
    tx(ax, (1672, 555), "Очаг", fs=14, ha="left")
    tx(ax, (1672, 620), "землетрясения", fs=14, ha="left")
    done(fig, "o18_seismic_layers")
