"""Блок 5: ЕГЭ №21–22 (условия и рисунки к решениям) — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)): расположение, пропорции и подписи как в
оригинале; стыки ровные, стрелки кончаются точно в точке. Результат — tools/redraw/preview/ (имена как в images/).
Проверка наложением: REDRAW_EXACT=1.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import devices as dv  # noqa: E402
import px  # noqa: E402
from px import BLUE, D, GREY, arrow, ball, dash, hatch, line, tx  # noqa: E402
from style import FONT, save  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
METER = "#e5e7eb"          # заливка приборов
GREEN = "#2563eb"
RED = dv.RED


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


# ───────────── элементы цепи (в пикселях) ─────────────

def res(ax, x0, y0, x1, y1, lw=px.LW, fc=None):
    """Резистор — прямоугольник."""
    px.rect(ax, x0, y0, x1 - x0, y1 - y0, fc=fc or px.FILLC, lw=lw, z=4)


def meter(ax, c, r, s, fs, lw=px.LW):
    """Прибор: круг с буквой."""
    ball(ax, c, r, fc=METER, lw=lw, z=4)
    tx(ax, c, s, fs=fs, z=6)


def lamp(ax, c, r, lw=px.LW):
    ball(ax, c, r, fc="white", lw=lw, z=4)
    d = r / math.sqrt(2)
    line(ax, [(c[0] - d, c[1] - d), (c[0] + d, c[1] + d)], lw=lw * 0.8, z=5, cap="butt")
    line(ax, [(c[0] - d, c[1] + d), (c[0] + d, c[1] - d)], lw=lw * 0.8, z=5, cap="butt")


def cell_h(ax, x, yc, long_, short, gap, thick, plus_left=True, lw=px.LW):
    """Источник на горизонтальном проводе: две вертикальные пластины у x (длинная — «+»)."""
    xl, xs = (x - gap / 2, x + gap / 2) if plus_left else (x + gap / 2, x - gap / 2)
    line(ax, [(xl, yc - long_ / 2), (xl, yc + long_ / 2)], lw=lw, z=5, cap="butt")
    px.rect(ax, xs - thick / 2, yc - short / 2, thick, short, fc=D, ec=D, lw=0.5, z=5)


def cell_v(ax, xc, y, long_, short, gap, thick, plus_top=True, lw=px.LW):
    """Источник на вертикальном проводе: две горизонтальные пластины у y (длинная — «+»)."""
    yl, ys = (y - gap / 2, y + gap / 2) if plus_top else (y + gap / 2, y - gap / 2)
    line(ax, [(xc - long_ / 2, yl), (xc + long_ / 2, yl)], lw=lw, z=5, cap="butt")
    px.rect(ax, xc - short / 2, ys - thick / 2, short, thick, fc=D, ec=D, lw=0.5, z=5)


def diode(ax, tip, ang, s, lw=px.LW, fc="white"):
    """Диод: треугольник остриём в tip (направление ang, градусы), черта у острия."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    n = (-u[1], u[0])
    b = (tip[0] - u[0] * s, tip[1] - u[1] * s)
    h = s * 0.62
    px.poly(ax, [tip, (b[0] + n[0] * h, b[1] + n[1] * h), (b[0] - n[0] * h, b[1] - n[1] * h)], fc=fc, lw=lw, z=5)
    line(ax, [(tip[0] + n[0] * h, tip[1] + n[1] * h), (tip[0] - n[0] * h, tip[1] - n[1] * h)], lw=lw, z=5, cap="butt")


def term(ax, c, r=9, lw=px.LW):
    """Клемма — пустой кружок."""
    ball(ax, c, r, fc="white", lw=lw, z=6)


def jn(ax, p, r=7):
    px.dot(ax, p, r, z=7)


# ═════════════ ЕГЭ №21 ═════════════

# источник, вольтметр, амперметр; R1 ∥ реостат R2
fig, ax = px.new((612, 68, 1775, 646), k=0.75)
FS = 48
line(ax, [(671, 387), (671, 191), (1148, 191)])
line(ax, [(1266, 191), (1472, 191)])
line(ax, [(1626, 191), (1771, 191), (1771, 642), (671, 642), (671, 406)])
cell_v(ax, 671, 396, 119, 61, 19, 9)
line(ax, [(956, 191), (956, 352)])
line(ax, [(956, 470), (956, 642)])
meter(ax, (956, 411), 59, "$V$", FS)
meter(ax, (1207, 191), 59, "$A$", FS)
res(ax, 1472, 157, 1626, 217)
line(ax, [(1412, 191), (1412, 350), (1477, 350)])
res(ax, 1477, 317, 1630, 377)
line(ax, [(1771, 439), (1596, 439)])
arrow(ax, (1596, 439), (1596, 379), lw=2.0, ms=16)
tx(ax, (1556, 104), "$R_1$", fs=FS)
tx(ax, (1690, 350), "$R_2$", fs=FS)
done(fig, "t21_ammeter_voltmeter_rheostat")


def grid(ax, x0, x1, y0, y1, step_x, step_y, color="#cbd5e1", lw=1.2):
    """Сетка клеток от (x0, y0) до (x1, y1) (y вниз)."""
    x = x0
    while x <= x1 + 0.5:
        line(ax, [(x, y0), (x, y1)], color=color, lw=lw, z=1, cap="butt")
        x += step_x
    y = y1
    while y >= y0 - 0.5:
        line(ax, [(x0, y), (x1, y)], color=color, lw=lw, z=1, cap="butt")
        y -= step_y


def axes(ax, O, xe, ye, lw=2.0, ms=20):
    """Оси из O: x до xe, y до ye (остриё ровно в точке)."""
    arrow(ax, O, (xe, O[1]), lw=lw, ms=ms, z=3)
    arrow(ax, O, (O[0], ye), lw=lw, ms=ms, z=3)


# вольт-амперная характеристика батареи
fig, ax = px.new((447, 20, 1250, 728))
FS = 24
O = (538, 668)
X = lambda u: O[0] + 14 * u  # noqa: E731
Y = lambda i: O[1] - 70 * i  # noqa: E731
grid(ax, O[0], X(40), Y(8), O[1], 70, 70)
axes(ax, O, 1238, 20)
for u in (10, 20, 30, 40):
    line(ax, [(X(u), O[1] - 8), (X(u), O[1] + 8)], lw=2.0, z=3, cap="butt")
    tx(ax, (X(u), 700), str(u), fs=FS)
for i in (2, 4, 6, 8):
    line(ax, [(O[0] - 8, Y(i)), (O[0] + 8, Y(i))], lw=2.0, z=3, cap="butt")
    tx(ax, (505, Y(i)), str(i), fs=FS)
tx(ax, (505, 700), "0", fs=FS)
line(ax, [(X(0), Y(8)), (X(40), Y(0))], color=BLUE, lw=3.0, z=4)
tx(ax, (482, 55), "$I$, А", fs=FS)
tx(ax, (1208, 700), "$U$, В", fs=FS)
done(fig, "t21_battery_graph")


# ───────────── электрометр, руки, провода ─────────────

RING = "#cbd5e1"
GLASS = "#bfdbfe"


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


def electrometer(ax, c, R, needle, lw=2.0, ring=None, legs=True):
    """Электрометр: корпус-кольцо, стержень, стрелка (needle — отклонение от вертикали, градусы), шкала, ножки."""
    ring = ring or R * 0.2
    if legs:
        fl, fr, fm = (c[0] - 0.62 * R, c[1] + 1.36 * R), (c[0] + 0.66 * R, c[1] + 1.22 * R), (c[0], c[1] + 1.12 * R)
        for a, f in ((236, fl), (304, fr)):
            p = (c[0] + R * 0.9 * math.cos(math.radians(a)), c[1] - R * 0.9 * math.sin(math.radians(a)))
            line(ax, [p, f], lw=lw, z=2)
        line(ax, [fl, fm, fr], lw=lw, z=2)
    ball(ax, c, R, fc=RING, lw=lw, z=3)
    ci = (c[0], c[1] - ring * 0.2)
    ball(ax, ci, R - ring, fc="white", lw=lw, z=3)
    ri = R - ring
    for a in range(206, 252, 8):
        t = math.radians(a)
        line(ax, [(ci[0] + ri * 0.72 * math.cos(t), ci[1] - ri * 0.72 * math.sin(t)),
                  (ci[0] + ri * 0.88 * math.cos(t), ci[1] - ri * 0.88 * math.sin(t))], lw=lw * 1.1, z=4, cap="butt")
    line(ax, [(c[0], c[1] - R), (c[0], c[1] + ri * 0.8)], lw=lw, z=4, cap="butt")
    a = math.radians(needle)
    L1, L2 = ri * 0.82, ri * 0.78
    line(ax, [(c[0] - L2 * math.sin(a), c[1] + L2 * math.cos(a)), (c[0] + L1 * math.sin(a), c[1] - L1 * math.cos(a))],
         lw=lw, z=5)
    px.dot(ax, c, R * 0.07, z=6)


def plate(ax, c, w, h, lw=2.0, fc=None):
    px.ellipse(ax, c, w, h, fc=fc or RING, lw=lw, z=6)


def hand(ax, sleeve, fist, s=1.0, lw=1.8):
    """Рука: рукав двумя линиями sleeve = ((x0, y0), (x1, y1), (x0', y0'), (x1', y1')) и кулак с центром fist."""
    a0, a1, b0, b1 = sleeve
    line(ax, [a0, a1], lw=lw, z=7)
    line(ax, [b0, b1], lw=lw, z=7)
    fx, fy = fist
    blob = smooth([a1, (fx - 18 * s, fy - 26 * s), (fx + 14 * s, fy - 24 * s), (fx + 30 * s, fy - 6 * s),
                   (fx + 26 * s, fy + 14 * s), (fx - 4 * s, fy + 24 * s), b1], 10)
    px.poly(ax, blob + [a1], fc="white", lw=lw, z=7, closed=True)
    for k in range(3):
        x = fx - 10 * s + k * 13 * s
        ax.add_patch(px.Arc((x, fy + 12 * s), 12 * s, 10 * s, theta1=0, theta2=180, color=D, lw=lw * 0.8, zorder=8))


def plug(ax, p0, p1, lw=2.0):
    """Штекер провода: толстый отрезок p0–p1."""
    line(ax, [p0, p1], lw=lw * 3, z=7, cap="round")


fig, ax = px.new((198, 9, 1472, 361), k=0.8)
# 1) электрометр с пластиной; вторая пластина на стекле, шерсть и палочка
electrometer(ax, (277, 131), 68, 0)
line(ax, [(276, 39), (276, 63)], lw=2.0, z=3)
plate(ax, (276, 39), 156, 29)
px.poly(ax, [(397, 227), (557, 260), (515, 350), (332, 302)], fc=GLASS, ec=BLUE, lw=1.2, z=2)
plate(ax, (452, 282), 165, 82)
line(ax, [(447, 165), (447, 282)], color="#9ca3af", lw=3.5, z=7)
line(ax, smooth([(330, 203), (368, 197), (395, 192), (430, 205), (500, 222), (552, 236), (545, 248)]), lw=2.0, z=3)
plug(ax, (318, 205), (338, 202))
plug(ax, (545, 248), (515, 262))
px.poly(ax, smooth([(247, 262), (275, 252), (330, 262), (325, 282), (282, 330), (262, 312), (247, 262)], 8),
        fc=GREEN, ec=GREEN, lw=1.0, z=4)
line(ax, [(242, 337), (354, 223)], color="#6b7280", lw=4.5, z=5)
# 2) верхняя пластина в руке над пластиной электрометра
electrometer(ax, (865, 260), 78, 26)
line(ax, [(865, 165), (865, 182)], lw=2.0, z=3)
plate(ax, (864, 150), 172, 31)
plate(ax, (864, 136), 172, 31)
line(ax, [(866, 22), (866, 136)], color="#9ca3af", lw=3.5, z=7)
hand(ax, ((700, 20), (790, 35), (700, 73), (790, 65)), (822, 42), 0.75)
line(ax, smooth([(950, 138), (1000, 133), (995, 175), (1003, 240), (1000, 300), (945, 333)]), lw=2.0, z=3)
plug(ax, (935, 141), (958, 137))
plug(ax, (945, 333), (922, 342))
# 3) то же, между пластинами вводят стекло
electrometer(ax, (1327, 257), 80, 17)
line(ax, [(1327, 162), (1327, 178)], lw=2.0, z=3)
px.poly(ax, [(1232, 137), (1480, 135), (1432, 175), (1185, 175)], fc=GLASS, ec="none", lw=0, z=5)
plate(ax, (1325, 150), 180, 31)
plate(ax, (1327, 135), 180, 31)
line(ax, [(1327, 22), (1327, 135)], color="#9ca3af", lw=3.5, z=7)
hand(ax, ((1165, 18), (1255, 33), (1165, 73), (1255, 63)), (1287, 40), 0.75)
hand(ax, ((1163, 250), (1205, 214), (1180, 200), (1218, 178)), (1232, 180), 0.7)
line(ax, smooth([(1430, 138), (1462, 132), (1458, 190), (1462, 260), (1458, 300), (1400, 333)]), lw=2.0, z=3)
plug(ax, (1418, 141), (1440, 136))
plug(ax, (1400, 333), (1378, 342))
done(fig, "t21_capacitor_glass")


