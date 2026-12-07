"""Блок 6: ЕГЭ №23–25 (условия и рисунки к решениям) — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)): расположение, пропорции и подписи как в
оригинале; стыки ровные, стрелки кончаются точно в точке. Результат — tools/redraw/preview/ (имена как в images/).
Проверка наложением: REDRAW_EXACT=1.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle, Wedge  # noqa: E402

import devices as dv  # noqa: E402
import px  # noqa: E402
from px import BLUE, D, GREY, arrow, ball, dash, line, tx  # noqa: E402
from style import save  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
GREEN = "#16a34a"
RED = dv.RED
GRID = "#e1e5e7"           # мелкая сетка графиков
GRID2 = "#c2c8cc"          # крупная сетка
RFILL = "#cbd2d9"          # заливка резисторов


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


def matplotlib_wedge(c, r, t1, t2, fc="#d6ebc8", ec=None, lw=1.3):
    """Закрашенный сектор угла (в координатах с осью y вниз углы идут по часовой)."""
    return Wedge(c, r, t1, t2, fc=fc, ec=ec or D, lw=lw, zorder=3)


def smooth(pts, n=12):
    """Гладкая кривая через точки (Catmull-Rom)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


# ───────────── элементы цепи ─────────────

def res(ax, x0, y0, x1, y1, lw=px.LW, fc=RFILL, z=4):
    px.rect(ax, x0, y0, x1 - x0, y1 - y0, fc=fc, lw=lw, z=z)


def term(ax, c, r=9, lw=px.LW):
    ball(ax, c, r, fc="white", lw=lw, z=6)


def jn(ax, p, r=7):
    px.dot(ax, p, r, z=7)


