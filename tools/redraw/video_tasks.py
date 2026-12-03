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