# кольцо на нитях у катушки на подставке; реостат и источник
fig, ax = px.new((807, 11, 1480, 1080), k=0.9)
FS = 44
px.rect(ax, 811, 13, 213, 16, fc="white", z=3)
line(ax, [(853, 29), (884, 283)])
line(ax, [(981, 29), (947, 283)])
px.ellipse(ax, (917, 440), 160, 342, fc="none", lw=px.LW * 1.2, z=4)
px.ellipse(ax, (920, 440), 134, 314, fc="none", lw=px.LW * 1.2, z=4)
dash(ax, [(813, 440), (1480, 440)], color=D, lw=2.4, on=6, off=5, z=3)
xs = [1060 + 38.2 * i for i in range(7)]
for i, x in enumerate(xs):
    ax.add_patch(px.Arc((x, 442), 102, 178, theta1=-90, theta2=90, color=D, lw=px.LW, zorder=5))
    if i == 0:
        ax.add_patch(px.Arc((x, 442), 102, 178, theta1=90, theta2=270, color=D, lw=px.LW, zorder=5))
    else:
        ax.add_patch(px.Arc((x, 442), 102, 178, theta1=90, theta2=270, color="#9ca3af", lw=px.LW, ls=(0, (4, 3)),
                            zorder=4))
# подставка
px.poly(ax, [(997, 613), (1443, 613), (1297, 773), (851, 773)], fc="white", z=2)
px.poly(ax, [(851, 773), (1297, 773), (1297, 808), (851, 808)], fc="white", z=2)
px.poly(ax, [(1297, 773), (1443, 613), (1443, 648), (1297, 808)], fc="white", z=2)
# выводы катушки, реостат, источник
line(ax, [(1041, 531), (1041, 673), (941, 773), (941, 843)], z=3)
line(ax, [(1297, 531), (1297, 673), (1197, 773), (1197, 987), (1113, 987)], z=3)
cell_h(ax, 1098, 987, 107, 45, 24, 10, plus_left=True)
line(ax, [(1086, 987), (1041, 987), (1041, 929), (1010, 929)], z=3)
arrow(ax, (1010, 929), (981, 929), lw=2.2, ms=20)
res(ax, 901, 843, 981, 1013, fc="white")
tx(ax, (858, 931), "$R$", fs=FS)
tx(ax, (1190, 1047), r"$\mathcal{E}, r$", fs=FS)
done(fig, "t21_coil_ring")


WALL = "#94a3b8"


def pot(ax, x0, x1, y_top, y_bot, wl, r=44, lw=12):
    """Сосуд: толстые серые стенки со скруглённым дном (по осевой линии), вода до уровня wl."""
    pts = [(x0, y_top)]
    for a in range(180, 271, 6):
        t = math.radians(a)
        pts.append((x0 + r + r * math.cos(t), y_bot - r - r * math.sin(t)))
    for a in range(270, 361, 6):
        t = math.radians(a)
        pts.append((x1 - r + r * math.cos(t), y_bot - r - r * math.sin(t)))
    pts.append((x1, y_top))
    if wl is not None:
        water = [(x0, wl)] + [p for p in pts[1:-1] if p[1] >= wl] + [(x1, wl)]
        px.poly(ax, water, fc=px.FILLC, ec="none", z=1)
    line(ax, pts, color=WALL, lw=lw, z=2, cap="butt")


def key_open(ax, pivot, tip, lw=px.LW):
    line(ax, [pivot, tip], lw=lw, z=5)


# нагреватель: два резистора в воде, ключ К замкнут
fig, ax = px.new((413, 13, 1291, 532))
FS = 30
pot(ax, 425, 1279, 137, 515, 294)
line(ax, [(547, 247), (547, 16), (1159, 16), (1159, 466), (1085, 466)])
line(ax, [(547, 316), (547, 466), (649, 466)])
line(ax, [(765, 466), (969, 466)])
line(ax, [(882, 466), (882, 187), (988, 187)])
line(ax, [(1054, 187), (1159, 187)])
res(ax, 649, 444, 765, 489, fc=METER)
res(ax, 969, 444, 1085, 489, fc=METER)
key_open(ax, (547, 316), (500, 257))
for p in ((547, 247), (547, 316), (882, 466), (1159, 187)):
    jn(ax, p, 7)
term(ax, (997, 187), 9)
term(ax, (1045, 187), 9)
tx(ax, (512, 221), "К", fs=FS - 2)
tx(ax, (716, 406), "$R_2$", fs=FS)
tx(ax, (1031, 406), "$R_1$", fs=FS)
tx(ax, (1021, 146), "$U$", fs=FS)
done(fig, "t21_heater_key_closed")

# решение: R1 ∥ R2
fig, ax = px.new((726, 21, 961, 580))
FS = 30
line(ax, [(779, 71), (727, 71), (727, 547), (769, 547)])
line(ax, [(907, 71), (959, 71), (959, 547), (917, 547)])
line(ax, [(727, 304), (769, 304)])
line(ax, [(917, 304), (959, 304)])
res(ax, 769, 277, 917, 331, fc=METER)
res(ax, 769, 522, 917, 577, fc=METER)
term(ax, (790, 71), 11)
term(ax, (896, 71), 11)
tx(ax, (846, 237), "$R_1$", fs=FS)
tx(ax, (846, 487), "$R_2$", fs=FS)
tx(ax, (844, 37), "$U$", fs=FS)
done(fig, "t21_heater_key_closed_s0")


def one_r(name):
    fig, ax = px.new((693, 36, 994, 351))
    line(ax, [(779, 85), (697, 85), (697, 324), (770, 324)])
    line(ax, [(908, 85), (992, 85), (992, 324), (918, 324)])
    res(ax, 770, 293, 918, 348, fc=METER)
    term(ax, (790, 85), 11)
    term(ax, (897, 85), 11)
    tx(ax, (845, 255), "$R_1$", fs=30)
    tx(ax, (845, 55), "$U$", fs=30)
    done(fig, name)


one_r("t21_heater_key_closed_s1")
one_r("t21_heater_key_positions_s1")

# решение: R1 и R2 последовательно
fig, ax = px.new((597, 37, 1086, 352))
line(ax, [(781, 85), (600, 85), (600, 324), (655, 324)])
line(ax, [(908, 85), (1083, 85), (1083, 324), (1033, 324)])
line(ax, [(802, 324), (885, 324)])
res(ax, 655, 293, 802, 348, fc=METER)
res(ax, 885, 293, 1033, 348, fc=METER)
term(ax, (792, 85), 11)
term(ax, (897, 85), 11)
tx(ax, (730, 255), "$R_1$", fs=30)
tx(ax, (960, 255), "$R_2$", fs=30)
tx(ax, (847, 55), "$U$", fs=30)
done(fig, "t21_heater_key_positions_s0")


def zigzag(ax, x0, x1, ytop, ybot, n=6, lw=px.LW):
    """Спираль нагревателя как в оригинале: n острых пиков вверх, впадины глубже концов, концы снизу."""
    s = x1 - x0
    ye = ybot - (ybot - ytop) * 0.11
    pts = [(x0, ye)]
    for i in range(n):
        xp = x0 + s * (0.10 + 0.1695 * i)
        pts.append((xp, ytop))
        if i < n - 1:
            pts.append((xp + s * 0.0667, ybot))
    pts.append((x1, ye))
    line(ax, pts, lw=lw, z=5, cap="butt")


def heater_panel(ax, L, R, top, mid, ycoil, r1, r2, j, coil, ves, wl, terms, dots, closed_to, caption, labels, FS):
    """Сосуд с двумя спиралями R1, R2; провода U и ключ К (closed_to = 1 — по верхнему проводу, 2 — вниз)."""
    vx0, vx1, vtop_l, vtop_r, vbot = ves
    px.poly(ax, [(vx0, wl), (vx1, wl), (vx1, vbot), (vx0, vbot)], fc="#e5e7eb", ec="none", z=1)
    line(ax, [(vx0, vtop_l), (vx0, vbot), (vx1, vbot), (vx1, vtop_r)], lw=px.LW, z=2)
    line(ax, [(terms[0] - 20, top), (L, top), (L, mid[0]), (mid[1], mid[0]), (mid[1], ycoil), (r1[0], ycoil)])
    line(ax, [(r2[1], ycoil), (mid[3], ycoil), (mid[3], mid[0]), (R, mid[0]), (R, top), (dots[1], top)])
    line(ax, [(terms[1] + 20, top), (dots[0], top)])
    line(ax, [(r1[1], ycoil), (r2[0], ycoil)])
    line(ax, [(j, ycoil), (j, dots[2])])
    if closed_to == 1:
        line(ax, [(dots[0], top), (dots[1], top)])
    else:
        line(ax, [(dots[0], top), (dots[0], dots[2])])
    for x0, x1 in (r1, r2):
        px.rect(ax, x0, coil[0], x1 - x0, coil[1] - coil[0], fc="none", lw=px.LW, z=4)
        zigzag(ax, x0 + 7, x1 + 4, coil[2], coil[3])
    for t in terms:
        term(ax, (t, top), 20)
    for p in ((dots[0], top), (dots[1], top), (dots[0], dots[2])):
        jn(ax, p, 20)
    for s, p in labels:
        tx(ax, p, s, fs=FS)
    tx(ax, caption[1], caption[0], fs=FS)


fig, ax = px.new((180, 18, 2634, 991), k=1.4)
FS = 34
heater_panel(ax, 183, 1173, 123, (310, 354, 0, 1001), 667, (370, 654), (699, 982), 679, (617, 733, 574, 779),
             (267, 1093, 410, 405, 856), 463, (447, 565), (679, 807, 258), 1, ("Рис. а", (670, 963)),
             [("$U$", (514, 50)), ("1", (807, 50)), ("К", (746, 263)), ("$R_1$", (514, 517)), ("$R_2$", (850, 517))], FS)
heater_panel(ax, 1639, 2613, 117, (306, 1813, 0, 2456), 667, (1827, 2114), (2154, 2439), 2134, (611, 729, 567, 774),
             (1724, 2549, 407, 399, 855), 460, (1903, 2020), (2134, 2263, 256), 2, ("Рис. б", (2130, 960)),
             [("$U$", (1987, 46)), ("2", (2070, 260)), ("К", (2191, 189)), ("$R_1$", (1966, 517)),
              ("$R_2$", (2306, 517))], FS)
done(fig, "t21_heater_key_positions")