def diode(ax, tip, ang, s, lw=px.LW, fc="white"):
    """Диод: треугольник остриём в tip (направление ang, градусы), черта у острия."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    n = (-u[1], u[0])
    b = (tip[0] - u[0] * s, tip[1] - u[1] * s)
    h = s * 0.62
    px.poly(ax, [tip, (b[0] + n[0] * h, b[1] + n[1] * h), (b[0] - n[0] * h, b[1] - n[1] * h)], fc=fc, lw=lw, z=5)
    line(ax, [(tip[0] + n[0] * h, tip[1] + n[1] * h), (tip[0] - n[0] * h, tip[1] - n[1] * h)], lw=lw, z=5, cap="butt")


def cell_h(ax, x, yc, long_, short, gap, thick, plus_left=True, lw=px.LW):
    """Источник на горизонтальном проводе: тонкая длинная пластина («+») и толстая короткая."""
    xl, xs = (x - gap / 2, x + gap / 2) if plus_left else (x + gap / 2, x - gap / 2)
    line(ax, [(xl, yc - long_ / 2), (xl, yc + long_ / 2)], lw=lw, z=5, cap="butt")
    px.rect(ax, xs - thick / 2, yc - short / 2, thick, short, fc=D, ec=D, lw=0.5, z=5)


def blk(ax, x0, y0, x1, y1, fc=GREEN, lw=px.LW, z=4, ls="-", r=7):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=D, lw=lw, ls=ls, zorder=z))


# ───────────── графики ─────────────

def gridlines(ax, xs, ys, x0, x1, y0, y1, color=GRID, lw=1.2, z=1):
    for x in xs:
        line(ax, [(x, y0), (x, y1)], color=color, lw=lw, z=z, cap="butt")
    for y in ys:
        line(ax, [(x0, y), (x1, y)], color=color, lw=lw, z=z, cap="butt")


def axes(ax, O, xe, ye, lw=2.2, ms=20, color=D):
    arrow(ax, (O[0], O[1]), (xe, O[1]), lw=lw, ms=ms, color=color, z=3)
    arrow(ax, (O[0], O[1]), (O[0], ye), lw=lw, ms=ms, color=color, z=3)


# ═════════════ ЕГЭ №23 ═════════════

# давление насыщенного пара p(t), 0…40 °C
fig, ax = px.new((406, 21, 1287, 658))
FS = 17
X = lambda t: 538.5 + 15.2 * t  # noqa: E731
Y = lambda p: 616 - 6.175 * p  # noqa: E731
gridlines(ax, [X(t) for t in range(2, 41, 2) if t % 10], [Y(p) for p in (10, 30, 50, 70)], X(0), X(40), Y(0), Y(80))
gridlines(ax, [X(t) for t in (10, 20, 30, 40)], [Y(p) for p in (20, 40, 60, 80)], X(0), X(40), Y(0), Y(80), color=GRID2)
axes(ax, (538.5, 616.5), 1275, 26)
pts = [(540, 561.5), (564, 559.0), (614, 551.0), (664, 540.5), (714, 524.5), (764, 501.5), (814, 474.0), (864, 438.0),
       (914, 393.5), (964, 341.5), (1014, 284.0), (1064, 215.5), (1089, 174.0), (1114, 128.5), (1135, 87)]
line(ax, smooth(pts, 6), color=GREEN, lw=2.6, z=4)
for p in (20, 40, 60, 80):
    tx(ax, (521, Y(p)), str(p), fs=FS, ha="right")
for t in (10, 20, 30, 40):
    tx(ax, (X(t), 640), str(t), fs=FS)
tx(ax, (513, 640), "0", fs=FS)
tx(ax, (462, 40), r"$p_{\mathrm{н}}$, гПа", fs=FS)
tx(ax, (1240, 646), "$t$, °C", fs=FS)
done(fig, "t23_room_vapor_mass")

# давление насыщенного пара до 130 гПа, точка t = 36 °C
fig, ax = px.new((541, 19, 1146, 760))
FS = 15
X = lambda t: 702.7 + 7.63 * t  # noqa: E731
Y = lambda p: 718 - 5.0 * p  # noqa: E731
gridlines(ax, [X(t) for t in (10, 20, 30, 40, 50)], [Y(p) for p in range(10, 131, 10)], 713, X(50), Y(0), Y(130), color=GRID2)
axes(ax, (713, 718.5), 1133, 22)
pts = [(714, 681), (735, 675.5), (760, 665.5), (800, 642.0), (840, 609.0), (880, 561.0), (920, 492.5), (948, 433),
       (974, 368), (1000, 279.5), (1020, 188.5), (1040, 72.5), (1047, 40)]
line(ax, smooth(pts, 6), color=GREEN, lw=2.6, z=4)
dash(ax, [(974, 368), (974, 717)], color=GREEN, lw=2, on=5, off=4, z=3)
px.dot(ax, (974, 368), 7, color=GREEN, z=5)
for p in range(10, 121, 10):
    tx(ax, (700, Y(p)), str(p), fs=FS, ha="right")
for t, x in ((0, 687), (10, 779), (20, 855), (30, 931), (36, 974)):
    tx(ax, (x, 736), str(t), fs=FS)
tx(ax, (627, 32), r"$p_{\mathrm{н.п.}}$, гПа", fs=FS)
tx(ax, (1112, 736), "$t$, °C", fs=FS)
done(fig, "t23_vacuum_humidity")


# ═════════════ ЕГЭ №24 ═════════════
CORK = "#64748b"
CORK2 = "#94a3b8"


def ell(ax, c, w, h, fc="none", lw=2.4, z=3, ls="-", t1=0, t2=360):
    if fc == "none" and (t1, t2) != (0, 360):
        ax.add_patch(Arc(c, w, h, theta1=t1, theta2=t2, lw=lw, color=D, ls=ls, zorder=z))
    else:
        px.ellipse(ax, c, w, h, fc=fc, lw=lw, z=z, ls=ls)


# бутылка с пробкой (вертикально): силы mg и Fтр вниз
fig, ax = px.new((735, 15, 949, 634))
FS = 26
L, R = 788, 898
sh = lambda s: [(843 + s * 55, 245), (843 + s * 55, 270), (843 + s * 80, 300), (843 + s * 103, 330)]  # noqa: E731
for s in (-1, 1):
    line(ax, [(843 + s * 55, 70)] + smooth(sh(s), 8) + [(843 + s * 103, 585)], lw=2.6, z=3)
ell(ax, (843, 585), 206, 90, t1=0, t2=180, lw=2.6)
ell(ax, (843, 580), 180, 72, t1=195, t2=345, lw=2.2, ls=(0, (5, 4)))
ell(ax, (843, 70), 110, 24, lw=2.4, z=3)
px.rect(ax, 803, 64, 81, 78, fc=CORK, ec="none", lw=0, z=4)
line(ax, [(803, 64), (803, 142)], lw=2.4, z=5)
line(ax, [(884, 64), (884, 142)], lw=2.4, z=5)
ell(ax, (843.5, 142), 81, 20, fc=CORK, lw=2.4, z=4.5)
px.rect(ax, 803, 64, 81, 78, fc=CORK, ec="none", lw=0, z=4.6)
line(ax, [(803, 64), (803, 142)], lw=2.4, z=5)
line(ax, [(884, 64), (884, 142)], lw=2.4, z=5)
ell(ax, (843.5, 64), 81, 20, fc=CORK2, lw=2.4, z=5)
arrow(ax, (820, 152), (820, 282), lw=2.6, ms=26, z=6)
arrow(ax, (866, 152), (866, 282), lw=2.6, ms=26, z=6)
tx(ax, (765, 32), "$p_0$", fs=FS)
tx(ax, (798, 317), r"$m\vec{g}$", fs=FS)
tx(ax, (890, 317), r"$\vec{F}_{\mathrm{тр}}$", fs=FS)
tx(ax, (854, 498), "$p_2$", fs=FS)
done(fig, "t24_bottle_cork_s0")

# бутылка с пробкой (горизонтально): F наружу, Fтр внутрь
fig, ax = px.new((480, 20, 1209, 232))
FS = 26
for s in (-1, 1):
    pts = smooth([(780, 123 + s * 54.5), (820, 123 + s * 54.5), (860, 123 + s * 80), (900, 123 + s * 102)], 8)
    line(ax, [(641, 123 + s * 54.5)] + pts + [(1155, 123 + s * 102)], lw=2.6, z=3)
ell(ax, (1155, 123), 104, 204, t1=270, t2=450, lw=2.6)
ell(ax, (1155, 123), 64, 190, t1=95, t2=265, lw=2.2, ls=(0, (6, 5)))
ell(ax, (641, 123), 32, 109, fc="white", lw=2.4, z=3)
px.rect(ax, 634, 84, 87, 78, fc=CORK, ec="none", lw=0, z=4)
line(ax, [(634, 84), (721, 84)], lw=2.4, z=5)
line(ax, [(634, 162), (721, 162)], lw=2.4, z=5)
ell(ax, (721, 123), 20, 78, fc=CORK, lw=2.4, z=4.5)
px.rect(ax, 634, 84, 87, 78, fc=CORK, ec="none", lw=0, z=4.6)
line(ax, [(634, 84), (721, 84)], lw=2.4, z=5)
line(ax, [(634, 162), (721, 162)], lw=2.4, z=5)
ell(ax, (634, 123), 22, 78, fc=CORK2, lw=2.4, z=5)
arrow(ax, (650, 123), (482, 123), lw=2.6, ms=26, z=6)
arrow(ax, (741, 123), (866, 123), lw=2.6, ms=26, z=6)
tx(ax, (566, 86), r"$\vec{F}$", fs=FS)
tx(ax, (512, 182), "$p_0$", fs=FS)
tx(ax, (920, 94), r"$\vec{F}_{\mathrm{тр}}$", fs=FS)
tx(ax, (1051, 123), "$p_1$", fs=FS)
done(fig, "t24_bottle_cork_s1")


# ── цикл 1→2 (p = const) → 3 (V = const) → 1 (кривая) ──
def bez(P0, C, P2, t):
    return ((1 - t) ** 2 * P0[0] + 2 * t * (1 - t) * C[0] + t * t * P2[0],
            (1 - t) ** 2 * P0[1] + 2 * t * (1 - t) * C[1] + t * t * P2[1])


def cycle(ax, P1, P3, C, FS):
    P2 = (P3[0], P1[1])
    line(ax, [P1, P2, P3], color=GREEN, lw=2.0, z=4, cap="butt")
    line(ax, [bez(P1, C, P3, i / 60) for i in range(61)], color=GREEN, lw=2.0, z=4)
    xm = P1[0] + 0.6 * (P2[0] - P1[0])
    arrow(ax, (xm - 14, P1[1]), (xm, P1[1]), color=GREEN, lw=2.0, ms=15, z=5)
    ym = P2[1] + 0.45 * (P3[1] - P2[1])
    arrow(ax, (P2[0], ym - 14), (P2[0], ym), color=GREEN, lw=2.0, ms=15, z=5)
    arrow(ax, bez(P1, C, P3, 0.47), bez(P1, C, P3, 0.40), color=GREEN, lw=2.0, ms=15, z=5)
    for P in (P1, P2, P3):
        px.dot(ax, P, r=5.5, color=GREEN, z=6)
    return P2


# ═════════════ ЕГЭ №24: циклы ═════════════
for name in ("t24_cycle_efficiency", "t24_cycle_work_ratio"):
    fig, ax = px.new((603, 14, 1090, 465))
    FS = 22
    axes(ax, (645, 411.5), 1090, 12, lw=1.6, ms=15)
    P1, P3 = (750.5, 131), (922, 271)
    P2 = cycle(ax, P1, P3, (790, 255), FS)
    tx(ax, (P1[0] - 16, P1[1] - 20), "1", fs=FS, color=GREEN)
    tx(ax, (P2[0] + 15, P2[1] - 20), "2", fs=FS, color=GREEN)
    tx(ax, (P3[0] + 15, P3[1] + 42), "3", fs=FS, color=GREEN)
    tx(ax, (622, 28), "$p$", fs=FS)
    tx(ax, (626, 450), "0", fs=FS)
    tx(ax, (1068, 446), "$V$", fs=FS)
    done(fig, name)

fig, ax = px.new((548, 5, 1139, 463))
FS = 22
axes(ax, (696, 401.5), 1137, 7, lw=1.6, ms=15)
P1, P3 = (799, 122), (972.5, 261.5)
dash(ax, [(702, 122), (P1[0] - 8, 122)], lw=1.5, on=6, off=5)
dash(ax, [(P1[0], P1[1] + 8), (P1[0], 401.5)], lw=1.5, on=6, off=5)
dash(ax, [(P3[0], P3[1] + 8), (P3[0], 401.5)], lw=1.5, on=6, off=5)
for x in (P1[0], P3[0]):
    line(ax, [(x, 395), (x, 408)], lw=1.6, z=3)
line(ax, [(690, 122), (702, 122)], lw=1.6, z=3)
P2 = cycle(ax, P1, P3, (839.5, 245.5), FS)
tx(ax, (P1[0] - 16, P1[1] - 20), "1", fs=FS, color=GREEN)
tx(ax, (P2[0] + 15, P2[1] - 20), "2", fs=FS, color=GREEN)
tx(ax, (P3[0] + 15, P3[1] + 42), "3", fs=FS, color=GREEN)
tx(ax, (682, 122), "$p_1\!=\!p_2$", fs=FS, ha="right")
tx(ax, (672, 24), "$p$", fs=FS)
tx(ax, (670, 445), "0", fs=FS)
tx(ax, (P1[0] + 4, 437), "$V_1$", fs=FS)
tx(ax, (P3[0], 437), "$V_2\!=\!V_3$", fs=FS)
tx(ax, (1120, 430), "$V$", fs=FS)
done(fig, "t24_cycle_work_ratio_s0")


# ═════════════ ЕГЭ №25 ═════════════

def rbox(ax, x0, y0, x1, y1, lw=1.4):
    blk(ax, x0, y0, x1, y1, fc=RFILL, lw=lw, z=4, r=3)


WL = 1.3   # провода схем блока 25 (≈2 px)

# сгоревший резистор: мост R1…R4
fig, ax = px.new((611, 9, 1076, 434))
FS = 24
line(ax, [(834.5, 344.5), (612, 344.5), (612, 158), (659, 158)], lw=WL)
line(ax, [(659, 89.5), (659, 226.5)], lw=WL)
line(ax, [(659, 89.5), (1028, 89.5), (1028, 226.5), (659, 226.5)], lw=WL)
line(ax, [(843.5, 89.5), (843.5, 226.5)], lw=WL)
line(ax, [(1028, 158), (1074.5, 158), (1074.5, 344.5), (853.5, 344.5)], lw=WL)
for y0, y1 in ((66.5, 112), (204, 249)):
    rbox(ax, 691.5, y0, 810, y1)
    rbox(ax, 876.5, y0, 995, y1)
for p in ((659, 158), (843.5, 89.5), (843.5, 226.5), (1028, 158)):
    jn(ax, p, r=7)
cell_h(ax, 844, 344.5, 62, 27, 19, 5, lw=WL)
tx(ax, (751, 35), "$R_1$", fs=FS)
tx(ax, (936, 35), "$R_3$", fs=FS)
tx(ax, (751, 283), "$R_2$", fs=FS)
tx(ax, (936, 283), "$R_4$", fs=FS)
tx(ax, (840, 410), r"$\mathcal{E},\,r$", fs=FS)
done(fig, "t25_burnt_resistor")

# после перегорания R2: R1 последовательно с (R3 ∥ R4)
fig, ax = px.new((612, 15, 1077, 439))
line(ax, [(835.5, 350.5), (613, 350.5), (613, 163), (844, 163)], lw=WL)
line(ax, [(1029, 163), (1075, 163), (1075, 350.5), (853.5, 350.5)], lw=WL)
line(ax, [(844, 94.5), (1029, 94.5), (1029, 232.5), (844, 232.5), (844, 94.5)], lw=WL)
rbox(ax, 665.5, 141.5, 783.5, 186)
rbox(ax, 877.5, 72.5, 996, 117.5)
rbox(ax, 877.5, 210, 996, 255)
for p in ((844, 163), (1029, 163)):
    jn(ax, p, r=7)
cell_h(ax, 844.5, 350.5, 62, 26, 18, 5, lw=WL)
tx(ax, (725, 107), "$R_1$", fs=FS)
tx(ax, (937.5, 42), "$R_3$", fs=FS)
tx(ax, (937.5, 295), "$R_4$", fs=FS)
tx(ax, (839, 415), r"$\mathcal{E},\,r$", fs=FS)
done(fig, "t25_burnt_resistor_s0")


def zig(ax, A, B, n, amp, l0=0.0, l1=0.0, lw=1.4, color=D, z=4, first=1):
    """Пружина A→B: прямые выводы l0, l1 (px), между ними n изломов амплитуды amp."""
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    nv = (-u[1], u[0])
    P = lambda d, o: (A[0] + u[0] * d + nv[0] * o, A[1] + u[1] * d + nv[1] * o)  # noqa: E731
    h = (L - l0 - l1) / n
    pts = [A, P(l0, 0)] + [P(l0 + (i + 0.5) * h, amp * first * (-1) ** i) for i in range(n)] + [P(L - l1, 0), B]
    line(ax, pts, lw=lw, color=color, z=z)


def ceiling(ax, x0, x1, y, step=37.8, h=20.5, color=GREY, lw=1.5, z=3):
    line(ax, [(x0, y), (x1, y)], color=color, lw=lw, z=z, cap="butt")
    x = x0
    while x <= x1 + 1:
        line(ax, [(x, y), (x + h, y - h)], color=color, lw=lw, z=z, cap="butt")
        x += step


def bline(ax, x, y0, y1, lw=1.5, ms=20, z=2):
    arrow(ax, (x, y0), (x, y1), color=GREEN, lw=lw, ms=ms, z=z)


LGREEN = "#8fd0a3"

# проводник на двух пружинах в вертикальном поле: вид спереди и сбоку
fig, ax = px.new((117, 10, 1567, 634))
FS = 24
ceiling(ax, 153, 710, 32)
for x in (231, 326, 421, 515, 611, 705):
    bline(ax, x, 32, 524)
bline(ax, 128, 32, 524)
for x in (196, 647):
    zig(ax, (x, 32), (x, 270), 8, 23.5, l0=39, l1=59, first=-1)
ax.add_patch(Rectangle((187, 270), 459, 60, fc=GREEN, ec="none", zorder=4))
ell(ax, (187, 300), 21, 60, fc=GREEN, lw=1.5, z=3.9)
line(ax, [(187, 270), (646, 270)], lw=1.5, z=5)
line(ax, [(187, 330), (646, 330)], lw=1.5, z=5)
ell(ax, (646, 300), 21, 60, fc=GREEN, lw=1.5, z=5)
arrow(ax, (303, 298), (474, 298), lw=1.6, ms=20, z=6)
tx(ax, (381, 243), "$I$", fs=FS)
line(ax, [(187, 337), (187, 371)], color=GREY, lw=1.2, z=3)
line(ax, [(644, 337), (644, 371)], color=GREY, lw=1.2, z=3)
arrow(ax, (300, 361), (188, 361), color=GREY, lw=1.4, ms=16, z=3)
arrow(ax, (530, 361), (643, 361), color=GREY, lw=1.4, ms=16, z=3)
line(ax, [(298, 361), (532, 361)], color=GREY, lw=1.4, z=3)
tx(ax, (374, 396), "$L$", fs=FS, color=GREY)
tx(ax, (561, 486), r"$\vec{B}$", fs=FS, color=GREEN)
tx(ax, (413.5, 606), "Вид спереди", fs=25)

ceiling(ax, 1228, 1417, 32)
for x in (979, 1056, 1176, 1271.5, 1366, 1461):
    bline(ax, x, 32, 524)
bline(ax, 1553, 21, 524)
H = (1325.7, 34)
zig(ax, H, (1325.7, 325), 8, 23.5, l0=47, l1=70, first=-1)
ball(ax, (1325.7, 353), 27, fc=LGREEN, lw=1.6, z=5, ls=(0, (3.2, 2.4)))
Q = (1173.3, 193.3)
line(ax, [H, (1293.3, 66.7), (1303.3, 92.7), (1255, 76), (1273.3, 123.3), (1225, 107.3), (1243.3, 155),
          (1195, 139.3), (1213.3, 186.7), (1165, 170), Q], lw=1.4, z=4)
C = (1108.6, 271.4)
line(ax, [Q, C], lw=1.4, z=4)
ball(ax, C, 27, fc=GREEN, lw=1.6, z=5)
line(ax, [(C[0] - 27, C[1]), (C[0] + 27, C[1])], lw=1.6, z=6, cap="butt")
line(ax, [(C[0], C[1] - 27), (C[0], C[1] + 27)], lw=1.6, z=6, cap="butt")
a0 = 135
ax.add_patch(Arc(H, 82, 82, theta1=90, theta2=a0, color=D, lw=1.2, zorder=6))
line(ax, [(1317, 62), (1378, 93), (1431, 93)], lw=1.2, z=6)
tx(ax, (1406, 68), r"$\alpha$", fs=FS)
tx(ax, (1130, 325), "$I$", fs=FS)
tx(ax, (1117, 486), r"$\vec{B}$", fs=FS, color=GREEN)
tx(ax, (1267, 606), "Вид сбоку", fs=25)
done(fig, "t25_conductor_springs")


# решение: силы на проводник (вид сбоку)
fig, ax = px.new((459, 13, 1178, 488))
FS = 24
ceiling(ax, 792, 1001.4, 35)
H = (892.1, 37)
zig(ax, H, (892.1, 326.4), 8, 23.5, l0=43, l1=71, first=-1)
ball(ax, (892.1, 355), 27, fc=LGREEN, lw=1.6, z=5, ls=(0, (3.2, 2.4)))
line(ax, [H, (862, 69.3), (868, 96.4), (820.7, 76.4), (840.7, 126.4), (790.7, 108.6), (808.6, 158.6),
          (762.1, 140.7), (780, 189.3), (732.1, 172.9), (740.7, 194.3)], color=GREY, lw=1.4, z=4)
ax.add_patch(Arc(H, 70, 70, theta1=90, theta2=133, color=D, lw=1.2, zorder=6))
line(ax, [(876, 68), (942.9, 94.3), (999.3, 94.3)], lw=1.2, z=6)
tx(ax, (976.4, 72), r"$\alpha$", fs=FS)
C = (676.4, 272.9)
R = 28.6
arrow(ax, (C[0] - R, C[1]), (458.6, C[1]), color=GREY, lw=1.4, ms=16, z=3)
arrow(ax, (C[0], C[1] + R), (C[0], 487), color=GREY, lw=1.4, ms=16, z=3)
arrow(ax, (C[0] - R, C[1]), (556, C[1]), lw=1.8, ms=22, z=5)
arrow(ax, (C[0], C[1] + R), (C[0], 393), lw=1.8, ms=22, z=5)
u = (744.3 - C[0], 192 - C[1])
L = math.hypot(*u)
arrow(ax, (C[0] + u[0] / L * R, C[1] + u[1] / L * R), (741, 196), lw=1.8, ms=22, z=5)
ball(ax, C, R, fc=GREEN, lw=1.6, z=6)
line(ax, [(C[0] - R, C[1]), (C[0] + R, C[1])], lw=1.6, z=7, cap="butt")
line(ax, [(C[0], C[1] - R), (C[0], C[1] + R)], lw=1.6, z=7, cap="butt")
tx(ax, (480, 244), "$x$", fs=FS, color=GREY)
tx(ax, (705, 462), "$y$", fs=FS, color=GREY)
tx(ax, (583.6, 330), r"$\vec{F}_{\mathrm{A}}$", fs=FS)
tx(ax, (648, 176), r"$\vec{F}_{\mathrm{упр}}$", fs=FS)
tx(ax, (730, 273), "$I$", fs=FS)
tx(ax, (744.3, 373), r"$m\vec{g}$", fs=FS)
arrow(ax, (1120.7, 98), (1120.7, 262), color=GREEN, lw=1.8, ms=22, z=4)
tx(ax, (1157, 169), r"$\vec{B}$", fs=FS, color=GREEN)
done(fig, "t25_conductor_springs_s0")


# цепь с диодом: A, B, R1 (с диодом), R2
for name, dy, variant in (("t25_diode_circuit", 0, "full"), ("t25_diode_circuit_s0", 1.5, "r2"),
                          ("t25_diode_circuit_s1", 1, "noD")):
    fig, ax = px.new({"full": (554, 7, 1133, 508), "r2": (555, 8, 1133, 510), "noD": (555, 8, 1133, 510)}[variant])
    FS = 23
    W = 1.5
    yA, yB = 62.5 + dy, 496.9 + dy
    yr0, yr1 = 223.75 + dy, 334.4 + dy
    line(ax, [(612.4, yA), (1101.3, yA), (1101.3, yr0)], lw=W)
    line(ax, [(1101.3, yr1), (1101.3, yB), (612.4, yB)], lw=W)
    rbox(ax, 1075.6, yr0, 1130.6, yr1, lw=W)
    if variant != "r2":
        xd = 732.5
        if variant == "full":
            yb, yt = 159.4 + dy, 113.75 + dy
            line(ax, [(xd, yA), (xd, yt)], lw=W)
            line(ax, [(687.5, yt), (777.5, yt)], lw=W, cap="butt")
            px.poly(ax, [(xd, yt), (688.75, yb), (776.25, yb)], fc="white", ec=D, lw=W, z=5)
            line(ax, [(xd, yb), (xd, yr0)], lw=W)
        else:
            line(ax, [(xd, yA), (xd, yr0)], lw=W)
        line(ax, [(xd, yr1), (xd, yB)], lw=W)
        rbox(ax, 705, yr0, 760, yr1, lw=W)
        jn(ax, (xd, yA), r=6.5)
        jn(ax, (xd, yB), r=6.5)
        tx(ax, (660.6, 278 + dy), "$R_1$", fs=FS)
    term(ax, (604.4, yA), r=7.5, lw=W)
    term(ax, (604.4, yB), r=7.5, lw=W)
    tx(ax, (573, 34.4 + dy), "$A$", fs=FS)
    tx(ax, (576, 468.8 + dy), "$B$", fs=FS)
    tx(ax, (1031, 278 + dy), "$R_2$", fs=FS)
    done(fig, name)



def rwire(ax, pts, r=8, lw=1.5, color=D, z=2):
    """Ломаная со скруглёнными углами радиуса r."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u = (a[0] - b[0], a[1] - b[1]); lu = math.hypot(*u)
        v = (c[0] - b[0], c[1] - b[1]); lv = math.hypot(*v)
        p0 = (b[0] + u[0] / lu * r, b[1] + u[1] / lu * r)
        p1 = (b[0] + v[0] / lv * r, b[1] + v[1] / lv * r)
        out += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * b[0] + t * t * p1[0],
                 (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * b[1] + t * t * p1[1]) for t in [i / 8 for i in range(9)]]
    out.append(pts[-1])
    line(ax, out, lw=lw, color=color, z=z)


