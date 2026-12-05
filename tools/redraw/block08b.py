"""Блок 8 (часть b): ОГЭ №4 (рисунки к текстам), №5 (весы с шарами), №6 (безмен, динамометр, траектория).
Результат — tools/redraw/preview/ (имена как в images/)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (ACCENT, FILL, INK, LW, METAL, MUTED, OIL, WATER, Arc, Circle, Ellipse, Polygon,  # noqa: E402
                 Rectangle, arrow, canvas, dim, dot, finish, hatch_line, txt, wire)
from style import badge  # noqa: E402

DASH = (0, (4, 3))
GLASS = "#e0f2fe"
DARK = "#475569"
HOT = "#fecaca"


def it(ax, x, y, s, ha="center", va="center", size=1, **kw):
    txt(ax, x, y, s, ha=ha, va=va, size=size, style="italic", **kw)


def dl(ax, p1, p2, color=MUTED, lw=1.1):
    wire(ax, p1, p2, color=color, lw=lw, ls=DASH)


def poly(ax, pts, fc="white", ec=INK, lw=LW, z=2, **kw):
    ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=z, **kw))


def rect(ax, x, y, w, h, fc="white", ec=INK, lw=LW, z=2, **kw):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, **kw))


def bez(p0, p1, p2, p3, n=60):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array(p) for p in (p0, p1, p2, p3)]
    return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]


def ceiling(ax, x1, x2, y):
    hatch_line(ax, x1, y, x2, y, side=1, step=0.2, L=0.16)


def vspring(ax, x, y1, y2, coils=8, amp=0.14, lw=1.6, z=3):
    """Вертикальная пружина от y1 (верх) до y2 (низ)."""
    lead = min(0.12, abs(y1 - y2) * 0.1)
    pts = [(x, y1), (x, y1 - lead)]
    L = (y1 - y2) - 2 * lead
    for i in range(coils * 2):
        pts.append((x + (amp if i % 2 == 0 else -amp), y1 - lead - L * (i + 0.5) / (coils * 2)))
    pts += [(x, y2 + lead), (x, y2)]
    wire(ax, *pts, lw=lw, z=z)


# ───────────── спутник на орбите ─────────────
fig, ax = canvas((4.4, 4.4))
R, r = 1.6, 2.15
ax.add_patch(Circle((0, 0), R, fc="#e2e8f0", ec=INK, lw=LW, zorder=1))
ax.add_patch(Circle((0, 0), r, fc="none", ec=MUTED, lw=1.3, ls=DASH, zorder=1))
dot(ax, 0, 0)
it(ax, -0.15, -0.12, "O", ha="right", va="top")
arrow(ax, (0, 0), (0, R), color=INK, lw=1.3, ms=12)
it(ax, 0.12, R / 2, "R", ha="left")
dl(ax, (0, R), (0, r))
it(ax, 0.12, (R + r) / 2, "h", ha="left")
dot(ax, 0, r, r=0.09)
arrow(ax, (0, r), (-0.9, r), color=INK, lw=1.8, ms=16)
txt(ax, 0.12, r + 0.12, "ИС", ha="left", va="bottom")
finish(fig, ax, "o4_71088")

# ───────────── камертон и шарик на нити ─────────────
fig, ax = canvas((4.0, 4.4))
rect(ax, -1.5, 0, 3.0, 0.55, fc=DARK)
poly(ax, [(-0.25, 0.55), (0.25, 0.55), (0.12, 0.75), (-0.12, 0.75)], fc=INK)
rect(ax, -0.07, 0.75, 0.14, 0.6, fc=METAL, lw=1.4)
for x in (-0.38, 0.24):
    rect(ax, x, 1.35, 0.14, 1.75, fc=METAL, lw=1.4)
rect(ax, -0.38, 1.25, 0.76, 0.14, fc=METAL, lw=1.4)
ceiling(ax, 0.2, 1.3, 4.0)
top = (0.6, 4.0)
c = (0.6, 2.45)
wire(ax, top, (c[0], c[1] + 0.2), lw=1.2)
ax.add_patch(Circle(c, 0.2, fc=METAL, ec=INK, lw=1.6, zorder=4))
a = math.radians(22)
c2 = (top[0] + (top[1] - c[1]) * math.sin(a), top[1] - (top[1] - c[1]) * math.cos(a))
dl(ax, top, c2)
ax.add_patch(Circle(c2, 0.2, fc="none", ec=MUTED, lw=1.4, ls=DASH, zorder=4))
finish(fig, ax, "o4_82797")


# ───────────── траектория камня 1–2–3–4 ─────────────

def stone(ax, p, ang=0):
    ax.add_patch(Ellipse(p, 0.22, 0.15, angle=ang, fc=INK, ec=INK, zorder=5))


def trajectory(name):
    fig, ax = canvas((2.8, 4.8))
    up = bez((0, 0), (0.05, 1.2), (0.45, 1.6), (0.65, 1.6))
    dn = bez((0.65, 1.6), (0.95, 1.6), (1.15, 1.1), (1.15, 0))
    xs = np.concatenate([up[:, 0], dn[:, 0], [1.15]])
    ys = np.concatenate([up[:, 1], dn[:, 1], [-3.2]])
    ax.plot(xs, ys, color=INK, lw=1.4, zorder=2)
    for p, lab, off in (((0, 0), "1", (-0.25, 0)), ((0.65, 1.6), "2", (0.28, 0.05)), ((1.15, 0), "3", (0.28, 0)),
                        ((1.15, -3.2), "4", (0.28, 0))):
        stone(ax, p)
        txt(ax, p[0] + off[0], p[1] + off[1], lab, size=0)
    finish(fig, ax, name)


trajectory("o4_71093")
trajectory("oge_en_trajectory")

# ───────────── пружина на нити: до и после перерезания ─────────────
fig, ax = canvas((4.4, 4.4))
for X in (0, 2.4):
    rect(ax, X - 0.6, 3.6, 1.2, 0.25, fc=METAL, lw=1.4)
wire(ax, (0, 3.6), (0, 3.25), lw=1.2)
vspring(ax, 0, 3.25, 1.2, coils=10, amp=0.13)
rect(ax, -0.4, 0.5, 0.8, 0.7, fc=DARK)
# после: нить перерезана, пружина не растянута, система падает
wire(ax, (2.4, 3.6), (2.4, 3.35), lw=1.2)
ax.plot([2.4, 2.47, 2.38], [3.35, 3.27, 3.2], color=INK, lw=1.2)
ax.plot([2.4, 2.33, 2.43], [2.75, 2.82, 2.88], color=INK, lw=1.2)
wire(ax, (2.4, 2.75), (2.4, 2.6), lw=1.2)
vspring(ax, 2.4, 2.6, 1.6, coils=10, amp=0.13)
rect(ax, 2.0, 0.9, 0.8, 0.7, fc=DARK)
arrow(ax, (3.2, 2.3), (3.2, 1.2), color=MUTED, lw=1.4, ms=14)
txt(ax, 0, 0.2, "до", va="top", size=-1)
txt(ax, 2.4, 0.2, "после", va="top", size=-1)
finish(fig, ax, "o4_71087")

# ───────────── шары под колпаком ─────────────
fig, ax = canvas((5.0, 4.4))
ax.add_patch(Ellipse((0, 0), 4.0, 0.7, fc="#e2e8f0", ec=INK, lw=1.8, zorder=1))
ax.plot([-1.8, -1.8], [0, 1.6], color=INK, lw=1.6, zorder=6)
ax.plot([1.8, 1.8], [0, 1.6], color=INK, lw=1.6, zorder=6)
ax.add_patch(Arc((0, 1.6), 3.6, 2.4, theta1=0, theta2=180, color=INK, lw=1.6, zorder=6))
ax.add_patch(Rectangle((-1.8, 0), 3.6, 1.6, fc=GLASS, ec="none", alpha=0.45, zorder=0))
ax.add_patch(Circle((0, 2.95), 0.13, fc=METAL, ec=INK, lw=1.4, zorder=6))
wire(ax, (0, 2.8), (0, 2.82), lw=1.4)
poly(ax, [(-0.2, 0.1), (0.2, 0.1), (0, 1.3)], fc=INK, z=3)
wire(ax, (-1.2, 1.3), (1.2, 1.3), lw=2.2, z=4)
dot(ax, 0, 1.3, r=0.06)
wire(ax, (-1.2, 1.3), (-1.2, 0.95), lw=1.1)
ax.add_patch(Circle((-1.2, 0.55), 0.4, fc=METAL, ec=INK, lw=1.6, zorder=4))
wire(ax, (1.2, 1.3), (1.2, 0.85), lw=1.1)
ax.add_patch(Circle((1.2, 0.65), 0.2, fc=METAL, ec=INK, lw=1.6, zorder=4))
txt(ax, -1.2, 0.55, "1", size=-1, zorder=8)
txt(ax, 1.5, 0.65, "2", ha="left", size=-1)
rect(ax, -0.15, -0.95, 0.3, 0.65, fc=METAL, lw=1.4)
rect(ax, -0.95, -0.95, 0.8, 0.28, fc=METAL, lw=1.4)
arrow(ax, (-2.0, -0.81), (-1.05, -0.81), color=ACCENT, lw=1.8, ms=14)
txt(ax, -2.05, -0.81, "накачка воздуха", ha="right", size=-2)
finish(fig, ax, "o4_47367")


# ───────────── рычажные весы ─────────────

def pans(ax, y_beam=2.4, L=1.6, drop=1.3):
    """Стойка, коромысло, две чаши; возвращает координаты дна чаш."""
    rect(ax, -0.08, 0, 0.16, y_beam, fc=METAL, lw=1.4)
    rect(ax, -0.9, -0.15, 1.8, 0.15, fc=DARK, lw=1.4)
    wire(ax, (-L, y_beam), (L, y_beam), lw=3, z=4)
    dot(ax, 0, y_beam, r=0.08)
    wire(ax, (0, y_beam), (0, y_beam + 0.55), color=ACCENT, lw=2, z=4)
    ax.add_patch(Arc((0, y_beam), 1.3, 1.3, theta1=70, theta2=110, color=INK, lw=1.4))
    res = []
    for s in (-1, 1):
        x = s * L
        yb = y_beam - drop
        wire(ax, (x, y_beam), (x - 0.45, yb), lw=1.0)
        wire(ax, (x, y_beam), (x + 0.45, yb), lw=1.0)
        ax.add_patch(Arc((x, yb), 1.1, 0.35, theta1=180, theta2=360, color=INK, lw=2))
        wire(ax, (x - 0.55, yb), (x + 0.55, yb), lw=1.2)
        res.append((x, yb))
    return res


fig, ax = canvas((4.8, 4.0))
(xl, yl), (xr, yr) = pans(ax)
rect(ax, xl - 0.3, yl, 0.6, 0.75, fc=WATER, lw=1.8)
wire(ax, (xl - 0.3, yl + 0.75), (xl + 0.3, yl + 0.75), color=ACCENT, lw=2, z=3)
txt(ax, xl - 0.65, yl + 0.4, "вода\nдо краёв", ha="right", size=-3, color=MUTED)
for dx, w, h in ((-0.25, 0.22, 0.3), (0.05, 0.18, 0.22), (0.3, 0.12, 0.14)):
    rect(ax, xr + dx - w / 2, yr, w, h, fc=DARK, lw=1.2)
finish(fig, ax, "o4_82594")

# ───────────── кубик льда и яйцо в жидкости ─────────────
fig, ax = canvas((3.6, 3.4))
rect(ax, -1.3, 0, 2.6, 1.9, fc=WATER, ec="none", z=0)
wire(ax, (-1.3, 2.6), (-1.3, 0), (1.3, 0), (1.3, 2.6), color=MUTED, lw=LW + 1)
wire(ax, (-1.3, 1.9), (1.3, 1.9), color=ACCENT, lw=1.4, z=1)
rect(ax, -0.95, 1.9 - 0.62, 0.7, 0.7, fc="#f8fafc", ec=INK, lw=1.8, z=3, alpha=0.9)
ax.add_patch(Ellipse((0.45, 0.33), 0.95, 0.66, fc="white", ec=INK, lw=1.8, zorder=3))
txt(ax, -0.6, 2.2, "лёд", va="bottom", size=-2)
txt(ax, 0.45, 0.85, "яйцо", va="bottom", size=-2)
finish(fig, ax, "o4_83113")

# ───────────── сегнерово колесо ─────────────
fig, ax = canvas((6.6, 4.0))
# вид сбоку
wire(ax, (0, -0.3), (0, 3.4), lw=2.4, z=1)
poly(ax, [(-1.1, 3.0), (1.1, 3.0), (0.12, 1.0), (-0.12, 1.0)], fc="white")
poly(ax, [(-0.95, 2.7), (0.95, 2.7), (0.12, 1.0), (-0.12, 1.0)], fc=WATER, lw=0)
rect(ax, -1.4, 0.82, 2.8, 0.2, fc=METAL, lw=1.6, z=3)
rect(ax, -1.4, 0.55, 0.2, 0.47, fc=METAL, lw=1.6, z=3)
ax.add_patch(Circle((1.3, 0.92), 0.08, fc=WATER, ec=INK, lw=1.2, zorder=4))
for k in range(4):
    dot(ax, -1.3 - 0.05 * k, 0.4 - 0.18 * k, r=0.04, color=ACCENT)
wire(ax, (-1.6, -0.3), (1.6, -0.3), lw=3)
txt(ax, 0, -0.55, "вид сбоку", va="top", size=-2)
# вид сверху: Г-образные концы трубки загнуты в разные стороны
X = 4.0
ax.add_patch(Circle((X, 1.5), 0.8, fc=WATER, ec=INK, lw=1.8, zorder=1))
rect(ax, X - 1.5, 1.4, 3.0, 0.2, fc=METAL, lw=1.6, z=3)
rect(ax, X - 1.5, 1.4, 0.2, -0.5, fc=METAL, lw=1.6, z=3)
rect(ax, X + 1.3, 1.6, 0.2, 0.5, fc=METAL, lw=1.6, z=3)
arrow(ax, (X - 1.4, 0.9), (X - 1.4, 0.2), color=ACCENT, lw=2, ms=14)
arrow(ax, (X + 1.4, 2.1), (X + 1.4, 2.8), color=ACCENT, lw=2, ms=14)
txt(ax, X - 1.25, 0.35, "струя", ha="left", size=-3, color=ACCENT)
txt(ax, X + 1.25, 2.65, "струя", ha="right", size=-3, color=ACCENT)
txt(ax, X, -0.55, "вид сверху", va="top", size=-2)
finish(fig, ax, "o4_71092")

# ───────────── U-образный манометр ─────────────
fig, ax = canvas((4.8, 4.6))
k = 0.05                                     # 1 см = 0.05
wire(ax, (-0.6, -0.1), (-0.6, 3.3), lw=3)
txt(ax, -0.75, 3.3, "см", ha="right", size=-2)
for v in range(0, 61, 10):
    wire(ax, (-0.6, v * k), (-0.45, v * k), lw=1.4)
    if v % 20 == 10:
        txt(ax, -0.75, v * k, str(v), ha="right", size=-2)
w, g = 0.18, 0.9                              # ширина трубки, расстояние между коленами
L1, L2, B = 50 * k, 10 * k, -0.3
ax.add_patch(Rectangle((0, B), w, L1 - B, fc=METAL, ec="none", zorder=0))
ax.add_patch(Rectangle((0, B), g + w, w, fc=METAL, ec="none", zorder=0))
ax.add_patch(Rectangle((g, B), w, L2 - B, fc=METAL, ec="none", zorder=0))
wire(ax, (0, 3.3), (0, B), (g + w, B), (g + w, 3.0), (2.0, 3.0), (2.0, 2.4), lw=1.6)
wire(ax, (w, 3.3), (w, B + w), (g, B + w), (g, 2.82), (1.82, 2.82), (1.82, 2.4), lw=1.6)
rect(ax, 1.4, -0.4, 1.6, 2.8, fc="#f8fafc", lw=1.8, z=1)
txt(ax, 2.2, 0.6, "газ", size=-1)
txt(ax, (g + w) / 2, B - 0.12, "ртуть", va="top", size=-2)
dl(ax, (-0.45, L1), (0, L1))
dl(ax, (-0.45, L2), (g, L2))
finish(fig, ax, "o4_82794")

# ───────────── трубка с эфиром и верёвка ─────────────
fig, ax = canvas((5.6, 3.8))
poly(ax, [(-0.8, -0.6), (0.8, -0.6), (0.18, 0.0), (-0.18, 0.0)], fc=DARK, lw=1.4)
rect(ax, -0.25, 0.0, 0.5, 1.9, fc=METAL, lw=1.6)
rect(ax, -0.25, 0.0, 0.5, 0.35, fc=WATER, lw=0, z=2)
txt(ax, 0.35, 0.18, "эфир", ha="left", size=-3, color=MUTED)
wire(ax, (-2.2, 1.05), (-0.25, 1.05), lw=1.8, color="#92400e")
wire(ax, (0.25, 1.25), (2.2, 1.25), lw=1.8, color="#92400e")
for y in (0.95, 1.15):
    wire(ax, (-0.25, y), (0.25, y + 0.2), lw=1.8, color="#92400e", z=3)
arrow(ax, (-2.3, 1.45), (-1.4, 1.45), color=INK, lw=1.4, ms=12, style="<|-|>")
arrow(ax, (1.4, 1.65), (2.3, 1.65), color=INK, lw=1.4, ms=12, style="<|-|>")
poly(ax, [(-0.2, 2.5), (0.2, 2.5), (0.16, 2.85), (-0.16, 2.85)], fc="#d6a06b", lw=1.4)
arrow(ax, (0.35, 2.5), (0.35, 3.0), color=MUTED, lw=1.3, ms=12)
for x0 in (-0.12, 0.08):
    ys = np.linspace(1.95, 2.4, 30)
    ax.plot(x0 + 0.05 * np.sin((ys - 1.95) * 30), ys, color=MUTED, lw=1.0)
txt(ax, -0.4, 2.7, "пробка", ha="right", size=-3)
finish(fig, ax, "o4_67871")

# ───────────── колба в горячей воде ─────────────
fig, ax = canvas((3.8, 4.2))
rect(ax, -1.5, 0, 3.0, 1.9, fc=HOT, ec="none", z=0)
wire(ax, (-1.5, 2.4), (-1.5, 0), (1.5, 0), (1.5, 2.4), color=MUTED, lw=LW + 1)
for x0 in (-1.1, 1.0):
    ys = np.linspace(2.05, 2.6, 30)
    ax.plot(x0 + 0.06 * np.sin((ys - 2.05) * 22), ys, color=MUTED, lw=1.2)
ax.add_patch(Circle((0, 0.8), 0.6, fc=WATER, ec=INK, lw=1.8, zorder=2))
rect(ax, -0.18, 1.3, 0.36, 0.55, fc=WATER, lw=1.8)
ax.add_patch(Rectangle((-0.16, 1.2), 0.32, 0.3, fc=WATER, ec="none", zorder=3))
rect(ax, -0.24, 1.85, 0.48, 0.25, fc=INK, lw=1)
rect(ax, -0.05, 1.85, 0.1, 1.8, fc="white", lw=1.2, z=4)
ax.add_patch(Rectangle((-0.05, 1.85), 0.1, 1.15, fc=ACCENT, ec="none", zorder=5))
dl(ax, (0.1, 2.65), (0.45, 2.65))
arrow(ax, (0.35, 2.65), (0.35, 3.0), color=ACCENT, lw=1.4, ms=12)
txt(ax, 0, -0.15, "горячая вода", va="top", size=-2, color=MUTED)
finish(fig, ax, "o4_80492")

# ───────────── свинцовый шар и плита ─────────────
fig, ax = canvas((4.6, 3.4))
for X, lab in ((0, "а)"), (2.6, "б)")):
    rect(ax, X - 0.8, 0, 1.6, 0.25, fc=DARK, lw=1.6)
    txt(ax, X - 0.9, 2.7, lab, ha="left", size=0)
ax.add_patch(Circle((0, 2.2), 0.25, fc=METAL, ec=INK, lw=1.8, zorder=4))
dl(ax, (0, 1.9), (0, 0.3))
arrow(ax, (0, 0.6), (0, 0.32), color=MUTED, lw=1.2, ms=12)
ax.add_patch(Ellipse((2.6, 0.45), 0.6, 0.42, fc=METAL, ec=INK, lw=1.8, zorder=4))
finish(fig, ax, "o4_67877")


# ───────────── кастрюли со льдом ─────────────

def pot(ax, x, y, w=1.4, h=1.0):
    rect(ax, x, y, w, h, fc="#f8fafc", lw=1.8, z=3)
    rect(ax, x + 0.05, y + 0.05, w - 0.1, h * 0.75, fc="#fda4af", ec="none", z=3)
    for s in (-1, 1):
        cx = x + w / 2 + s * (w / 2 + 0.12)
        rect(ax, cx - 0.12, y + h - 0.3, 0.24, 0.12, fc=INK, lw=1, z=3)


def ice(ax, x1, x2, y1, y2, seed):
    rnd = np.random.default_rng(seed)
    for _ in range(int((x2 - x1) * (y2 - y1) * 40)):
        cx, cy = rnd.uniform(x1 + 0.06, x2 - 0.06), rnd.uniform(y1 + 0.06, y2 - 0.06)
        a = rnd.uniform(0, 6.28)
        pts = [(cx + 0.08 * math.cos(a + t), cy + 0.06 * math.sin(a + t)) for t in np.linspace(0, 6.28, 6)[:-1]]
        poly(ax, pts, fc="#e0f2fe", ec="#64748b", lw=0.8, z=4)


fig, ax = canvas((6.0, 3.0))
wire(ax, (-1.0, 0), (5.0, 0), lw=5)
poly(ax, [(-0.6, 0.05), (2.0, 0.05), (2.2, 0.6), (-0.8, 0.6)], fc="#f8fafc", lw=1.6)
ice(ax, -0.6, 2.0, 0.08, 0.55, 1)
pot(ax, 0.0, 0.45)
rect(ax, -0.05, 1.45, 1.5, 0.08, fc=INK, lw=1, z=3)
ax.add_patch(Arc((0.7, 1.53), 0.3, 0.25, theta1=0, theta2=180, color=INK, lw=2))
pot(ax, 2.8, 0.05)
poly(ax, [(2.7, 1.05), (4.3, 1.05), (4.1, 1.35), (2.9, 1.35)], fc="#f8fafc", lw=1.6, z=3)
ice(ax, 2.9, 4.1, 1.15, 1.6, 2)
txt(ax, 0.7, -0.15, "1", va="top")
txt(ax, 3.5, -0.15, "2", va="top")
txt(ax, 2.4, 2.0, "лёд", va="bottom", size=-1)
wire(ax, (2.2, 2.0), (1.8, 0.55), lw=0.9)
wire(ax, (2.6, 2.0), (3.2, 1.5), lw=0.9)
finish(fig, ax, "o4_83552")

# ───────────── банки: в шарфе и без ─────────────
fig, ax = canvas((4.6, 3.0))
for X in (0, 2.4):
    poly(ax, [(X - 0.8, 0), (X + 0.8, 0), (X + 0.8, 1.6), (X + 0.5, 1.9), (X + 0.5, 2.1), (X - 0.5, 2.1),
              (X - 0.5, 1.9), (X - 0.8, 1.6)], fc=GLASS, lw=1.8)
    ax.add_patch(Rectangle((X - 0.78, 0.02), 1.56, 0.9, fc=WATER, ec="none", zorder=2))
poly(ax, [(-0.95, -0.1), (0.95, -0.1), (1.0, 1.7), (0.6, 2.05), (-0.6, 2.05), (-1.0, 1.7)], fc="#94a3b8", lw=1.8,
     z=3, hatch="xx")
txt(ax, 0, -0.25, "в шарфе", va="top", size=-2)
txt(ax, 2.4, -0.25, "без шарфа", va="top", size=-2)
finish(fig, ax, "o4_67883")

# ───────────── гильза и заряженная палочка ─────────────
fig, ax = canvas((4.6, 3.8))
ax.add_patch(Ellipse((0, 0), 1.4, 0.4, fc="#e2e8f0", ec=INK, lw=1.6, zorder=1))
rect(ax, -0.06, 0, 0.12, 3.0, fc=METAL, lw=1.4)
wire(ax, (0, 3.0), (1.6, 3.3), lw=2.2)
top = (1.6, 3.3)
a = math.radians(10)
Lt = 1.4
end = (top[0] + Lt * math.sin(a), top[1] - Lt * math.cos(a))
wire(ax, top, end, lw=1.0)
rect(ax, end[0] - 0.09, end[1] - 0.5, 0.18, 0.5, fc=METAL, lw=1.4, z=3)
poly(ax, [(2.25, 1.75), (3.9, 1.75), (3.9, 1.95), (2.25, 1.95)], fc="#fef3c7", lw=1.4)
for x in (2.45, 2.75, 3.05):
    txt(ax, x, 1.85, "+", size=-2, zorder=8)
finish(fig, ax, "o4_69712")

# ───────────── электроскоп ─────────────
fig, ax = canvas((4.6, 4.2))
ax.add_patch(Circle((0, 1.6), 1.0, fc="#f8fafc", ec=INK, lw=2.2, zorder=1))
wire(ax, (0, 2.6), (0, 3.1), lw=2.4, z=2)
ax.add_patch(Circle((0, 3.3), 0.25, fc=METAL, ec=INK, lw=1.8, zorder=3))
wire(ax, (0, 2.6), (0, 1.5), lw=1.6, z=2)
for s in (-1, 1):
    wire(ax, (0, 1.5), (s * 0.3, 0.9), lw=1.6, z=2)
wire(ax, (0, 0.6), (0, -0.2), lw=3)
ax.add_patch(Ellipse((0, -0.25), 1.6, 0.3, fc=DARK, ec=INK, lw=1.4, zorder=2))
poly(ax, [(0.55, 3.45), (2.4, 4.0), (2.45, 3.85), (0.6, 3.3)], fc="#fef3c7", lw=1.4)
for t in (0.25, 0.5, 0.75):
    txt(ax, 0.57 + 1.85 * t, 3.38 + 0.55 * t, "+", size=-3, zorder=8)
finish(fig, ax, "o4_77992")


# ───────────── две лампы последовательно ─────────────

def lamp_on_stand(ax, x, y):
    rect(ax, x - 0.45, y, 0.9, 0.2, fc=DARK, lw=1.3)
    rect(ax, x - 0.15, y + 0.2, 0.3, 0.2, fc=METAL, lw=1.2)
    ax.add_patch(Circle((x, y + 0.75), 0.38, fc="#fef9c3", ec=INK, lw=1.6, zorder=3))
    ax.plot([x - 0.1, x - 0.05, x, x + 0.05, x + 0.1], [y + 0.45, y + 0.8, y + 0.7, y + 0.8, y + 0.45],
            color=INK, lw=1.0, zorder=4)
    for s in (-1, 1):
        dot(ax, x + s * 0.35, y + 0.1, r=0.05)
    return (x - 0.35, y + 0.1), (x + 0.35, y + 0.1)


fig, ax = canvas((5.4, 3.4))
rect(ax, -0.6, 1.6, 1.2, 1.1, fc="#cbd5e1", lw=1.8)
rect(ax, -0.45, 2.7, 0.25, 0.18, fc=INK, lw=1)
rect(ax, 0.2, 2.7, 0.25, 0.18, fc=INK, lw=1)
txt(ax, -0.55, 2.8, "+", ha="right", size=-1)
txt(ax, 0.55, 2.8, "−", ha="left", size=-1)
l1a, l1b = lamp_on_stand(ax, -1.3, 0)
l2a, l2b = lamp_on_stand(ax, 1.3, 0)
wire(ax, (-0.32, 2.88), (-0.32, 3.2), (-2.2, 3.2), (-2.2, 0.1), l1a, lw=1.4)
wire(ax, l1b, (-0.8, 0.1), (-0.8, -0.3), (0.8, -0.3), (0.8, 0.1), l2a, lw=1.4)
wire(ax, l2b, (2.2, 0.1), (2.2, 3.2), (0.32, 3.2), (0.32, 2.88), lw=1.4)
finish(fig, ax, "o4_79978")

# ───────────── картина линий двух магнитов ─────────────
fig, ax = canvas((4.6, 5.4))
q = [((0, 0.7), 1), ((0, 2.7), -1), ((0, -0.7), 1), ((0, -2.7), -1)]
X, Y = np.meshgrid(np.linspace(-2.2, 2.2, 240), np.linspace(-3.2, 3.2, 320))
U = np.zeros_like(X)
V = np.zeros_like(X)
for (x0, y0), s in q:
    dx, dy = X - x0, Y - y0
    r2 = dx ** 2 + dy ** 2 + 1e-3
    U += s * dx / r2
    V += s * dy / r2
seeds = []
for (x0, y0), s in q:
    if s > 0:
        for t in np.linspace(0, 2 * math.pi, 22, endpoint=False):
            seeds.append((x0 + 0.33 * math.cos(t), y0 + 0.33 * math.sin(t)))
ax.streamplot(X, Y, U, V, start_points=np.array(seeds), color=MUTED, linewidth=0.9, arrowsize=0, density=3,
              integration_direction="both", zorder=1)
for y1 in (0.6, -2.8):
    rect(ax, -0.32, y1, 0.64, 2.2, fc=DARK, lw=1.6, z=4)
badge(ax, 0, 0.95, "1")
badge(ax, 0, -0.95, "2")
# стрелка: южный конец к области 2
c, a = (1.05, -0.65), math.radians(150)
u = (math.cos(a), math.sin(a))
n = (-u[1], u[0])
S = (c[0] + 0.4 * u[0], c[1] + 0.4 * u[1])
N = (c[0] - 0.4 * u[0], c[1] - 0.4 * u[1])
m1 = (c[0] + 0.1 * n[0], c[1] + 0.1 * n[1])
m2 = (c[0] - 0.1 * n[0], c[1] - 0.1 * n[1])
poly(ax, [S, m1, m2], fc=ACCENT, lw=1.2, z=6)
poly(ax, [N, m1, m2], fc="#ef4444", lw=1.2, z=6)
txt(ax, S[0] - 0.05, S[1] + 0.22, "S", size=-2, fontweight="bold", zorder=8)
txt(ax, N[0] + 0.12, N[1] - 0.18, "N", size=-2, fontweight="bold", zorder=8)
ax.add_patch(Rectangle((-2.3, -3.3), 4.6, 6.6, fc="none", ec="none"))
txt(ax, 1.7, -1.5, "магнитная\nстрелка", size=-3, zorder=8, bbox=dict(fc="white", ec="none", pad=1))
wire(ax, (1.5, -1.25), (1.2, -0.85), lw=0.9, z=7)
ax.set_xlim(-2.2, 2.2)
ax.set_ylim(-3.2, 3.2)
from style import save  # noqa: E402
from kit import out  # noqa: E402

save(fig, out("o4_44853"))

# ───────────── опыт Эрстеда ─────────────
fig, ax = canvas((6.0, 3.6))
rect(ax, -2.6, 0.6, 1.3, 0.8, fc="#cbd5e1", lw=1.6)
txt(ax, -2.55, 1.6, "+", size=-1)
txt(ax, -1.35, 1.6, "−", size=-1)
rect(ax, 1.0, -0.15, 1.2, 0.8, fc="#e2e8f0", lw=1.6)
wire(ax, (1.6, 0.65), (1.6, 1.3), lw=2.4, z=3)
a = math.radians(0)
wire(ax, (0.6, 1.35), (2.6, 1.35), lw=4, color=ACCENT, z=4)
txt(ax, 2.7, 1.35, "N", ha="left", size=-2, fontweight="bold")
b = math.radians(-40)
wire(ax, (1.6 - math.cos(b), 1.38 - math.sin(b) * 0.5), (1.6 + math.cos(b), 1.38 + math.sin(b) * 0.5),
     color=MUTED, lw=2.5, ls=DASH, z=4)
wire(ax, (-2.35, 1.4), (-2.35, 2.4), (3.4, 2.4), (3.4, -0.6), (-0.4, -0.6), lw=1.8)
wire(ax, (-1.55, 1.4), (-1.55, 1.9), (-1.0, 1.9), (-1.0, 0.2), (-0.9, 0.2), lw=1.8)
dot(ax, -0.9, 0.2)
dot(ax, -0.4, 0.2)
wire(ax, (-0.9, 0.2), (-0.45, 0.5), lw=2)
wire(ax, (-0.4, 0.2), (-0.4, -0.6), lw=1.8)
txt(ax, -1.1, 0.1, "ключ", ha="right", size=-3)
wire(ax, (0.2, 2.4), (3.0, 2.4), lw=3.2, z=2)
ax.add_patch(Arc((1.6, 1.35), 2.4, 1.3, theta1=10, theta2=45, color=INK, lw=1.4))
arrow(ax, (2.55, 1.75), (2.45, 1.82), color=INK, lw=1.4, ms=12)
txt(ax, 1.6, 2.55, "проводник", va="bottom", size=-3)
txt(ax, 1.6, -0.3, "магнитная стрелка", va="top", size=-3)
finish(fig, ax, "o4_69786")


# ───────────── линзы ─────────────

def lens_fig(name):
    fig, ax = canvas((7.4, 2.8))
    F = 2.0
    # рис. 1: собирающая (двояковыпуклая)
    t = np.linspace(-1, 1, 60)
    ax.fill(np.concatenate([0.18 * (1 - t ** 2), -0.18 * (1 - t ** 2)[::-1]]),
            np.concatenate([t, t[::-1]]), fc=GLASS, ec=INK, lw=1.6, zorder=2)
    wire(ax, (-1.6, 0), (3.2, 0), lw=1.0)
    for y in (-0.8, -0.55, -0.3, 0.3, 0.55, 0.8):
        wire(ax, (-1.6, y), (0, y), color=ACCENT, lw=1.4, z=3)
        arrow(ax, (-1.6, y), (-1.0, y), color=ACCENT, lw=1.4, ms=10)
        k = (0 - y) / F
        wire(ax, (0, y), (3.0, y + k * 3.0), color=ACCENT, lw=1.4, z=3)
    dot(ax, F, 0, r=0.05)
    it(ax, F, -0.15, "F", va="top", size=-1)
    txt(ax, 0.6, -1.4, "Рис. 1", va="top", size=-1)
    # рис. 2: рассеивающая (двояковогнутая)
    X = 6.2
    xs = np.concatenate([X + 0.25 - 0.18 * (1 - t ** 2), (X - 0.25 + 0.18 * (1 - t ** 2))[::-1]])
    ax.fill(xs, np.concatenate([t, t[::-1]]), fc=GLASS, ec=INK, lw=1.6, zorder=2)
    wire(ax, (X - 2.8, 0), (X + 2.6, 0), lw=1.0)
    for y in (-0.8, -0.55, -0.3, 0.3, 0.55, 0.8):
        wire(ax, (X - 2.6, y), (X, y), color=ACCENT, lw=1.4, z=3)
        arrow(ax, (X - 2.6, y), (X - 2.0, y), color=ACCENT, lw=1.4, ms=10)
        k = y / F
        e = (X + 2.2, y + k * 2.2)
        wire(ax, (X, y), e, color=ACCENT, lw=1.4, z=3)
        arrow(ax, (X + 1.6, y + k * 1.6), e, color=ACCENT, lw=1.4, ms=10)
        dl(ax, (X - F, 0), (X, y), color=MUTED, lw=0.9)
    dot(ax, X - F, 0, r=0.05)
    it(ax, X - F - 0.1, -0.15, "F", va="top", size=-1)
    txt(ax, X, -1.4, "Рис. 2", va="top", size=-1)
    finish(fig, ax, name)


lens_fig("o4_69767")

# ───────────── преломление в воде и стекле ─────────────
fig, ax = canvas((5.8, 3.6))
a = math.radians(35)
for X, n, fc, lab in ((0, 1.33, WATER, "вода"), (2.8, 1.5, "#e2e8f0", "стекло")):
    rect(ax, X, 0, 2.2, 1.6, fc=fc, lw=2.2, z=1)
    P = (X + 0.7, 1.6)
    src = (P[0] - 1.2 * math.tan(a), 2.8)
    wire(ax, src, P, color=INK, lw=1.4, z=3)
    arrow(ax, src, ((src[0] + P[0]) / 2, (src[1] + P[1]) / 2), color=INK, lw=1.4, ms=12)
    b = math.asin(math.sin(a) / n)
    e = (P[0] + 1.3 * math.sin(b), 1.6 - 1.3 * math.cos(b))
    wire(ax, P, e, color=INK, lw=1.4, z=3)
    arrow(ax, P, ((P[0] + e[0]) / 2 + 0.2 * math.sin(b), (P[1] + e[1]) / 2 - 0.2 * math.cos(b)), color=INK,
          lw=1.4, ms=12)
    dl(ax, P, (P[0] + 1.25 * math.tan(a), 0.35))
    txt(ax, X + 0.25, 0.25, lab, ha="left", size=-1, zorder=8)
txt(ax, 1.6, 2.4, "воздух", size=-1)
finish(fig, ax, "o4_69768")


# ───────────── весы с шарами над стаканами (ОГЭ №5) ─────────────

def balance_balls(name, balls, liquids):
    fig, ax = canvas((5.0, 3.6))
    wire(ax, (-1.8, 2.6), (1.8, 2.6), lw=3, z=3)
    wire(ax, (0, 2.6), (0, 0), lw=2.2)
    dot(ax, 0, 2.6, r=0.08)
    for s, (r, fc, blab), (lfc, llab), num in zip((-1, 1), balls, liquids, ("1", "2")):
        x = s * 1.8
        wire(ax, (x, 2.6), (x, 1.75 + r), lw=1.1)
        ax.add_patch(Circle((x, 1.75), r, fc=fc, ec=INK, lw=1.8, zorder=4))
        if blab:
            txt(ax, x, 1.75, blab, size=-4, zorder=8, color="white" if fc == "#b45309" else INK)
        ax.add_patch(Rectangle((x - 0.75, 0), 1.5, 0.75, fc=lfc, ec="none", zorder=0))
        wire(ax, (x - 0.75, 1.3), (x - 0.75, 0), (x + 0.75, 0), (x + 0.75, 1.3), color=MUTED, lw=LW + 0.6)
        txt(ax, x, 0.35, llab, size=-3, zorder=8)
        badge(ax, x - s * 0.6 - 0.0, 2.95, num)
    finish(fig, ax, name)


balance_balls("scheme8_al_cu_kerosene", [(0.24, "#b45309", "Cu"), (0.36, METAL, "Al")],
              [(OIL, "керосин"), (OIL, "керосин")])
balance_balls("scheme7_steel_water_kerosene", [(0.3, METAL, None), (0.3, METAL, None)],
              [(WATER, "вода"), (OIL, "керосин")])


# ───────────── безмен и линейка; динамометр ─────────────

def bezmen(ax, x, s_cm, k, weight=None):
    """Корпус со шкалой 0–5 кг (1 кг = 1 см), пружина от y=0 до указателя на s_cm см."""
    rect(ax, x - 0.45, 0.25, 0.9, -(7.0 * k) - 0.25, fc="#f8fafc", lw=1.8, z=1)
    ax.add_patch(Circle((x, 0.55), 0.2, fc="white", ec=INK, lw=1.6, zorder=2))
    for kg in range(6):
        y = -(1 + kg) * k
        wire(ax, (x - 0.1, y), (x + 0.35, y), lw=1.0, z=2)
        txt(ax, x - 0.15, y, str(kg), ha="right", size=-3)
    txt(ax, x, -6.6 * k, "кг", size=-3)
    yp = -s_cm * k
    vspring(ax, x, 0, yp, coils=7 if s_cm > 2 else 5, amp=0.09, lw=1.2)
    poly(ax, [(x - 0.2, yp), (x, yp + 0.06), (x + 0.2, yp), (x, yp - 0.06)], fc=ACCENT, lw=1, z=5)
    wire(ax, (x, yp), (x, -(7.0 * k) - 0.35), lw=1.4)
    ax.add_patch(Arc((x + 0.08, -(7.0 * k) - 0.45), 0.2, 0.2, theta1=180, theta2=360 + 90, color=INK, lw=1.4))
    if weight:
        rect(ax, x - 0.4, -(7.0 * k) - 1.0, 0.8, 0.42, fc=FILL, lw=1.6)
        txt(ax, x, -(7.0 * k) - 0.79, weight, size=-3, zorder=8)
    return yp


fig, ax = canvas((4.4, 5.6))
k = 0.7
rect(ax, -0.3, 0.15, 0.6, -(6.0 * k) - 0.6, fc="#f8fafc", lw=1.6, z=1)
for mm in range(0, 61, 5):
    y = -mm / 10 * k
    wire(ax, (0.3, y), (0.3 - (0.2 if mm % 10 == 0 else 0.1), y), lw=1.0, z=2)
    if mm % 10 == 0:
        txt(ax, -0.22, y, str(mm // 10), ha="left", size=-3)
txt(ax, 0, -(6.0 * k) - 0.3, "см", size=-3)
yl = bezmen(ax, -1.4, 1, k)
yr = bezmen(ax, 1.4, 3, k, weight="2 кг")
dl(ax, (-1.4, 0), (1.4, 0))
dl(ax, (-1.2, yl), (0.3, yl))
dl(ax, (0.3, yr), (1.2, yr))
finish(fig, ax, "graph35")

fig, ax = canvas((3.4, 5.0))
rect(ax, -0.6, -4.2, 1.2, 4.6, fc="#f8fafc", lw=1.8, z=1)
ax.add_patch(Circle((0, 0.75), 0.25, fc="white", ec=INK, lw=1.6, zorder=2))
wire(ax, (0, 0.4), (0, 0.5), lw=1.6)
d = 0.3
vspring(ax, 0, 0.1, -1.0, coils=9, amp=0.1, lw=1.2)
poly(ax, [(-0.3, -1.0), (0, -0.93), (0.3, -1.0), (0, -1.07)], fc=ACCENT, lw=1, z=5)
txt(ax, 0.45, -0.85, "0", ha="left", size=-2)
for i in range(11):
    y = -1.0 - i * d
    wire(ax, (0.15, y), (0.55, y), lw=1.0, z=2)
wire(ax, (0, -1.0), (0, -4.4), lw=1.6)
ax.add_patch(Arc((0.12, -4.55), 0.3, 0.3, theta1=180, theta2=450, color=INK, lw=1.6))
for i, lab in ((2, "A"), (4, "B"), (6, "C")):
    y = -1.0 - i * d
    wire(ax, (0.6, y), (1.0, y), lw=1.0)
    ax.text(1.25, y, lab, ha="center", va="center", color="white", fontsize=13, fontweight="bold", zorder=6,
            bbox=dict(boxstyle="circle,pad=0.2", fc=ACCENT, ec=ACCENT))
finish(fig, ax, "graph36")