def switch_arrow(ax, p0, p1, bend=0.35, lw=1.8):
    """Изогнутая стрелка переключения ключа от p0 к p1."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    c = (mx - dy * bend, my + dx * bend)
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in [i / 20 for i in range(21)]]
    line(ax, pts[:-2], lw=lw, z=6)
    arrow(ax, pts[-3], pts[-1], lw=lw, ms=16, z=6)


# лампа и диод, два источника, ключ К (1 → 2)
fig, ax = px.new((542, 13, 1144, 752))
FS = 30
line(ax, [(1093, 193), (1093, 65), (992, 65)])
line(ax, [(972, 65), (740, 65), (740, 335)])
cell_h(ax, 982, 65, 90, 35, 20, 9, plus_left=False)
line(ax, [(740, 258), (900, 258)])
line(ax, [(915, 258), (1028, 258)])
cell_h(ax, 907, 258, 90, 35, 15, 9, plus_left=True)
line(ax, [(1093, 258), (1093, 728), (994, 728)])
line(ax, [(876, 728), (740, 728), (740, 650)])
res(ax, 876, 705, 994, 748, fc=METER)
line(ax, [(622, 650), (622, 335), (858, 335), (858, 650), (622, 650)])
lamp(ax, (622, 405), 36)
res(ax, 598, 476, 643, 592, fc=METER)
diode(ax, (858, 493), -90, 52)
for p in ((1093, 193), (1028, 258), (1093, 258)):
    jn(ax, p, 7)
switch_arrow(ax, (1067, 292), (1086, 210), bend=-0.35)
tx(ax, (945, 27), "−", fs=FS)
tx(ax, (1025, 27), "+", fs=FS)
tx(ax, (865, 232), "+", fs=FS)
tx(ax, (945, 232), "−", fs=FS)
tx(ax, (1127, 168), "2", fs=FS)
tx(ax, (1130, 232), "К", fs=FS - 2)
tx(ax, (1020, 298), "1", fs=FS)
tx(ax, (565, 537), "$R$", fs=FS)
tx(ax, (935, 670), "$R$", fs=FS)
done(fig, "t21_lamp_diode_key")

# решение: источник и резистор
fig, ax = px.new((670, 14, 1038, 411))
FS = 32
line(ax, [(843, 80), (672, 80), (672, 330), (798, 330)])
line(ax, [(863, 80), (1035, 80), (1035, 330), (910, 330)])
cell_h(ax, 853, 80, 100, 48, 20, 10, plus_left=True)
res(ax, 798, 305, 910, 360, fc=METER)
tx(ax, (812, 27), "+", fs=FS)
tx(ax, (888, 27), "−", fs=FS)
tx(ax, (800, 120), r"$\mathcal{E}$", fs=FS)
tx(ax, (855, 390), "$R$", fs=FS)
done(fig, "t21_lamp_diode_key_s0")

# решение: лампа и два резистора последовательно
fig, ax = px.new((468, 9, 1150, 406))
FS = 32
line(ax, [(842, 73), (567, 73), (567, 325), (653, 325)])
line(ax, [(862, 73), (1147, 73), (1147, 325), (1062, 325)])
line(ax, [(765, 325), (950, 325)])
cell_h(ax, 852, 73, 100, 47, 20, 10, plus_left=False)
lamp(ax, (567, 200), 37)
res(ax, 653, 300, 765, 355, fc=METER)
res(ax, 950, 300, 1062, 355, fc=METER)
tx(ax, (810, 20), "−", fs=FS)
tx(ax, (888, 20), "+", fs=FS)
tx(ax, (905, 100), r"$\mathcal{E}$", fs=FS)
tx(ax, (494, 200), "$R$", fs=FS)
tx(ax, (707, 381), "$R$", fs=FS)
tx(ax, (1008, 381), "$R$", fs=FS)
done(fig, "t21_lamp_diode_key_s1")


def coil_h(ax, x0, x1, y, n=3, lw=px.LW):
    """Катушка на горизонтальном проводе: n полуокружностей вверх."""
    r = (x1 - x0) / (2 * n)
    for i in range(n):
        ax.add_patch(px.Arc((x0 + r * (2 * i + 1), y), 2 * r, 2 * r, theta1=180, theta2=360, color=D, lw=lw, zorder=4))


# лампа параллельно катушке; график I(t); оси «Яркость»
fig, ax = px.new((194, 13, 1490, 1070))
FS = 32
line(ax, [(194, 414), (401, 414)])
line(ax, [(566, 414), (770, 414)])
coil_h(ax, 401, 566, 414)
arrow(ax, (318, 414), (356, 414), lw=2.2, ms=20)
line(ax, [(291, 414), (291, 174), (440, 174)])
line(ax, [(514, 174), (673, 174), (673, 414)])
lamp(ax, (477, 174), 37)
jn(ax, (291, 414), 8)
jn(ax, (673, 414), 8)
tx(ax, (349, 374), "$I$", fs=FS)
tx(ax, (487, 347), "$L$", fs=FS)
tx(ax, (477, 103), "Л", fs=FS - 2)
tx(ax, (473, 536), "а)", fs=FS - 2)
O = (1049, 403)
axes(ax, O, 1473, 14)
dash(ax, [(1227, 71), (1227, 403)], color=GREY, lw=2.0)
line(ax, [(1049, 271), (1227, 154), (1444, 154)], color=BLUE, lw=3.2, z=4)
tx(ax, (1023, 36), "$I$", fs=FS)
tx(ax, (1011, 429), "0", fs=FS - 2)
tx(ax, (1230, 436), "$t_0$", fs=FS)
tx(ax, (1473, 429), "$t$", fs=FS)
tx(ax, (1230, 536), "б)", fs=FS - 2)
O = (677, 1007)
axes(ax, O, 1116, 617)
dash(ax, [(856, 679), (856, 1007)], color=GREY, lw=2.0)
tx(ax, (537, 650), "Яркость", fs=FS - 4)
tx(ax, (637, 1040), "0", fs=FS - 2)
tx(ax, (859, 1040), "$t_0$", fs=FS)
tx(ax, (1101, 1036), "$t$", fs=FS)
done(fig, "t21_lamp_parallel_coil")

# решение: яркость до t0 постоянна, после — ноль
fig, ax = px.new((416, 5, 1136, 350))
FS = 32
arrow(ax, (636, 345), (636, 5), lw=2.0, ms=20, z=3)
arrow(ax, (636, 283), (1136, 283), lw=2.0, ms=20, z=3)
dash(ax, [(810, 90), (810, 283)], color=GREY, lw=2.0)
line(ax, [(636, 90), (810, 90)], color=BLUE, lw=3.6, z=4)
line(ax, [(810, 283), (1083, 283)], color=BLUE, lw=3.6, z=4)
for p in ((636, 90), (810, 90), (810, 283)):
    px.dot(ax, p, 9, color=BLUE, z=5)
tx(ax, (415, 32), "Яркость", fs=FS - 7, ha="left")
tx(ax, (813, 326), "$t_0$", fs=FS)
tx(ax, (1117, 322), "$t$", fs=FS)
done(fig, "t21_lamp_parallel_coil_s0")


def plates_rheo(dy, yp, ybat, ybot, rr, rh):
    """Конденсатор (пластины yp), R вертикально, реостат с ползунком сверху, источник справа."""
    line(ax, [(676, yp[0]), (676, 125 + dy), (920, 125 + dy)])
    line(ax, [(676, yp[1]), (676, ybot), (1116, ybot), (1116, ybat[1])])
    line(ax, [(1116, ybat[0]), (1116, 20 + dy), (980, 20 + dy)])
    arrow(ax, (980, 20 + dy), (980, rh[0]), lw=2.2, ms=22)
    line(ax, [(620, yp[0]), (730, yp[0])], lw=2.6, cap="butt")
    line(ax, [(620, yp[1]), (730, yp[1])], lw=2.6, cap="butt")
    res(ax, 920, rh[0], 1040, rh[1], fc=METER)
    line(ax, [(846, 125 + dy), (846, ybot)])
    res(ax, 822, rr[0], 868, rr[1], fc=METER)
    line(ax, [(1098, ybat[0]), (1135, ybat[0])], lw=6, cap="butt")
    line(ax, [(1072, ybat[1]), (1162, ybat[1])], lw=2.6, cap="butt")
    jn(ax, (846, 125 + dy), 7)
    jn(ax, (846, ybot), 7)


fig, ax = px.new((506, 18, 1223, 339))
FS = 29
plates_rheo(0, (191, 268), (230, 248), 332, (165, 282), (102, 147))
px.dot(ax, (676, 227), 12)
tx(ax, (566, 227), "$m, q$", fs=FS)
tx(ax, (898, 222), "$R$", fs=FS)
tx(ax, (1168, 292), r"$\mathcal{E}, r$", fs=FS)
done(fig, "t21_plates_rheostat")

fig, ax = px.new((507, 14, 1223, 352))
FS = 29
plates_rheo(-3, (150, 303), (227, 245), 327, (162, 277), (98, 143))
px.dot(ax, (676, 222), 12)
arrow(ax, (676, 222), (676, 160), lw=2.4, ms=20, z=7)
arrow(ax, (676, 222), (676, 285), lw=2.4, ms=20, z=7)
arrow(ax, (945, 73), (848, 73), lw=2.4, ms=20)
arrow(ax, (564, 295), (564, 163), lw=2.4, ms=20)
tx(ax, (525, 240), r"$\vec{E}$", fs=FS)
tx(ax, (718, 185), r"$\vec{F}$", fs=FS)
tx(ax, (730, 263), r"$m\vec{g}$", fs=FS)
tx(ax, (898, 217), "$R$", fs=FS)
tx(ax, (1168, 287), r"$\mathcal{E}, r$", fs=FS)
tx(ax, (632, 123), "−", fs=FS, color=BLUE)
tx(ax, (632, 227), "+", fs=FS, color=RED)
tx(ax, (632, 330), "+", fs=FS, color=RED)
done(fig, "t21_plates_rheostat_s0")


def b_into(ax, c, r=29, color=GREEN):
    """Линия индукции «от нас»: окружность с крестом."""
    ball(ax, c, r, fc="white", ec=color, lw=2.6, z=4)
    d = r * 0.707
    line(ax, [(c[0] - d, c[1] - d), (c[0] + d, c[1] + d)], color=color, lw=2.6, z=5, cap="butt")
    line(ax, [(c[0] - d, c[1] + d), (c[0] + d, c[1] - d)], color=color, lw=2.6, z=5, cap="butt")


def crossed(dx, forces):
    FS = 31
    for y in (98, 276, 455):
        arrow(ax, (653 + dx, y), (1053 + dx, y), lw=2.6, ms=24, z=3)
    for c in ((712, 184), (960, 184), (712, 365), (960, 365)):
        b_into(ax, (c[0] + dx, c[1]))
    xc = 836 + dx
    dash(ax, [(xc, 55), (xc, 502)], lw=2.2, on=3.2, off=3.2)
    arrow(ax, (xc, 351), (xc, 203), color=GREEN, lw=2.6, ms=24, z=7)
    if forces:
        arrow(ax, (xc, 351), (746, 351), color=GREEN, lw=2.6, ms=24, z=7)
        arrow(ax, (xc, 351), (937, 351), color=GREEN, lw=2.6, ms=24, z=7)
        tx(ax, (777, 320), r"$\vec{F}_l$", fs=FS)
        tx(ax, (898, 318), r"$\vec{F}_e$", fs=FS)
    px.dot(ax, (xc, 351), 8, color=GREEN, z=8)
    tx(ax, (1028 + dx * 0.4, 58), r"$\vec{E}$", fs=FS)
    tx(ax, (645 + dx, 185), r"$\vec{B}$", fs=FS)
    tx(ax, (xc + 26, 218), r"$\vec{v}$", fs=FS)
    tx(ax, (xc + 32, 376), "$p$", fs=FS)


fig, ax = px.new((623, 19, 1054, 501))
crossed(0, False)
done(fig, "t21_proton_crossed_fields")

fig, ax = px.new((628, 19, 1059, 501))
crossed(5, True)
done(fig, "t21_proton_crossed_fields_s0")


def cavity_sphere(Co, Ro, Ci, Ri):
    """Заряженный шар (зелёный) со сферической полостью, смещённой вниз."""
    from matplotlib.patches import Circle
    ax.add_patch(Circle(Co, Ro, fc=GREEN, ec=D, lw=px.LW * 1.2, zorder=2))
    ax.add_patch(Circle(Ci, Ri, fc="white", ec=D, lw=px.LW * 1.2, zorder=3))


fig, ax = px.new((592, 15, 1095, 517))
cavity_sphere((843, 266), 249, (843, 357), 123)
px.dot(ax, (842, 356), 8)
tx(ax, (869, 380), "$q$", fs=32)
done(fig, "t21_sphere_cavity_field")

fig, ax = px.new((492, 15, 1195, 719))
Co, Ci = (843, 368), (843, 460)
cavity_sphere(Co, 250, Ci, 122)
for i in range(8):
    a = math.radians(45 * i)
    u = (math.cos(a), -math.sin(a))
    P = lambda r, c=Ci: (c[0] + u[0] * r, c[1] + u[1] * r)  # noqa: E731
    line(ax, [Ci, P(122)], lw=2.2, z=4)
    arrow(ax, P(20), P(66), lw=0.1, ms=22, z=5)
    # снаружи — от поверхности шара наружу
    Q = lambda r: (Co[0] + u[0] * r, Co[1] + u[1] * r)  # noqa: E731
    line(ax, [Q(250), Q(345)], lw=2.2, z=4)
    arrow(ax, Q(260), Q(306), lw=0.1, ms=22, z=5)
px.dot(ax, Ci, 9, z=6)
tx(ax, (850, 232), "$E = 0$", fs=29, color="white")
done(fig, "t21_sphere_cavity_field_s0")


def cap_heat(dx, gap, sub):
    """Цепь: клеммы U сверху, R и ключ К (1 — вверх, 2 — к R), конденсатор снизу."""
    FS = 48
    L, Rx, T, B, M = 386 + dx, 994 + dx, 90, 696, 437
    p1, p2 = 605 + dx + (gap[0] if gap else 0), 775 + dx + (gap[1] if gap else 0)
    line(ax, [(617 + dx, T), (L, T), (L, B), (p1, B)], lw=3)
    line(ax, [(p2, B), (Rx, B), (Rx, M)], lw=3)
    line(ax, [(Rx, 341), (Rx, T), (761 + dx, T)], lw=3)
    line(ax, [(L, M), (899 + dx, M)], lw=3)
    for x in (p1, p2):
        line(ax, [(x, 605), (x, 788)], lw=4, cap="butt")
    res(ax, 595 + dx, 405, 783 + dx, 469, lw=3, fc="white")
    term(ax, (617 + dx, T), 13, lw=3)
    term(ax, (761 + dx, T), 13, lw=3)
    for p in ((899 + dx, M), (Rx, M), (Rx, 341)):
        jn(ax, p, 13)
    switch_arrow(ax, (1043 + dx, 364), (936 + dx, 456), bend=0.3, lw=2.6)
    tx(ax, (694 + dx, 40), "$U$", fs=FS)
    tx(ax, (690 + dx, 357), "$R$", fs=FS)
    tx(ax, (899 + dx, 373), "К", fs=FS, family="serif")
    tx(ax, (1049 + dx, 297), "1", fs=FS, family="serif")
    tx(ax, (898 + dx, 503), "2", fs=FS, family="serif")
    tx(ax, (535 + dx, 643), sub, fs=FS)


fig, ax = px.new((383, 8, 2015, 792), k=0.75)
cap_heat(0, None, "$C_1$")
cap_heat(955, (58, -53), "$C_2$")
done(fig, "t21_two_capacitors_heat")


def rbar(ax, p0, p1, w, r=8, lw=1.7, fc="white", z=4):
    """Скруглённая полоса (палочка) шириной w от центра торца p0 до центра торца p1."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    n = (-u[1], u[0])
    pts = []
    for (a, b), a0 in (((L - r, w / 2 - r), -90), ((L - r, -w / 2 + r), 0), ((r, -w / 2 + r), 90), ((r, w / 2 - r), 180)):
        for i in range(10):
            t = math.radians(a0 + 90 * i / 9)
            s_, q_ = a + r * math.cos(t), b - r * math.sin(t)
            pts.append((p0[0] + u[0] * s_ + n[0] * q_, p0[1] + u[1] * s_ + n[1] * q_))
    px.poly(ax, pts, fc=fc, lw=lw, z=z)
    return u, n