def ic_box(ax, x0, y0, x1, y1, fs, lw=1.5):
    """Источник частиц «И.Ч.»: серый корпус, белое окно, 10 отверстий."""
    blk(ax, x0, y0, x1, y1, fc=RFILL, lw=lw, z=4, r=4)
    k = (x1 - x0) / 241.9
    blk(ax, x0 + 20.9 * k, y0 + 20 * k, x1 - 21.9 * k, y1 - 20 * k, fc="white", lw=lw, z=5, r=11 * k)
    xs = [x0 + d * k for d in (49.5, 95.2, 144.7, 191.4)]
    ys = [y0 + d * k for d in (41.9, 84.7, 127.6)]
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if j == 1 and i in (1, 2):
                continue
            ball(ax, (x, y), 9.5 * k, fc=RFILL, ec=GREY, lw=lw * 0.9, z=6)
    tx(ax, ((x0 + x1) / 2 + 3 * k, ys[1] + 2 * k), "И.Ч.", fs=fs, z=7)


def clamp(ax, c, r=14, lw=1.5):
    """Клемма: кружок, перечёркнутый наклонной чертой."""
    term(ax, c, r=r, lw=lw)
    line(ax, [(c[0] - 22, c[1] + 29), (c[0] + 22.5, c[1] - 26)], lw=lw, z=7)


# изогнутый конденсатор, источник частиц
fig, ax = px.new((387, 4, 1291, 621))
FS = 30
OUTER = [(394.3, 113), (397, 130), (405.5, 180), (421.5, 230), (445, 280), (478, 330), (525, 380), (600, 434), (650, 457.5),
         (700, 475), (740, 484), (751, 486)]
INNER = [(499, 115), (501.5, 130), (512, 180), (534.5, 230), (573, 280), (600, 305), (634.5, 330), (650, 340), (700, 365.5),
         (740, 381.5), (753, 386)]
MID = [(446.7, 124), (459, 180), (477.5, 230), (506.5, 280), (527.6, 314), (565, 352), (611.5, 381), (660, 407), (703.8, 424),
       (746.7, 438)]
rwire(ax, [(580, 274), (1216.5, 274), (1216.5, 381)])
rwire(ax, [(1216.5, 509), (1216.5, 617.5), (524.8, 617.5), (524.8, 390)])
line(ax, smooth(OUTER, 8), color=GREY, lw=8, z=5)
line(ax, smooth(INNER, 8), color=GREY, lw=8, z=5)
ax.plot(*zip(*smooth(MID, 8)), color=D, lw=1.5, ls=(0, (8, 6)), zorder=4)
arrow(ax, (446.7, 100), (446.7, 9.5), lw=1.5, ms=24, z=4)
line(ax, [(765.7, 114.3), (694, 181)], lw=1.5, z=4)
arrow(ax, (632, 243), (549.5, 323.8), lw=1.5, ms=26, z=4)
tx(ax, (661, 214), "$R$", fs=FS)
ic_box(ax, 904.8, 354.3, 1146.7, 526.7, fs=21)
arrow(ax, (904.8, 439), (791.4, 439), lw=1.5, ms=26, z=4)
clamp(ax, (1216.2, 395.2))
clamp(ax, (1216.2, 495.2))
tx(ax, (1264, 441), "$U$", fs=FS)
done(fig, "t25_curved_capacitor")



def sign(ax, c, plus, color, h=11, lw=1.6):
    line(ax, [(c[0] - h, c[1]), (c[0] + h, c[1])], color=color, lw=lw, z=3, cap="butt")
    if plus:
        line(ax, [(c[0], c[1] - h), (c[0], c[1] + h)], color=color, lw=lw, z=3, cap="butt")


def particle(ax, c, r=12, lw=1.4):
    ball(ax, c, r, fc=GREEN, lw=lw, z=7)
    line(ax, [(c[0] - r * 0.45, c[1]), (c[0] + r * 0.45, c[1])], lw=lw * 1.2, z=8, cap="butt")


SBLUE = "#3b82f6"
SRED = "#ef4444"

