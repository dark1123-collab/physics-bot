"""Блок 12: ОГЭ №20–22 — в пикселях оригиналов, наш стиль.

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



# ═════════════ оригиналы: чистые векторные схемы в палитре ФИПИ — оставляем ═════════════
for _n in ("o20e_five_resistors_r3", "o20e_power_r1", "o20e_series_ab", "o20e_six_resistors_r4", "o20e_three_conductors",
           "o20m_balls_inelastic_s0", "o20m_bullet_block_s0", "o20m_copper_cavity_s0", "o20m_cube_two_liquids_s0",
           "o20m_cylinder_two_liquids_s0", "o20m_dead_loop_s0", "o20m_ke_ratio_s0", "o20m_lead_ball_water_s0",
           "o20m_marble_slab_s0", "o20m_mass_half_loss_s0", "o20m_push_friction_s0", "o20m_rod_springs_s0",
           "o20m_rough_surface_s0", "o20m_shell_burst_s0", "o20m_skater_throw_s0", "o20m_spring_friction_s0",
           "o20m_tension_up_s0", "o20m_traction_work_s0", "o20e_nickel_iu"):
    if want(_n):
        keep(_n)


# ═════════════ ОГЭ №20: графики ═════════════

# I(t): 2 А до 6 с, затем линейно до 0 к 8 с — заряд 14 Кл
if want("o20e_charge_graph"):
    fig, ax = px.new((790, 0, 1940, 747), k=K(2770))
    O, cx, cy = (986.5, 627.5), 74.0, 148.0
    GX = [O[0] + 2 * cx * i for i in range(6)]
    GY = [O[1] - cy * i for i in range(4)]
    grid(ax, GX, GY[::-1], lw=0.8)
    axes(ax, O, 1893, 18, 1.1, 22)
    ticks_x(ax, GX[1:], O[1], 14, 1.1)
    ticks_y(ax, GY[1:], O[0], 18, 1.1, right=True)
    line(ax, [(O[0], O[1] - 2 * cy), (O[0] + 6 * cx, O[1] - 2 * cy), (O[0] + 8 * cx, O[1])], lw=2.4, z=4)
    texts(ax, [(925, 186, "3"), (925, 334, "2"), (925, 482, "1"), (935, 690, "0")] +
          [(GX[i], 690, str(2 * i)) for i in range(1, 5)], 22)
    texts(ax, [(888, 50, "$I$, А"), (1885, 690, "$t$, с")], 22)
    done(fig, "o20e_charge_graph")


# ═════════════ ОГЭ №20: механика ═════════════

def qarc(c, rx, ry, a0, a1, n=16):
    return [(c[0] + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# кубик на границе воды и керосина: по условию погружён в воду на 4 см при ребре 8 см — ровно наполовину
if want("o20m_cube_two_liquids"):
    fig, ax = px.new((300, 0, 1080, 420))
    L, R, B, TOPK, IF = 335.5, 1039.5, 387.5, 73.5, 230.5
    KER, WAT = "#fbe3a1", "#bfdbfe"
    ax.add_patch(Rectangle((L, TOPK), R - L, IF - TOPK, fc=KER, ec="none", zorder=1))
    ax.add_patch(Rectangle((L, IF), R - L, B - IF, fc=WAT, ec="none", zorder=1))
    line(ax, [(L, TOPK), (R, TOPK)], color="#d4a72c", lw=0.9, z=2, cap="butt")
    line(ax, [(L, IF), (R, IF)], color=SBLUE, lw=0.9, z=2, cap="butt")
    a = 145
    ax.add_patch(Rectangle((771.5, IF - a / 2), a, a, fc="#8d97a5", ec=D, lw=1.3, zorder=3))
    dash(ax, [(771.5, IF), (771.5 + a, IF)], color=D, lw=0.9, on=4, off=3, z=4)
    line(ax, [(L, 15), (L, B), (R, B), (R, 15)], lw=1.9, z=5)
    tx(ax, (360, 119), "керосин", fs=15, ha="left")
    tx(ax, (360, 263), "вода", fs=15, ha="left")
    done(fig, "o20m_cube_two_liquids")

# стержень на двух одинаковых пружинах (по 5 витков)
if want("o20m_rod_springs"):
    fig, ax = px.new((760, 0, 1650, 715), k=K(2426))
    line(ax, [(791, 68.5), (1619, 68.5)], lw=1.1, z=2, cap="butt")
    for x in range(797, 1619 - 50, 41):
        line(ax, [(x, 68.5), (x + 50, 18.5)], lw=0.9, z=2, cap="butt")
    for cx in (922.5, 1460):
        # передние полувитки справа и задние витки-эллипсы слева, как в оригинале
        line(ax, [(cx, 68.5), (cx, 104)], lw=1.1, z=3, cap="butt")
        for i in range(6):
            line(ax, qarc((cx, 162 + 80 * i), 100, 58, -90, 90, 40), lw=1.1, z=3)
        for i in range(5):
            px.ellipse(ax, (cx - 17, 202 + 80 * i), 175, 40, fc="none", ec=D, lw=1.1, z=3)
        line(ax, [(cx, 620), (cx + 4, 621), (cx + 4, 661)], lw=1.1, z=3)
    ax.add_patch(Rectangle((790.5, 661), 829, 31.5, fc="#9aa3ae", ec=D, lw=1.2, zorder=4))
    done(fig, "o20m_rod_springs")

# вагоны до и после сцепки: навстречу v₁ (вправо) и v₂ (влево), после — вместе вправо со скоростью v
if want("o20m_wagons_path_s0"):
    fig, ax = px.new((80, 0, 2290, 444), k=K(2398))
    lw = 1.35
    WF = "#dbe3ec"

    def wagon(x0, wheels):
        ax.add_patch(Rectangle((x0, 215), 242, 94, fc=WF, ec=D, lw=lw, zorder=3))
        for wx in wheels:
            ball(ax, (wx, 333), 24, fc="white", ec=D, lw=lw, z=4)

    def ground(x0, xh, xa):
        line(ax, [(x0, 357), (xa - 2, 357)], lw=lw, z=2, cap="butt")
        arrow(ax, (xa - 40, 357), (xa, 357), lw=lw, ms=26, z=2, style="->")
        for x in range(int(x0), int(xh) - 30, 33):
            line(ax, [(x, 391), (x + 34, 357)], lw=0.9, z=1, cap="butt")
    ground(104, 975, 1070)
    ground(1295, 2165, 2261)
    wagon(132.5, (182, 330))
    wagon(684.5, (733, 882))
    wagon(1463.5, (1512, 1660))
    wagon(1747.5, (1797, 1945))
    for p0, p1 in (((245, 262), (472, 262)), ((806, 262), (594, 262)), ((1726, 265), (2078, 265))):
        px.dot(ax, p0, r=9, color=D, z=6)
        arrow(ax, p0, p1, lw=2.0, ms=30, z=6)
    texts(ax, [(432, 195, r"$\vec v_1$"), (630, 195, r"$\vec v_2$"), (2035, 200, r"$\vec v$"),
               (1042, 408, "$x$"), (2238, 410, "$x$")], 22)
    texts(ax, [(525, 40, "До"), (1750, 40, "После")], 20)
    done(fig, "o20m_wagons_path_s0")