def stand_em(ax, cx, cy, needle, nl):
    """Электрометр как в оригинале: кольцо-корпус, стержень, шарик, стрелка, шкала, винт, тренога."""
    R = 96
    # тренога и колонка (сплошная заливка)
    F = dict(fc=D, ec=D, lw=1.2, z=3)
    px.poly(ax, [(cx - 12.5, cy + 94), (cx + 12.5, cy + 94), (cx + 12.5, cy + 166), (cx - 12.5, cy + 166)], **F)
    px.poly(ax, [(cx - 19, cy + 164), (cx + 19, cy + 164), (cx + 19, cy + 186), (cx - 19, cy + 186)], **F)
    for s, (fi, fo) in ((-1, (67, 91)), (1, (80, 103))):       # тренога в перспективе: правая лапа дальше
        px.poly(ax, [(cx + s * 12, cy + 174), (cx + s * (fi + 2), cy + 194), (cx + s * (fi + 2), cy + 212), (cx + s * 8, cy + 204)], **F)
        x0, x1 = sorted((cx + s * fi, cx + s * fo))
        from matplotlib.patches import FancyBboxPatch
        ax.add_patch(FancyBboxPatch((x0, cy + 190), x1 - x0, 28, boxstyle="round,pad=0,rounding_size=5",
                                    fc=D, ec=D, lw=1.2, zorder=3))
    px.poly(ax, [(cx - 11.5, cy + 186), (cx + 11.5, cy + 186), (cx + 11.5, cy + 222), (cx - 11.5, cy + 222)], **F)
    # винт справа снизу
    line(ax, [(cx + 34, cy + 92), (cx + 39, cy + 106)], lw=3.6, z=3)
    ax.add_patch(__import__("matplotlib.patches", fromlist=["Ellipse"]).Ellipse(
        (cx + 40, cy + 111), 23, 19, fc=D, ec=D, lw=1, zorder=3))
    # корпус-кольцо с утолщением снизу
    ball(ax, (cx, cy), R, fc="white", lw=3.4, z=4)
    from matplotlib.patches import Arc
    ax.add_patch(Arc((cx, cy), 2 * R + 6, 2 * R + 6, theta1=62, theta2=118, lw=6.2, color=D, zorder=4))
    # шкала
    for i in range(7):
        a = math.radians(163 - 9.75 * i)
        rc = 68 - 8 * i / 6
        u = (math.cos(a), math.sin(a))
        line(ax, [(cx + u[0] * (rc - 7), cy + u[1] * (rc - 7)), (cx + u[0] * (rc + 7), cy + u[1] * (rc + 7))],
             lw=2.2, z=5, cap="butt")
    # стержень, пробка, крючок
    line(ax, [(cx, cy - 133), (cx, cy + R - 2)], lw=1.5, z=5, cap="butt")
    px.dot(ax, (cx - 3.5, cy - 110), 6.5, z=6)
    px.dot(ax, (cx + 4.5, cy - 102), 5.5, z=6)
    hk = [(cx + 3.5, cy - 92), (cx + 3.5, cy - 70)] + [
        (cx + 9 + 5.5 * math.cos(math.radians(t)), cy - 70 + 5.5 * math.sin(math.radians(t))) for t in range(180, -25, -15)]
    line(ax, hk, lw=1.5, z=5)
    # стрелка
    a = math.radians(needle)
    s_, c_ = math.sin(a), math.cos(a)
    line(ax, [(cx - nl[1] * s_, cy + nl[1] * c_), (cx + nl[0] * s_, cy - nl[0] * c_)], lw=1.6, z=6)
    px.dot(ax, (cx, cy), 6, z=7)
    # шарик сверху
    ball(ax, (cx, cy - 173), 41.5, fc="white", lw=1.5, z=5)


def em_pair(dx, dy, xs, needle, nl):
    for x in xs:
        stand_em(ax, x + dx, 306 + dy, needle, nl)
    yb = 100 + dy
    line(ax, [(xs[0] + dx - 41.5, yb), (xs[1] + dx + 41.5, yb)], lw=2.9, z=6, cap="butt")
    xc = (xs[0] + xs[1]) / 2 + dx - 3.5
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((xc - 7.5, yb - 24), 15, 48, boxstyle="round,pad=0,rounding_size=7",
                                fc="none", ec=D, lw=1.5, zorder=7))


def stick(p0, p1, signs, plus):
    u, n = rbar(ax, p0, p1, 39.5, r=8, lw=1.7, z=4)
    for c in signs:
        for d in ((n,) if not plus else (n, u)):
            line(ax, [(c[0] - d[0] * 11, c[1] - d[1] * 11), (c[0] + d[0] * 11, c[1] + d[1] * 11)], lw=1.8, z=5, cap="butt")


fig, ax = px.new((141, 18, 1549, 622))
em_pair(0, 0, (240.5, 524), -4, (94, 84))
em_pair(920.5, 0, (240.5, 524), 38, (96, 94))
stick((923, 208.6), (1128, 33.2), ((1061.5, 90.5), (1087.5, 67.5), (1112.5, 45.5)), False)
tx(ax, (383, 604), "Рис. а", fs=24)
tx(ax, (1303, 604), "Рис. б", fs=24)
done(fig, "t21_two_electrometers_neg")

fig, ax = px.new((140, 9, 1548, 617))
em_pair(0, -67, (240.5, 524), -4, (84, 62))
em_pair(920.5, -67, (240.5, 524), 41, (71, 69))
stick((901, 262), (1052.6, 46), ((1040.6, 63), (1016, 98), (992.4, 132)), True)
for x, s in ((238.5, "1"), (525.5, "2"), (1159, "1"), (1446, "2")):
    tx(ax, (x, 516), s, fs=27)
tx(ax, (380, 600), "Рис. 1", fs=24)
tx(ax, (1304, 600), "Рис. 2", fs=24)
done(fig, "t21_two_electrometers_pos")


# два источника, ключ 1/2, диоды Д1, Д2 и лампы Л1, Л2
GRAYR = "#cbd2d9"
fig, ax = px.new((411, 11, 1263, 525))
FS = 30
L, Rr, T, B = 519, 1158, 17.5, 516.5
line(ax, [(L, 108), (L, T), (Rr, T), (Rr, 112)])
line(ax, [(L, 159), (L, B), (Rr, B), (Rr, 162)])
line(ax, [(750, T), (750, 378)])
line(ax, [(937, T), (937, 378)])
line(ax, [(842, 436), (842, B)])
diode(ax, (L, 159), -90, 51.5)
diode(ax, (Rr, 112), 90, 50)
lamp(ax, (L, 408), 36.5)
lamp(ax, (Rr, 408), 36.5)
res(ax, 726, 62, 774, 177, fc=GRAYR)
for x, y0 in ((750, 248), (937, 267)):
    line(ax, [(x - 45, y0), (x + 45, y0)], lw=px.LW, z=5, cap="butt")
px.rect(ax, 729, 262, 41, 7, fc=D, ec=D, lw=0.5, z=5)
px.rect(ax, 916, 246, 40, 7, fc=D, ec=D, lw=0.5, z=5)
# ключ: из точки 1 к общей точке
line(ax, [(750, 378), (842, 436)], z=4)
for p in ((750, T), (937, T), (750, 378), (937, 378), (842, 436), (842, B)):
    jn(ax, p, 8)
tx(ax, (443, 133), "Д2", fs=FS - 2)
tx(ax, (1237, 133), "Д1", fs=FS - 2)
tx(ax, (445, 410), "Л2", fs=FS - 2)
tx(ax, (1240, 410), "Л1", fs=FS - 2)
tx(ax, (806, 126), "$R$", fs=FS)
tx(ax, (689, 291), r"$\mathcal{E}, r$", fs=FS)
tx(ax, (997, 220), r"$\mathcal{E}, r$", fs=FS)
tx(ax, (708, 378), "1", fs=FS - 2)
tx(ax, (893, 378), "2", fs=FS - 2)
done(fig, "t21_two_sources_lamps")