# решение: силы в изогнутом конденсаторе
fig, ax = px.new((223, 11, 1198, 589))
FS = 28
OUTER = [(265.5, 16), (266.5, 20), (271, 60), (279, 100), (295, 150), (317.5, 200), (347, 250), (387, 300), (450, 357.5),
         (500, 391), (550, 416.5), (600, 436), (650, 450), (680, 456.5), (686, 457.5)]
INNER = [(389.5, 16), (390, 20), (394.5, 60), (405, 100), (427.5, 150), (463, 200), (500, 237), (516, 250), (550, 274.5),
         (594.5, 300), (650, 325), (680, 337), (686, 339)]
O = (705, 15)
P1, P2 = (443, 268), (685, 397)
rwire(ax, [(600, 293), (1134, 293), (1134, 383)])
rwire(ax, [(1134, 497), (1134, 585), (515, 585), (515, 410)])
line(ax, smooth(OUTER, 8), color=GREY, lw=7, z=5)
line(ax, smooth(INNER, 8), color=GREY, lw=7, z=5)
MID = [(330, 18), (336, 70), (350, 130), (372, 185), (405, 232), (P1[0], 268), (500, 312), (560, 350), (620, 377), (P2[0], 397)]
ax.plot(*zip(*smooth(MID, 8)), color=GREY, lw=1.5, ls=(0, (8, 6)), zorder=4)
for c in ((423, 45), (445, 115), (478, 177), (537, 232), (603, 270), (682, 307)):
    sign(ax, c, True, SRED)
for c in ((235, 38), (248, 115), (277, 190), (315, 265), (363, 328), (420, 378), (485, 421), (560, 456), (647, 480)):
    sign(ax, c, False, SBLUE)
px.dot(ax, O, r=5, color=D, z=8)
line(ax, [O, (580, 78)], lw=1.5, z=6)
arrow(ax, (515, 112), (390, 183), lw=1.5, ms=24, z=6)
tx(ax, (550, 98), "$R$", fs=FS)
ax.plot([O[0], 587], [O[1], 131], color=D, lw=1.5, ls=(0, (7, 5)), zorder=6)
arrow(ax, (P1[0] + 7, P1[1] - 10), (575, 140), lw=1.5, ms=24, z=6)
tx(ax, (572, 200), r"$\vec{F}$", fs=FS)
ax.plot([O[0], 560], [O[1], 280], color=SRED, lw=1.5, ls=(0, (7, 5)), zorder=6)
arrow(ax, (560, 280), (500, 382), color=SRED, lw=1.5, ms=24, z=6)
tx(ax, (474, 343), r"$\vec{E}$", fs=FS, color=SRED)
arrow(ax, (P1[0] - 8, P1[1] - 8), (375, 183), lw=1.5, ms=24, z=6)
tx(ax, (385, 255), r"$\vec{v}$", fs=FS)
# прямой угол между v и F
u = (375 - P1[0], 183 - P1[1]); lu = math.hypot(*u); u = (u[0] / lu, u[1] / lu)
w = (575 - P1[0], 140 - P1[1]); lw_ = math.hypot(*w); w = (w[0] / lw_, w[1] / lw_)
q = 22
line(ax, [(P1[0] + u[0] * q, P1[1] + u[1] * q), (P1[0] + (u[0] + w[0]) * q, P1[1] + (u[1] + w[1]) * q),
          (P1[0] + w[0] * q, P1[1] + w[1] * q)], lw=1.4, z=6)
particle(ax, P1)
particle(ax, P2)
arrow(ax, (P2[0] - 12, P2[1]), (583, P2[1]), lw=1.5, ms=24, z=6)
tx(ax, (640, 370), r"$\vec{v}$", fs=FS)
dash(ax, [(695, 340), (770, 340)], color=GREY, lw=1.5, on=8, off=6, z=3)
dash(ax, [(695, 457), (770, 457)], color=GREY, lw=1.5, on=8, off=6, z=3)
arrow(ax, (752, 298), (752, 340), color=GREY, lw=1.4, ms=18, z=4)
arrow(ax, (752, 500), (752, 457), color=GREY, lw=1.4, ms=18, z=4)
tx(ax, (750, 400), "$d$", fs=FS, color=GREY)
ic_box(ax, 841, 362, 1047, 508, fs=18)
arrow(ax, (841, 432), (780, 432), lw=1.5, ms=24, z=4)
clamp(ax, (1133, 397), r=12)
clamp(ax, (1133, 483), r=12)
tx(ax, (1097, 395), "$+$", fs=FS)
tx(ax, (1097, 480), "$-$", fs=FS)
tx(ax, (1177, 432), "$U$", fs=FS)
done(fig, "t25_curved_capacitor_s0")



PINK = "#e5487a"
PLATE = "#d5dade"

# частица влетает в плоский конденсатор (пылинка / электрон — один и тот же рисунок)
for name in ("t25_dust_min_speed", "t25_electron_deflection"):
    fig, ax = px.new((471, 10, 1217, 317))
    FS = 24
    px.rect(ax, 511, 11.5, 704, 46.2, fc=PLATE, lw=1.5, z=3)
    px.rect(ax, 511, 267.7, 704, 46.1, fc=PLATE, lw=1.5, z=3)
    for i in range(10):
        x = 553.5 + 68.8 * i
        sign(ax, (x, 34.6), True, PINK, h=13.5, lw=1.8)
        sign(ax, (x, 290.8), False, SBLUE, h=13, lw=2.2)
    dash(ax, [(676.5, 161.5), (1215, 161.5)], color="#a3aab0", lw=1.5, on=8, off=8, z=2)
    arrow(ax, (563, 161.5), (671, 161.5), lw=1.8, ms=24, z=5)
    ball(ax, (536.5, 161.5), 27, fc=GREEN, lw=1.6, z=6)
    tx(ax, (611, 130), r"$\vec{v}$", fs=FS)
    tx(ax, (492, 200), "$m$", fs=FS)
    done(fig, name)



def dim_v(ax, x, y0, y1, gap, color=GREY, lw=1.4, ms=18):
    """Вертикальный размер со стрелками к y0 и y1 и разрывом gap=(ya, yb) под подпись."""
    arrow(ax, (x, gap[0]), (x, y0), color=color, lw=lw, ms=ms, z=3)
    arrow(ax, (x, gap[1]), (x, y1), color=color, lw=lw, ms=ms, z=3)


def dim_h(ax, y, x0, x1, gap, color=GREY, lw=1.4, ms=18):
    arrow(ax, (gap[0], y), (x0, y), color=color, lw=lw, ms=ms, z=3)
    arrow(ax, (gap[1], y), (x1, y), color=color, lw=lw, ms=ms, z=3)


# решение: пылинка в конденсаторе — силы и траектория
fig, ax = px.new((283, 0, 1406, 564))
FS = 28
x0p, x1p = 419.5, 1359.5
px.rect(ax, x0p, 113.2, x1p - x0p, 51.6, fc="white", lw=1.6, z=3)
px.rect(ax, x0p, 438.8, x1p - x0p, 49.8, fc="white", lw=1.6, z=3)
for x in (492.5, 606, 723, 837, 939, 1052.7, 1164, 1277.7):
    sign(ax, (x, 139.8), True, GREEN, h=16, lw=1.8)
    sign(ax, (x, 463.6), False, GREEN, h=16, lw=1.8)
P = (451.4, 305)
arrow(ax, (P[0], P[1]), (P[0], 12.9), color=GREY, lw=1.4, ms=18, z=4)
arrow(ax, (P[0], P[1]), (1348, P[1]), color=GREY, lw=1.4, ms=18, z=2)
c = (P[1] - 164.8) / (x1p - P[0]) ** 2
ax.plot(*zip(*[(x, P[1] - c * (x - P[0]) ** 2) for x in [P[0] + (1405 - P[0]) * i / 80 for i in range(81)]
               if x >= 560]), color=GREEN, lw=1.6, zorder=4)
ball(ax, P, 28.6, fc=GREEN, lw=1.6, z=6)
px.dot(ax, P, r=5.5, color=D, z=7)
arrow(ax, P, (P[0], 210), lw=1.8, ms=24, z=8)
arrow(ax, P, (569.8, P[1]), lw=1.8, ms=24, z=8)
arrow(ax, (561.8, 278.4), (561.8, 181.8), color=GREEN, lw=1.8, ms=24, z=5)
arrow(ax, (745.9, 164.8), (745.9, 437.5), lw=1.6, ms=24, z=5)
dash(ax, [(300, 164.8), (x0p, 164.8)], color=GREY, lw=1.5, on=10, off=8, z=2)
dash(ax, [(300, 438.8), (x0p, 438.8)], color=GREY, lw=1.5, on=10, off=8, z=2)
dim_v(ax, 300, 165.5, 438, (264, 342))
dash(ax, [(x0p, 488.6), (x0p, 560)], color=GREY, lw=1.5, on=10, off=8, z=2)
dash(ax, [(x1p, 488.6), (x1p, 560)], color=GREY, lw=1.5, on=10, off=8, z=2)
dim_h(ax, 545.5, x0p + 1, x1p - 1, (880, 930))
tx(ax, (296, 305), "$d$", fs=FS, color=GREY)
tx(ax, (905, 545.5), "$L$", fs=FS, color=GREY)
tx(ax, (422, 28.4), "$y$", fs=FS, color=GREY)
tx(ax, (1327.7, 332), "$x$", fs=FS, color=GREY)
tx(ax, (387, 305), "$m$", fs=FS)
tx(ax, (503, 234), r"$\vec{F}_{\mathit{эл}}$", fs=FS)
tx(ax, (588, 242), r"$\vec{a}$", fs=FS)
tx(ax, (509, 339), r"$\vec{v}$", fs=FS)
tx(ax, (782, 361), r"$\vec{E}$", fs=FS)
done(fig, "t25_dust_min_speed_s0")


# решение: электрон в конденсаторе — силы и траектория
fig, ax = px.new((170, 29, 1320, 642))
FS = 28
x0p, x1p = 341.7, 1269.7
px.rect(ax, x0p, 165.3, x1p - x0p, 48.9, fc="white", lw=1.6, z=3)
px.rect(ax, x0p, 489.8, x1p - x0p, 48.8, fc="white", lw=1.6, z=3)
for x in (392, 508, 620, 717, 814, 911, 1006, 1102, 1198):
    sign(ax, (x, 191), True, D, h=13, lw=1.6)
    sign(ax, (x, 516.5), False, D, h=13, lw=1.6)
P = (369.7, 354.9)
arrow(ax, P, (P[0], 40.9), color=GREY, lw=1.4, ms=18, z=4)
arrow(ax, P, (1269.7, P[1]), color=GREY, lw=1.4, ms=18, z=2)
c = (P[1] - 214.2) / (x1p - P[0]) ** 2
ax.plot(*zip(*[(x, P[1] - c * (x - P[0]) ** 2) for x in [484.8 + (1316 - 484.8) * i / 80 for i in range(81)]]),
        color=RED, lw=1.6, zorder=4)
