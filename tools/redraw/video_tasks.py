"""Рисунки к задачам из роликов (questions/video_links.py). Результат — tools/redraw/preview/."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ACCENT, INK, LW, MUTED, arrow, canvas, dim, dot, finish, hatch_line, txt  # noqa: E402

# «Шайба из жёлоба» (zhelob): жёлоб A → B, вылет под α = 15° к горизонту, падение в D на уровне B.
fig, ax = canvas((7.2, 4.4))
yB, H = 0.0, 3.0
xA, xB, xD = 0.0, 3.6, 7.6
al = math.radians(15)


def chute(t):
    """Кривая жёлоба: из A круто вниз, у B — подъём под углом α (кубическая кривая Безье)."""
    p0, p1, p3 = (xA, yB + H), (xA + 0.45, yB + 0.15), (xB, yB)
    p2 = (xB - 0.45 * math.cos(al), yB - 0.45 * math.sin(al))
    x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
    y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
    return x, y


pts = [chute(i / 120) for i in range(121)]
ax.plot(*zip(*pts), color=INK, lw=LW + 1.2, zorder=3, solid_capstyle="round")
# опора жёлоба и земля
lo = min(p[1] for p in pts)
G = lo - 0.03                       # земля: B и D на одной горизонтали
hatch_line(ax, -0.6, G, xD + 0.6, G, side=-1)
ax.plot([xA, xA], [yB + H, G], color=MUTED, lw=1.2, zorder=1)
# траектория полёта B → D (парабола с углом вылета α)
L = xD - xB
xs = [xB + L * i / 80 for i in range(81)]
ax.plot(xs, [yB + (x - xB) * math.tan(al) * (1 - (x - xB) / L) for x in xs], color=ACCENT, lw=LW,
        ls=(0, (6, 4)), zorder=2)
arrow(ax, (xB, yB), (xB + 1.5 * math.cos(al), yB + 1.5 * math.sin(al)), color=ACCENT, lw=2.2, ms=18, z=6)
txt(ax, xB + 0.75, yB + 0.32, "$\\vec{v}_0$", ha="center", va="bottom", size=1)
# угол α
from kit import Arc  # noqa: E402

ax.add_patch(Arc((xB, yB), 1.9, 1.9, theta1=0, theta2=15, color=INK, lw=1.3))
am = math.radians(7.5)
ax.plot([xB + 0.97 * math.cos(am), xB + 1.95], [yB + 0.97 * math.sin(am), yB + 0.62], color=INK, lw=0.9)
txt(ax, xB + 2.0, yB + 0.64, "α", ha="left", va="bottom", style="italic")
# шайба в A, точки
ax.add_patch(__import__("matplotlib.patches", fromlist=["Ellipse"]).Ellipse((xA + 0.13, yB + H + 0.08), 0.34, 0.16,
                                                                           fc=INK, zorder=5))
for (x, y, s, ha, va) in ((xA - 0.15, yB + H + 0.1, "A", "right", "bottom"), (xB - 0.15, yB + 0.12, "B", "right", "bottom"),
                          (xD + 0.12, yB + 0.12, "D", "left", "bottom")):
    txt(ax, x, y, s, ha=ha, va=va, style="italic", size=1)
dot(ax, xD, yB, r=0.06)
# высота H
ax.plot([xA + 0.3, xB + 0.0], [yB + H, yB + H], color=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=1)
dim(ax, (xB + 0.0, yB + 0.05), (xB + 0.0, yB + H), "H", off=(0.12, 0), ha="left", va="center")
finish(fig, ax, "t26_chute_jump")
print("ok")


# ───────────── в пикселях (px): кольцо с шайбой и жёлоб — без наложений ─────────────
import px  # noqa: E402
from px import BLUE, D, GREY, arrow as parrow, dash, hatch, line, tx  # noqa: E402
from style import FONT, save  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")

# «Шайба в кольце»: шайба внутри кольца у нижней точки, скорость v⃗ над шайбой (не пересекает кольцо)
fig, ax = px.new((105, 90, 823, 600))
FS = FONT + 12
C, R, yF = (416, 333), 236, 571
hatch(ax, 105, 823, yF + 2, step=30, L=24)
ax.add_patch(px.Circle(C, R, fc="none", ec=D, lw=4.0, zorder=3))
yb = C[1] + R - 2                                   # внутренняя нижняя точка кольца
px.rect(ax, C[0] - 30, yb - 30, 60, 26, fc=D, ec=D, lw=1.0, z=4)
parrow(ax, (C[0] - 20, yb - 52), (C[0] + 78, yb - 52), color=BLUE, lw=3.0, ms=24, z=5)
tx(ax, (C[0] + 30, yb - 92), r"$\vec{v}$", fs=FS)
px.dot(ax, C, 8, z=5)
a = math.radians(45)
parrow(ax, C, (C[0] + (R - 4) * math.cos(a), C[1] - (R - 4) * math.sin(a)), lw=3.0, ms=26, z=5)
tx(ax, (480, 218), "$R$", fs=FS)
yh = 177
xh = C[0] + math.sqrt(R ** 2 - (C[1] - yh) ** 2)
line(ax, [(xh + 2, yh), (810, yh)], lw=2.0, z=2)
px.dim(ax, (773, yh), (773, yF), lw=2.0, ms=18)
tx(ax, (800, 372), "$h$", fs=FS)
save(fig, os.path.join(OUT, "t26_ring_puck_detach.png"))

# «Шайба из жёлоба»: уровень B → D пунктиром, α — между этим уровнем и v⃗0
fig, ax = px.new((110, 40, 1070, 440), k=0.75)
FS = FONT + 12
yG, A_, B_, D_ = 421, (195, 98), (575, 414), (997, 414)
hatch(ax, 125, 1063, yG, step=26, L=22)
line(ax, [(193, 104), (193, yG)], color=GREY, lw=2.0, z=1, cap="butt")
al = math.radians(15)
p0, p1 = (193, 104), (222, 340)
p2 = (B_[0] - 46 * math.cos(al), B_[1] + 46 * math.sin(al))
bz = []
for i in range(121):
    t = i / 120
    bz.append(tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t ** 2 * p2[k] + t ** 3 * B_[k]
                    for k in range(2)))
line(ax, bz, lw=6.5, z=3)
ax.add_patch(px.Ellipse((A_[0] + 12, A_[1] - 6), 36, 18, fc=D, ec="none", zorder=5))
dash(ax, [(B_[0] + 4, B_[1]), (D_[0] - 10, D_[1])], color=GREY, lw=1.6, on=6, off=5)
L = D_[0] - B_[0]
xs = [B_[0] + 170 + (L - 170) * i / 60 for i in range(61)]
dash(ax, [(x, B_[1] - (x - B_[0]) * math.tan(al) * (1 - (x - B_[0]) / L)) for x in xs], color=BLUE, lw=3.0, on=9, off=6)
parrow(ax, B_, (B_[0] + 150 * math.cos(al), B_[1] - 150 * math.sin(al)), color=BLUE, lw=3.0, ms=24, z=6)
px.angle(ax, B_, 105, 0, 15, lw=2.0)
tx(ax, (B_[0] + 128, B_[1] - 16), r"$\alpha$", fs=FS - 2, ha="left")
tx(ax, (650, 352), r"$\vec{v}_0$", fs=FS)
px.dot(ax, D_, 8, z=6)
px.dot(ax, B_, 6, z=7)
dash(ax, [(A_[0] + 34, A_[1]), (B_[0], A_[1])], color=GREY, lw=1.8, on=6, off=5)
px.dim(ax, (B_[0], A_[1]), (B_[0], B_[1] - 10), color=GREY, lw=2.0, ms=18)
tx(ax, (B_[0] + 28, 255), "$H$", fs=FS, ha="left")
tx(ax, (160, 66), "$A$", fs=FS)
tx(ax, (B_[0] - 30, 380), "$B$", fs=FS)
tx(ax, (D_[0] + 28, 380), "$D$", fs=FS)
save(fig, os.path.join(OUT, "t26_chute_jump.png"))
print("ok px")