def wire_mark(ax, c, ang, s=17, color=D):
    """Маленький треугольник-указатель тока на проводе (центр c, направление ang)."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    n = (-u[1], u[0])
    tip = (c[0] + u[0] * s / 2, c[1] + u[1] * s / 2)
    b = (c[0] - u[0] * s / 2, c[1] - u[1] * s / 2)
    px.poly(ax, [tip, (b[0] + n[0] * s * 0.36, b[1] + n[1] * s * 0.36), (b[0] - n[0] * s * 0.36, b[1] - n[1] * s * 0.36)],
            fc=color, ec=color, lw=0.6, z=6)


def red_x(ax, c, s=17):
    for d in ((1, 1), (1, -1)):
        line(ax, [(c[0] - d[0] * s, c[1] - d[1] * s), (c[0] + d[0] * s, c[1] + d[1] * s)], color=RED, lw=2.6, z=6)


fig, ax = px.new((260, 20, 1427, 212))
FS = 30
y = 65.5
line(ax, [(262, y), (700, y)])
line(ax, [(982, y), (1425, y)])
diode(ax, (514, y), 0, 77, fc=GREEN)
diode(ax, (1235, y), 0, 77, fc=GREEN)
wire_mark(ax, (345, y), 0)
wire_mark(ax, (608, y), 0)
tx(ax, (341, 108), "$I$", fs=FS)
tx(ax, (610, 108), "$I$", fs=FS)
red_x(ax, (1060, y))
red_x(ax, (1330, y))
arrow(ax, (1265, 158), (1121, 158), lw=2.4, ms=22)
tx(ax, (1197, 194), "$I$", fs=FS)
done(fig, "t21_two_sources_lamps_s0")


# контур при ключе в положении 1: Д2, Л2, R, источник
fig, ax = px.new((549, 11, 1191, 602))
FS = 30
line(ax, [(615, 131), (615, 20), (984, 20), (984, 420), (1125, 420)])
line(ax, [(615, 178), (615, 534), (1183, 534), (1183, 464)])
line(ax, [(1125, 420), (1183, 464)])
diode(ax, (615, 178), -90, 47)
lamp(ax, (615, 330), 34.5)
res(ax, 960, 140, 1006, 254, fc=GRAYR)
line(ax, [(937, 323), (1029, 323)], z=5, cap="butt")
px.rect(ax, 962, 336.5, 41, 7, fc=D, ec=D, lw=0.5, z=5)
jn(ax, (1125, 420), 7)
jn(ax, (1183, 464), 7)
wire_mark(ax, (802, 20), 180, s=24, color=GREEN)
wire_mark(ax, (615, 455), -90, s=24, color=GREEN)
wire_mark(ax, (882, 534), 0, s=24, color=GREEN)
tx(ax, (800, 66), "$I_1$", fs=FS, color=GREEN)
tx(ax, (568, 462), "$I_1$", fs=FS, color=GREEN)
tx(ax, (880, 578), "$I_1$", fs=FS, color=GREEN)
tx(ax, (683, 155), "Д2", fs=FS - 2)
tx(ax, (683, 332), "Л2", fs=FS - 2)
tx(ax, (925, 198), "$R$", fs=FS)
tx(ax, (902, 347), r"$\mathcal{E}, r$", fs=FS)
tx(ax, (1135, 395), "1", fs=FS - 2)
done(fig, "t21_two_sources_lamps_s1")

# контур при ключе в положении 2: источник, Д1, Л1
fig, ax = px.new((518, 12, 1217, 537))
FS = 30
line(ax, [(732, 316), (732, 14), (1117, 14), (1117, 124)])
line(ax, [(732, 332), (732, 412), (591, 412)])
line(ax, [(1117, 172), (1117, 525), (522, 525), (522, 462)])
line(ax, [(591, 412), (522, 462)])
diode(ax, (1117, 124), 90, 48)
lamp(ax, (1117, 318.5), 34.5)
px.rect(ax, 714, 312.5, 37, 7, fc=D, ec=D, lw=0.5, z=5)
line(ax, [(690, 332), (775, 332)], z=5, cap="butt")
jn(ax, (591, 412), 7)
jn(ax, (522, 462), 7)
wire_mark(ax, (1117, 68), 90, s=24, color=GREEN)
wire_mark(ax, (732, 155), -90, s=24, color=GREEN)
wire_mark(ax, (665, 412), 180, s=24, color=GREEN)
wire_mark(ax, (807, 525), 0, s=24, color=GREEN)
tx(ax, (1064, 70), "$I_2$", fs=FS, color=GREEN)
tx(ax, (690, 160), "$I_2$", fs=FS, color=GREEN)
tx(ax, (668, 378), "$I_2$", fs=FS, color=GREEN)
tx(ax, (812, 488), "$I_2$", fs=FS, color=GREEN)
tx(ax, (1186, 150), "Д1", fs=FS - 2)
tx(ax, (1186, 322), "Л1", fs=FS - 2)
tx(ax, (790, 282), r"$\mathcal{E}, r$", fs=FS)
tx(ax, (592, 378), "2", fs=FS - 2)
done(fig, "t21_two_sources_lamps_s2")


# вольтметр, конденсатор, ключ К, резистор, источник
fig, ax = px.new((720, 14, 1016, 495))
FS = 28
L, Rr, T, B = 727, 962.5, 50, 434
line(ax, [(812, T), (L, T), (L, B), (835, B)])
line(ax, [(878, T), (Rr, T), (Rr, 210)])
line(ax, [(855, B), (Rr, B), (Rr, 282)])
line(ax, [(L, 165), (834, 165)])
line(ax, [(855, 165), (Rr, 165)])
line(ax, [(L, 317), (Rr, 317)])
meter(ax, (845, 49), 33, "$V$", FS + 2)
for x in (834, 855):
    line(ax, [(x, 131), (x, 202)], lw=px.LW * 1.1, z=5, cap="butt")
res(ax, 788, 295, 903, 340, fc=GRAYR)
line(ax, [(835, 387), (835, 478)], z=5, cap="butt")
px.rect(ax, 849.5, 413, 6.5, 39, fc=D, ec=D, lw=0.5, z=5)
# ключ К: разомкнутый рычаг и стрелка замыкания
line(ax, [(Rr, 210), (997, 268)], z=5)
arc = [(998 - 30 * (1 - math.cos(math.radians(t))), 228 + 22 * math.sin(math.radians(t))) for t in range(0, 91, 10)]
line(ax, arc[:-1], lw=1.8, z=6)
arrow(ax, arc[-3], (943, 250), lw=1.8, ms=22, z=6)
for p in ((Rr, 210), (Rr, 282)):
    jn(ax, p, 5.5)
for p in ((L, 165), (Rr, 165), (L, 317), (Rr, 317)):
    jn(ax, p, 6.5)
tx(ax, (1003, 206), "К", fs=FS - 2)
tx(ax, (883, 138), "$C$", fs=FS)
tx(ax, (846, 269), "$R$", fs=FS)
tx(ax, (898, 471), r"$\mathcal{E}, r$", fs=FS)
done(fig, "t21_voltmeter_capacitor_key")


# источник (r = 0), резистор R, реостат R с ползунком, вольтметр на ползунке
fig, ax = px.new((607, 20, 1631, 524))
FS = 38
T, B = 22.5, 520.5
line(ax, [(890.5, 260.5), (890.5, T), (1526.5, T), (1526.5, 133.5)])
line(ax, [(890.5, 305), (890.5, B), (1409, B), (1409, 433.5)])
line(ax, [(1208.5, T), (1208.5, B)])
line(ax, [(765, 260.5), (1015, 260.5)], z=5, cap="butt")
px.rect(ax, 831, 300, 118, 11, fc=D, ec=D, lw=0.5, z=5)
res(ax, 1179.5, 133.5, 1240.5, 344.5, fc="white")
res(ax, 1496.5, 133.5, 1556.5, 344.5, fc="white")
meter(ax, (1408.5, 377.5), 56, "$V$", FS + 2)
line(ax, [(1409, 321.5), (1409, 233), (1470, 233)])
arrow(ax, (1440, 233), (1496.5, 233), lw=px.LW, ms=26, z=6)
tx(ax, (743, 207), "$E, r = 0$", fs=FS)
tx(ax, (972, 205), "+", fs=FS)
tx(ax, (1124, 240), "$R$", fs=FS)
tx(ax, (1605, 240), "$R$", fs=FS)
done(fig, "t21_voltmeter_rheostat")


# решение: при r = 0 вольтметр показывает ℰ — схема источник + R
fig, ax = px.new((942, 33, 1714, 661), k=0.8)
FS = 54
T, B, X, XR = 34.5, 658.5, 1223.5, 1592.5
line(ax, [(X, 327), (X, T), (XR, T), (XR, 243.5)])
line(ax, [(X, 356.5), (X, B), (XR, B), (XR, 454.5)])
res(ax, 1555.5, 243.5, 1628.5, 454.5, fc="white")
px.rect(ax, 1175, 326, 97, 12, fc=D, ec=D, lw=0.5, z=5)
line(ax, [(1129, 356.5), (1318, 356.5)], z=5, cap="butt")
line(ax, [(1241, 408), (1293, 408)], z=5, cap="butt")
line(ax, [(1267, 382), (1267, 434)], z=5, cap="butt")
tx(ax, (1062, 282), r"$\mathcal{E}, r = 0$", fs=FS)
tx(ax, (1686, 360), "$R$", fs=FS)
done(fig, "t21_voltmeter_rheostat_s0")


# ═════════════ ЕГЭ №22 ═════════════

def blk(ax, x0, y0, x1, y1, fc=GREEN, lw=px.LW, z=4, ls="-", r=7):
    """Брусок со скруглёнными углами."""
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=D, lw=lw, ls=ls, zorder=z))


# два бруска на нити, сила F
fig, ax = px.new((447, 17, 1245, 160))
FS = 34
px.hatch(ax, 464, 1243, 140, step=18, L=17)
line(ax, [(669, 90), (803, 90)], color=GREY, lw=2.4, z=3)
blk(ax, 538, 40, 669, 140)
blk(ax, 803, 40, 1004, 140)
arrow(ax, (1004, 90), (1192, 90), lw=2.4, ms=24)
tx(ax, (603, 92), "$M_2$", fs=FS + 12, color="white")
tx(ax, (903, 92), "$M_1$", fs=FS + 12, color="white")
tx(ax, (1110, 42), r"$\vec{F}$", fs=FS)
done(fig, "t22_thread_breaks")

fig, ax = px.new((305, 5, 1429, 530), k=0.85)
FS = 37
px.hatch(ax, 330, 1300, 358, step=20, L=18)
arrow(ax, (1300, 358), (1400, 358), color=GREY, lw=2.4, ms=24)
blk(ax, 527, 278, 673, 358)
blk(ax, 866, 278, 1065, 358)
for c, up, dn in (((600, 318), 178, 454), ((965, 318), 120, 498)):
    arrow(ax, c, (c[0], up), lw=2.4, ms=24, z=7)
    arrow(ax, c, (c[0], dn), lw=2.4, ms=24, z=7)
    px.dot(ax, c, 6, z=8)
arrow(ax, (673, 318), (762, 318), lw=2.4, ms=24, z=7)
arrow(ax, (866, 318), (777, 318), lw=2.4, ms=24, z=7)
arrow(ax, (1065, 318), (1265, 318), lw=2.4, ms=24, z=7)
for p in ((673, 318), (866, 318), (1065, 318)):
    px.dot(ax, p, 6, z=8)
arrow(ax, (554, 62), (676, 62), color=GREEN, lw=2.6, ms=24)
arrow(ax, (940, 62), (1062, 62), color=GREEN, lw=2.6, ms=24)
tx(ax, (606, 28), r"$\vec{a}_1$", fs=FS, color=GREEN)
tx(ax, (992, 28), r"$\vec{a}_2$", fs=FS, color=GREEN)
tx(ax, (650, 190), r"$\vec{N}_2$", fs=FS)
tx(ax, (1015, 140), r"$\vec{N}_1$", fs=FS)
tx(ax, (714, 262), r"$\vec{T}_2$", fs=FS)
tx(ax, (826, 262), r"$\vec{T}_1$", fs=FS)
tx(ax, (478, 270), "$M_2$", fs=FS)
tx(ax, (1112, 280), "$M_1$", fs=FS)
tx(ax, (1240, 255), r"$\vec{F}$", fs=FS)
tx(ax, (676, 440), r"$M_2\vec{g}$", fs=FS)
tx(ax, (1042, 498), r"$M_1\vec{g}$", fs=FS)
tx(ax, (1408, 390), "$x$", fs=FS, color=GREY)
done(fig, "t22_thread_breaks_s0")


def table_corner(ax, x0, xc, y, yb, step=50, L=34):
    """Стол: верх y от x0 до угла xc, стенка xc вниз до yb; редкие серые штрихи (как в оригинале)."""
    line(ax, [(x0, y), (xc, y), (xc, yb)], color=GREY, lw=3, z=2)
    x = x0 + L + 4
    while x <= xc - 4:
        line(ax, [(x, y), (x - L, y + L)], color=GREY, lw=2.2, z=2, cap="butt")
        x += step
    yy = y + step
    while yy <= yb:
        line(ax, [(xc, yy - L), (xc - L, yy)], color=GREY, lw=2.2, z=2, cap="butt")
        yy += step


def pulley(ax, c, r):
    ball(ax, c, r, fc="white", lw=2.6, z=5)
    px.dot(ax, c, 7, z=6)


fig, ax = px.new((522, 7, 1166, 423))
FS = 36
table_corner(ax, 522, 990, 142, 428, step=48)
line(ax, [(839, 87), (1022, 87)], lw=2.4, z=3)
line(ax, [(1051, 115), (1051, 301)], lw=2.4, z=3)
pulley(ax, (1022.5, 115), 28.5)
line(ax, [(1022.5, 115), (985, 142)], lw=2.4, z=4)
blk(ax, 729, 30, 839, 142)
blk(ax, 1029, 301, 1073, 397)
arrow(ax, (729, 87), (598, 87), lw=2.6, ms=24)
arrow(ax, (1117, 238), (1117, 352), lw=2.4, ms=24)
tx(ax, (668, 40), r"$\vec{F}$", fs=FS)
tx(ax, (1148, 290), r"$\vec{a}$", fs=FS)
done(fig, "t22_table_pulley_mass")

# То же, ускорение второго груза направлено вверх (ЕГЭ 2026, основная волна, Дальний Восток)
fig, ax = px.new((522, 7, 1166, 423))
FS = 36
table_corner(ax, 522, 990, 142, 428, step=48)
line(ax, [(839, 87), (1022, 87)], lw=2.4, z=3)
line(ax, [(1051, 115), (1051, 301)], lw=2.4, z=3)
pulley(ax, (1022.5, 115), 28.5)
line(ax, [(1022.5, 115), (985, 142)], lw=2.4, z=4)
blk(ax, 729, 30, 839, 142)
blk(ax, 1029, 301, 1073, 397)
arrow(ax, (729, 87), (598, 87), lw=2.6, ms=24)
arrow(ax, (1117, 352), (1117, 238), lw=2.4, ms=24)
tx(ax, (668, 40), r"$\vec{F}$", fs=FS)
tx(ax, (1148, 290), r"$\vec{a}$", fs=FS)
done(fig, "t22_table_pulley_a_up")

fig, ax = px.new((521, 9, 1185, 546))
FS = 31
table_corner(ax, 557, 988, 214, 494)
line(ax, [(840, 159), (1020, 159)], lw=2.4, z=3)
line(ax, [(1048, 189), (1048, 375)], lw=2.4, z=3)
pulley(ax, (1020, 189), 28)
line(ax, [(1020, 189), (985, 214)], lw=2.4, z=4)
blk(ax, 729, 104, 840, 214)
blk(ax, 1028, 375, 1072, 470)
arrow(ax, (784, 159), (784, 22), lw=2.4, ms=24, z=7)
arrow(ax, (784, 214), (784, 312), lw=2.4, ms=24, z=7)
arrow(ax, (729, 159), (597, 159), lw=2.4, ms=24, z=7)
arrow(ax, (784, 214), (635, 214), lw=2.4, ms=24, z=7)
arrow(ax, (840, 159), (970, 159), lw=2.4, ms=24, z=7)
arrow(ax, (1048, 378), (1048, 270), lw=2.4, ms=24, z=7)
arrow(ax, (1048, 421), (1048, 540), lw=2.4, ms=24, z=7)
for p in ((784, 159), (784, 214), (840, 159), (1048, 378), (1048, 421)):
    px.dot(ax, p, 6, z=8)
arrow(ax, (965, 76), (1082, 76), lw=2.4, ms=24)
arrow(ax, (1115, 312), (1115, 428), lw=2.4, ms=24)
tx(ax, (828, 40), r"$\vec{N}$", fs=FS)
tx(ax, (1018, 42), r"$\vec{a}_1$", fs=FS)
tx(ax, (662, 117), r"$\vec{F}$", fs=FS)
tx(ax, (900, 117), r"$\vec{T}_1$", fs=FS)
tx(ax, (688, 266), r"$\vec{F}_{\mathrm{тр}}$", fs=FS)
tx(ax, (852, 297), r"$M\vec{g}$", fs=FS)
tx(ax, (1098, 260), r"$\vec{T}_2$", fs=FS)
tx(ax, (1160, 368), r"$\vec{a}_2$", fs=FS)
tx(ax, (1124, 520), r"$m\vec{g}$", fs=FS)
done(fig, "t22_table_pulley_mass_s0")


def wall_floor(ax, xw, ytop, yg, xr, L=36, step=48):
    """Стенка xw (штрихи слева) и пол yg до xr (штрихи снизу), серые, как в оригинале."""
    line(ax, [(xw, ytop), (xw, yg), (xr, yg)], color=GREY, lw=3, z=2)
    y = ytop + 4
    while y <= yg - 10:
        line(ax, [(xw, y), (xw - 27, y + 27)], color=GREY, lw=2.2, z=2, cap="butt")
        y += step
    x = xw - 20
    while x <= xr:
        line(ax, [(x, yg), (x - L, yg + L)], color=GREY, lw=2.2, z=2, cap="butt")
        x += step


def cart(ax, x0, x1, y0, y1, wheels, rw=23):
    blk(ax, x0, y0, x1, y1, r=10)
    for xw in wheels:
        ball(ax, (xw, y1 + rw - 1), rw, fc="white", lw=2.6, z=5)
        px.dot(ax, (xw, y1 + rw - 1), 7, z=6)


fig, ax = px.new((464, 11, 1223, 291))
FS = 34
wall_floor(ax, 502, 30, 253, 1223)
line(ax, [(502, 150), (553, 150), (562, 104), (581, 192), (604, 104), (623, 192), (645, 104), (667, 192), (689, 104),
          (707, 192), (721, 150), (761, 150)], lw=2.4, z=3)
cart(ax, 761, 934, 96, 206, (801.5, 897.5))
done(fig, "t22_spring_max_force")

fig, ax = px.new((465, 9, 1332, 365))
FS = 34
wall_floor(ax, 503, 30, 251, 1290)
arrow(ax, (1290, 251), (1332, 251), color=GREY, lw=3, ms=24)
line(ax, [(503, 148), (584, 148), (599, 106), (629, 188), (666, 106), (695, 188), (731, 106), (764, 188), (800, 106),
          (829, 188), (845, 148), (897, 148)], lw=2.4, z=3)
cart(ax, 897, 1065, 94, 206, (931.5, 1027.5))
for x in (765, 893):
    line(ax, [(x, 150), (x, 322)], lw=2.2, ls=(0, (4, 3)), z=3, cap="butt")
arrow(ax, (897, 148), (772, 148), lw=2.6, ms=26, z=7)
px.dot(ax, (897, 148), 6, z=8)
tx(ax, (765, 345), "$0$", fs=FS)
tx(ax, (893, 345), "$x$", fs=FS)
tx(ax, (842, 68), r"$\vec{F}$", fs=FS)
tx(ax, (1306, 300), "$X$", fs=FS + 4, color=GREY)
done(fig, "t22_spring_max_force_s0")


def gdim(ax, x0, x1, y, label, at, fs, gap=26):
    """Серый размер со стрелками в обе стороны, подпись в разрыве линии."""
    arrow(ax, (at[0] - gap, y), (x0, y), color=GREY, lw=2, ms=18, z=3)
    arrow(ax, (at[0] + gap, y), (x1, y), color=GREY, lw=2, ms=18, z=3)
    tx(ax, at, label, fs=fs, color=GREY)


def lever(sol):
    FS = 34 - 3 * sol
    table_corner(ax, 477, 719, 239, 520, step=28, L=26)
    hinge = (618, 168.5)
    px.poly(ax, [hinge, (566, 239), (670, 239)], fc="white", lw=2.2, z=3)
    line(ax, [(780, 180), (780, 298)], lw=2, z=3)
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((634, 157), 540, 23, boxstyle="round,pad=0,rounding_size=3", fc=GREEN, ec=D,
                                lw=2.2, zorder=4))
    ball(ax, hinge, 14, fc="white", lw=2.4, z=5)
    blk(ax, 737, 298, 823, 385, r=4)
    dash(ax, [(618, 45), (618, 152)], lw=2, on=3, off=3)
    dash(ax, [(780, 90), (780, 155)], lw=2, on=3, off=3)
    gdim(ax, 618, 1172, 60 - 4 * sol, "$L$", (890, 60 - 4 * sol), FS)
    arrow(ax, (1173, 157), (1173, 18), lw=2.6, ms=26, z=6)
    tx(ax, (1200, 84), r"$\vec{F}$", fs=FS)
    if not sol:
        gdim(ax, 618, 780, 105, "$b$", (697, 105), FS, gap=16)
        tx(ax, (780, 341), "$M$", fs=FS, color="white")
        return
    gdim(ax, 618, 780, 105, "$b$", (690, 105), FS, gap=16)
    dash(ax, [(893, 100), (893, 160)], lw=2, on=3, off=3)
    gdim(ax, 893, 1172, 105, "$L/2$", (1040, 105), FS, gap=50)
    px.dot(ax, hinge, 5, z=6)
    arrow(ax, hinge, (617, 16), lw=2.6, ms=26, z=6)
    arrow(ax, (893, 168.5), (893, 290), lw=2.6, ms=26, z=6)
    arrow(ax, (780, 180), (780, 232), lw=2.2, ms=20, z=6)
    arrow(ax, (780, 298), (780, 252), lw=2.2, ms=20, z=6)
    arrow(ax, (780, 341), (780, 484), lw=2.6, ms=26, z=6)
    for p in ((893, 168.5), (780, 180), (780, 298), (780, 341), (1173, 168.5)):
        px.dot(ax, p, 5.5, z=7)
    tx(ax, (580, 100), r"$\vec{N}$", fs=FS)
    tx(ax, (950, 218), r"$m\vec{g}$", fs=FS)
    tx(ax, (822, 214), r"$\vec{T}_2$", fs=FS - 4)
    tx(ax, (822, 276), r"$\vec{T}_1$", fs=FS - 4)
    tx(ax, (832, 430), r"$M\vec{g}$", fs=FS)


fig, ax = px.new((476, 8, 1223, 524))
lever(False)
done(fig, "t22_lever_lift")

fig, ax = px.new((474, 11, 1222, 527))
lever(True)
done(fig, "t22_lever_lift_s0")


PALE = "#dbeafe"
BLUE2 = "#3b8ff0"


def pulley_two(sol):
    FS = 24
    line(ax, [(784, 62), (784, 175)], color=GREY, lw=2.6, z=3)
    ball(ax, (784, 174.5), 50.5, fc="none", lw=2.6, z=4)
    px.dot(ax, (784, 174.5), 6, color=GREEN, z=6)
    line(ax, [(733.5, 175), (733.5, 380)], color=GREY, lw=2, z=3)
    line(ax, [(834.5, 175), (834.5, 396)], color=GREY, lw=2, z=3)
    blk(ax, 715, 380, 752, 462, fc=PALE, lw=2, r=5)
    blk(ax, 809, 396, 860, 437, fc=PALE, lw=2, r=5)
    if not sol:
        tx(ax, (682, 460), "$M$", fs=FS)
        tx(ax, (877, 446), "$m$", fs=FS)
        return
    for c, top, up, dn in (((733.5, 421), 380, 270, 520), ((834.5, 416.5), 396, 292, 500)):
        arrow(ax, (c[0], top), (c[0], up), color=GREEN, lw=2.4, ms=20, z=7)
        arrow(ax, c, (c[0], dn), color=GREEN, lw=2.4, ms=20, z=7)
        px.dot(ax, c, 6, color=GREEN, z=8)
    arrow(ax, (631, 372), (631, 490), color=BLUE2, lw=2.8, ms=24, z=6)
    arrow(ax, (920, 480), (920, 345), color=BLUE2, lw=2.8, ms=24, z=6)
    arrow(ax, (990, 30), (990, 520), color=GREY, lw=2.4, ms=20, z=2)
    tx(ax, (697, 345), r"$\vec{T}_1$", fs=FS)
    tx(ax, (870, 362), r"$\vec{T}_2$", fs=FS)
    tx(ax, (588, 420), r"$\vec{a}_1$", fs=FS, color=BLUE2)
    tx(ax, (964, 399), r"$\vec{a}_2$", fs=FS, color=BLUE2)
    tx(ax, (672, 494), r"$M\vec{g}$", fs=FS)
    tx(ax, (876, 482), r"$m\vec{g}$", fs=FS)
    tx(ax, (1018, 545), "$x$", fs=FS, color=GREY)


fig, ax = px.new((658, 62, 896, 473))
pulley_two(False)
done(fig, "t22_pulley_tension")

fig, ax = px.new((570, 30, 1037, 557))
pulley_two(True)
done(fig, "t22_pulley_tension_s0")


def bdim(ax, x0, x1, y, lw=2, ms=20):
    """Чёрный размер со стрелками на концах."""
    arrow(ax, ((x0 + x1) / 2, y), (x0, y), lw=lw, ms=ms, z=3)
    arrow(ax, ((x0 + x1) / 2, y), (x1, y), lw=lw, ms=ms, z=3)


def weight_sq(ax, x0, y0, x1, y1):
    px.rect(ax, x0, y0, x1 - x0, y1 - y0, fc="#8a8a8a", ec=D, lw=4.4, z=5)


# линейка на краю стола с грузом
fig, ax = px.new((780, 74, 1664, 612), k=0.75)
FS = 48
line(ax, [(780, 291.5), (940, 291.5)], lw=4.5, z=3, cap="butt")
px.rect(ax, 940, 282, 721, 19, fc=D, ec=D, lw=0.5, z=4)
line(ax, [(1419.5, 301), (1419.5, 612)], lw=4.5, z=3, cap="butt")
weight_sq(ax, 1579.5, 211.5, 1659.5, 282)
line(ax, [(939.5, 131.5), (939.5, 282)], lw=2, z=3)
line(ax, [(1659.5, 131.5), (1659.5, 211)], lw=2, z=3)
line(ax, [(1659.5, 301), (1659.5, 451.5)], lw=2, z=3)
bdim(ax, 939.5, 1659.5, 131.5)
bdim(ax, 1419.5, 1659.5, 451.5)
tx(ax, (1281, 96), "$l$", fs=FS)
tx(ax, (1562, 524), "$l\,/\,4$", fs=FS - 6)
done(fig, "t22_ruler_table")

fig, ax = px.new((198, 50, 2406, 704), k=0.75)
FS = 46
for dx, (n_, m_, d_) in ((0, (r"$\vec{N}$", r"$m_1\vec{g}$", "$l\,/\,4$")), (1200, (r"$\vec{N}_1$", r"$m_2\vec{g}$", "$l_2$"))):
    X = lambda x: x + dx  # noqa: E731
    line(ax, [(X(198), 384), (X(358), 384)], lw=4.5, z=3, cap="butt")
    px.rect(ax, X(357.5), 374.5, 721, 19, fc=D, ec=D, lw=0.5, z=4)
    line(ax, [(X(837.5), 384), (X(837.5), 703)], lw=4.5, z=3, cap="butt")
    weight_sq(ax, X(1000), 303.5, X(1075), 374.5)
    for x, y0, y1 in ((357.5, 223.5, 374), (717.5, 223.5, 374), (1077.5, 223.5, 303), (1077.5, 394, 543.5)):
        line(ax, [(X(x), y0), (X(x), y1)], lw=2, z=3)
    bdim(ax, X(357.5), X(717.5), 223.5)
    bdim(ax, X(717.5), X(1077.5), 223.5)
    bdim(ax, X(837.5), X(1077.5), 543.5)
    arrow(ax, (X(837.5), 384), (X(837.5), 147), lw=4.5, ms=34, z=6)
    arrow(ax, (X(717.5), 384), (X(717.5), 542), lw=4.5, ms=34, z=6)
    arrow(ax, (X(1037.5), 340), (X(1037.5), 498), lw=4.5, ms=34, z=7)
    px.dot(ax, (X(837.5), 384), 17, z=8)
    tx(ax, (X(515), 165), "$l\,/\,2$", fs=FS)
    tx(ax, (X(957), 165), "$l\,/\,2$", fs=FS)
    tx(ax, (X(957), 622), d_, fs=FS)
    tx(ax, (X(782), 140), n_, fs=FS)
    tx(ax, (X(893), 437), "$O$", fs=FS)
    tx(ax, (X(665), 607), r"$M\vec{g}$", fs=FS)
    tx(ax, (X(1140), 490), m_, fs=FS)
done(fig, "t22_ruler_table_s0")


# пластилин и свинец: до и после соударения
fig, ax = px.new((41, 37, 1645, 446))
FS = 28
blk(ax, 164, 195, 321, 351, r=5)
ball(ax, (645, 273), 48, fc=GREEN, lw=2.4, z=4)
blk(ax, 1010, 195, 1166, 351, r=5)
ball(ax, (1214, 273), 48, fc=GREEN, lw=2.4, z=4)
for a, b in (((321, 273), (400, 273)), ((597, 273), (521, 273)), ((1262, 273), (1342, 273))):
    arrow(ax, a, b, lw=2.4, ms=22, z=6)
    px.dot(ax, a, 6, z=7)
for x0, x1 in ((52, 795), (899, 1642)):
    arrow(ax, (x0, 401), (x1, 401), color=GREY, lw=2, ms=20)
tx(ax, (50, 432), "$0$", fs=FS, color=GREY)
tx(ax, (897, 432), "$0$", fs=FS, color=GREY)
tx(ax, (783, 432), "$x$", fs=FS, color=GREY)
tx(ax, (1632, 432), "$x$", fs=FS, color=GREY)
tx(ax, (419, 52), "до соударения", fs=23, fontweight="bold")
tx(ax, (1240, 52), "после соударения", fs=23, fontweight="bold")
tx(ax, (122, 160), "$M$", fs=FS)
tx(ax, (727, 212), "$m$", fs=FS)
tx(ax, (1082, 157), "$M + m$", fs=FS)
tx(ax, (388, 240), r"$\vec{v}_1$", fs=FS)
tx(ax, (530, 240), r"$\vec{v}_2$", fs=FS)
tx(ax, (1330, 238), r"$\vec{v}$", fs=FS)
done(fig, "t22_plasticine_lead_s0")


# льдина: надводная часть h, сила Архимеда и mg
fig, ax = px.new((527, 8, 1161, 413))
FS = 29
from matplotlib.patches import FancyBboxPatch
ax.add_patch(FancyBboxPatch((527, 182), 630, 233, boxstyle="round,pad=0,rounding_size=22", fc="#add2ff", ec="none", zorder=1))
line(ax, [(527, 182), (1157, 182)], color="#3190ff", lw=2, z=2)
px.rect(ax, 634, 81, 419, 101, fc=GREEN, ec="none", lw=0, z=3)
px.rect(ax, 634, 182, 419, 103, fc="#1d4ed8", ec="none", lw=0, z=3)
blk(ax, 634, 81, 1053, 285, fc="none", lw=2.4, r=4, z=4)
dash(ax, [(527, 81), (634, 81)], color=GREY, lw=2.2, on=4, off=3)
arrow(ax, (567, 131), (567, 83), lw=2.4, ms=22, z=6)
arrow(ax, (567, 131), (567, 180), lw=2.4, ms=22, z=6)
arrow(ax, (845, 182), (845, 6), lw=2.6, ms=24, z=6)
arrow(ax, (845, 182), (845, 396), lw=2.6, ms=24, z=6)
px.dot(ax, (845, 182), 8, z=7)
tx(ax, (720, 42), "$S$", fs=FS)
tx(ax, (900, 42), r"$\vec{F}_A$", fs=FS)
tx(ax, (543, 130), "$h$", fs=FS)
tx(ax, (910, 370), r"$m\vec{g}$", fs=FS)
done(fig, "t22_ice_floe_s0")


# брусок, сила под углом α вниз, скорость v
fig, ax = px.new((600, 5, 1087, 233))
FS = 26
px.hatch(ax, 601, 1085, 96, step=20, L=16)
blk(ax, 632, 9, 885, 96, r=4)
from matplotlib.patches import Arc
c0 = (760, 52)
aF = math.degrees(math.atan2(179 - 52, 982 - 760))
ax.add_patch(Arc(c0, 120, 120, theta1=0, theta2=aF, lw=1.8, color=D, zorder=6))
arrow(ax, c0, (1023, 52), lw=2.2, ms=20, z=6)
arrow(ax, c0, (994, 186), lw=2.2, ms=20, z=6)
px.dot(ax, c0, 6, z=7)
tx(ax, (842, 60), r"$\alpha$", fs=FS)
tx(ax, (1013, 24), r"$\vec{v}$", fs=FS)
tx(ax, (948, 212), r"$\vec{F}$", fs=FS)
done(fig, "t22_force_angle_friction")

fig, ax = px.new((804, 15, 1611, 703), k=0.75)
FS = 46
px.rect(ax, 805, 427, 804, 18, fc="#e5e7eb", ec="none", lw=0, z=1)
px.rect(ax, 991.5, 311.5, 341, 115.5, fc="none", ec=D, lw=2.2, z=3)
arrow(ax, (1609, 427), (805, 427), lw=2, ms=22, z=4, style="->")
arrow(ax, (1162.5, 703), (1162.5, 15), lw=2, ms=22, z=4, style="->")
A, B = (1162.5, 369.5), (1162.5, 427)
aF = math.degrees(math.atan2(558 - 369.5, 1440 - 1162.5))
ax.add_patch(Arc(A, 180, 180, theta1=0, theta2=aF, lw=2, color=D, zorder=6))
arrow(ax, A, (1162.5, 95), lw=4.5, ms=34, z=6)
arrow(ax, A, (1512, 369.5), lw=4.5, ms=34, z=6)
arrow(ax, A, (1440, 558), lw=4.5, ms=34, z=6)
arrow(ax, B, (1162.5, 680), lw=4.5, ms=34, z=6)
arrow(ax, B, (900, 427), lw=4.5, ms=34, z=6)
px.dot(ax, A, 11, z=7)
px.dot(ax, B, 11, z=7)
tx(ax, (1112, 40), "$y$", fs=FS)
tx(ax, (835, 482), "$x$", fs=FS)
tx(ax, (1223, 150), r"$\vec{N}$", fs=FS)
tx(ax, (1510, 290), r"$\vec{v}$", fs=FS)
tx(ax, (1290, 400), r"$\alpha$", fs=FS)
tx(ax, (1483, 560), r"$\vec{F}$", fs=FS)
tx(ax, (890, 342), r"$\vec{F}_{\mathrm{тр}}$", fs=FS)
tx(ax, (1077, 673), r"$m\vec{g}$", fs=FS)
done(fig, "t22_force_angle_friction_s0")


def u_vessel(ax, xl, xr, ytop, ybot, w, rc, color="#8998a0", z=5):
    """Сосуд-«U» толстой стенкой w (по центру стенки), скруглённые нижние углы радиуса rc."""
    pts = [(xl, ytop), (xl, ybot - rc)]
    pts += [(xl + rc - rc * math.cos(math.radians(t)), ybot - rc + rc * math.sin(math.radians(t))) for t in range(0, 91, 6)]
    pts += [(xr - rc + rc * math.sin(math.radians(t)), ybot - rc + rc * math.cos(math.radians(t))) for t in range(0, 91, 6)]
    pts += [(xr, ytop)]
    line(ax, pts, color=color, lw=w * 72 / 150, z=z, cap="butt")


# шар между керосином и водой
fig, ax = px.new((608, 13, 1081, 620))
px.rect(ax, 630, 92, 428, 180, fc="#ffe49d", ec="none", lw=0, z=1)
px.rect(ax, 630, 271, 428, 200, fc="#9ccaff", ec="none", lw=0, z=1)
ax.add_patch(FancyBboxPatch((630, 400), 428, 205, boxstyle="round,pad=0,rounding_size=30", fc="#9ccaff", ec="none", zorder=1))
ball(ax, (845, 230.5), 111, fc="#ccd1d4", lw=2.4, z=3)
u_vessel(ax, 620, 1068, 13, 606, 24, 44)
done(fig, "t22_ball_water_kerosene")


# наклонная плоскость, удар о брусок m2 (s0 и s1 в оригинале одинаковые)
for nm in ("t22_incline_collision_s0", "t22_incline_collision_s1"):
    fig, ax = px.new((26, 15, 1660, 450))
    FS = 21
    px.hatch(ax, 43, 1657, 431, step=20, L=12, color=D)
    line(ax, [(43, 105), (936, 431)], lw=2.4, z=3)
    px.poly(ax, [(104, 47), (207, 80), (180, 151), (77, 117)], fc=GREEN, lw=2.4, z=4)
    arrow(ax, (193, 120), (247, 135), lw=2.4, ms=20, z=5)
    arrow(ax, (77, 274), (77, 119), color=GREY, lw=2, ms=18)
    arrow(ax, (77, 274), (77, 429), color=GREY, lw=2, ms=18)
    ax.add_patch(Arc((936, 431), 230, 230, theta1=180, theta2=200.06, lw=2, color=D, zorder=4))
    blk(ax, 936, 351, 1043, 431, fc="#bfdbfe", ls=(0, (4, 2)), r=2)
    blk(ax, 1127, 351, 1234, 431, r=2)
    blk(ax, 1350, 351, 1536, 431, fc="#bfdbfe", ls=(0, (4, 2)), r=2)
    arrow(ax, (1043, 391), (1105, 391), lw=2.4, ms=20, z=5)
    arrow(ax, (1536, 391), (1595, 391), lw=2.4, ms=20, z=5)
    tx(ax, (88, 22), "$m_1$", fs=FS)
    tx(ax, (250, 110), r"$\vec{v}_0$", fs=FS)
    tx(ax, (54, 323), "$h$", fs=FS, color=GREY)
    tx(ax, (802, 408), r"$\alpha$", fs=FS)
    tx(ax, (921, 333), "$m_1$", fs=FS)
    tx(ax, (1090, 367), r"$\vec{v}_1$", fs=FS)
    tx(ax, (1243, 330), "$m_2$", fs=FS)
    tx(ax, (1440, 323), "$m_1 + m_2$", fs=FS)
    tx(ax, (1575, 365), r"$\vec{v}$", fs=FS)
    done(fig, nm)


# камень: траектория, вершина, высота h
fig, ax = px.new((383, 14, 1300, 500))
FS = 18
O = (446, 458)
dash(ax, [(394, 458), (446, 458)], color=GREY, lw=2.2, on=4, off=3)
arrow(ax, O, (1290, 458), color=GREY, lw=2.2, ms=20, z=2)
arrow(ax, O, (446, 20), color=GREY, lw=2.2, ms=20, z=2)
xs = [446 + (1143 - 446) * i / 60 for i in range(61)]
pts = [(x, 458 - (458 - 197) * (1 - ((x - 794.5) / 348.5) ** 2)) for x in xs]
dash(ax, pts, color=GREY, lw=2.2, on=6, off=4, z=3)
arrow(ax, (794, 456), (794, 199), color=GREY, lw=2, ms=18, z=3)
arrow(ax, (794, 199), (794, 456), color=GREY, lw=2, ms=18, z=3)
arrow(ax, O, (503, 338), color=GREEN, lw=2.4, ms=20, z=5)
arrow(ax, O, (446, 327), color=GREEN, lw=2.4, ms=20, z=5)
arrow(ax, O, (493, 458), color=GREEN, lw=2.4, ms=20, z=5)
arrow(ax, (794, 197), (937, 197), color=GREEN, lw=2.4, ms=20, z=5)
for p in (O, (794, 197), (1143, 458)):
    px.dot(ax, p, 7, color=GREEN, z=6)
tx(ax, (421, 24), "$y$", fs=FS, color=GREY)
tx(ax, (1290, 478), "$x$", fs=FS, color=GREY)
tx(ax, (408, 317), "$v_{0y}$", fs=FS)
tx(ax, (480, 318), r"$\vec{v}_0$", fs=FS)
tx(ax, (863, 166), "$v_y = 0$", fs=FS)
tx(ax, (776, 330), "$h$", fs=FS, color=GREY)
tx(ax, (503, 488), "$v_{0x}$", fs=FS)
done(fig, "t22_stone_top_time_s0")

# снаряд: импульсы осколков
fig, ax = px.new((175, 3, 306, 225), k=0.4)
FS = 12
O = (200, 120)
arrow(ax, (200, 227), (200, 3), color=GREY, lw=1.6, ms=12, z=2)
arrow(ax, (172, 120), (302, 120), color=GREY, lw=1.6, ms=12, z=2)
dash(ax, [(200, 51), (261, 120)], lw=1.4, on=3, off=3, color=D)
dash(ax, [(261, 120), (261, 220)], lw=1.4, on=3, off=3, color=D)
ax.add_patch(Arc(O, 30, 30, theta1=0, theta2=math.degrees(math.atan2(100, 61)), lw=1.4, color=D, zorder=4))
arrow(ax, O, (200, 51), color=GREEN, lw=2, ms=13, z=5)
arrow(ax, O, (261, 120), color=GREEN, lw=2, ms=13, z=5)
arrow(ax, O, (261, 220), color=GREEN, lw=2, ms=13, z=5)
px.dot(ax, O, 3, color=GREEN, z=6)
tx(ax, (190, 10), "$y$", fs=FS, color=GREY)
tx(ax, (300, 132), "$x$", fs=FS, color=GREY)
tx(ax, (186, 68), r"$\vec{p}_1$", fs=FS, color=GREEN)
tx(ax, (246, 134), r"$\vec{p}$", fs=FS, color=GREEN)
tx(ax, (220, 133), r"$\alpha$", fs=FS)
tx(ax, (242, 216), r"$\vec{p}_2$", fs=FS, color=GREEN)
done(fig, "t22_shell_angle_s0")


# грузовик на горке, точки А и Б, высота h
fig, ax = px.new((600, 8, 1087, 303))
FS = 26
px.hatch(ax, 611, 1087, 282, step=20, L=14)
line(ax, [(611, 282), (1087, 7)], lw=2.6, z=3)
px.poly(ax, [(601, 189), (702, 131), (729, 144), (735, 149), (766, 147), (778, 170), (638, 250)], fc="white", lw=2.4, z=4)
for c in ((662, 231), (739, 190)):
    ball(ax, c, 16, fc=D, ec="white", lw=1.6, z=5)
dash(ax, [(848, 146), (1087, 146)], color=GREY, lw=2, on=5, off=4)
dash(ax, [(1003, 57), (1003, 282)], color=GREY, lw=2, on=5, off=4)
arrow(ax, (1003, 101), (1003, 60), color=GREEN, lw=2, ms=16, z=6)
arrow(ax, (1003, 101), (1003, 143), color=GREEN, lw=2, ms=16, z=6)
px.dot(ax, (848, 146), 7, color=GREEN, z=7)
px.dot(ax, (1003, 57), 7, color=GREEN, z=7)
tx(ax, (823, 124), "А", fs=FS, color=GREEN, fontweight="bold")
tx(ax, (982, 33), "Б", fs=FS, color=GREEN, fontweight="bold")
tx(ax, (1031, 106), "$h$", fs=FS - 4)
done(fig, "t22_truck_hill_s0")


def sledder(ax, P, ang=0.0, s=1.0, z=6):
    """Пиктограмма «человек на санках» (как в оригинале): P — середина полоза на опоре, ang — наклон (°)."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))          # вперёд
    n = (-math.sin(a), -math.cos(a))         # «вверх» от опоры (экран, y вниз)
    T = lambda x, y: (P[0] + s * (u[0] * x + n[0] * y), P[1] + s * (u[1] * x + n[1] * y))  # noqa: E731

    def bar(pts):
        q = [T(*p) for p in pts]
        line(ax, q, lw=6.4, z=z, color=D)
        line(ax, q, lw=3.4, z=z + 0.1, color=GREEN)
    bar([(-55, 4), (42, 4), (50, 6), (55, 13)])
    bar([(-45, 20), (36, 20)])
    bar([(-36, 20), (-36, 5)])
    bar([(26, 20), (26, 5)])
    body = [(-32, 24), (-27, 46), (-22, 55), (-14, 59), (-4, 58), (12, 44), (25, 24)]
    px.poly(ax, [T(*p) for p in body], fc=GREEN, lw=2.2, z=z + 0.2)
    line(ax, [T(-4, 42), T(8, 45)], lw=2.2, z=z + 0.3)
    ball(ax, T(-3.5, 77), 13 * s, fc=GREEN, lw=2.2, z=z + 0.2)