ball(ax, P, 29, fc="#a8adb3", lw=1.6, z=6)
arrow(ax, P, (P[0], 258.4), color=SBLUE, lw=1.8, ms=24, z=8)
arrow(ax, P, (484.8, P[1]), lw=1.8, ms=24, z=8)
arrow(ax, (479, 328), (479, 235), lw=1.8, ms=24, z=5)
arrow(ax, (665, 214.2), (665, 487.4), color=SBLUE, lw=1.6, ms=24, z=5)
dash(ax, [(223, 214.2), (x0p, 214.2)], color=GREY, lw=1.5, on=10, off=8, z=2)
dash(ax, [(223, 489.8), (x0p, 489.8)], color=GREY, lw=1.5, on=10, off=8, z=2)
dim_v(ax, 211.5, 215, 489, (352, 352))
dash(ax, [(x0p, 538.6), (x0p, 632)], color=GREY, lw=1.5, on=10, off=8, z=2)
dash(ax, [(x1p, 538.6), (x1p, 632)], color=GREY, lw=1.5, on=10, off=8, z=2)
dim_h(ax, 624.7, x0p + 1, x1p - 1, (805, 805))
tx(ax, (186, 354.9), "$d$", fs=FS, color=GREY)
tx(ax, (816, 594), "$L$", fs=FS, color=GREY)
tx(ax, (316, 52.6), "$y$", fs=FS, color=GREY)
tx(ax, (1246.4, 401.4), "$x$", fs=FS, color=GREY)
tx(ax, (298.7, 368.8), "$m$", fs=FS)
tx(ax, (418, 290), r"$\vec{F}_{\mathrm{эл}}$", fs=FS, color=SBLUE)
tx(ax, (519.7, 285), r"$\vec{a}$", fs=FS)
tx(ax, (451, 418), r"$\vec{v}$", fs=FS)
tx(ax, (702, 287.4), r"$\vec{E}$", fs=FS, color=SBLUE)
done(fig, "t25_electron_deflection_s0")


# четыре конденсатора и источник
fig, ax = px.new((551, 25, 1115, 509))
FS = 24
W = 1.3
xl, xr = 552.5, 1112.5
for y, (ya, yb) in ((79.4, (44.4, 115)), (270.6, (235.6, 306.3))):
    line(ax, [(xl, y), (682.5, y)], lw=W)
    line(ax, [(703.1, y), (962.5, y)], lw=W)
    line(ax, [(983.1, y), (xr, y)], lw=W)
    for x in (682.5, 703.1, 962.5, 983.1):
        line(ax, [(x, ya), (x, yb)], lw=W * 1.3, cap="butt", z=4)
    jn(ax, (832.5, y), r=7.5)
line(ax, [(832.5, 79.4), (832.5, 270.6)], lw=W)
line(ax, [(xl, 79.4), (xl, 461.9), (822.5, 461.9)], lw=W)
line(ax, [(xr, 79.4), (xr, 461.9), (843.75, 461.9)], lw=W)
line(ax, [(822.5, 416.3), (822.5, 507.5)], lw=W * 1.3, cap="butt", z=4)
line(ax, [(843.75, 436.9), (843.75, 486.9)], lw=W * 1.3, cap="butt", z=4)
tx(ax, (744, 53.75), "$C_1$", fs=FS)
tx(ax, (1024, 53.75), "$C_2$", fs=FS)
tx(ax, (744, 246.25), "$C_3$", fs=FS)
tx(ax, (1024, 246.25), "$C_4$", fs=FS)
tx(ax, (898, 430.6), r"$\mathcal{E},\,r$", fs=FS)
done(fig, "t25_four_capacitors")


# график B_n(t) для рамки
fig, ax = px.new((523, 22, 1164, 517))
FS = 17
X = lambda t: 665 + 37.15 * t  # noqa: E731
Y = lambda b: 318.2 - 371 * b  # noqa: E731
gridlines(ax, [X(t) for t in (2, 4, 6, 8, 10)], [Y(b) for b in (0.6, 0.4, 0.2, -0.2, -0.4)], X(0), X(10), Y(0.6), Y(-0.4),
          color=GRID2, lw=1.2)
arrow(ax, (X(0), 515), (X(0), 27), lw=1.6, ms=20, z=3)
arrow(ax, (X(0), Y(0)), (1153, Y(0)), lw=1.6, ms=20, z=3)
for t in (4, 6, 8, 10):
    line(ax, [(X(t), Y(0)), (X(t), Y(0) + 10)], lw=1.6, z=3, cap="butt")
pts = [(X(0), Y(0.6)), (X(4), Y(-0.4)), (X(10), Y(0.2))]
line(ax, pts, color=GREEN, lw=2.4, z=4)
for q in pts:
    px.dot(ax, q, r=7, color=GREEN, z=5)
for b, sl in ((0.6, "0,6"), (0.4, "0,4"), (0.2, "0,2"), (0, "0"), (-0.2, "-0,2"), (-0.4, "-0,4")):
    tx(ax, (646, Y(b) + 3), sl, fs=FS, ha="right")
for t in (4, 6, 8, 10):
    tx(ax, (X(t) + 4, 355), str(t), fs=FS, ha="left")
tx(ax, (1134, 355), "$t$, с", fs=FS)
tx(ax, (583, 43), "$B_n$, Тл", fs=FS)
done(fig, "t25_frame_heat")



def dot_b(ax, c, R, r, lw):
    """Линия поля «на нас»: кружок с точкой."""
    ball(ax, c, R, fc="white", lw=lw, z=4)
    px.dot(ax, c, r=r, color=D, z=5)


# источник ионов, ускоряющее напряжение, поле B «на нас»
fig, ax = px.new((678, 26, 1610, 441), k=1687 / 2272)
FS = 40
W = 2.3
line(ax, [(1005.2, 148.3), (1005.2, 100.7), (739.5, 100.7), (739.5, 286.4), (1005.2, 286.4)], lw=W)
line(ax, [(1005.2, 224.5), (1005.2, 338.8), (1065.3, 338.8)], lw=W)
line(ax, [(1103.3, 338.8), (1151, 338.8)], lw=0)
line(ax, [(1189, 338.8), (1246.2, 338.8), (1246.2, 224.5)], lw=W)
ax.plot([1246.2, 1246.2], [224.5, 62], color=D, lw=W, ls=(0, (1, 3.2)), zorder=2)
for c in ((1084.3, 338.8), (1170, 338.8)):
    term(ax, c, r=19, lw=W)
    line(ax, [(c[0] - 15, c[1] - 30), (c[0] + 15, c[1] + 30)], lw=W, z=7)
arrow(ax, (1005.2, 186.4), (1256, 186.4), lw=W, ms=38, z=5)
BX = ((1322.5, 1443.5, 1567.5), (1321, 1442, 1566), (1323.5, 1444.5, 1569))      # по строкам
BY = ((71, 193, 320), (68, 191, 317.5), (67.5, 189.5, 316))                     # по столбцам
for i in range(3):
    for j in range(3):
        dot_b(ax, (BX[i][j], BY[j][i]), 38.5, 13.5, W)
tx(ax, (1117.6, 262), "$U$", fs=FS)
tx(ax, (1082.4, 394), "$+$", fs=FS)
tx(ax, (1177.6, 394), "$-$", fs=FS)
tx(ax, (822.4, 340), "Источник", fs=35)
tx(ax, (822.4, 412), "ионов", fs=35)
tx(ax, (1503.3, 412), r"$\vec{B}$", fs=FS)
done(fig, "t25_ion_magnetic")



def kc_circuit(ax, ox, oy, k, mode, W, FS):
    """Схема «ключ и конденсатор» (координаты основного рисунка, сдвиг ox, oy, масштаб k).
    mode: "key" — ключ К с контактами 1 и 2; "a" — конденсатор к правому проводу сверху (рис. а);
    "b" — конденсатор к правому проводу снизу (рис. б)."""
    T = lambda x, y: (ox + (x - 843.3) * k, oy + (y - 36.7) * k)  # noqa: E731
    L = lambda pts, **kw: line(ax, [T(*q) for q in pts], lw=W, **kw)  # noqa: E731
    xl, xr, xm, yt, yb, ym = 843.3, 1546.7, 1195.6, 36.7, 783.3, 410
    L([(xl, 398.9), (xl, yt), (xr, yt)] + ([(xr, 338.9)] if mode == "key" else [(xr, ym)] if mode == "a" else []))
    L([(xl, 434.4), (xl, yb), (xr, yb)] + ([(xr, 490)] if mode == "key" else [(xr, ym)] if mode == "b" else []))
    if mode == "a":
        L([(xr, yt), (xr, ym)])
    L([(xm, yt), (xm, 113.3)])
    L([(xm, 323.3), (xm, 500)])
    L([(xm, 710), (xm, yb)])
    L([(xm, ym), (1355.6, ym)])
    L([(1387.8, ym), (1460 if mode == "key" else xr, ym)])
    for x in (1355.6, 1387.8):
        L([(x, 348.9), (x, 473.3)], cap="butt", z=4)
    for y0, y1 in ((113.3, 323.3), (500, 710)):
        a, b = T(1145.6, y0), T(1245.6, y1)
        px.rect(ax, a[0], a[1], b[0] - a[0], b[1] - a[1], fc="white", lw=W, z=4)
    L([(763.3, 398.9), (923.3, 398.9)], cap="butt", z=4)
    a, b = T(812.2, 428.9), T(878.9, 439.9)
    px.rect(ax, a[0], a[1], b[0] - a[0], b[1] - a[1], fc=D, ec=D, lw=0.5, z=4)
    js = [(xm, yt), (xm, ym), (xm, yb)]
    if mode == "key":
        L([(1460, ym), (1546.7, 338.9)], z=5)
        js += [(1460, ym), (xr, 338.9), (xr, 490)]
    for q in js:
        jn(ax, T(*q), r=10.5 * k)
    tx(ax, T(1087.8, 214.4), "$R_1$", fs=FS)
    tx(ax, T(1087.8, 608.9), "$R_2$", fs=FS)
    tx(ax, T(771, 353), r"$\mathcal{E},\,r$", fs=FS)
    tx(ax, T(1367.8, 520), "$C$", fs=FS)
    if mode == "key":
        tx(ax, T(1480, 336.7), "К", fs=FS * 0.9)
        tx(ax, T(1590, 338.9), "1", fs=FS * 0.9)
        tx(ax, T(1590, 492.2), "2", fs=FS * 0.9)


# конденсатор, два резистора, ключ К
fig, ax = px.new((720, 27, 1603, 795), k=1687 / 2410)
kc_circuit(ax, 843.3, 36.7, 1, "key", W=2.6, FS=44)
done(fig, "t25_key_capacitor_charge")


# решение: рис. а — ключ в положении 1, рис. б — в положении 2
fig, ax = px.new((461, 15, 1933, 753), k=1687 / 2426)
W, FS = 2.6, 44
for dx, mode, cap in ((0, "a", "Рис.  а"), (806.1, "b", "Рис.  б")):
    X = lambda x: x + dx  # noqa: E731
    xl, xm, xr, yt, ym, yb = X(594.4), X(858), X(1121.7), 25.2, 325, 623.6
    line(ax, [(xl, 317.6), (xl, yt), (xr if mode == "a" else xm, yt)], lw=W)
    if mode == "a":
        line(ax, [(xr, yt), (xr, ym)], lw=W)
        line(ax, [(xl, 340.3), (xl, yb), (xm, yb)], lw=W)
    else:
        line(ax, [(xl, 340.3), (xl, yb), (xr, yb), (xr, ym)], lw=W)
    line(ax, [(xm, yt), (xm, 96.4)], lw=W)
    line(ax, [(xm, 255.5), (xm, 393.3)], lw=W)
    line(ax, [(xm, 555.5), (xm, yb)], lw=W)
    line(ax, [(xm, ym), (X(977.7), ym)], lw=W)
    line(ax, [(X(1012.6), ym), (xr, ym)], lw=W)
    for x in (X(977.7), X(1012.6)):
        line(ax, [(x, 270.6), (x, 382.7)], lw=W, cap="butt", z=4)
    for y0, y1 in ((96.4, 255.5), (393.3, 555.5)):
        px.rect(ax, X(818.6), y0, 78.8, y1 - y0, fc="white", lw=W, z=4)
    line(ax, [(X(533.8), 317.6), (X(652), 317.6)], lw=W, cap="butt", z=4)
    px.rect(ax, X(564), 335.3, 57.7, 10, fc=D, ec=D, lw=0.5, z=4)
    jn(ax, (xm, yt), r=10)
    jn(ax, (xm, ym), r=10)
    tx(ax, (X(761), 184.2), "$R_1$", fs=FS)
    tx(ax, (X(761), 482.7), "$R_2$", fs=FS)
    tx(ax, (X(985.3), 434.2), "$C$", fs=FS)
    tx(ax, (X(508), 267.6), r"$\mathcal{E},\,r$", fs=FS)
    tx(ax, (X(879.2), 729.7), cap, fs=FS * 0.85)
done(fig, "t25_key_capacitor_charge_s0")


# ВАХ лампы I(U)
fig, ax = px.new((531, 18, 1161, 816))
FS = 21
X = lambda u: 630.5 + 32.4 * u  # noqa: E731
Y = lambda i: 755.9 - 324 * i  # noqa: E731
gridlines(ax, [X(u) for u in range(2, 13, 2)], [Y(i / 10) for i in range(2, 21, 2)], X(0), X(12), Y(0), Y(2), color=GRID2, lw=1.2)
arrow(ax, (X(0), Y(0)), (X(0), 23.6), lw=2.0, ms=24, z=3)
arrow(ax, (X(0), Y(0)), (1111, Y(0)), lw=2.0, ms=24, z=3)
pts = [(630.5, 755.9), (634, 735), (640, 713.0), (660, 633.0), (680, 570.5), (700, 518.5), (720, 472.0), (740, 431.0),
       (760, 394.0), (780, 360.5), (800, 328.5), (820, 300.0), (840, 273.0), (860, 249.5), (880, 227.5), (900, 207.0),
       (920, 188.0), (940, 171.0), (960, 154.0), (980, 138.0), (1000, 122.5), (1019, 108.0)]
line(ax, smooth(pts, 6), color=GREEN, lw=2.6, z=4)
for i in range(2, 21, 2):
    tx(ax, (614, Y(i / 10) + 4), f"{i // 10},{i % 10}", fs=FS, ha="right")
for u in range(2, 13, 2):
    tx(ax, (X(u), 793), str(u), fs=FS)
tx(ax, (602, 793), "0", fs=FS)
tx(ax, (1122, 793), "$U$, В", fs=FS)
tx(ax, (582, 48), "$I$, А", fs=FS)
done(fig, "t25_lamp_vac")



def charge_disc(ax, c, r, plus, lw):
    ball(ax, c, r, fc=GREEN, ec=GREEN, lw=0.5, z=5)
    line(ax, [(c[0] - r * 0.55, c[1]), (c[0] + r * 0.55, c[1])], color="white", lw=lw, z=6, cap="butt")
    if plus:
        line(ax, [(c[0], c[1] - r * 0.55), (c[0], c[1] + r * 0.55)], color="white", lw=lw, z=6, cap="butt")


# решение: капля ртути в поле конденсатора
fig, ax = px.new((1523, 34, 3317, 1246), k=1.4)
FS = 42
W = 3.4
line(ax, [(1630, 284), (3004, 284)], lw=W, cap="butt")
line(ax, [(1630, 996), (3004, 996)], lw=W, cap="butt")
for i in range(21):
    x = 1631 + 68.5 * i
    line(ax, [(x, 284), (x + 56, 214)], color=GREY, lw=W * 0.8, z=1, cap="butt")
    xb = 1633 + 68.5 * i
    line(ax, [(xb, 996), (xb - 56, 1066)], color=GREY, lw=W * 0.8, z=1, cap="butt")
arrow(ax, (1630, 640), (1630, 287), lw=W, ms=40, z=4)
arrow(ax, (1630, 640), (1630, 993), lw=W, ms=40, z=4)
P = (2314, 644)
arrow(ax, (P[0], P[1] - 60), (P[0], 376), color=GREEN, lw=W, ms=40, z=4)
arrow(ax, (P[0], P[1] + 60), (P[0], 910), color=GREEN, lw=W, ms=40, z=4)
ball(ax, P, 60, fc=D, ec=D, lw=0.5, z=5)
arrow(ax, (2980, 820), (2980, 464), color=GREEN, lw=W, ms=40, z=4)
arrow(ax, (3204, 164), (3204, 1110), color=GREY, lw=W, ms=40, z=4)
charge_disc(ax, (2314, 94), 60, False, W * 1.2)
charge_disc(ax, (2314, 1180), 60, True, W * 1.2)
tx(ax, (1552, 644), "$d$", fs=FS)
tx(ax, (2450, 420), r"$q\vec{E}$", fs=FS, color=GREEN)
tx(ax, (2452, 826), r"$m\vec{g}$", fs=FS, color=GREEN)
tx(ax, (2504, 644), "$q$", fs=FS)
tx(ax, (3066, 596), r"$\vec{E}$", fs=FS, color=GREEN)
tx(ax, (3282, 1036), "$y$", fs=FS, color=GREY)
done(fig, "t25_mercury_drop_s0")



def meter_c(ax, c, r, letter, fs, lw):
    ball(ax, c, r, fc="white", lw=lw, z=5)
    tx(ax, c, f"${letter}$", fs=fs, z=6)


def ohm_circuit(ax, dy, FS, W, s0=False):
    Y = lambda y: y + dy  # noqa: E731
    rwire(ax, [(800, Y(78.1)), (546.2, Y(78.1)), (546.2, Y(425)), (649.2, Y(425))], r=6, lw=W)
    line(ax, [(889.2, Y(78.1)), (1014.6, Y(78.1))], lw=W)
    rwire(ax, [(1074.6, Y(78.1)), (1140, Y(78.1)), (1140, Y(338.8)), (940, Y(338.8)), (940, Y(370))], r=6, lw=W)
    arrow(ax, (940, Y(365)), (940, Y(399.6)), lw=W, ms=26, z=5)
    if not s0:
        line(ax, [(1014.6, Y(78.1)), (1064.6, Y(48.1))], lw=W, z=5)
    else:
        line(ax, [(1014.6, Y(78.1)), (1074.6, Y(78.1))], lw=W)
    line(ax, [(669.2, Y(425)), (866.9, Y(425))], lw=W)
    rwire(ax, [(596.2, Y(425)), (596.2, Y(576.5)), (640, Y(576.5))], r=6, lw=W)
    rwire(ax, [(724.6, Y(576.5)), (769.2, Y(576.5)), (769.2, Y(425))], r=6, lw=W)
    blk(ax, 866.9, Y(401.2), 1013.1, Y(449.6), fc=RFILL, lw=W, z=4, r=3)
    px.rect(ax, 646.2, Y(401.9), 6, 47.7, fc=D, ec=D, lw=0.5, z=4)
    line(ax, [(669.2, Y(375)), (669.2, Y(478.8))], lw=W, cap="butt", z=4)
    meter_c(ax, (845.4, Y(78.1)), 43.8, "A", FS, W)
    meter_c(ax, (682.3, Y(576.5)), 42.3, "V", FS, W)
    for q in ((1014.6, Y(78.1)), (1074.6, Y(78.1)), (596.2, Y(425)), (769.2, Y(425))):
        jn(ax, q, r=7)
    tx(ax, (1032.3, Y(115.8)), "$K$", fs=FS)
    tx(ax, (936.2, Y(486.5)), "$R$", fs=FS)
    tx(ax, (610.8, Y(375)), r"$\mathcal{E},\,r$", fs=FS)


# закон Ома для полной цепи: амперметр, ключ K, реостат R, вольтметр на источнике
fig, ax = px.new((544, 34, 1143, 623))
ohm_circuit(ax, 0, 26, 1.5)
done(fig, "t25_ohm_full_graph")