def sled_scene(dy, sol2):
    FS = 32
    yg = 541 + dy
    px.hatch(ax, 419, 1371, yg, step=36.5, L=22, color=GREY, lw=2.6, hlw=1.8)
    line(ax, [(419, 87 + dy), (419, yg)], color=GREY, lw=2.4, z=2)
    line(ax, [(419, 87 + dy), (873, yg)], color=GREY, lw=2.2, z=2)
    hc = GREY if sol2 else D
    arrow(ax, (358, 315 + dy), (358, 94 + dy), color=hc, lw=2, ms=18)
    arrow(ax, (358, 315 + dy), (358, 536 + dy), color=hc, lw=2, ms=18)
    sledder(ax, (463, 126 + dy), -45)
    P = (1071.5, yg)
    sledder(ax, (P[0], yg - 1))
    if not sol2:
        arrow(ax, (873, yg), (1252, yg), lw=3, ms=24, z=8)
    arrow(ax, P, (965, yg), lw=2.4, ms=20, z=8)
    for p in ((419, 87 + dy), (873, yg), P) + (() if sol2 else ((1254, yg),)):
        px.dot(ax, p, 7, z=9)
    tx(ax, (417, 40 + dy), "1", fs=FS)
    tx(ax, (873, 590 + dy), "2", fs=FS)
    tx(ax, (1254, 590 + dy), "3", fs=FS)
    tx(ax, (330, 322 + dy), "$h$", fs=FS, color=hc)
    tx(ax, (948, 486 + dy), r"$\vec{F}_{\mathrm{тр}}$", fs=FS)
    return P


fig, ax = px.new((321, 23, 1373, 609))
sled_scene(0, False)
tx(ax, (1241, 483), r"$\vec{S}$", fs=32)
done(fig, "t22_sled_distance_s0")

fig, ax = px.new((321, 30, 1373, 643))
P = sled_scene(8, True)
FS = 32
arrow(ax, (763, 227), (763, 58), color=GREY, lw=2, ms=18)
arrow(ax, (763, 227), (938, 227), color=GREY, lw=2, ms=18)
tx(ax, (737, 70), "$y$", fs=FS, color=GREY)
tx(ax, (748, 248), "$0$", fs=FS - 6, color=GREY)
tx(ax, (921, 253), "$x$", fs=FS, color=GREY)
arrow(ax, (1217, 331), (1139, 331), color=GREEN, lw=2.6, ms=22)
tx(ax, (1201, 302), r"$\vec{a}$", fs=FS, color=GREEN)
arrow(ax, P, (1071.5, 400), lw=2.4, ms=20, z=8)
arrow(ax, P, (1071.5, 618), lw=2.4, ms=20, z=8)
tx(ax, (1037, 404), r"$\vec{N}$", fs=FS)
tx(ax, (1128, 620), r"$m\vec{g}$", fs=FS)
done(fig, "t22_sled_distance_s1")