def head(ax, c, ang, L=30, h=7.5, color=GREEN, z=6):
    """Стрелка-треугольник на проводе: центр c, направление ang (0 — вправо, 180 — влево)."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    n = (-u[1], u[0])
    tip = (c[0] + u[0] * L / 2, c[1] + u[1] * L / 2)
    b = (c[0] - u[0] * L / 2, c[1] - u[1] * L / 2)
    px.poly(ax, [tip, (b[0] + n[0] * h, b[1] + n[1] * h), (b[0] - n[0] * h, b[1] - n[1] * h)], fc=color, ec=color, lw=0.5, z=z)


# решение: направление тока I в цепи
fig, ax = px.new((544, 25, 1143, 623))
FS = 26
ohm_circuit(ax, 2.5, FS, 1.5, s0=True)
for c, ang in (((966.9, 80.6), 180), ((1043.8, 341.3), 0), ((722.3, 427.5), 0), ((820.8, 427.5), 0)):
    head(ax, c, ang)
for c in ((974.6, 43), (1041.5, 304.6), (715.4, 395.4), (818.5, 395.4)):
    tx(ax, c, "$I$", fs=FS)
tx(ax, (630, 472), "$-$", fs=FS)
tx(ax, (694, 472), "$+$", fs=FS)
done(fig, "t25_ohm_full_graph_s0")


# источник и реостат
fig, ax = px.new((644, 5, 1045, 261))
FS = 21
W = 1.3
line(ax, [(759, 123.5), (759, 7.5), (929, 7.5), (929, 133), (980, 133)], lw=W)
arrow(ax, (975, 133), (997.5, 133), lw=W, ms=22, z=5)
line(ax, [(1021, 177.5), (1021, 259), (759, 259), (759, 141.5)], lw=W)
blk(ax, 998.5, 88.5, 1043.5, 177.5, fc=RFILL, lw=W, z=4, r=3)
line(ax, [(727.5, 123.5), (790, 123.5)], lw=W, cap="butt", z=4)
px.rect(ax, 744, 138.5, 28.5, 6, fc=D, ec=D, lw=0.5, z=4)
tx(ax, (682.5, 133), r"$\mathcal{E},\,r$", fs=FS)
tx(ax, (971, 175), "$R$", fs=FS)
done(fig, "t25_rheostat_equal_power")


def cross_b(ax, c, r, color, lw):
    """Линия поля «от нас»: кружок с крестом."""
    ball(ax, c, r, fc="white", ec=color, lw=lw, z=4)
    d = r / math.sqrt(2)
    line(ax, [(c[0] - d, c[1] - d), (c[0] + d, c[1] + d)], color=color, lw=lw, z=5, cap="butt")
    line(ax, [(c[0] - d, c[1] + d), (c[0] + d, c[1] - d)], color=color, lw=lw, z=5, cap="butt")


# кольцо диаметра D с конденсатором C в поле B «от нас»
fig, ax = px.new((596, 7, 1093, 413))
FS = 24
W = 1.5
ax.add_patch(Arc((863.75, 235.6), 350, 350, theta1=4.7, theta2=354.9, color=D, lw=W, zorder=3))
for y in (220, 250):
    line(ax, [(990, y), (1091.9, y)], lw=W, cap="butt", z=4)
a, b = (824.4, 406.3), (913.75, 68.75)
m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
arrow(ax, m, a, color=GREY, lw=1.6, ms=22, z=4)
arrow(ax, m, b, color=GREY, lw=1.6, ms=22, z=4)
tx(ax, (840, 222), "$D$", fs=FS, color=GREY)
tx(ax, (1068, 190.6), "$C$", fs=FS)
cross_b(ax, (688, 41.25), 32.5, GREEN, 1.6)
tx(ax, (613.75, 38.75), r"$\vec{B}$", fs=FS)
done(fig, "t25_ring_capacitor")



def rails_rc(ax, W, FS, top, dx=0.0, dy=0.0):
    """Вертикальные рельсы, резистор R между рельсами, внизу конденсатор (сдвиг dx, dy)."""
    X = lambda x: x + dx  # noqa: E731
    Y = lambda y: y + dy  # noqa: E731
    xl, xr = X(657), X(1029.2)
    line(ax, [(xl, top), (xl, Y(517))], lw=W)
    line(ax, [(xr, top), (xr, Y(517))], lw=W)
    rwire(ax, [(xl, Y(510)), (xl, Y(525.4)), (X(830.8), Y(525.4))], r=6, lw=W)
    rwire(ax, [(xr, Y(510)), (xr, Y(525.4)), (X(855.4), Y(525.4))], r=6, lw=W)
    line(ax, [(xl, Y(351.5)), (X(765.4), Y(351.5))], lw=W)
    line(ax, [(X(919.2), Y(351.5)), (xr, Y(351.5))], lw=W)
    px.rect(ax, X(765.4), Y(326.2), 153.8, 50.7, fc=RFILL, lw=W, z=4)
    for x in (X(830.8), X(855.4)):
        line(ax, [(x, Y(486.2)), (x, Y(563))], lw=W, cap="butt", z=4)
    jn(ax, (xl, Y(351.5)), r=9.5)
    jn(ax, (xr, Y(351.5)), r=9.5)


# стержень скользит по рельсам; R и C между рельсами; поле B «от нас»
fig, ax = px.new((647, 9, 1040, 565))
FS = 30
W = 2.2
rails_rc(ax, W, FS, 24.6)
px.rect(ax, 657, 140.8, 372.2, 26.9, fc=RFILL, lw=W, z=5)
dim_h(ax, 67.7, 659, 1027, (843, 843), color=GREY, lw=2.0, ms=26)
tx(ax, (843.8, 40), "$l$", fs=FS, color=GREY)
cross_b(ax, (784.6, 203.8), 27, D, 2.0)
tx(ax, (778.5, 271), r"$\vec{B}$", fs=FS)
tx(ax, (893.8, 288.5), "$R$", fs=FS)
tx(ax, (893.8, 475), "$C$", fs=FS)
done(fig, "t25_sliding_rod_capacitor")


# решение: индукционный ток I_i, его поле B_i, силы на стержень
fig, ax = px.new((596, 2, 1088, 544))
FS = 30
W = 2.2
rails_rc(ax, W, FS, 2, dx=1.3, dy=-21)
px.rect(ax, 658.3, 120.8, 371.7, 25, fc=RFILL, lw=W, z=5)
C0 = (844.2, 133.3)
arrow(ax, C0, (C0[0], 15), color=GREEN, lw=2.2, ms=28, z=6)
arrow(ax, C0, (C0[0], 258.3), color=GREEN, lw=2.2, ms=28, z=6)
px.dot(ax, C0, r=10, color=GREEN, z=7)
cross_b(ax, (706.7, 193.3), 26.7, GREEN, 2.2)
cross_b(ax, (788.3, 193.3), 26.7, D, 2.2)
head(ax, (658.3, 237.5), 90, L=28, h=8)
head(ax, (1030, 237.5), -90, L=28, h=8)
tx(ax, (927.5, 80), r"$\vec{F}_A$", fs=FS, color=GREEN)
tx(ax, (896, 240), r"$m\vec{g}$", fs=FS, color=GREEN)
tx(ax, (706.7, 256.7), r"$\vec{B}_i$", fs=FS, color=GREEN)
tx(ax, (783.3, 254.2), r"$\vec{B}$", fs=FS)
tx(ax, (618, 240), "$I_i$", fs=FS, color=GREEN)
tx(ax, (1066.7, 237.5), "$I_i$", fs=FS, color=GREEN)
done(fig, "t25_sliding_rod_capacitor_s0")


# стержень на двух проводах: импульс тока отклоняет его на угол φ
fig, ax = px.new((880, 42, 1674, 971), k=2648 / 1687)
FS = 28
W, WD = 2.05, 1.5
DS = (0, (4, 3))
px.rrect(ax, (1162.8, 145), 581.2, 20, 18.17, fc="#7b8086", ec=D, lw=1.4, z=5)
line(ax, [(955.6, 230), (955.6, 946.7), (1376.7, 811.1), (1376.7, 96.7)], lw=W, z=3)
ax.plot([955.6, 1247.8, 1672.2, 1376.7], [230, 957.8, 824.4, 96.7], color=D, lw=WD, ls=DS, zorder=3)
arrow(ax, (1180, 873.8), (1128, 890.5), lw=W, ms=26, z=4, style="->")
ax.add_patch(Arc((955.6, 230), 400, 400, theta1=68.1, theta2=90, color=D, lw=1.4, zorder=4))
arrow(ax, (1123.3, 274.4), (1123.3, 438.9), color=SBLUE, lw=W, ms=26, z=4)
tx(ax, (1014.4, 478), r"$\varphi$", fs=FS)
tx(ax, (1186.7, 344), r"$\vec{B}$", fs=FS, color=SBLUE)
tx(ax, (1603.3, 446.7), "$L$", fs=FS)
tx(ax, (1323.3, 778), "$l$", fs=FS)
tx(ax, (1166, 948), "$I$", fs=FS)
done(fig, "t25_rod_current_pulse")



def ceil_block(ax, x0, x1, y, h, step, lw):
    """Потолок-подвес: линия и частая штриховка «/» над ней."""
    line(ax, [(x0, y), (x1, y)], lw=lw * 1.6, z=4, cap="butt")
    x = x0
    while x + h * 0.6 <= x1 + 1:
        line(ax, [(x, y), (x + h * 0.6, y - h)], lw=lw, z=4, cap="butt")
        x += step


# решение: силы на стержень во время импульса и после (вид сбоку)
fig, ax = px.new((868, 76, 2341, 1017), k=3210 / 1687)
FS = 15
W = 1.3
R = 46.7
for xc, right in ((1065, False), (1910, True)):
    ceil_block(ax, xc - 125, xc + 125, 126.7, 58, 18, W * 0.9)
    line(ax, [(xc, 126.7), (xc, 410)], lw=W, z=3)
    ball(ax, (xc, 660), R, fc="#e5e7e9", lw=W, z=5)
    px.dot(ax, (xc, 660), r=5, color=D, z=6)
    arrow(ax, (xc, 660 - R), (xc, 410), color=SBLUE, lw=W, ms=20, z=4)
    arrow(ax, (xc, 660 + R), (xc, 860), color=SBLUE, lw=W, ms=20, z=4)
    tx(ax, (xc + 62, 530), r"$2\vec{T}$", fs=FS, color=SBLUE)
    tx(ax, (xc + 70, 825), r"$m\vec{g}$", fs=FS, color=SBLUE)
arrow(ax, (1065 + R, 660), (1268.3, 660), color=SBLUE, lw=W, ms=20, z=4)
tx(ax, (1290, 600), r"$\vec{F}_A$", fs=FS, color=SBLUE)
arrow(ax, (868.3, 943.3), (1360, 943.3), lw=W, ms=20, z=4)
tx(ax, (1390, 1000), "$x$", fs=FS)
# отклонённое положение
H, B2 = (1910, 126.7), (2290, 568.3)
ax.plot(*zip(*smooth([(1526.7, 568.3), (1650, 625), (1780, 652), (1910, 660), (2050, 648), (2243, 602)], 8)),
        color="#9aa1a7", lw=W, ls=(0, (6, 4)), zorder=2)
a2 = math.degrees(math.atan2(B2[1] - H[1], B2[0] - H[0]))
ax.add_patch(matplotlib_wedge(H, 100, a2, 90))
line(ax, [H, (B2[0] - (B2[0] - H[0]) / 582 * R, B2[1] - (B2[1] - H[1]) / 582 * R)], lw=W, z=3)
ball(ax, B2, R, fc="#e5e7e9", lw=W, z=5)
arrow(ax, (1910, 660), (2106.7, 660), color=GREEN, lw=W, ms=20, z=6)
tx(ax, (2113.3, 735), r"$\vec{v}_0$", fs=FS, color=GREEN)
tx(ax, (1968.3, 276.7), r"$\alpha_{max}$", fs=FS, color=GREEN)
tx(ax, (2143.3, 326.7), "$L$", fs=FS)
done(fig, "t25_rod_current_pulse_s0")



def lens_conv(ax, x, y0, y1, lw, ms):
    """Собирающая линза: вертикаль со стрелками на концах."""
    ym = (y0 + y1) / 2
    arrow(ax, (x, ym), (x, y0), lw=lw, ms=ms, z=4)
    arrow(ax, (x, ym), (x, y1), lw=lw, ms=ms, z=4)


def tick(ax, x, y, up, down, lw):
    line(ax, [(x, y - up), (x, y + down)], lw=lw, z=4, cap="butt")


# треугольник ABC перед собирающей линзой (катет BC на 2F)
fig, ax = px.new((397, 14, 1283, 532))
FS = 24
W = 2.0
YA = 272.3
line(ax, [(397.3, YA), (1280.9, YA)], lw=W, z=2)
lens_conv(ax, 946.4, 14, 530.5, W, 30)
px.poly(ax, [(465.5, YA), (465.5, 64.1), (606.4, YA)], fc=GREEN, ec=D, lw=2.2, z=5)
ax.add_patch(Arc((606.4, YA), 112, 112, theta1=180, theta2=235.9, color=D, lw=1.8, zorder=6))
tick(ax, 465.5, YA, 0, 11, W)
for x in (707.3, 1185.5):
    tick(ax, x, YA, 14, 13, W)
tx(ax, (530.9, 230), r"$\alpha$", fs=FS)
tx(ax, (467.3, 312), "$2F$", fs=FS)
tx(ax, (540, 312), "$c$", fs=FS)
tx(ax, (707.3, 312), "$F$", fs=FS)
tx(ax, (924.5, 312), "$O$", fs=FS)
tx(ax, (1185.5, 312), "$F$", fs=FS)
done(fig, "t25_triangle_lens")



def ray(ax, pts, marks, lw=1.5, ms=18, color=GREEN):
    """Луч по точкам pts; marks — доли (сегмент, t) для стрелок-направлений."""
    line(ax, pts, color=color, lw=lw, z=3)
    for i, t in marks:
        a, b = pts[i], pts[i + 1]
        p0 = (a[0] + (b[0] - a[0]) * (t - 0.04), a[1] + (b[1] - a[1]) * (t - 0.04))
        p1 = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        arrow(ax, p0, p1, color=color, lw=lw, ms=ms, z=4)


# решение: построение изображения треугольника
fig, ax = px.new((228, 12, 1452, 536))
FS = 24
W = 2.0
YA, XO = 271.3, 776.3
line(ax, [(226, YA), (1457.5, YA)], lw=W, z=2)
lens_conv(ax, XO, 27.5, 530, W, 30)
Cp = (1257.5, 477.5)
ray(ax, [(297.5, 61.3), (XO, 61.3), (1016.3, YA), Cp], [(0, 0.55), (2, 0.2)])
ray(ax, [(297.5, 61.3), (XO, YA), Cp], [(0, 0.72), (1, 0.43)])
px.poly(ax, [(297.5, YA), (297.5, 61.3), (438.8, YA)], fc=GREEN, ec=D, lw=2.2, z=5)
px.poly(ax, [(1257.5, YA), (1395, YA), Cp], fc=GREEN, ec=D, lw=2.2, z=5)
ax.add_patch(Arc((438.8, YA), 112, 112, theta1=180, theta2=235.9, color=D, lw=1.8, zorder=6))
bA = math.degrees(math.atan2(Cp[1] - YA, Cp[0] - 1395))
for r in (75, 95):
    ax.add_patch(Arc((1395, YA), r, r, theta1=bA, theta2=180, color=D, lw=1.8, zorder=6))
line(ax, [(1257.5, YA + 35), (1292.5, YA + 35), (1292.5, YA)], lw=1.6, z=6, cap="butt")
for x in (538.8, 1016.3):
    tick(ax, x, YA, 14, 13, W)
tick(ax, 297.5, YA, 0, 11, W)
tick(ax, 1257.5, YA, 11, 0, W)
for x in (438.8, 1395):
    dash(ax, [(x, YA), (x, 530)], color=GREY, lw=1.5, on=8, off=6, z=2)
dim_h(ax, 498.8, 440, XO - 2, (600, 600), lw=1.6, ms=20)
dim_h(ax, 498.8, XO + 2, 1393.5, (1090, 1090), lw=1.6, ms=20)
tx(ax, (601.3, 466), "$d$", fs=FS, color=GREY)
tx(ax, (1095, 466), "$f$", fs=FS, color=GREY)
for (x, y), t in (((263.8, 55), "$C$"), ((263.8, 230), "$B$"), ((463.8, 230), "$A$"), ((297.5, 311), "$2F$"),
                  ((370, 311), "$c$"), ((538.8, 311), "$F$"), ((757.5, 311), "$O$"), ((1016.3, 311), "$F$"),
                  ((1257.5, 222), "$B'$"), ((1401.3, 222), "$A'$"), ((1211.3, 311), "$2F$"), ((1328, 466), "$C\\,'$"),
                  ((1320, 332.5), r"$\beta$"), ((360, 232.5), r"$\alpha$")):
    tx(ax, (x, y), t, fs=FS)
done(fig, "t25_triangle_lens_s0")



LBLUE = "#dbeafe"


def star(ax, c, r, n=8, lw=1.4, fc=GREEN, z=7):
    """Точечный источник: n-лучевая звёздочка."""
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    px.poly(ax, pts, fc=fc, ec=D, lw=lw, z=z)


def half_lens(ax, x0, x1, ycut, xtip, ytip, cl, cr, lw=1.5):
    """Половина линзы: плоский срез y=ycut от x0 до x1, вершина (xtip, ytip); cl, cr — контрольные точки краёв."""
    B = lambda P0, C, P2: [bez(P0, C, P2, i / 30) for i in range(31)]  # noqa: E731
    pts = B((x0, ycut), cl, (xtip, ytip)) + B((xtip, ytip), cr, (x1, ycut))[1:]
    px.poly(ax, pts, fc=LBLUE, ec=SBLUE, lw=lw, z=4)


# линза разрезана пополам, половинки раздвинуты на 2r; источник S на расстоянии d
fig, ax = px.new((470, 0, 1217, 512))
FS = 22
W = 1.8
YA = 248.8
line(ax, [(471.2, YA), (1214.4, YA)], lw=W, z=2)
half_lens(ax, 738.4, 824.8, 170.4, 781.6, 0, (749, 40), (808, 40))
half_lens(ax, 738.4, 824.8, 327.2, 781.6, 496, (749, 457), (808, 457))
for y in (170.4, 327.2):
    dash(ax, [(824.8, y), (1024, y)], color=GREY, lw=1.6, on=10, off=7, z=2)
arrow(ax, (949.6, YA), (949.6, 171.4), lw=W, ms=24, z=4)
arrow(ax, (949.6, YA), (949.6, 326.2), lw=W, ms=24, z=4)
dash(ax, [(528, YA + 18), (528, 502.4)], color=GREY, lw=1.6, on=10, off=7, z=2)
dim_h(ax, 502.4, 529, 780.6, (655, 655), color=D, lw=W, ms=24)
star(ax, (528, YA), 17.6)
tx(ax, (970.4, 214.4), "$r$", fs=FS)
tx(ax, (530.4, 209.6), "$S$", fs=FS)
tx(ax, (657.6, 476), "$d$", fs=FS)
done(fig, "t25_split_lens")


# решение: два изображения S′ и S″ от половинок линзы
fig, ax = px.new((430, 5, 1257, 519))
FS = 22
W = 1.8
RW = 2.4
YA, XL = 260.9, 812
Sx = (585.9, YA)
S1, S2 = (1116.3, 80), (1116.3, 446.1)
line(ax, [(429.3, YA), (1259.8, YA)], lw=W, z=2)
for y in (184.3, 339.1):
    dash(ax, [(429.3, y), (1259.8, y)], color=GREY, lw=1.6, on=10, off=7, z=1)
for x in (585.9, 1116.3):
    dash(ax, [(x, 15.7), (x, 504)], color=GREY, lw=1.6, on=10, off=7, z=1)
dash(ax, [(942.4, 78.3), (942.4, 443.5)], color=GREY, lw=1.6, on=10, off=7, z=1)
lens_conv(ax, XL, 13, 513, W, 26)
dash(ax, [(742.4, 239.1), (942.4, 78.3)], color=GREEN, lw=1.6, on=10, off=7, z=2)
dash(ax, [(742.4, 285.2), (942.4, 443.5)], color=GREEN, lw=1.6, on=10, off=7, z=2)
ray(ax, [Sx, (XL, 80), S1], [(0, 0.75), (1, 0.62)], lw=RW, ms=22)
ray(ax, [Sx, (XL, 184.3), S1], [(0, 1.45)], lw=RW, ms=22)
ray(ax, [Sx, (XL, 446.1), S2], [(0, 0.72), (1, 0.62)], lw=RW, ms=22)
ray(ax, [Sx, (XL, 339.1), S2], [(0, 1.45)], lw=RW, ms=22)
for x in (683.3, 942.4):
    for y in (184.3, 339.1):
        tick(ax, x, y, 9, 9, W)
arrow(ax, (840.7, YA), (840.7, 185.3), lw=W, ms=22, z=4)
arrow(ax, (840.7, YA), (840.7, 338.1), lw=W, ms=22, z=4)
arrow(ax, (1116.3, YA), (1116.3, 92), lw=W, ms=22, z=4)
arrow(ax, (1116.3, YA), (1116.3, 434), lw=W, ms=22, z=4)
dim_h(ax, 53.9, 587, XL - 1, (700, 700), color=D, lw=W, ms=22)
dim_h(ax, 53.9, XL + 1, 1115, (965, 965), color=D, lw=W, ms=22)
for c in (Sx, S1, S2):
    star(ax, c, 16)
for (x, y), t in (((703.3, 26), "$d$"), ((968.5, 26), "$f$"), ((859.8, 233), "$r$"), ((1135, 233), "$l$"),
                  ((564.1, 227.8), "$S$"), ((1145, 52.2), "$S'$"), ((1145, 484), "$S''$"),
                  ((672.8, 157), "$F$"), ((668.5, 370), "$F$"), ((959.8, 213), "$F$"), ((959.8, 370), "$F$")):
    tx(ax, (x, y), t, fs=FS)
done(fig, "t25_split_lens_s0")


# решение: смещения H и h изображений относительно оптических осей половинок
fig, ax = px.new((435, 8, 1262, 519))
FS = 22
W = 1.8
RW = 2.4
YA, XL = 262.6, 817
Sx = (590.9, YA)
S1, S2 = (1121.3, 80), (1121.3, 446.1)
line(ax, [(434.3, YA), (1260.4, YA)], lw=W, z=2)
for y in (184.3, 341.7):
    dash(ax, [(434.3, y), (1260.4, y)], color=GREY, lw=1.6, on=10, off=7, z=1)
arrow(ax, (XL, 184.3), (XL, 13), lw=W, ms=26, z=4)
arrow(ax, (XL, 341.7), (XL, 513), lw=W, ms=26, z=4)
ray(ax, [Sx, (XL, 184.3), S1], [(1, 0.62)], lw=RW, ms=22)
ray(ax, [Sx, (XL, 341.7), S2], [(1, 0.62)], lw=RW, ms=22)
arrow(ax, (Sx[0], 222), (Sx[0], 185.3), color=GREY, lw=W, ms=20, z=4)
arrow(ax, (Sx[0], 222), (Sx[0], 248), color=GREY, lw=W, ms=20, z=4)
arrow(ax, (S1[0], 135), (S1[0], 93), color=GREY, lw=W, ms=20, z=4)
arrow(ax, (S1[0], 135), (S1[0], 183.3), color=GREY, lw=W, ms=20, z=4)
for c in (Sx, S1, S2):
    star(ax, c, 16)
for (x, y), t, col in (((560.4, 224.3), "$H$", GREY), ((1143, 134.8), "$h$", GREY), ((569, 304.3), "$S$", D),
                       ((1150, 52.2), "$S'$", D), ((1150, 482), "$S''$", D)):
    tx(ax, (x, y), t, fs=FS, color=col)
done(fig, "t25_split_lens_s1")