def ball_parts(ax, c, r, bands, z=4):
    """Шар, разрезанный по горизонталям: bands = [(y0, y1, fc, hatch)], контур сверху."""
    from matplotlib.patches import Circle, Rectangle
    clip = Circle(c, r, transform=ax.transData)
    for y0, y1, fc, h in bands:
        p = Rectangle((c[0] - r, y0), 2 * r, y1 - y0, fc=fc, ec=LBLUE if h else "none", lw=0, hatch=h, zorder=z)
        ax.add_patch(p)
        p.set_clip_path(clip)
        if h and y0 > c[1] - r + 2:                        # граница уровня внутри шара
            d = math.sqrt(max(r * r - (y0 - c[1]) ** 2, 0))
            line(ax, [(c[0] - d, y0), (c[0] + d, y0)], color=D, lw=2.4, z=z + 0.5)
    ball(ax, c, r, fc="none", lw=4, z=z + 1)


LBLUE = "#4a90e2"
LIME = "#3b82f6"
# шар на нити у дна: два сосуда, слой h·S, объёмы V1 − V2 и V2
fig, ax = px.new((610, 19, 3028, 912), k=0.5)
FS = 64
import matplotlib as mpl
mpl.rcParams["hatch.color"] = LBLUE
mpl.rcParams["hatch.linewidth"] = 1.6
arrow(ax, (700, 905), (700, 19), lw=3.5, ms=36)
tx(ax, (650, 45), "$y$", fs=FS)
for xl, xr, yw in ((854.5, 1564.5, 262), (1912.5, 2623.5, 314)):
    px.rect(ax, xl, yw, xr - xl, 858.5 - yw, fc="#f5f5f5", ec="none", lw=0, z=1)
    line(ax, [(xl, 43), (xl, 858.5), (xr, 858.5), (xr, 43)], lw=4, z=3)
line(ax, [(854.5, 262), (1564.5, 262)], color="#9ca3af", lw=1.6, z=2)
from matplotlib.patches import Rectangle
ax.add_patch(Rectangle((1912.5, 262), 711, 52, fc="#dbe8f8", ec=LBLUE, lw=1.4, hatch="///", zorder=2))
for y in (262, 314):
    dash(ax, [(1564.5, y), (1912.5, y)], color=D, lw=3.4, on=4, off=3)
arrow(ax, (1738.5, 200), (1738.5, 260), lw=3.2, ms=30)
arrow(ax, (1738.5, 380), (1738.5, 316), lw=3.2, ms=30)
tx(ax, (1792, 210), "$h$", fs=FS)
# левый сосуд: шар на нити
ball(ax, (1205, 506.5), 100, fc="#b6b6b6", lw=4, z=4)
line(ax, [(1205, 617), (1205, 858.5)], color=LBLUE, lw=4.5, z=5)
arrow(ax, (1205, 506.5), (1205, 308), color=LBLUE, lw=5, ms=44, z=6)
arrow(ax, (1205, 506.5), (1205, 595), color=LBLUE, lw=5, ms=44, z=6)
arrow(ax, (1205, 606.5), (1205, 786), color=LBLUE, lw=5, ms=44, z=6)
for cy in (506.5, 606.5):
    ball(ax, (1205, cy), 11, fc=LBLUE, lw=3.5, z=7)
tx(ax, (1029, 507), "$V_1$", fs=FS)
tx(ax, (1340, 350), r"$\vec{F}_{\mathrm{A1}}$", fs=FS - 6, color=LBLUE)
tx(ax, (1340, 612), r"$m\vec{g}$", fs=FS - 6, color=LBLUE)
tx(ax, (1143, 733), r"$\vec{T}$", fs=FS - 6, color=LBLUE)
# правый сосуд: шар всплыл, перенос объёма
ball_parts(ax, (2263.5, 287.5), 100, [(187, 262, "#b6b6b6", None), (262, 314, "#dbe8f8", "///"), (314, 388, LIME, None)])
ball_parts(ax, (2263.5, 503.5), 100, [(403, 530, "#dbe8f8", "///"), (530, 604, LIME, None)])
from matplotlib.patches import FancyArrowPatch
ax.add_patch(FancyArrowPatch((2018, 330), (2118, 525), connectionstyle="arc3,rad=-0.55", arrowstyle="simple,head_width=26,head_length=26,tail_width=11",
                             fc="#8ec0f2", ec=LBLUE, lw=1.4, zorder=6))
arrow(ax, (2745, 245), (2650, 282), color=LBLUE, lw=3.2, ms=30)
arrow(ax, (2745, 383), (2390, 471), color=LBLUE, lw=3.2, ms=30)
arrow(ax, (2738, 488), (2392, 567), color=LIME, lw=3.2, ms=30)
tx(ax, (2826, 238), r"$h\cdot S$", fs=FS - 6, color=LBLUE)
tx(ax, (2886, 369), "$V_1 - V_2$", fs=FS - 6, color=LBLUE)
tx(ax, (2802, 500), "$V_2$", fs=FS - 6, color=LIME)
mpl.rcParams["hatch.color"] = "black"
done(fig, "t22_ball_thread_bottom_s0")


# крокетный шар в ямке: оригинал — рисунок от руки (ямка со штриховкой, трава), а не схема;
# перерисовывать штрихи нельзя без потери вида — берём оригинал и перекрашиваем в нашу палитру:
# зелёный шар → ACCENT, ярко-синяя вода → светлая заливка, зелёная трава (над ямкой) → серый.
import numpy as np
from PIL import Image


def recolor_croquet(src, dst):
    im = np.asarray(Image.open(src).convert("RGBA")).astype(float)
    rgb, alpha = im[..., :3], im[..., 3:]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)  # noqa: E731
    green = (g - np.maximum(r, b)) > 25
    water = (b - np.maximum(r, g)) > 40
    rows = np.arange(rgb.shape[0])[:, None]
    grass = green & (rows < rgb.shape[0] * 0.3)
    out = rgb.copy()
    out = np.where((green & ~grass)[..., None], hexrgb("#2563eb") * (rgb.max(axis=-1, keepdims=True) / 165), out)
    out = np.where(grass[..., None], hexrgb("#64748b"), out)
    out = np.where(water[..., None], hexrgb("#bfdbfe"), out)
    Image.fromarray(np.dstack([np.clip(out, 0, 255), alpha]).astype(np.uint8), "RGBA").save(dst)


for nm in ("t22_croquet_ball", "t22_croquet_ball_s0"):
    recolor_croquet(os.path.join(os.path.dirname(OUT), "orig", nm + ".png"), os.path.join(OUT, nm + ".png"))
