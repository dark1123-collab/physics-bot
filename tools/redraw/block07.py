"""Блок 7: ЕГЭ №26 (условия и рисунки сил в решениях) — в пикселях оригиналов, наш стиль.

Каждая картинка рисуется в координатах оригинала (px.new(рамка)), поэтому расположение, пропорции и подписи
совпадают с оригиналом; стыки ровные (скруглённые соединения), стрелки кончаются точно в точке.
Результат — tools/redraw/preview/ (имена как в images/). Проверка наложением: REDRAW_EXACT=1.
"""
import math

import matplotlib.patheffects as pe
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px  # noqa: E402
from px import BLUE, D, GREY, arrow, ball, dash, hatch, line, tx  # noqa: E402
from style import FONT, save  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")


def out(name):
    return os.path.join(OUT, name + ".png")


def done(fig, name):
    save(fig, out(name))


# ───────────── шар на нити рвёт нить, удар о брусок ─────────────

fig, ax = px.new((956, 61, 1705, 666))
FS = FONT + 16
hatch(ax, 1250, 1475, 110, below=False, step=28, L=26)
line(ax, [(1360, 110), (1360, 530)])
dash(ax, [(1360, 530), (1360, 535)])
ax.add_patch(px.Circle((1360, 570), 35, fc="none", ec=GREY, lw=1.8, ls=(0, (3, 2)), zorder=2))
line(ax, [(1360, 110), (1035, 295)])
ball(ax, (1005, 312), 35)
px.rect(ax, 1378, 517, 159, 93)
hatch(ax, 960, 1705, 610, step=30, L=28)
tx(ax, (1147, 165), "$l$", fs=FS)
tx(ax, (980, 252), "$m$", fs=FS)
tx(ax, (1457, 563), "$M$", fs=FS)
done(fig, "t26_ball_breaks_thread")

# решение: рис. 1 — шар внизу касается бруска; рис. 2 — силы на шар в нижней точке
fig, ax = px.new((309, 32, 2100, 930), k=1.7)
FS = FONT + 5
hatch(ax, 598, 915, 203, below=False, step=40, L=34)
line(ax, [(757, 203), (757, 596)])
dash(ax, [(732, 212), (420, 430)], color=GREY, lw=2.0)
ax.add_patch(px.Circle((398, 450), 30, fc="none", ec=GREY, lw=2.0, ls=(0, (2, 2)), zorder=2))
ball(ax, (757, 633), 37)
px.rect(ax, 794, 590, 160, 80)
hatch(ax, 357, 1232, 670, step=46, L=40)
tx(ax, (540, 270), "$l$", fs=FS)
tx(ax, (373, 385), "$m$", fs=FS)
tx(ax, (905, 553), "$M$", fs=FS)
tx(ax, (921, 895), "рис. 1", fs=FONT + 1)
ball(ax, (1910, 633), 37)
arrow(ax, (1910, 596), (1910, 362), lw=2.6, ms=26)
arrow(ax, (1910, 670), (1910, 820), lw=2.6, ms=26)
arrow(ax, (1855, 560), (1855, 455), color=BLUE, lw=2.6, ms=24)
arrow(ax, (2085, 720), (2085, 330), color=GREY, lw=1.8, ms=20)
tx(ax, (1972, 412), r"$\vec{T}$", fs=FS)
tx(ax, (1805, 505), r"$\vec{a}$", fs=FS, color=BLUE)
tx(ax, (1990, 792), r"$m\vec{g}$", fs=FS)
tx(ax, (2085, 290), "$y$", fs=FS, color=GREY)
tx(ax, (1910, 895), "рис. 2", fs=FONT + 1)
done(fig, "t26_ball_breaks_thread_s0")


# ───────────── велосипедист на холме-полусфере ─────────────

def half_ellipse(ax, c, rx, ry, front=True, dashed=False, color=D, lw=2.2, z=2):
    """Передняя (нижняя на экране) или задняя половина эллипса; ось y направлена вниз."""
    t1, t2 = (0, 180) if front else (180, 360)
    ax.add_patch(px.Arc(c, 2 * rx, 2 * ry, theta1=t1, theta2=t2, color=color, lw=lw, zorder=z,
                        ls=(0, (7, 5)) if dashed else "-"))


def hill(ax, O, rx, ry_base, top_y, ring_c, ring_rx, ring_ry, axis_y, base_dy=8):
    """Полусфера: основание (эллипс чуть ниже O, как в оригинале), купол, сечение-окружность, ось."""
    B = (O[0], O[1] + base_dy)
    half_ellipse(ax, B, rx, ry_base, front=True)
    half_ellipse(ax, B, rx, ry_base, front=False, dashed=True, lw=2.0)
    for sx in (-1, 1):
        line(ax, [(O[0] + sx * rx, O[1]), (O[0] + sx * rx, B[1])], cap="butt")
    ax.add_patch(px.Arc(O, 2 * rx, 2 * (O[1] - top_y), theta1=180, theta2=360, color=D, lw=2.2, zorder=2))
    half_ellipse(ax, ring_c, ring_rx, ring_ry, front=True)
    half_ellipse(ax, ring_c, ring_rx, ring_ry, front=False, dashed=True, lw=2.0)
    dash(ax, [(O[0], axis_y[0]), (O[0], axis_y[1])], color=D, lw=2.0, on=9, off=6)
    dash(ax, [O, (O[0] + rx, O[1])], color=D, lw=2.0, on=9, off=6)


fig, ax = px.new((1271, 56, 2299, 1176))
FS = FONT + 12
O = (1786, 598)
P = (2146, 270)
hill(ax, O, 511, 147, 133, (1789, 270), 357, 70, (56, 1176))
line(ax, [O, P])
px.dot(ax, O, 8)
px.dot(ax, P, 8)
px.dot(ax, (1789, 270), 8)
aR = math.degrees(math.atan2(O[1] - P[1], P[0] - O[0]))
px.angle(ax, O, 100, 0, aR)
tx(ax, (1738, 600), "$O$", fs=FS)
tx(ax, (1740, 262), "$x$", fs=FS)
tx(ax, (2070, 405), "$R$", fs=FS)
tx(ax, (1925, 560), r"$\alpha$", fs=FS - 4)
done(fig, "t26_bike_hill")

# решение: силы в точке P на окружности радиусом r, оси x (к… от оси холма) и y
fig, ax = px.new((1352, 19, 2472, 832))
FS = FONT + 11
O = (1866, 589)
P = (2229, 256)
hill(ax, O, 511, 150, 103, (1870, 256), 359, 66, (19, 832))
line(ax, [O, P])
line(ax, [(1866, 256), P])
for p_ in (O, P, (1866, 256)):
    px.dot(ax, p_, 8)
ur = ((P[0] - O[0]) / math.hypot(P[0] - O[0], P[1] - O[1]), (P[1] - O[1]) / math.hypot(P[0] - O[0], P[1] - O[1]))
arrow(ax, P, (P[0] + 280 * ur[0], P[1] + 280 * ur[1]), lw=2.6, ms=24)              # N — вдоль радиуса
fa = arrow(ax, P, (P[0] + 220 * ur[1], P[1] - 220 * ur[0]), lw=2.6, ms=24, z=5)       # Fтр — по касательной вверх
fa.set_path_effects([pe.withStroke(linewidth=7, foreground="white"), pe.Normal()])   # поверх контура сферы — без двойной линии
arrow(ax, P, (P[0], P[1] + 275), lw=2.6, ms=24)                                     # mg
arrow(ax, P, (P[0], P[1] - 175), color=GREY, lw=1.8, ms=20)                         # y
arrow(ax, P, (P[0] - 200, P[1]), color=GREY, lw=2.6, ms=20, z=4)                    # x — к оси холма, поверх r
aR = math.degrees(math.atan2(O[1] - P[1], P[0] - O[0]))
px.angle(ax, O, 100, 0, aR)
px.angle(ax, P, 78, 180, 180 + aR)
tx(ax, (2445, 112), r"$\vec{N}$", fs=FS)
tx(ax, (2010, 80), r"$\vec{F}_{тр}$", fs=FS)
tx(ax, (2300, 470), r"$m\vec{g}$", fs=FS)
tx(ax, (2262, 85), "$y$", fs=FS, color=GREY)
tx(ax, (2030, 290), "$x$", fs=FS, color=GREY)
tx(ax, (1808, 230), "$x$", fs=FS)
tx(ax, (1990, 228), "$r$", fs=FS)
tx(ax, (2150, 415), "$R$", fs=FS)
tx(ax, (2085, 345), r"$\alpha$", fs=FS - 3)
tx(ax, (1985, 555), r"$\alpha$", fs=FS - 3)
tx(ax, (1818, 590), "$O$", fs=FS)
done(fig, "t26_bike_hill_s0")


# ───────────── доска на столе, нить через ступенчатый блок к грузу ─────────────
SUP = "#8a959c"      # опоры (стол, потолок) — серые, как в оригиналах
BOARD = "#cfd4d6"


def table(ax, x0, x1, y, y_bot, slant=30):
    """Стол в перспективе: верхняя кромка со скосом слева, правая ножка-кромка вниз."""
    line(ax, [(x0 - slant, y + slant * 0.8), (x0, y), (x1, y), (x1, y_bot)], color=SUP, lw=2.4)


def ceil_persp(ax, x0, x1, y, slant=36):
    line(ax, [(x0, y), (x0 + slant, y - slant * 0.8)], color=SUP, lw=2.4)
    line(ax, [(x1, y), (x1 + slant, y - slant * 0.8)], color=SUP, lw=2.4)
    line(ax, [(x0, y), (x1, y)], color=SUP, lw=2.4)


def pulley2(ax, c, R, r, top_y):
    """Ступенчатый блок на кронштейне от потолка."""
    px.poly(ax, [(c[0] - 43, top_y), (c[0] + 43, top_y), (c[0] + 18, c[1] + 25), (c[0] - 18, c[1] + 25)],
            fc="#e5e7eb", z=5)
    ball(ax, c, R, fc="white", z=3)
    ball(ax, c, r, fc="white", z=4)
    px.dot(ax, c, 8, z=6)


def leader(ax, at, p_end, p_tip, label, fs):
    """Подпись с полкой и стрелкой-выноской к окружности."""
    line(ax, [at, p_end], lw=1.8)
    arrow(ax, p_end, p_tip, lw=1.8, ms=18)


fig, ax = px.new((303, 10, 1341, 653))
FS = FONT + 11
ceil_persp(ax, 897, 1283, 49)
table(ax, 343, 917, 511, 653)
C = (1105, 213)
pulley2(ax, C, 132, 76, 49)
line(ax, [(C[0] - 76, C[1]), (C[0] - 76, 483)])
line(ax, [(C[0] + 132, C[1]), (C[0] + 132, 451)])
px.rect(ax, 507, 483, C[0] - 76 - 507, 28, fc=BOARD)
px.rect(ax, 1207, 451, 63, 76)
line(ax, [(863, 133), (957, 133)], lw=1.8)
arrow(ax, (957, 133), (C[0] - 76 * 0.8, C[1] - 76 * 0.6), lw=1.8, ms=18)
line(ax, [(830, 336), (930, 336)], lw=1.8)
arrow(ax, (930, 336), (C[0] - 132 * 0.83, C[1] + 132 * 0.56), lw=1.8, ms=18)
tx(ax, (905, 108), "$r$", fs=FS)
tx(ax, (877, 306), "$R$", fs=FS)
tx(ax, (467, 470), "$A$", fs=FS)
tx(ax, (1072, 470), "$B$", fs=FS)
tx(ax, (770, 440), "$M$", fs=FS)
tx(ax, (1314, 487), "$m$", fs=FS)
done(fig, "t26_block_compound_pulley")

# решение: силы на доску, блок и груз
fig, ax = px.new((323, 14, 1363, 715))
FS = FONT + 11
ceil_persp(ax, 917, 1303, 87)
table(ax, 363, 937, 549, 715)
C = (1123, 253)
pulley2(ax, C, 130, 73, 87)
xl, xr = C[0] - 73, C[0] + 130
line(ax, [(xl, C[1]), (xl, 520)])
line(ax, [(xr, C[1]), (xr, 491)])
px.rect(ax, 527, 520, xl - 527, 29, fc=BOARD)
px.rect(ax, 1227, 491, 63, 80)
for p_ in ((xl, C[1]), (xr, C[1]), (xl, 520), (xr, 491), (527, 549), (787, 534), (xr, 531)):
    px.dot(ax, p_, 7)
arrow(ax, C, (C[0], 20), lw=2.6, ms=24)
arrow(ax, (xl, C[1]), (xl, 373), lw=2.6, ms=24)
arrow(ax, (xl, 520), (xl, 416), lw=2.6, ms=24)
arrow(ax, (xr, C[1]), (xr, 353), lw=2.6, ms=24)
arrow(ax, (xr, 491), (xr, 396), lw=2.6, ms=24)
arrow(ax, (xr, 531), (xr, 653), lw=2.6, ms=24)
arrow(ax, (527, 549), (527, 393), lw=2.6, ms=24)
arrow(ax, (787, 534), (787, 707), lw=2.6, ms=24)
arrow(ax, (393, 247), (393, 22), color=GREY, lw=1.8, ms=20)
arrow(ax, (393, 247), (640, 247), color=GREY, lw=1.8, ms=20)
tx(ax, (1078, 48), r"$\vec{F}$", fs=FS)
tx(ax, (1000, 365), r"$\vec{T}_3$", fs=FS)
tx(ax, (1000, 470), r"$\vec{T}_1$", fs=FS)
tx(ax, (1322, 310), r"$\vec{T}_4$", fs=FS)
tx(ax, (1322, 440), r"$\vec{T}_2$", fs=FS)
tx(ax, (1325, 600), r"$m\vec{g}$", fs=FS)
tx(ax, (578, 462), r"$\vec{N}$", fs=FS)
tx(ax, (850, 625), r"$M\vec{g}$", fs=FS)
tx(ax, (487, 507), "$A$", fs=FS)
tx(ax, (1090, 505), "$B$", fs=FS)
tx(ax, (362, 275), "$O$", fs=FS, color=GREY)
tx(ax, (360, 40), "$y$", fs=FS, color=GREY)
tx(ax, (622, 280), "$x$", fs=FS, color=GREY)
done(fig, "t26_block_compound_pulley_s0")


# ───────────── доска и брусок: сила F приложена к доске ─────────────

fig, ax = px.new((303, 16, 1379, 195))
FS = FONT + 11
hatch(ax, 343, 1143, 185, step=26, L=18)
px.rect(ax, 347, 104, 747, 81, fc=BOARD)
px.rect(ax, 743, 23, 191, 81)
line(ax, [(347, 40), (347, 86)], color=GREY, lw=1.8)
arrow(ax, (347, 63), (838, 63), color=GREY, lw=1.8, ms=18, style="<|-|>")
arrow(ax, (1094, 144), (1377, 144), lw=2.6, ms=24)
tx(ax, (593, 37), "$L$", fs=FS, color=GREY)
tx(ax, (888, 64), "$m$", fs=FS)
tx(ax, (1033, 149), "$M$", fs=FS)
tx(ax, (1323, 105), r"$\vec{F}$", fs=FS)
done(fig, "t26_board_block_mu")

# решение: силы на брусок (N1, mg, Fтр1) и на доску (N2, Mg, N1′, Fтр2, F); ускорения a1, a2; оси
fig, ax = px.new((269, 35, 1421, 666))
FS = FONT + 11
hatch(ax, 382, 1188, 536, step=26, L=22)
px.rect(ax, 412, 453, 750, 80, fc=BOARD)
px.rect(ax, 808, 369, 190, 84)
cm, cb = (902, 413), (722, 495)
arrow(ax, (412, 413), cm, color=GREY, lw=1.8, ms=18, style="<|-|>")
line(ax, [(412, 390), (412, 436)], color=GREY, lw=1.8)
arrow(ax, cm, (902, 300), lw=2.6, ms=22)                         # N1
arrow(ax, cm, (902, 520), lw=2.6, ms=22)                         # mg
arrow(ax, (902, 453), (1062, 453), lw=2.6, ms=22)                # Fтр1 на брусок
arrow(ax, (902, 453), (748, 453), lw=2.6, ms=22)                 # Fтр2 на доску
arrow(ax, cb, (722, 364), lw=2.6, ms=22)                         # N2
arrow(ax, cb, (722, 655), lw=2.6, ms=22)                         # Mg
arrow(ax, (672, 536), (672, 625), lw=2.6, ms=22)                 # N1′ — давление бруска на доску
arrow(ax, (1162, 493), (1422, 493), lw=2.6, ms=24)               # F
arrow(ax, (604, 284), (708, 284), color=BLUE, lw=2.6, ms=22)     # a1
arrow(ax, (1175, 363), (1275, 363), color=BLUE, lw=2.6, ms=22)   # a2
for p_ in (cm, cb, (902, 453), (1162, 493)):
    px.dot(ax, p_, 7)
arrow(ax, (308, 193), (308, 40), color=GREY, lw=1.8, ms=20)
arrow(ax, (308, 193), (482, 193), color=GREY, lw=1.8, ms=20)
tx(ax, (280, 50), "$y$", fs=FS, color=GREY)
tx(ax, (478, 225), "$x$", fs=FS, color=GREY)
tx(ax, (655, 382), "$L$", fs=FS, color=GREY)
tx(ax, (955, 305), r"$\vec{N}_1$", fs=FS)
tx(ax, (950, 400), "$m$", fs=FS)
tx(ax, (925, 497), r"$m\vec{g}$", fs=FS, ha="left")
tx(ax, (1095, 412), r"$\vec{F}_{тр1}$", fs=FS)
tx(ax, (800, 502), r"$\vec{F}_{тр2}$", fs=FS)
tx(ax, (765, 360), r"$\vec{N}_2$", fs=FS)
tx(ax, (770, 640), r"$M\vec{g}$", fs=FS)
tx(ax, (622, 612), r"$\vec{N}_1^{\,\prime}$", fs=FS)
tx(ax, (1100, 497), "$M$", fs=FS)
tx(ax, (1372, 445), r"$\vec{F}$", fs=FS)
tx(ax, (648, 255), r"$\vec{a}_1$", fs=FS, color=BLUE)
tx(ax, (1225, 330), r"$\vec{a}_2$", fs=FS, color=BLUE)
done(fig, "t26_board_block_mu_s0")


# ───────────── доска и брусок, связанные нитью через блок у стены ─────────────

def wall_pulley(ax, xw, c, r, y_top, y_floor, x_floor_end, hatch_floor=True):
    px.vhatch(ax, xw, y_top, y_floor, left=True, step=26, L=20)
    if hatch_floor:
        hatch(ax, xw, x_floor_end, y_floor, step=26, L=20)
    line(ax, [(xw, c[1]), (c[0] - r, c[1])])
    ball(ax, c, r, fc="white", z=4)
    px.dot(ax, c, 7)


fig, ax = px.new((356, 11, 1329, 273))
FS = FONT + 11
C = (459, 172)
wall_pulley(ax, 386, C, 34, 12, 246, 1327)
px.rect(ax, 575, 172, 496, 74, fc=BOARD)
px.rect(ax, 995, 102, 76, 70)
line(ax, [(995, 138), (C[0], 138)])
line(ax, [(C[0], 206), (575, 206)])
arrow(ax, (1071, 209), (1221, 209), lw=2.6, ms=24)
tx(ax, (821, 208), "$M$", fs=FS)
tx(ax, (1033, 137), "$m$", fs=FS)
tx(ax, (1200, 160), r"$\vec{F}$", fs=FS)
done(fig, "t26_board_block_pulley")

# решение: силы на доску (N2, Mg, T2, Fтр2, F′тр1, F) и на брусок (N1, mg, T1, Fтр1, P)
fig, ax = px.new((325, 13, 1373, 510))
FS = FONT + 10
C = (429, 244)
px.vhatch(ax, 356, 60, 319, left=True, step=26, L=20)
hatch(ax, 356, 1300, 319, step=26, L=20)
line(ax, [(356, C[1]), (C[0] - 34, C[1])])
ball(ax, C, 34, fc="white", z=4)
px.dot(ax, C, 7)
px.rect(ax, 548, 246, 493, 73, fc=BOARD)
px.rect(ax, 966, 172, 75, 74)
line(ax, [(966, 210), (C[0], 210)])
line(ax, [(C[0], 278), (548, 278)])
arrow(ax, (356, 319), (356, 14), color=GREY, lw=1.8, ms=20)
arrow(ax, (356, 319), (1362, 319), color=GREY, lw=1.8, ms=20)
cb, cm = (797, 282), (1004, 210)
F = dict(lw=2.6, ms=22)
arrow(ax, cb, (797, 40), **F)                     # N2
arrow(ax, cb, (797, 477), **F)                    # Mg
arrow(ax, (548, 278), (455, 278), **F)            # T2
arrow(ax, (548, 319), (448, 319), **F)            # Fтр2 (от пола)
arrow(ax, (1004, 246), (922, 246), **F)           # F′тр1 (от бруска на доску)
arrow(ax, (1041, 282), (1191, 282), **F)          # F
arrow(ax, cm, (1004, 44), **F)                    # N1
arrow(ax, (966, 210), (882, 210), **F)            # T1
arrow(ax, (1004, 246), (1095, 246), **F)          # Fтр1
arrow(ax, cm, (1004, 419), **F)                   # mg
arrow(ax, (1024, 246), (1024, 505), **F)          # P — вес бруска (на доску)
for p_ in (cb, cm, (548, 278), (548, 319), (1004, 246), (1041, 282), (966, 210)):
    px.dot(ax, p_, 7)
tx(ax, (748, 150), r"$\vec{N}_2$", fs=FS)
tx(ax, (740, 415), r"$M\vec{g}$", fs=FS)
tx(ax, (505, 240), r"$\vec{T}_2$", fs=FS)
tx(ax, (500, 375), r"$\vec{F}_{тр2}$", fs=FS)
tx(ax, (905, 395), r"$\vec{F}_{тр1}^{\,\prime}$", fs=FS)
tx(ax, (1165, 250), r"$\vec{F}$", fs=FS)
tx(ax, (1050, 85), r"$\vec{N}_1$", fs=FS)
tx(ax, (925, 172), r"$\vec{T}_1$", fs=FS)
tx(ax, (1112, 175), r"$\vec{F}_{тр1}$", fs=FS)
tx(ax, (1070, 390), r"$m\vec{g}$", fs=FS)
tx(ax, (1065, 482), r"$\vec{P}$", fs=FS)
tx(ax, (328, 28), "$y$", fs=FS, color=GREY)
tx(ax, (1345, 348), "$x$", fs=FS, color=GREY)
done(fig, "t26_board_block_pulley_s0")


# ───────────── пуля застревает в шаре на нити: рис. 1 — полный оборот, рис. 2 — силы вверху ─────────────

fig, ax = px.new((213, 26, 2194, 1278), k=1.9)
FS = FONT + 6
O = (838, 632)
ax.add_patch(px.Circle(O, 395, fc="none", ec=D, lw=2.2, ls=(0, (1, 2.2)), zorder=1))
line(ax, [(O[0], 318), O])
dash(ax, [O, (O[0], 972)], color=D, lw=2.0, on=5, off=4)
ball(ax, (O[0], 244), 74, fc="white")
ax.add_patch(px.Circle((O[0], 1046), 74, fc="none", ec=D, lw=2.0, ls=(0, (4, 3)), zorder=2))
px.dot(ax, O, 12)
bul = [(252, 1022), (335, 1022)] + [(335 + 20 * math.cos(math.radians(a)), 1042 - 20 * math.sin(math.radians(a)))
                                     for a in range(90, -91, -15)] + [(252, 1062)]
px.poly(ax, bul, fc="white")
arrow(ax, (282, 962), (440, 962), lw=2.4, ms=22)
tx(ax, (350, 915), r"$\vec{v}_0$", fs=FS)
tx(ax, (240, 1030), "$m$", fs=FS, ha="right")
tx(ax, (990, 1080), "$M$", fs=FS)
tx(ax, (838, 1230), "рис. 1", fs=FS - 2)
C2 = (1560, 244)
ball(ax, C2, 74, fc="white")
px.dot(ax, C2, 10)
arrow(ax, C2, (1560, 700), lw=2.4, ms=22)
arrow(ax, (1620, 330), (1620, 520), color=BLUE, lw=2.4, ms=22)
tx(ax, (1425, 360), r"$\vec{T} = 0$", fs=FS)
tx(ax, (1680, 455), r"$\vec{a}_ц$", fs=FS, color=BLUE)
tx(ax, (1640, 690), r"$m\vec{g}$", fs=FS)
arrow(ax, (2180, 40), (1770, 40), color=GREY, lw=1.8, ms=20)
arrow(ax, (2180, 40), (2180, 450), color=GREY, lw=1.8, ms=20)
tx(ax, (1725, 75), "$x$", fs=FS, color=GREY)
tx(ax, (2135, 470), "$y$", fs=FS, color=GREY)
tx(ax, (1560, 1230), "рис. 2", fs=FS - 2)
done(fig, "t26_bullet_loop_s0")


# ───────────── гладкий цилиндр между стенкой и плоскостью под углом α ─────────────

fig, ax = px.new((715, 15, 975, 495))
FS = FONT + 10
V = (725, 490)
line(ax, [(V[0], 15), V, (962, 80)], cap="butt")
line(ax, [(V[0] + 6, 15), (V[0] + 6, V[1] - 10)], lw=1.2)
ball(ax, (815, 153), 90)
px.angle(ax, V, 80, 60, 90)
tx(ax, (815, 153), "$m$", fs=FS)
tx(ax, (755, 380), r"$\alpha$", fs=FS)
done(fig, "t26_cylinder_two_planes")


def tangent_dir(O, C, r, right=True):
    """Направление (единичное) прямой из O, касающейся окружности (C, r)."""
    dx, dy = C[0] - O[0], C[1] - O[1]
    d = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    da = math.asin(r / d)
    a = base + (da if right else -da)
    return math.cos(a), math.sin(a), math.sqrt(d * d - r * r)


fig, ax = px.new((900, 24, 2011, 1497), k=1.7)
FS = FONT + 8
O = (1145, 1430)
r = 303
C = (O[0] + r, 437)
ux, uy, Lt = tangent_dir(O, C, r, right=True)
K = (O[0] + ux * Lt, O[1] + uy * Lt)                  # точка касания с наклонной плоскостью
tend = (1993 - O[0]) / ux
line(ax, [(O[0], 24), O, (O[0] + ux * tend, O[1] + uy * tend)], cap="butt")
ball(ax, C, r, fc="none", z=2)
W = (O[0], C[1])
# оси
arrow(ax, O, (O[0], 1000), color=GREY, lw=1.8, ms=20, z=3)
arrow(ax, O, (1995, O[1]), color=GREY, lw=1.8, ms=20, z=3)
tx(ax, (1095, 1030), "$y$", fs=FS, color=GREY)
tx(ax, (1965, 1465), "$x$", fs=FS, color=GREY)
tx(ax, (1085, 1475), "$0$", fs=FS)
aO = math.degrees(math.atan2(-uy, ux))
px.angle(ax, O, 135, aO, 90)
tx(ax, (1185, 1255), r"$\alpha$", fs=FS)
# вспомогательные линии
dash(ax, [(O[0], K[1]), K], color=D, lw=1.6)
dash(ax, [C, K], color=D, lw=1.6)
nx, ny = (C[0] - K[0]) / r, (C[1] - K[1]) / r      # направление N1 (к центру)
LN = 215
N1e = (K[0] + nx * LN, K[1] + ny * LN)
dash(ax, [(N1e[0], N1e[1]), (K[0], N1e[1])], color=D, lw=1.6)
dash(ax, [(N1e[0], N1e[1]), (N1e[0], K[1])], color=D, lw=1.6)
px.right_angle(ax, (O[0], K[1]), 0, -90, s=70)

# силы
arrow(ax, W, (905, W[1]), lw=2.6, ms=24)
arrow(ax, W, (1375, W[1]), lw=2.6, ms=24)
dash(ax, [(1375, W[1]), C], color=D, lw=1.6)
arrow(ax, C, (C[0], 655), lw=2.6, ms=24)
arrow(ax, K, N1e, lw=2.6, ms=24)
arrow(ax, K, (K[0], N1e[1]), color=BLUE, lw=2.2, ms=20)
arrow(ax, K, (N1e[0], K[1]), color=BLUE, lw=2.2, ms=20)
for p in (W, C, K):
    px.dot(ax, p, 12)
aN = math.degrees(math.atan2(-ny, nx))
px.angle(ax, K, 70, aN, 180)
tx(ax, (K[0] - 122, K[1] - 37), r"$\alpha$", fs=FS)
# 90° − α — вертикальный угол справа от K (между горизонталью и плоскостью), вне цилиндра
dash(ax, [K, (K[0] + 125, K[1])], color=D, lw=1.6)
px.angle(ax, K, 62, 0, aO)
tx(ax, (985, 352), r"$\vec{F}_{д.верт}$", fs=FS)
tx(ax, (1320, 365), r"$\vec{N}_2$", fs=FS)
tx(ax, (1370, 545), r"$m\vec{g}$", fs=FS)
tx(ax, (1600, 410), r"$\vec{N}_1$", fs=FS)
tx(ax, (K[0] + 92, K[1] - 62), r"$90°\!-\alpha$", fs=FS - 2, ha="left")
done(fig, "t26_cylinder_two_planes_s0")


# ───────────── треугольник сил для цилиндра ─────────────

fig, ax = px.new((753, 44, 1482, 847), k=1.6)
FS = FONT + 8
A, B, Cc = (755, 296), (1300, 296), (1300, 845)
arrow(ax, A, B, lw=2.6, ms=24)
arrow(ax, B, Cc, lw=2.6, ms=24)
arrow(ax, Cc, A, lw=2.6, ms=24)
px.right_angle(ax, B, 180, -90, s=70)
px.angle(ax, A, 185, -45, 0)
tx(ax, (990, 390), r"$\alpha$", fs=FS)
tx(ax, (1010, 160), r"$\vec{N}_2$", fs=FS)
tx(ax, (1410, 560), r"$m\vec{g}$", fs=FS)
tx(ax, (850, 670), r"$\vec{N}_1$", fs=FS)
done(fig, "t26_cylinder_two_planes_s1")


# ───────────── брусок на шероховатой поверхности: силы ─────────────

fig, ax = px.new((475, 7, 1212, 420))
FS = FONT + 10
hatch(ax, 490, 1210, 267)
px.rect(ax, 757, 172, 183, 95)
arrow(ax, (848, 218), (848, 25), lw=2.6, ms=24)
arrow(ax, (848, 218), (848, 410), lw=2.6, ms=24)
arrow(ax, (848, 266), (650, 266), lw=2.6, ms=24)
px.dot(ax, (848, 218), 8)
px.dot(ax, (848, 266), 8)
tx(ax, (895, 40), r"$\vec{N}$", fs=FS)
tx(ax, (905, 392), r"$m\vec{g}$", fs=FS)
tx(ax, (690, 222), r"$\vec{F}_{тр}$", fs=FS)
done(fig, "t26_disk_friction_s0")


# ───────────── шайба соскальзывает с полусферы: силы и оси ─────────────

fig, ax = px.new((343, 26, 1429, 589))
FS = FONT + 8
O = (820, 457)
R = 371
line(ax, [(343, O[1]), (1290, O[1])], cap="butt")
ax.add_patch(px.Arc(O, 2 * R, 2 * R, theta1=180, theta2=360, color=D, lw=2.2, zorder=2))
px.rect(ax, O[0] - 45, O[1] - R - 38, 90, 38)
tx(ax, (O[0], O[1] - R - 19), "$m$", fs=FS - 2)
al = math.radians(42)
er = (math.sin(al), -math.cos(al))                  # от центра к шайбе
P = (O[0] + R * er[0], O[1] + R * er[1])
et = (math.cos(al), math.sin(al))                   # касательная вниз-вправо
px.rrect(ax, (P[0] + er[0] * 22 + et[0] * 10, P[1] + er[1] * 22 + et[1] * 10), 66, 44, -42, fc="white", z=7)
line(ax, [(P[0] - et[0] * 0, P[1]), O], lw=2.0)
line(ax, [O, (710, 559)], lw=2.0)
arrow(ax, (O[0] + (O[0] - 710) * 0, O[1]), (710, 559), lw=2.0, ms=20)
arrow(ax, (P[0] + et[0] * 45, P[1] + et[1] * 45), (1383, P[1] + (1383 - P[0]) * et[1] / et[0]), lw=2.0, ms=20)
tx(ax, (683, 563), "$y$", fs=FS)
tx(ax, (1415, 505), "$x$", fs=FS)
line(ax, [P, (O[0] - 8, P[1])], lw=1.8)
px.dim(ax, (O[0] - 8, P[1]), (O[0] - 8, O[1]))
tx(ax, (787, 320), "$h$", fs=FS)
px.angle(ax, O, 52, 90 - 42, 90)
tx(ax, (850, 360), r"$\alpha$", fs=FS)
arrow(ax, P, (P[0], 337), lw=2.4, ms=22)
px.angle(ax, P, 52, -90 - 42, -90)
tx(ax, (1035, 275), r"$\alpha$", fs=FS)
arrow(ax, P, (P[0] + er[0] * 160, P[1] + er[1] * 160), color=BLUE, lw=2.4, ms=22)
arrow(ax, P, (P[0] - er[0] * 190, P[1] - er[1] * 190), color=BLUE, lw=2.4, ms=22)
px.dot(ax, P, 7, z=8)
tx(ax, (1140, 55), r"$\vec{N}$", fs=FS, color=BLUE)
tx(ax, (918, 270), r"$\vec{a}_ц$", fs=FS, color=BLUE)
tx(ax, (1105, 362), r"$m\vec{g}$", fs=FS)
arrow(ax, (1200, 205), (1200 + 80, 205 + 80 * et[1] / et[0]), lw=2.0, ms=18)
tx(ax, (1252, 192), r"$\vec{v}$", fs=FS)
done(fig, "t26_hemisphere_fall_time_s0")


# ───────────── полусфера: скорость в момент отрыва и её проекции ─────────────

fig, ax = px.new((310, 23, 1381, 540))
FS = FONT + 8
O = (835, 437)
R = 372
hatch(ax, 312, 1380, O[1], step=24, L=22)
ax.add_patch(px.Arc(O, 2 * R, 2 * R, theta1=180, theta2=360, color=D, lw=2.2, zorder=2))
px.rect(ax, O[0] - 45, O[1] - R - 37, 90, 37)
tx(ax, (O[0], O[1] - R - 18), "$m$", fs=FS - 2)
line(ax, [O, (O[0], O[1] - R)], lw=1.6)
al = math.radians(43)
er = (math.sin(al), -math.cos(al))
et = (math.cos(al), math.sin(al))
P = (O[0] + R * er[0], O[1] + R * er[1])
px.rrect(ax, (P[0] + er[0] * 22 - et[0] * 31, P[1] + er[1] * 22 - et[1] * 31), 66, 44, -43, fc="white", z=7)  # P — нижний правый угол шайбы
line(ax, [O, P], lw=1.8)
px.angle(ax, O, 56, 90 - 43, 90)
tx(ax, (866, 345), r"$\alpha$", fs=FS)
arrow(ax, P, (1373, P[1]), lw=2.0, ms=20)
arrow(ax, P, (P[0], 530), lw=2.0, ms=20)
tx(ax, (1358, 128), "$x$", fs=FS)
tx(ax, (1050, 515), "$y$", fs=FS)
tx(ax, (1055, 403), "$h$", fs=FS)
L0 = 165
V0 = (P[0] + et[0] * L0, P[1] + et[1] * L0)
dash(ax, [(P[0], V0[1]), V0], color=D, lw=1.6)
dash(ax, [(V0[0], P[1]), V0], color=D, lw=1.6)
pts = []
for i in range(0, 21):
    s = 1.12 + 0.30 * i / 20
    pts.append((P[0] + et[0] * L0 * s, P[1] + et[1] * L0 * s + 47 * s * s - 47))
px.dash(ax, [p for p in pts if p[1] <= O[1]], color=GREY, lw=1.8)
arrow(ax, P, (V0[0], P[1]), color=BLUE, lw=2.4, ms=22)
arrow(ax, P, (P[0], V0[1]), color=BLUE, lw=2.4, ms=22)
arrow(ax, P, V0, color=BLUE, lw=2.4, ms=22)
px.angle(ax, P, 60, -43, 0)
tx(ax, (1175, 203), r"$\alpha$", fs=FS)
tx(ax, (1185, 132), r"$\vec{v}_{0x}$", fs=FS, color=BLUE)
tx(ax, (1040, 293), r"$\vec{v}_{0y}$", fs=FS, color=BLUE)
tx(ax, (V0[0] + 38, V0[1] + 2), r"$\vec{v}_0$", fs=FS, color=BLUE)
arrow(ax, (529, 50), (529, 137), color=BLUE, lw=2.2, ms=20)
tx(ax, (560, 62), r"$\vec{g}$", fs=FS, color=BLUE)
done(fig, "t26_hemisphere_fall_time_s1")


# ───────────── брусок M на наклонной плоскости, нить через блок к грузу m ─────────────

def tangent_pt(S, C, r, upper=True):
    """Точка касания на окружности (C, r) для прямой из внешней точки S (upper — верхняя на экране)."""
    dx, dy = S[0] - C[0], S[1] - C[1]
    d = math.hypot(dx, dy)
    b = math.atan2(dy, dx)
    da = math.acos(r / d)
    cands = [(C[0] + r * math.cos(b + s * da), C[1] + r * math.sin(b + s * da)) for s in (1, -1)]
    return min(cands, key=lambda p: p[1]) if upper else max(cands, key=lambda p: p[1])


def incline_setup(A, T, floor_y, x_floor, Pc, pr, post_x, brace_y):
    ang = math.degrees(math.atan2(A[1] - T[1], T[0] - A[0]))
    hatch(ax, x_floor[0], x_floor[1], floor_y, step=24, L=22)
    line(ax, [A, T], cap="butt")
    line(ax, [(post_x, T[1] - 2), (post_x, floor_y)], cap="butt")
    line(ax, [(post_x, brace_y), Pc], lw=2.0)
    ball(ax, Pc, pr, fc="white", z=4)
    px.dot(ax, Pc, 7)
    return ang


fig, ax = px.new((442, 24, 1246, 416))
FS = FONT + 10
A, T = (513, 380), (1102, 112)
Pc, pr = (1169, 71), 47
ang = incline_setup(A, T, 388, (450, 1246), Pc, pr, 1102, 158)
u = ((T[0] - A[0]), (T[1] - A[1]))
n0 = math.hypot(*u)
u = (u[0] / n0, u[1] / n0)
nv = (u[1], -u[0])                                  # нормаль вверх-влево
w, h, t0 = 128, 110, 240
Cb = (A[0] + u[0] * t0 + nv[0] * h / 2, A[1] + u[1] * t0 + nv[1] * h / 2)
px.rrect(ax, Cb, w, h, ang)
tx(ax, Cb, "$M$", fs=FS)
S = (Cb[0] + u[0] * w / 2 + nv[0] * 8, Cb[1] + u[1] * w / 2 + nv[1] * 8)
Tp = tangent_pt(S, Pc, pr, upper=True)
line(ax, [S, Tp], lw=1.8)
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=math.degrees(math.atan2(Tp[1] - Pc[1], Tp[0] - Pc[0])), theta2=360,
                    color=D, lw=1.8, zorder=5))
line(ax, [(Pc[0] + pr, Pc[1]), (Pc[0] + pr, 221)], lw=1.8)
px.rect(ax, Pc[0] + pr - 31, 221, 62, 115)
px.angle(ax, A, 85, 0, ang)
tx(ax, (632, 360), r"$\alpha$", fs=FS)
Bm = (A[0] + u[0] * (t0 - 30), A[1] + u[1] * (t0 - 30))
line(ax, [(612, 296), Bm], lw=1.6)
tx(ax, (588, 290), r"$\mu$", fs=FS)
done(fig, "t26_incline_rest_min_mass")


fig, ax = px.new((394, 7, 1397, 535))
FS = FONT + 8
A, T = (461, 409), (1055, 131)
Pc, pr = (1120, 97), 44
ang = incline_setup(A, T, 409, (394, 1130), Pc, pr, 1055, 150)
u = ((T[0] - A[0]), (T[1] - A[1]))
n0 = math.hypot(*u)
u = (u[0] / n0, u[1] / n0)
nv = (u[1], -u[0])
w, h, t0 = 131, 100, 232
O1 = (A[0] + u[0] * t0, A[1] + u[1] * t0)
Cb = (O1[0] + nv[0] * h / 2, O1[1] + nv[1] * h / 2)
px.rrect(ax, Cb, w, h, ang)
S = (Cb[0] + u[0] * w / 2, Cb[1] + u[1] * w / 2)
Tp = tangent_pt(S, Pc, pr, upper=True)
line(ax, [S, Tp], lw=1.8)
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=math.degrees(math.atan2(Tp[1] - Pc[1], Tp[0] - Pc[0])), theta2=360,
                    color=D, lw=1.8, zorder=5))
Hc = (Pc[0] + pr, 306)
line(ax, [(Pc[0] + pr, Pc[1]), (Pc[0] + pr, 250)], lw=1.8)
px.rect(ax, Hc[0] - 30, 250, 60, 112)
# оси
arrow(ax, Cb, (Cb[0] + u[0] * 640, Cb[1] + u[1] * 640), color=GREY, lw=1.8, ms=20, z=3)
arrow(ax, Cb, (Cb[0] + nv[0] * 270, Cb[1] + nv[1] * 270), color=GREY, lw=1.8, ms=20, z=3)
arrow(ax, (1055, 409), (1055, 519), color=GREY, lw=1.8, ms=20, z=3)
tx(ax, (1282, 72), "$x_1$", fs=FS, color=GREY)
tx(ax, (512, 32), "$y_1$", fs=FS, color=GREY, ha="right")
tx(ax, (1015, 505), "$y_2$", fs=FS, color=GREY)
tx(ax, (1018, 196), "$O_2$", fs=FS, color=GREY)
tx(ax, (735, 330), "$O_1$", fs=FS, color=GREY)
# силы
arrow(ax, Cb, (Cb[0] + nv[0] * 160, Cb[1] + nv[1] * 160), lw=2.4, ms=22)
arrow(ax, S, (S[0] + u[0] * 140, S[1] + u[1] * 140), lw=2.4, ms=22)
arrow(ax, O1, (O1[0] - u[0] * 110, O1[1] - u[1] * 110), lw=2.4, ms=22)
arrow(ax, Cb, (Cb[0], 481), lw=2.4, ms=22)
arrow(ax, (Hc[0], 250), (Hc[0], 156), lw=2.4, ms=22)
arrow(ax, (Hc[0], 362), (Hc[0], 462), lw=2.4, ms=22)
for p in (Cb, O1, Hc):
    px.dot(ax, p, 7)
tx(ax, (650, 128), r"$\vec{N}$", fs=FS)
tx(ax, (765, 160), r"$\vec{T}_1$", fs=FS)
tx(ax, (548, 312), r"$\vec{F}_{тр}$", fs=FS)
tx(ax, (668, 468), r"$M\vec{g}$", fs=FS, ha="left")
tx(ax, (1214, 205), r"$\vec{T}_2$", fs=FS)
tx(ax, (1222, 398), r"$m\vec{g}$", fs=FS)
px.angle(ax, A, 70, 0, ang)
tx(ax, (554, 391), r"$\alpha$", fs=FS)
arrow(ax, (720, 90), (845, 90 - 125 * math.tan(math.radians(ang))), color=BLUE, lw=2.2, ms=20)
tx(ax, (760, 30), r"$\vec{a}_1$", fs=FS, color=BLUE)
arrow(ax, (1336, 206), (1336, 319), color=BLUE, lw=2.2, ms=20)
tx(ax, (1374, 258), r"$\vec{a}_2$", fs=FS, color=BLUE)
done(fig, "t26_incline_rest_min_mass_s0")


# ───────────── рычаг с грузами: состояние 1 (в воздухе) и 2 (грузы в воде) ─────────────

import devices as dv  # noqa: E402

fig, ax = px.new((24, 12, 1422, 474))
FS = FONT + 7
WALL = "#94a3b8"


def lever_state(O, xl, xr, hatch_x, names_l, names_r, top_l, top_r, dims, water):
    if water:
        for xc, sd in ((xl, -1), (xr, 1)):
            x0, x1 = sorted((xc + sd * 115, xc - sd * 58))
            px.rect(ax, x0 + 4, 165, x1 - x0 - 8, 206, fc=px.FILLC, ec="none", z=1)
            line(ax, [(x0, 153), (x0, 375), (x1, 375), (x1, 153)], color=WALL, lw=7, z=2, cap="butt")
    hatch(ax, hatch_x[0], hatch_x[1], 167, below=False, step=18, L=14)
    px.poly(ax, [O, (O[0] - 32, 167), (O[0] + 32, 167)], fc="white", z=3)
    line(ax, [(xl, O[1]), (xr, O[1])], lw=3.0, z=4)
    px.dot(ax, O, 7)
    for x, (tp, t), tl, side in ((xl, names_l, top_l, -1), (xr, names_r, top_r, 1)):
        line(ax, [(x, O[1]), (x, 250)], lw=1.8, z=3)
        px.rect(ax, x - 33, 250, 66, 62, fc=dv.BODY, z=5)
        px.dot(ax, (x, 281), 7, z=8)
        arrow(ax, (x, O[1]), (x, 170), lw=2.4, ms=20, z=7)
        arrow(ax, (x, 250), (x, 200), lw=2.4, ms=20, z=7)
        arrow(ax, (x, 281), (x, 362 if water else 385), lw=2.4, ms=20, z=7)
        lx = x + side * 48
        tx(ax, (lx, 150), tp, fs=FS)
        tx(ax, (lx, 212), t, fs=FS)
        if tl:
            arrow(ax, (x, O[1]), (x, 20), lw=2.4, ms=20, z=7)
            tx(ax, (x + 30, 40), tl, fs=FS, ha="left")
    if water:
        tx(ax, (xl - 16, 345), r"$M\vec{g}$", fs=FS, ha="right")
        tx(ax, (xr + 16, 345), r"$m\vec{g}$", fs=FS, ha="left")
    else:
        tx(ax, (xl + 58, 345), r"$M\vec{g}$", fs=FS)
        tx(ax, (xr + 50, 345), r"$m\vec{g}$", fs=FS, ha="left")
    arrow(ax, O, (O[0], 20), lw=2.4, ms=20, z=7)
    dash(ax, [(O[0], 192), (O[0], 218)], color=GREY, lw=1.6)
    arrow(ax, (O[0], 208), (xl, 208), color=GREY, lw=1.6, ms=16, z=3)
    arrow(ax, (O[0], 208), (xr, 208), color=GREY, lw=1.6, ms=16, z=3)
    tx(ax, ((xl + O[0]) / 2 + (35 if water else 0), 245), dims[0], fs=FS - (2 if water else 0), color=GREY)
    tx(ax, ((xr + O[0]) / 2 - (25 if water else 0), 245), dims[1], fs=FS - (2 if water else 0), color=GREY)


lever_state((295, 122), 75, 575, (175, 417), (r"$\vec{T}_1^{\,\prime}$", r"$\vec{T}_1$"),
            (r"$\vec{T}_2^{\,\prime}$", r"$\vec{T}_2$"), None, None, ("$x_1$", "$x_2$"), False)
tx(ax, (330, 40), r"$\vec{N}_1$", fs=FS, ha="left")
tx(ax, (318, 100), "$O$", fs=FS, ha="left")
tx(ax, (325, 455), "Состояние 1", fs=FS - 2, weight="bold")
lever_state((1030, 122), 845, 1317, (947, 1197), (r"$\vec{T}_3^{\,\prime}$", r"$\vec{T}_3$"),
            (r"$\vec{T}_4^{\,\prime}$", r"$\vec{T}_4$"), r"$\vec{F}_{A2}$", r"$\vec{F}_{A1}$",
            ("$x_1 - x$", "$x_2 + x$"), True)
tx(ax, (1065, 40), r"$\vec{N}_2$", fs=FS, ha="left")
tx(ax, (1053, 100), "$O_1$", fs=FS, ha="left")
tx(ax, (1075, 455), "Состояние 2", fs=FS - 2, weight="bold")
done(fig, "t26_lever_in_water_s0")


# ───────────── рычаг-линейка, транспортир, динамометр под 45° ─────────────

def protractor_px(ax, A, R, r, fc, fs, base_x0=None, h=48):
    """Транспортир с центром A (на верхней кромке линейки), полукольцо r…R, шкала 0…180."""
    if base_x0 is not None:
        px.rect(ax, base_x0, A[1], A[0] - base_x0, h, fc=fc, z=2)
    pts = [(A[0] + R * math.cos(math.radians(t)), A[1] - R * math.sin(math.radians(t))) for t in range(0, 181, 2)]
    pts += [(A[0] + r * math.cos(math.radians(t)), A[1] - r * math.sin(math.radians(t))) for t in range(180, -1, -2)]
    px.poly(ax, pts, fc=fc, z=2)
    for t in range(0, 181, 5):
        c, s = math.cos(math.radians(t)), -math.sin(math.radians(t))
        Lo = 0.13 * R if t % 10 == 0 else 0.07 * R
        Li = 0.07 * R if t % 10 == 0 else 0.0
        if 0 < t < 180 and t not in (5, 175):   # у 0 и 180 — место под подписи
            line(ax, [(A[0] + R * c, A[1] + R * s), (A[0] + (R - Lo) * c, A[1] + (R - Lo) * s)], lw=1.6, z=3,
                 cap="butt")
            if Li:
                line(ax, [(A[0] + r * c, A[1] + r * s), (A[0] + (r + Li) * c, A[1] + (r + Li) * s)], lw=1.6, z=3,
                     cap="butt")
        if t % 30 == 0:
            rr = (R + r) / 2 - 0.02 * R
            if t in (0, 180):                         # 0 и 180 — горизонтально в «ножке» шкалы, над основанием
                tx(ax, (A[0] + (r + R) / 2 * c, A[1] - 0.06 * R), str(t), fs=fs - 2, weight="bold")
            else:
                tx(ax, (A[0] + rr * c, A[1] + rr * s), str(t), fs=fs, rotation=t - 90, weight="bold")


def dynamo_px(ax, A, ang, s_ring, s0, s1, w, off, Z, RZ, reading, fs, zsh=0.3):
    """Динамометр вдоль направления ang от точки A (нить A—кольцо—корпус s0…s1), увеличение шкалы в круге Z."""
    u = (math.cos(math.radians(ang)), -math.sin(math.radians(ang)))
    nrm = (-u[1], u[0])                       # на экране — вправо-вниз от оси для ang=45
    P = lambda s, o=0.0: (A[0] + u[0] * s + nrm[0] * o, A[1] + u[1] * s + nrm[1] * o)  # noqa: E731
    line(ax, [A, P(s_ring - 12)], lw=1.6)
    ax.add_patch(px.Circle(P(s_ring), 12, fc="white", ec=D, lw=2.0, zorder=6))
    line(ax, [P(s_ring + 12), P(s0, off)], lw=2.0)
    px.rrect(ax, P((s0 + s1) / 2, off), s1 - s0, w, ang, fc="white", z=5)
    # шкала 0…2,5 Н на нижней части корпуса
    sa, sb = s0 + 20, s0 + (s1 - s0) * 0.62          # 0 Н вверху (у пружины), 2 Н внизу
    for k in range(21):
        s = sb - (sb - sa) * k / 20
        L = 0.42 * w if k % 5 == 0 else 0.24 * w
        line(ax, [P(s, off + w / 2 - 2), P(s, off + w / 2 - 2 - L)], lw=1.3, z=6, cap="butt")
    sp = sb - (sb - sa) * reading / 2.0
    px.poly(ax, [P(sp, off - w / 2 + 4), P(sp - 10, off - w / 2 + 20), P(sp, off + w / 2 - 22), P(sp + 10, off - w / 2 + 20)],
            fc=BLUE, ec=D, lw=1.2, z=7)
    px.spring(ax, P(sb + 25, off), P(s1 - 8, off), coils=9, amp=w * 0.22, lead=6, lw=1.6, z=6)
    ax.add_patch(px.Circle(P(s1 + 22, off), 13, fc="none", ec=D, lw=4, zorder=6))
    # увеличение
    ax.add_patch(px.Circle(Z, RZ, fc="white", ec=D, lw=2.2, zorder=8))
    for k in range(11):
        v = 1.0 + k * 0.1
        c = (Z[0] + u[0] * (1.5 - v) * RZ * 1.05, Z[1] + u[1] * (1.5 - v) * RZ * 1.05)
        L = 0.38 * RZ if k % 5 == 0 else 0.22 * RZ
        a0 = (c[0] - nrm[0] * zsh * RZ, c[1] - nrm[1] * zsh * RZ)
        line(ax, [a0, (a0[0] + nrm[0] * L, a0[1] + nrm[1] * L)], lw=2.0 if k % 5 == 0 else 1.5, z=9, cap="butt")
        if k % 5 == 0:
            q = (a0[0] + nrm[0] * (L + 0.3 * RZ), a0[1] + nrm[1] * (L + 0.3 * RZ))
            tx(ax, q, ("%.1f" % v).replace(".", ","), fs=fs, rotation=ang - 90, z=9)
    c = (Z[0] + u[0] * (1.5 - reading) * RZ * 1.05, Z[1] + u[1] * (1.5 - reading) * RZ * 1.05)
    b = (c[0] - nrm[0] * (zsh + 0.03) * RZ, c[1] - nrm[1] * (zsh + 0.03) * RZ)
    px.poly(ax, [b, (b[0] - nrm[0] * 0.42 * RZ + u[0] * 0.09 * RZ, b[1] - nrm[1] * 0.42 * RZ + u[1] * 0.09 * RZ),
                 (b[0] - nrm[0] * 0.42 * RZ - u[0] * 0.09 * RZ, b[1] - nrm[1] * 0.42 * RZ - u[1] * 0.09 * RZ)],
            fc=BLUE, ec=D, lw=1.4, z=9)
    # выноска от круга к шкале
    e = P(sp, off - w / 2 - 6)
    d = math.dist(e, Z)
    st = (Z[0] + (e[0] - Z[0]) * RZ / d, Z[1] + (e[1] - Z[1]) * RZ / d)
    px.dot(ax, st, 6, z=9)
    arrow(ax, st, e, lw=1.8, ms=16, z=9)


def ruler_px(ax, x0, x1, y, h, n, fc="white"):
    px.rect(ax, x0, y, x1 - x0, h, fc=fc, z=3)
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        line(ax, [(x, y), (x, y + h)], lw=1.8, z=4, cap="butt")


def plate_px(ax, x, y0, y1, w=66):
    line(ax, [(x, y0 - 56), (x, y0)], lw=1.8, z=3)
    px.poly(ax, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2 + 2, y1), (x - w / 2 + 4, y1 + 2)], fc=FILLC_P, z=4)
    for k in range(5):
        ax.add_patch(px.Ellipse((x, y0 + 30 + k * (y1 - y0 - 58) / 4), 20, 26, fc="white", ec=D, lw=1.6, zorder=5))


FILLC_P = dv.BODY

fig, ax = px.new((95, 26, 1590, 1193))
FS = FONT + 10
A = (497, 902)
protractor_px(ax, A, 368, 250, dv.BODY, FS - 3, base_x0=98)
ruler_px(ax, 497, 1571, 902, 48, 6)
dynamo_px(ax, A, 44.5, 572, 625, 925, 54, 4, (843, 180), 150, 1.6, FS - 3)
px.dot(ax, A, 8, z=7)
plate_px(ax, 855, 1006, 1186)
tx(ax, (478, 862), "$A$", fs=FS)
tx(ax, (905, 860), "$C$", fs=FS)
tx(ax, (1392, 852), "$D$", fs=FS)
tx(ax, (1567, 852), "$B$", fs=FS)
done(fig, "t26_lever_plate_45")


fig, ax = px.new((1125, 65, 3991, 2215), k=2.8)
FS = FONT + 10
A, B = (1289, 783), (3589, 783)
px.rect(ax, 1279, 783, 3589 - 1279, 107, fc=px.FILLC, z=3)
Cx, Dp, Mp = 1993, (3118, 836), (2434, 836)
for p in (A, B, Dp, Mp):
    px.dot(ax, p, 26, z=8)
arrow(ax, A, (1743, 329), lw=2.6, ms=24)
px.angle(ax, A, 196, 0, 45)
tx(ax, (1640, 650), r"$45°$", fs=FS)
tx(ax, (1650, 290), r"$\vec{F}$", fs=FS)
tx(ax, (1171, 700), "$A$", fs=FS)
tx(ax, (1993, 700), "$C$", fs=FS)
tx(ax, (3661, 700), "$B$", fs=FS)
tx(ax, (3154, 1004), "$D$", fs=FS)
Rt = (2814, 236)
dash(ax, [(Rt[0], Rt[1]), (Dp[0], Rt[1])], color=GREY, lw=1.8, on=6, off=4)
dash(ax, [(Rt[0], Rt[1]), (Rt[0], Dp[1])], color=GREY, lw=1.8, on=6, off=4)
arrow(ax, Dp, Rt, lw=2.6, ms=24)
arrow(ax, Dp, (Dp[0], Rt[1]), lw=2.6, ms=24)
arrow(ax, Dp, (Rt[0], Dp[1]), lw=2.6, ms=24, z=9)
tx(ax, (2796, 160), r"$\vec{R}$", fs=FS)
arrow(ax, Mp, (Mp[0], 1451), lw=2.6, ms=24)
tx(ax, (2575, 1405), r"$M\vec{g}$", fs=FS)
px.rect(ax, 1843, 1408, 293, 436, fc=dv.BODY, z=3)
Cb = (Cx, 1629)
arrow(ax, (Cx, 890), (Cx, 1150), color=BLUE, lw=2.6, ms=24)
arrow(ax, (Cx, 1408), (Cx, 1158), color=BLUE, lw=2.6, ms=24)
px.dot(ax, (Cx, 890), 26, color=BLUE, z=8)
px.dot(ax, (Cx, 1408), 26, color=BLUE, z=8)
px.dot(ax, Cb, 26, z=8)
arrow(ax, Cb, (Cx, 2129), lw=2.6, ms=24)
tx(ax, (1868, 1076), r"$\vec{T}_2$", fs=FS, color=BLUE)
tx(ax, (2118, 1272), r"$\vec{T}_1$", fs=FS, color=BLUE)
tx(ax, (2125, 2150), r"$m\vec{g}$", fs=FS)
arrow(ax, (3957, 1497), (3957, 219), color=GREY, lw=2.0, ms=22)
tx(ax, (3880, 283), "$y$", fs=FS, color=GREY)
done(fig, "t26_lever_plate_45_s0")


# ───────────── демо-вариант: транспортир у A, динамометр вверх-влево, два увеличения ─────────────

def clip_new(ax, n_lines, n_patches, n_texts, clip):
    for a in ax.lines[n_lines:] + ax.patches[n_patches:] + ax.texts[n_texts:]:
        a.set_clip_path(clip)


fig, ax = px.new((209, 13, 1490, 946))
FS = FONT + 9
A = (813, 637)
# рычаг из двух слоёв
px.rect(ax, 813, 587, 1437 - 813, 50, fc="white", z=3)
px.rect(ax, 813, 637, 1437 - 813, 50, fc="white", z=3)
dv_ = (1437 - 813) / 7
for k in range(1, 7):
    x = 813 + dv_ * k
    line(ax, [(x, 587), (x, 605)], lw=1.8, z=4, cap="butt")
    if k >= 3:
        line(ax, [(x, 637), (x, 687)], lw=1.8, z=4, cap="butt")
C, Op, Bp = (813 + 2 * dv_, 637), (813 + 6 * dv_, 637), (1437, 637)
# транспортир
px.rect(ax, 700, 637, 230, 35, fc="white", z=5)
pts = [(A[0] + 108 * math.cos(math.radians(t)), A[1] - 108 * math.sin(math.radians(t))) for t in range(0, 181, 3)]
px.poly(ax, pts, fc="white", z=5)
for t in range(5, 180, 5):
    c, s = math.cos(math.radians(t)), -math.sin(math.radians(t))
    Lt = 16 if t % 10 == 0 else 9
    line(ax, [(A[0] + 108 * c, A[1] + 108 * s), (A[0] + (108 - Lt) * c, A[1] + (108 - Lt) * s)], lw=1.3, z=6,
         cap="butt")
ax.add_patch(px.Arc(A, 60, 60, theta1=180, theta2=360, color=D, lw=1.3, zorder=6))
for p in (A, C, Op, Bp):
    px.dot(ax, p, 8, z=8)
line(ax, [C, (C[0], 763)], lw=1.8, z=3)
plate_px(ax, C[0], 763, 940, w=72)
tx(ax, (853, 580), "$A$", fs=FS - 2)
tx(ax, (995, 542), "$C$", fs=FS)
tx(ax, (1345, 542), "$O$", fs=FS)
tx(ax, (1472, 606), "$B$", fs=FS)
tx(ax, (782, 730), "$T$", fs=FS)
tx(ax, (395, 120), "$D$", fs=FS)
dynamo_px(ax, A, 136, 336, 375, 690, 58, 0, (430, 652), 220, 1.6, FS, zsh=0.15)
# увеличение транспортира
Z2, R2 = (828, 233), 220
nl, npch, nt = len(ax.lines), len(ax.patches), len(ax.texts)
Rz = 620
P135 = (Z2[0] - 45, Z2[1] - 55)
Cz = (P135[0] - Rz * math.cos(math.radians(135)), P135[1] + Rz * math.sin(math.radians(135)))
ax.add_patch(px.Circle(Z2, R2, fc="white", ec="none", zorder=7))
band = [(Cz[0] + Rz * math.cos(math.radians(t / 4)), Cz[1] - Rz * math.sin(math.radians(t / 4))) for t in range(400, 641)]
band += [(Cz[0] + (Rz - 26) * math.cos(math.radians(t / 4)), Cz[1] - (Rz - 26) * math.sin(math.radians(t / 4)))
         for t in range(640, 399, -1)]
px.poly(ax, band, fc=dv.BODY, ec=D, lw=2.0, z=8)
for t in range(100, 161):
    c, s = math.cos(math.radians(t)), -math.sin(math.radians(t))
    Lt = 60 if t % 10 == 0 else (42 if t % 5 == 0 else 26)
    r0 = Rz - 26
    line(ax, [(Cz[0] + r0 * c, Cz[1] + r0 * s), (Cz[0] + (r0 - Lt) * c, Cz[1] + (r0 - Lt) * s)], lw=1.8, z=8,
         cap="butt")
    rr = r0 - 95
    if t % 10 == 0 and math.dist((Cz[0] + rr * c, Cz[1] + rr * s), Z2) < R2 - 45:
        tx(ax, (Cz[0] + rr * c, Cz[1] + rr * s), str(t - 90), fs=FS, rotation=t - 90 - 90, z=8)
far = (Cz[0] + (Rz + 300) * math.cos(math.radians(135)), Cz[1] - (Rz + 300) * math.sin(math.radians(135)))
line(ax, [Cz, far], lw=4.0, z=9, cap="butt")
clip = px.Circle(Z2, R2, transform=ax.transData)
clip_new(ax, nl, npch + 1, nt, clip)
ax.add_patch(px.Circle(Z2, R2, fc="none", ec=D, lw=2.2, zorder=10))
st = (733, Z2[1] + math.sqrt(R2 ** 2 - (733 - Z2[0]) ** 2))
px.dot(ax, st, 6, z=10)
arrow(ax, st, (733, 545), lw=1.8, ms=16, z=10)
done(fig, "t26_lever_plate_demo")


def gdim(ax, x0, x1, y, label, at, color=GREY, fs=None, gap=None):
    """Размерная стрелка x0↔x1 на высоте y; подпись в разрыве (gap — полуширина разрыва) или над стрелкой."""
    if gap:
        xm = at[0]
        arrow(ax, (xm - gap, y), (x0, y), color=color, lw=1.8, ms=16, z=4)
        arrow(ax, (xm + gap, y), (x1, y), color=color, lw=1.8, ms=16, z=4)
    else:
        arrow(ax, (x0, y), (x1, y), color=color, lw=1.8, ms=16, z=4, style="<|-|>")
    tx(ax, at, label, fs=fs, color=color)


fig, ax = px.new((346, 0, 1279, 563))
FS = FONT + 7
A, Bx, y0 = (593, 213), 1213, 213
C, M, O = (797, y0), (901, y0), (1054, y0)
px.rect(ax, 593, 203, Bx - 593, 21, fc=dv.BODY, z=4)
# опора O
px.poly(ax, [O, (O[0] - 24, 273), (O[0] + 24, 273)], fc="white", z=3)
hatch(ax, 983, 1130, 273, step=18, L=14)
# сила F и её линия действия
D_ = (463, 104)
line(ax, [A, D_], lw=2.2, z=5)
arrow(ax, D_, (403, 44), lw=2.4, ms=20)
px.dot(ax, D_, 6)
line(ax, [D_, (383, 104)], lw=1.6)
px.angle(ax, D_, 42, 135, 180)
tx(ax, (360, 72), r"$\alpha$", fs=FS)
tx(ax, (460, 36), r"$\vec{F}$", fs=FS)
ua = (math.cos(math.radians(-45)), -math.sin(math.radians(-45)))     # вниз-вправо
tf = (O[0] - A[0]) * ua[0] + (O[1] - A[1]) * ua[1]
Ft = (A[0] + ua[0] * tf, A[1] + ua[1] * tf)
dash(ax, [A, (A[0] + ua[0] * (tf + 120), A[1] + ua[1] * (tf + 120))], color=BLUE, lw=1.8)
dash(ax, [O, Ft], color=BLUE, lw=1.6)
px.right_angle(ax, Ft, 45, 135, s=22, color=BLUE)
off = 150
Oo = (O[0] + ua[0] * off, O[1] + ua[1] * off)
Fo = (Ft[0] + ua[0] * off, Ft[1] + ua[1] * off)
dash(ax, [(O[0] + ua[0] * 20, O[1] + ua[1] * 20), (Oo[0] + ua[0] * 15, Oo[1] + ua[1] * 15)], color=BLUE, lw=1.4)
dash(ax, [(Ft[0] + ua[0] * 120, Ft[1] + ua[1] * 120), (Fo[0] + ua[0] * 15, Fo[1] + ua[1] * 15)], color=BLUE, lw=1.4)
arrow(ax, Oo, Fo, color=BLUE, lw=1.8, ms=16, style="<|-|>", z=4)
tx(ax, (1165, 433), r"$6x\,\sin\alpha$", fs=FS, color=BLUE)
px.angle(ax, A, 55, -45, 0, color=BLUE)
tx(ax, (692, 255), r"$\alpha$", fs=FS, color=BLUE)
# реакция опоры
Rt = (1137, 53)
dash(ax, [(O[0], 77), (Rt[0], 77), (Rt[0], 190)], color=GREY, lw=1.6)
arrow(ax, O, Rt, lw=2.4, ms=20, z=7)
arrow(ax, O, (O[0], 77), lw=2.4, ms=20, z=7)
arrow(ax, O, (Rt[0], O[1]), lw=2.4, ms=20, z=7)
tx(ax, (1165, 38), r"$\vec{R}$", fs=FS)
# груз
line(ax, [(C[0], 224), (C[0], 389)], lw=1.8, z=3)
px.rect(ax, 772, 389, 54, 72, fc=dv.BODY, z=5)
arrow(ax, (C[0], 224), (C[0], 322), color=BLUE, lw=2.4, ms=20, z=7)
arrow(ax, (C[0], 389), (C[0], 330), color=BLUE, lw=2.4, ms=20, z=7)
px.dot(ax, (C[0], 425), 6, z=8)
arrow(ax, (C[0], 425), (C[0], 556), lw=2.4, ms=20, z=7)
arrow(ax, M, (M[0], 387), lw=2.4, ms=20, z=7)
for p in (A, C, M, O):
    px.dot(ax, p, 7, z=8)
tx(ax, (757, 282), r"$\vec{T}_2$", fs=FS, color=BLUE)
tx(ax, (818, 340), r"$\vec{T}_1$", fs=FS, color=BLUE, ha="left")
tx(ax, (735, 424), "$m$", fs=FS)
tx(ax, (852, 540), r"$m\vec{g}$", fs=FS)
tx(ax, (957, 382), r"$M\vec{g}$", fs=FS)
tx(ax, (560, 248), "$A$", fs=FS)
tx(ax, (C[0] + 12, 165), "$C$", fs=FS)
tx(ax, (1248, 243), "$B$", fs=FS)
tx(ax, (1050, 318), "$O$", fs=FS)
gdim(ax, 593, 765, 167, "$2x$", (679, 165), gap=30, fs=FS)
gdim(ax, M[0], O[0], 175, "$2{,}5x$", (970, 138), fs=FS)
gdim(ax, C[0], O[0], 260, "$4x$", (935, 260), gap=30, fs=FS)
gdim(ax, O[0], Bx, 260, "$x$", (1168, 260), gap=16, fs=FS)
done(fig, "t26_lever_plate_demo_s0")


# ───────────── два груза M на нити через блок, на правом — перегрузок m ─────────────

def atwood(ax, ceil, Pc, R, lw_rope=2.0):
    hatch(ax, ceil[0], ceil[1], ceil[2], below=False, step=22, L=18)
    line(ax, [(Pc[0], ceil[2]), Pc], lw=2.0, cap="butt")
    ball(ax, Pc, R, fc="white", z=3)
    px.dot(ax, Pc, 6, z=4)


fig, ax = px.new((682, 5, 1004, 611))
FS = FONT + 12
atwood(ax, (698, 931, 33), (826, 191), 80)
line(ax, [(746, 191), (746, 456)], lw=2.0, cap="butt")
line(ax, [(906, 191), (906, 472)], lw=2.0, cap="butt")
px.rect(ax, 683, 456, 123, 83, fc=px.FILLC, z=5)
px.rect(ax, 878, 472, 61, 52, fc=dv.BODY, z=5)
px.rect(ax, 848, 524, 122, 85, fc=px.FILLC, z=5)
tx(ax, (744, 497), "$M$", fs=FS)
tx(ax, (909, 566), "$M$", fs=FS)
tx(ax, (976, 498), "$m$", fs=FS, ha="left")
done(fig, "t26_load_on_block")


fig, ax = px.new((101, 5, 1618, 749), k=1.4)
FS = FONT + 8
atwood(ax, (326, 590, 15), (459, 191), 82)
line(ax, [(377, 191), (377, 455)], lw=2.0, cap="butt")
line(ax, [(541, 191), (541, 527)], lw=2.0, cap="butt")
px.rect(ax, 317, 455, 124, 85, fc=px.FILLC, z=5)
px.rect(ax, 512, 469, 60, 58, fc=dv.BODY, z=5)
px.rect(ax, 479, 527, 124, 82, fc=px.FILLC, z=5)
arrow(ax, (377, 497), (377, 313), lw=2.4, ms=20, z=7)
arrow(ax, (377, 497), (377, 676), lw=2.4, ms=20, z=7)
px.dot(ax, (377, 497), 7, z=8)
tx(ax, (326, 382), r"$\vec{T}_1$", fs=FS)
tx(ax, (305, 588), r"$M\vec{g}$", fs=FS)
arrow(ax, (235, 545), (235, 431), color=BLUE, lw=2.2, ms=20)
tx(ax, (185, 495), r"$\vec{a}_1$", fs=FS, color=BLUE)
arrow(ax, (541, 527), (541, 373), lw=2.4, ms=20, z=7)
arrow(ax, (541, 568), (541, 742), lw=2.4, ms=20, z=7)
px.dot(ax, (541, 527), 7, z=8)
px.dot(ax, (541, 568), 7, z=8)
tx(ax, (600, 418), r"$\vec{T}_2$", fs=FS)
tx(ax, (715, 692), r"$(M+m)\vec{g}$", fs=FS)
arrow(ax, (668, 515), (668, 627), color=BLUE, lw=2.2, ms=20)
tx(ax, (717, 567), r"$\vec{a}_2$", fs=FS, color=BLUE)
for x in (108, 1126):
    arrow(ax, (x, 635), (x, 109), color=GREY, lw=1.8, ms=20)
    tx(ax, (x + 42, 125), "$y$", fs=FS, color=GREY)
# силы на верхний груз m (синие) и на нижний M (тёмные): грузы чуть разнесены, у каждой силы своя линия
px.rect(ax, 1273, 330, 56, 54, fc=dv.BODY, z=5)
px.rect(ax, 1240, 430, 122, 82, fc=px.FILLC, z=5)
cm_, cM_ = (1301, 357), (1301, 471)
arrow(ax, cm_, (1301, 245), color=BLUE, lw=2.4, ms=20, z=7)        # N на m
arrow(ax, cm_, (1301, 418), color=BLUE, lw=2.4, ms=20, z=7)        # mg на m
px.dot(ax, cm_, 7, color=BLUE, z=8)
arrow(ax, (1345, 430), (1345, 255), lw=2.4, ms=20, z=6)            # T2 на M
arrow(ax, (1262, 430), (1262, 570), lw=2.4, ms=20, z=6)            # F — давление m на M
arrow(ax, cM_, (1301, 651), lw=2.4, ms=20, z=6)                    # Mg
px.dot(ax, cM_, 7, z=8)
px.dot(ax, (1345, 430), 6, z=8)
px.dot(ax, (1262, 430), 6, z=8)
tx(ax, (1372, 268), r"$\vec{T}_2$", fs=FS, ha="left")
tx(ax, (1286, 262), r"$\vec{N}$", fs=FS, color=BLUE, ha="right")
tx(ax, (1262, 380), r"$m\vec{g}$", fs=FS, color=BLUE, ha="right")
tx(ax, (1250, 598), r"$\vec{F}$", fs=FS, ha="right")
tx(ax, (1322, 640), r"$M\vec{g}$", fs=FS, ha="left")
arrow(ax, (1539, 400), (1539, 518), color=BLUE, lw=2.2, ms=20)
tx(ax, (1590, 468), r"$\vec{a}_2$", fs=FS, color=BLUE)
done(fig, "t26_load_on_block_s0")


# ───────────── пластилиновые шарики: встреча в воздухе, импульсы ─────────────

fig, ax = px.new((78, 7, 1609, 679), k=1.3)
FS = FONT + 8
hatch(ax, 96, 1605, 636, step=26, L=22, color=GREY)
B1, Mp, B2 = (175, 621), (469, 382), (469, 73)
xs = [175 + (469 - 175) * i / 40 for i in range(41)]
dash(ax, [(x, 622 - 1.33 * (x - 175) + 0.001747 * (x - 175) ** 2) for x in xs], color=BLUE, lw=2.0)
dash(ax, [(B2[0], B2[1] + 16), (Mp[0], Mp[1] - 22)], color=BLUE, lw=2.0)
dash(ax, [(Mp[0], Mp[1] + 22), (Mp[0], 636)], color=GREY, lw=1.6)
ball(ax, B1, 15, z=6)
ball(ax, B2, 15, z=6)
ball(ax, Mp, 22, z=6)
arrow(ax, B1, (260, 509), lw=2.4, ms=20, z=7)
px.angle(ax, B1, 55, 0, 53)
tx(ax, (262, 594), r"$\alpha$", fs=FS)
tx(ax, (220, 470), r"$\vec{v}_0$", fs=FS)
tx(ax, (110, 616), "$m$", fs=FS)
tx(ax, (469, 25), "$m$", fs=FS)
tx(ax, (318, 424), "$t_1$", fs=FS, color=BLUE)
tx(ax, (436, 236), "$t_1$", fs=FS, color=BLUE)
px.dim(ax, (414, Mp[1]), (414, 636))
tx(ax, (388, 525), "$h$", fs=FS)
P1, P2 = (633, 295), (469, 476)
S_ = (P1[0], P2[1] - (Mp[1] - P1[1]))
dash(ax, [P1, S_], color=D, lw=1.4)
dash(ax, [P2, S_], color=D, lw=1.4)
arrow(ax, (Mp[0] + 20, Mp[1] - 11), P1, lw=2.4, ms=20, z=7)
arrow(ax, (Mp[0], Mp[1] + 22), P2, lw=2.4, ms=20, z=7)
arrow(ax, (Mp[0] + 22, Mp[1] + 1), S_, lw=2.4, ms=20, z=7)
b1 = math.degrees(math.atan2(Mp[1] - P1[1], P1[0] - Mp[0]))
b2 = math.degrees(math.atan2(Mp[1] - S_[1], S_[0] - Mp[0]))
px.angle(ax, Mp, 115, b2, b1)
tx(ax, (600, 352), r"$\beta$", fs=FS - 2)
tx(ax, (590, 247), r"$m\vec{v}_1$", fs=FS)
tx(ax, (728, 380), r"$2m\vec{u}$", fs=FS)
tx(ax, (545, 500), r"$m\vec{v}_2$", fs=FS)
arrow(ax, (178, 118), (178, 264), lw=2.4, ms=20)
tx(ax, (140, 175), r"$\vec{g}$", fs=FS)
arrow(ax, (984, 300), (984, 20), color=GREY, lw=2.0, ms=22)
arrow(ax, (984, 300), (1600, 300), color=GREY, lw=2.0, ms=22)
tx(ax, (940, 35), "$y$", fs=FS + 4, color=GREY)
tx(ax, (1570, 340), "$x$", fs=FS + 4, color=GREY)
done(fig, "t26_plasticine_balls_s0")


# ───────────── стержень на шарнире, горизонтальная сила F в точке B ─────────────

def brace(ax, p0, p1, depth, color=GREY, lw=1.8, z=3):
    """Фигурная скобка от p0 до p1; остриё смещено на depth по левой нормали к направлению p0→p1 (на экране)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = uy, -ux
    if depth < 0:
        nx, ny, depth = -nx, -ny, -depth
    q = depth / 2
    loc = []
    for a in range(0, 91, 10):                          # конец скобки → плечо
        t = math.radians(a)
        loc.append((q - q * math.cos(t), q * math.sin(t)))
    for a in range(0, 91, 10):                          # плечо → остриё
        t = math.radians(a)
        loc.append((L / 2 - q + q * math.sin(t), 2 * q - q * math.cos(t)))
    loc += [(L - x, y) for x, y in reversed(loc)]
    pts = [(p0[0] + ux * a + nx * b, p0[1] + uy * a + ny * b) for a, b in loc]
    line(ax, pts, color=color, lw=lw, z=z)
    return (p0[0] + ux * L / 2 + nx * depth, p0[1] + uy * L / 2 + ny * depth)


def hinge_top(ax, A, r=13):
    ax.add_patch(px.Arc(A, 2 * r, 2 * r, theta1=180, theta2=360, color=D, lw=2.0, zorder=6))


def rod_px(ax, A, B, w, fc=None, round_a=False):
    """Стержень A–B ширины w; round_a — конец A скруглён (полукруг с центром A, как ось шарнира)."""
    if not round_a:
        ang = math.degrees(math.atan2(A[1] - B[1], B[0] - A[0]))
        L = math.dist(A, B)
        px.rrect(ax, ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), L, w, ang, z=4, fc=fc or px.FILLC)
        return
    L = math.dist(A, B)
    u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    n = (-u[1], u[0])
    h = w / 2
    pts = [(B[0] + n[0] * h, B[1] + n[1] * h), (B[0] - n[0] * h, B[1] - n[1] * h)]
    for i in range(0, 37):
        t = math.radians(5 * i)                  # от -n через -u к +n
        d = (-n[0] * math.cos(t) - u[0] * math.sin(t), -n[1] * math.cos(t) - u[1] * math.sin(t))
        pts.append((A[0] + d[0] * h, A[1] + d[1] * h))
    px.poly(ax, pts, fc=fc or px.FILLC, z=4)


def edge_deg(r, w):
    """Угол (в градусах), на который половина ширины стержня w видна с радиуса r — чтобы дуга угла кончалась у кромки."""
    return math.degrees(math.asin(w / 2 / r))


fig, ax = px.new((556, 17, 1129, 571))
FS = FONT + 10
A, B = (712, 58), (990, 533)
ceil_persp(ax, 557, 832, 33, slant=24)
hatch(ax, 557 + 28, 832, 33, below=False, step=22, L=18, color=SUP, lw=0.01)
line(ax, [A, (A[0], 539)], lw=1.6, z=2)
rod_px(ax, A, B, 20, round_a=True)
hinge_top(ax, A, r=22)
px.dot(ax, A, 7, z=7)
px.dot(ax, B, 7, z=7)
aR = math.degrees(math.atan2(A[1] - B[1], B[0] - A[0]))
px.angle(ax, A, 95, -90, aR - edge_deg(95, 20))
tx(ax, (743, 192), r"$\alpha$", fs=FS)
tx(ax, (902, 278), "$m$", fs=FS)
tx(ax, (676, 90), "$A$", fs=FS)
tx(ax, (950, 550), "$B$", fs=FS)
arrow(ax, B, (1127, B[1]), lw=2.6, ms=22)
tx(ax, (1058, 495), r"$\vec{F}$", fs=FS)
done(fig, "t26_rod_hinge_force")


fig, ax = px.new((367, 19, 1245, 843))
FS = FONT + 8
A, B = (747, 264), (1021, 743)
Mc = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
hatch(ax, 590, 897, 243, below=False, step=22, L=18)
line(ax, [A, (A[0], 747)], lw=1.6, z=2)
dash(ax, [A, (1150, A[1])], color=GREY, lw=1.6)
dash(ax, [(A[0], B[1]), B], color=GREY, lw=1.6)
dash(ax, [(Mc[0], 127), (Mc[0], 830)], color=GREY, lw=1.6)
dash(ax, [(A[0], 127), (A[0], A[1] - 26)], color=GREY, lw=1.6)
rod_px(ax, A, B, 24, round_a=True)
hinge_top(ax, A, r=20)
px.dot(ax, A, 7, z=8)
px.dot(ax, B, 7, z=8)
# угол α у A и у B
aR = math.degrees(math.atan2(A[1] - B[1], B[0] - A[0]))
px.angle(ax, A, 115, -90, aR - edge_deg(115, 24), color=D)
tx(ax, (770, 400), r"$\alpha$", fs=FS)
dash(ax, [B, (B[0], B[1] - 150)], color=GREY, lw=1.6)
px.angle(ax, B, 120, 90, aR + 180 - edge_deg(120, 24), color=D)
tx(ax, (990, 590), r"$\alpha$", fs=FS)
# размер l вдоль стержня
u = ((B[0] - A[0]) / math.dist(A, B), (B[1] - A[1]) / math.dist(A, B))
n = (-u[1], u[0])
dl_ = 150
A2, B2 = (A[0] + n[0] * dl_, A[1] + n[1] * dl_), (B[0] + n[0] * dl_, B[1] + n[1] * dl_)
line(ax, [(A[0] + n[0] * 30, A[1] + n[1] * 30), (A2[0] + n[0] * 12, A2[1] + n[1] * 12)], color=GREY, lw=1.4)
line(ax, [(B[0] + n[0] * 30, B[1] + n[1] * 30), (B2[0] + n[0] * 12, B2[1] + n[1] * 12)], color=GREY, lw=1.4)
arrow(ax, A2, B2, color=GREY, lw=1.8, ms=16, style="<|-|>", z=3)
tx(ax, (700, 560), "$l$", fs=FS, color=GREY)
# скобки
brace(ax, (1043, 272), (1043, 738), 26)
tx(ax, (1150, 507), r"$l\,\cos\alpha$", fs=FS, color=GREY)
brace(ax, (A[0] + 4, 127), (Mc[0] - 4, 127), 22)
tx(ax, (843, 70), r"$\frac{l}{2}\,\sin\alpha$", fs=FS, color=GREY)
# силы
Nt = (672, 93)
dash(ax, [Nt, (A[0], Nt[1])], color=GREY, lw=1.4)
dash(ax, [Nt, (Nt[0], A[1])], color=GREY, lw=1.4)
for e_ in (Nt, (A[0], Nt[1])):                     # N и Ny проходят сквозь потолок — с белой каймой, без каши из штрихов
    line(ax, [A, e_], color="white", lw=7, z=3)
    arrow(ax, A, e_, lw=2.4, ms=20, z=5)
arrow(ax, A, (Nt[0], A[1]), lw=2.4, ms=20, z=7)
tx(ax, (628, 140), r"$\vec{N}$", fs=FS)
tx(ax, (800, 175), "$N_y$", fs=FS)
tx(ax, (628, 292), "$N_x$", fs=FS)
tx(ax, (713, 310), "$A$", fs=FS)
arrow(ax, Mc, (Mc[0], 650), lw=2.4, ms=20, z=7)
px.dot(ax, Mc, 7, z=8)
tx(ax, (815, 575), r"$m\vec{g}$", fs=FS)
tx(ax, (935, 470), "$m$", fs=FS)
arrow(ax, B, (1160, B[1]), lw=2.4, ms=20, z=7)
tx(ax, (1092, 700), r"$\vec{F}$", fs=FS)
tx(ax, (1052, 778), "$B$", fs=FS)
arrow(ax, (410, 707), (410, 547), color=GREY, lw=1.8, ms=18)
arrow(ax, (410, 707), (583, 707), color=GREY, lw=1.8, ms=18)
tx(ax, (382, 567), "$y$", fs=FS, color=GREY)
tx(ax, (562, 738), "$x$", fs=FS, color=GREY)
tx(ax, (388, 735), "$0$", fs=FS, color=GREY)
done(fig, "t26_rod_hinge_force_s0")


# ───────────── стержень на шарнире в кастрюле с водой ─────────────

ROD_W = "#a3b1c2"


def pot(ax, x0, x1, y_top, y_bot, wl, r=28, lw=13):
    """Кастрюля: толстые серые стенки со скруглённым дном (по осевой линии стенки), вода до уровня wl."""
    pts = [(x0, y_top)]
    for a in range(180, 271, 6):
        t = math.radians(a)
        pts.append((x0 + r + r * math.cos(t), y_bot - r - r * math.sin(t)))
    for a in range(270, 361, 6):
        t = math.radians(a)
        pts.append((x1 - r + r * math.cos(t), y_bot - r - r * math.sin(t)))
    pts.append((x1, y_top))
    inner = [(x + (lw / 2 if x < (x0 + x1) / 2 else -lw / 2), min(y, y_bot - lw / 2)) for x, y in pts[1:-1]]
    water = [(x0 + lw / 2, wl)] + [p for p in inner] + [(x1 - lw / 2, wl)]
    px.poly(ax, water, fc=px.FILLC, ec="none", z=1)
    line(ax, [(x0 + lw / 2, wl), (x1 - lw / 2, wl)], color=BLUE, lw=1.4, z=1)
    line(ax, pts, color=WALL, lw=lw, z=2, cap="butt")


fig, ax = px.new((464, 15, 1223, 530))
FS = FONT + 10
A, B = (730, 462), (995, 38)
wl = A[1] - 0.36 * (A[1] - B[1])
hatch(ax, 465, 1220, 495, step=26, L=22)
pot(ax, 605, 1105, 15, 488, wl)
rod_px(ax, A, B, 18, fc=ROD_W, round_a=True)
px.dot(ax, A, 7, z=8)
tx(ax, (690, 437), "$A$", fs=FS)
tx(ax, (1040, 85), "$B$", fs=FS)
done(fig, "t26_rod_in_water")


fig, ax = px.new((201, 14, 1209, 626))
FS = FONT + 9
A, B = (717, 464), (990, 24)
wl = A[1] - 0.36 * (A[1] - B[1])
hatch(ax, 450, 1217, 496, step=26, L=22)
pot(ax, 600, 1100, 14, 489, wl)
dash(ax, [(A[0], 14), A], color=D, lw=1.6, z=3)
rod_px(ax, A, B, 20, fc=ROD_W, round_a=True)
Lr = math.dist(A, B)
u = ((B[0] - A[0]) / Lr, (B[1] - A[1]) / Lr)
pA = (A[0] + u[0] * Lr * 0.18, A[1] + u[1] * Lr * 0.18)
pm = (A[0] + u[0] * Lr * 0.5, A[1] + u[1] * Lr * 0.5)
aR = math.degrees(math.atan2(-u[1], u[0]))
px.angle(ax, A, 185, aR + edge_deg(185, 20), 90)
tx(ax, (800, 250), r"$\alpha$", fs=FS)
arrow(ax, A, (A[0], 287), lw=2.4, ms=20, z=7)
arrow(ax, A, (A[0], 620), lw=2.4, ms=20, z=7)
arrow(ax, pA, (pA[0], 120), lw=2.4, ms=20, z=7)
arrow(ax, pm, (pm[0], 410), lw=2.4, ms=20, z=7)
for p in (A, pA, pm):
    px.dot(ax, p, 7, z=8)
tx(ax, (678, 340), r"$\vec{F}$", fs=FS)
tx(ax, (757, 585), r"$\vec{N}$", fs=FS)
tx(ax, (pA[0] + 50, 135), r"$\vec{F}_A$", fs=FS)
tx(ax, (pm[0] + 60, 380), r"$m\vec{g}$", fs=FS)
tx(ax, (678, 445), "$A$", fs=FS)
tx(ax, (1025, 92), "$B$", fs=FS)
arrow(ax, (257, 267), (257, 107), color=GREY, lw=1.8, ms=18)
arrow(ax, (257, 267), (423, 267), color=GREY, lw=1.8, ms=18)
tx(ax, (220, 130), "$y$", fs=FS, color=GREY)
tx(ax, (405, 305), "$x$", fs=FS, color=GREY)
tx(ax, (222, 296), "$O$", fs=FS, color=GREY)
done(fig, "t26_rod_in_water_s0")


# ───────────── невесомый стержень AB с грузиками, нить через блок к грузу M ─────────────

def ceil_px(ax, x0, x1, y):
    ceil_persp(ax, x0, x1, y, slant=22)
    hatch(ax, x0 + 26, x1, y, below=False, step=22, L=18, color=SUP, lw=0.01, hlw=1.8)  # штрихи не пересекают скос


fig, ax = px.new((431, 13, 1301, 616))
FS = FONT + 10
A, B = (510, 129), (805, 456)
C = (A[0] + 0.37 * (B[0] - A[0]), A[1] + 0.37 * (B[1] - A[1]))
Pc, pr = (1120, 119), 47
ceil_px(ax, 432, 589, 125)
ceil_px(ax, 1045, 1189, 23)
line(ax, [(Pc[0], 23), Pc], lw=2.0, cap="butt")
dash(ax, [A, (A[0], 569)], color=GREY, lw=1.6)
line(ax, [A, B], lw=3.0, z=4)
Tp = min([tangent_pt(B, Pc, pr, upper=True), tangent_pt(B, Pc, pr, upper=False)], key=lambda p: p[0])
line(ax, [B, Tp], lw=2.0, z=3)
a_t = math.degrees(math.atan2(Tp[1] - Pc[1], Tp[0] - Pc[0]))
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=a_t, theta2=360, color=D, lw=2.0, zorder=4))
ball(ax, Pc, pr, fc="white", z=3)
px.dot(ax, Pc, 6, z=5)
line(ax, [(Pc[0] + pr, Pc[1]), (Pc[0] + pr, 560)], lw=2.0, cap="butt")
px.rect(ax, 1111, 560, 109, 55, fc=px.FILLC, z=5)
tx(ax, (1268, 581), "$M$", fs=FS)
dash(ax, [Tp, (Tp[0], 547)], color=GREY, lw=1.6)
a_B = math.degrees(math.atan2(Tp[1] - B[1], B[0] - Tp[0]))     # направление от точки касания на B
for rr in (52, 62):                                              # двойная дуга β, как в оригинале
    px.angle(ax, Tp, rr, a_B, -90)
tx(ax, (1030, 228), r"$\beta$", fs=FS)
aR = math.degrees(math.atan2(A[1] - B[1], B[0] - A[0]))
px.angle(ax, A, 58, -90, aR)
tx(ax, (544, 220), r"$\alpha$", fs=FS)
for p in (A, C, B):
    px.dot(ax, p, 8, z=6)
tx(ax, (466, 180), "$A$", fs=FS)
tx(ax, (C[0] - 40, C[1] + 30), "$C$", fs=FS)
tx(ax, (772, 497), "$B$", fs=FS)
done(fig, "t26_rod_two_weights")


fig, ax = px.new((383, 11, 1310, 815))
FS = FONT + 9
A, B = (509, 207), (806, 531)
C = (A[0] + 0.37 * (B[0] - A[0]), A[1] + 0.37 * (B[1] - A[1]))
Pc, pr = (1120, 193), 47
ceil_px(ax, 434, 584, 190)
ceil_px(ax, 1041, 1206, 107)
line(ax, [(Pc[0], 107), Pc], lw=2.0, cap="butt")
# оси
arrow(ax, (A[0], 815), (A[0], 21), color=GREY, lw=1.8, ms=18, z=1)
arrow(ax, (413, B[1]), (1306, B[1]), color=GREY, lw=1.8, ms=18, z=1)
tx(ax, (475, 33), "$y$", fs=FS, color=GREY)
tx(ax, (1290, 565), "$x$", fs=FS, color=GREY)
tx(ax, (477, 565), "$O$", fs=FS, color=GREY)
line(ax, [A, B], lw=3.0, z=4)
Tp = min([tangent_pt(B, Pc, pr, upper=True), tangent_pt(B, Pc, pr, upper=False)], key=lambda p: p[0])
line(ax, [B, Tp], lw=2.0, z=3)
a_t = math.degrees(math.atan2(Tp[1] - Pc[1], Tp[0] - Pc[0]))
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=a_t, theta2=360, color=D, lw=2.0, zorder=4))
ball(ax, Pc, pr, fc="white", z=3)
px.dot(ax, Pc, 6, z=5)
dash(ax, [Tp, (Tp[0], 779)], color=GREY, lw=1.6)
a_B = math.degrees(math.atan2(Tp[1] - B[1], B[0] - Tp[0]))
for rr in (52, 62):
    px.angle(ax, Tp, rr, a_B, -90)
tx(ax, (1036, 295), r"$\beta$", fs=FS)
# груз M
X = Pc[0] + pr
line(ax, [(X, Pc[1]), (X, 636)], lw=2.0, cap="butt")
px.rect(ax, 1110, 636, 112, 53, fc=px.FILLC, z=5)
arrow(ax, (X, 662), (X, 493), lw=2.4, ms=20, z=7)
arrow(ax, (X, 662), (X, 812), lw=2.4, ms=20, z=7)
px.dot(ax, (X, 662), 7, z=8)
tx(ax, (1215, 568), r"$\vec{T}_1$", fs=FS)
tx(ax, (1228, 730), r"$M\vec{g}$", fs=FS)
# точка D на нити, пунктир A–D (плечо силы натяжения)
uBD = ((Tp[0] - B[0]) / math.dist(B, Tp), (Tp[1] - B[1]) / math.dist(B, Tp))
tD = (A[0] - B[0]) * uBD[0] + (A[1] - B[1]) * uBD[1]
Dp = (B[0] + uBD[0] * tD, B[1] + uBD[1] * tD)
dash(ax, [A, Dp], color=GREY, lw=1.6)
px.right_angle(ax, Dp, math.degrees(math.atan2(-(A[1] - Dp[1]), A[0] - Dp[0])), math.degrees(math.atan2(-uBD[1], uBD[0])), s=14, color=GREY)
arrow(ax, Dp, (Dp[0] + uBD[0] * 100, Dp[1] + uBD[1] * 100), lw=2.4, ms=20, z=7)
tx(ax, (Dp[0] + 100, Dp[1] - 70), r"$\vec{T}_2$", fs=FS)
tx(ax, (Dp[0] - 18, Dp[1] - 42), "$D$", fs=FS)
# сила F вдоль продолжения BA
uAB = ((A[0] - B[0]) / math.dist(A, B), (A[1] - B[1]) / math.dist(A, B))
line(ax, [A, (A[0] + uAB[0] * 120, A[1] + uAB[1] * 120)], color="white", lw=7, z=3)   # сквозь потолок — без штрихов под стрелкой
arrow(ax, A, (A[0] + uAB[0] * 140, A[1] + uAB[1] * 140), lw=2.4, ms=20, z=7)
tx(ax, (408, 72), r"$\vec{F}$", fs=FS)
# углы
aR = math.degrees(math.atan2(A[1] - B[1], B[0] - A[0]))
px.angle(ax, A, 70, -90, aR)
tx(ax, (538, 292), r"$\alpha$", fs=FS)
aBA = math.degrees(math.atan2(B[1] - A[1], A[0] - B[0]))
for rr in (40, 48, 56):
    px.angle(ax, B, rr, a_B + 180, aBA)
tx(ax, (786, 428), r"$\varphi$", fs=FS)
px.angle(ax, B, 80, 0, a_B + 180, lw=1.4)
tx(ax, (940, 480), r"$\left(\frac{\pi}{2}-\beta\right)$", fs=FS - 2)
# грузы и силы тяжести
arrow(ax, C, (C[0], C[1] + 120), lw=2.4, ms=20, z=7)
arrow(ax, B, (B[0], 650), lw=2.4, ms=20, z=7)
for p in (A, C, B, Dp):
    px.dot(ax, p, 8, z=8)
tx(ax, (463, 257), "$A$", fs=FS)
tx(ax, (C[0] - 40, C[1] + 42), "$C$", fs=FS)
tx(ax, (C[0] + 6, C[1] + 166), r"$m_1\vec{g}$", fs=FS)
tx(ax, (770, 571), "$B$", fs=FS)
tx(ax, (877, 590), r"$m_2\vec{g}$", fs=FS)
done(fig, "t26_rod_two_weights_s0")


# ───────────── снаряд разрывается на два осколка: импульсы вдоль оси x ─────────────

SHELL = "#475569"


def local_poly(c, ang, pts):
    """Многоугольник pts (x вдоль направления ang, y — вверх от оси) вокруг точки c."""
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    vx, vy = -math.sin(a), -math.cos(a)                 # «вверх» относительно оси
    return [(c[0] + x * ux + y * vx, c[1] + x * uy + y * vy) for x, y in pts]


def blast(ax, c, R=62, r=26, n=9, rot=0):
    pts = []
    for k in range(2 * n):
        rr = R if k % 2 == 0 else r
        a = math.radians(rot + 180 * k / n)
        pts.append((c[0] + rr * math.cos(a) * 0.62, c[1] + rr * math.sin(a)))
    px.poly(ax, pts, fc="#fbbf24", ec=dv.RED, lw=1.6, z=6)
    for dx, dy, rr in ((-8, -6, 15), (8, -2, 14), (0, 10, 15), (-10, 12, 11)):
        ax.add_patch(px.Circle((c[0] + dx, c[1] + dy), rr, fc="#d1d5db", ec="none", zorder=7))


def shell_pieces(name):
    fig, ax = px.new((375, 63, 1312, 582))
    FS = FONT + 10
    ang = 23
    P0 = (610, 352)
    u = (math.cos(math.radians(ang)), -math.sin(math.radians(ang)))
    P = lambda t: (P0[0] + u[0] * t, P0[1] + u[1] * t)  # noqa: E731
    import numpy as np
    xs, ys = [378, 756, 1311], [582, 300, 100]
    cf = np.polyfit(xs, ys, 2)
    tr = [(x, float(np.polyval(cf, x))) for x in np.linspace(378, 1311, 60)]
    dash(ax, tr, color=GREY, lw=2.2, on=8, off=6)
    arrow(ax, P0, P(708), lw=2.0, ms=20, z=3)
    tx(ax, (1282, 84), "$x$", fs=FS)
    px.poly(ax, local_poly(P(203), ang, [(-42, -20), (36, -20), (42, -14), (42, 14), (36, 20), (-42, 20)]),
            fc=SHELL, z=5)
    px.poly(ax, local_poly(P(347), ang, [(-62, -20), (14, -20), (78, -4), (78, 4), (14, 20), (-62, 20)]),
            fc=SHELL, z=5)
    px.poly(ax, local_poly(P(532), ang, [(-32, -22), (34, -3), (34, 3), (-32, 22), (-24, 0)]), fc=SHELL, z=5)
    blast(ax, (P(347)[0] - 20, P(347)[1] + 6), rot=90)
    # импульсы — параллельно оси, сдвинуты с неё, чтобы не лежать на оси, осколках и траектории
    up = (u[1], -u[0])                                   # нормаль «вверх» к оси
    Q = lambda t, o: (P(t)[0] + up[0] * o, P(t)[1] + up[1] * o)  # noqa: E731
    arrow(ax, Q(420, -40), Q(540, -40), color=BLUE, lw=2.6, ms=22, z=8)
    arrow(ax, Q(580, 40), Q(690, 40), color=BLUE, lw=2.6, ms=22, z=8)
    arrow(ax, Q(165, 40), Q(75, 40), color=BLUE, lw=2.6, ms=22, z=8)
    tx(ax, Q(470, -92), r"$2m\vec{v}_0$", fs=FS, color=BLUE)
    tx(ax, Q(625, 92), r"$m\vec{v}_1$", fs=FS, color=BLUE)
    tx(ax, Q(110, 92), r"$m\vec{v}_2$", fs=FS, color=BLUE)
    done(fig, name)


shell_pieces("t26_shell_mass_s0")
shell_pieces("t26_shell_v1_s0")


# ───────────── разрыв в верхней точке траектории ─────────────

fig, ax = px.new((305, 4, 1385, 462))
FS = FONT + 9
O = (344, 393)
arrow(ax, O, (344, 7), color=GREY, lw=2.0, ms=20, z=2)
arrow(ax, O, (1397, 393), color=GREY, lw=2.0, ms=20, z=2)
tx(ax, (318, 22), "$y$", fs=FS, color=GREY)
tx(ax, (1370, 428), "$x$", fs=FS, color=GREY)
V = (740, 157)
for x_end, a in ((383, 236 / (740 - 383) ** 2), (1290, 236 / 550 ** 2), (511, 236 / 229 ** 2)):
    xs_ = [V[0] + (x_end - V[0]) * i / 40 for i in range(41)]
    dash(ax, [(x, V[1] + a * (x - V[0]) ** 2) for x in xs_], color=GREY, lw=1.8, on=8, off=6)
px.poly(ax, local_poly((383, 357), 52, [(-34, -26), (14, -26), (40, 0), (14, 26), (-34, 26)]), fc=SHELL, z=5)
arrow(ax, (426, 326), (470, 271), lw=2.4, ms=20, z=6)
px.angle(ax, O, 107, 0, 52)
tx(ax, (472, 345), r"$\alpha$", fs=FS)
tx(ax, (433, 262), r"$\vec{v}_0$", fs=FS)
px.rect(ax, 723, 139, 36, 37, fc=SHELL, z=5)
px.poly(ax, [(776, 139), (803, 139), (826, 157), (803, 176), (776, 176)], fc=SHELL, z=5)
arrow(ax, (723, 157), (672, 157), lw=2.4, ms=20, z=6)
arrow(ax, (826, 157), (892, 157), lw=2.4, ms=20, z=6)
tx(ax, (690, 127), r"$\vec{v}_2$", fs=FS)
tx(ax, (876, 127), r"$\vec{v}_1$", fs=FS)
px.dim(ax, (741, 178), (741, 393))
tx(ax, (765, 286), "$h$", fs=FS)
px.dim(ax, (511, 412), (741, 412))
tx(ax, (628, 440), "$S_2$", fs=FS)
done(fig, "t26_shell_top_explosion_s0")


# ───────────── груз на пружине, подвешенной к потолку ─────────────

fig, ax = px.new((748, 17, 993, 373))
hatch(ax, 748, 969, 43, below=False, step=24, L=20, color=SUP)
px.spring(ax, (864, 43), (864, 282), coils=6, amp=21, lead=22, lw=2.4)
px.rect(ax, 818, 282, 89, 89, fc=px.FILLC, z=4)
done(fig, "t26_spring_fragment")


fig, ax = px.new((1072, 99, 4447, 1665), k=2.8)
FS = FONT + 10
hatch(ax, 1238, 3196, 184, below=False, step=70, L=56, lw=2.4, hlw=1.8)
arrow(ax, (1238, 184), (1238, 1665), color=GREY, lw=2.0, ms=22, z=2)
tx(ax, (1150, 1590), "$y$", fs=FS, color=GREY)
for y, lab in ((405, "$0$"), (655, None), (905, r"$y'$"), (1151, "$y_0$")):
    dash(ax, [(1238, y), (3112, y)], color=GREY, lw=1.8, on=6, off=5)
    if lab:
        tx(ax, (1150, y), lab, fs=FS, color=GREY)
for x, ybot, coils, (bx0, bx1, by1), lab, at in (
        (1583, 1151, 16, (1467, 1696, 1338), "$M+m$", (1571, 1450)),
        (2217, 901, 13, (2112, 2333, 1093), "$M$", (2215, 1213)),
        (2875, 651, 10, (2767, 2992, 842), None, None)):
    px.spring(ax, (x, 184), (x, ybot), coils=coils, amp=42, lead=40, lw=1.8)
    px.rect(ax, bx0, ybot, bx1 - bx0, by1 - ybot, fc=px.FILLC, z=4)
    if lab:
        tx(ax, at, lab, fs=FS)
tx(ax, (3215, 572), "$v = 0$", fs=FS)
px.dim(ax, (1792, 655), (1792, 1151))
tx(ax, (1890, 822), "$h$", fs=FS)
for i, s in enumerate(("положение", "недеформированной", "пружины")):
    tx(ax, (3330, 122 + 140 * i), s, fs=FS - 3, ha="left")
arrow(ax, (3300, 330), (3140, 400), lw=1.8, ms=18)
done(fig, "t26_spring_fragment_s0")


# ───────────── два бруска с пружиной на наклонной плоскости, нить через блок ─────────────

def incl2(ax, A, T, floor, Pc, pr, t1, t2, w, h, hang, post_bottom):
    """Клин A (низ) — T (верх, x = T[0]), бруски на расстояниях t1, t2 вдоль склона, груз hang = (y0, y1, w)."""
    Pc = (T[0], Pc[1])                         # блок на верхнем углу клина, как в оригинале (без отдельной стойки)
    hatch(ax, floor[0], floor[1], A[1], step=24, L=20, color=GREY)
    px.poly(ax, [A, T, (T[0], A[1])], fc=px.FILLC, ec=D, lw=2.2, z=1)
    L = math.dist(A, T)
    u = ((T[0] - A[0]) / L, (T[1] - A[1]) / L)
    nv = (u[1], -u[0])
    ang = math.degrees(math.atan2(A[1] - T[1], T[0] - A[0]))
    cs = []
    for t in (t1, t2):
        c = (A[0] + u[0] * t + nv[0] * h / 2, A[1] + u[1] * t + nv[1] * h / 2)
        px.rrect(ax, c, w, h, ang, fc=dv.BODY, z=4)
        cs.append(c)
    s0 = (cs[0][0] + u[0] * w / 2, cs[0][1] + u[1] * w / 2)
    s1 = (cs[1][0] - u[0] * w / 2, cs[1][1] - u[1] * w / 2)
    px.spring(ax, s0, s1, coils=7, amp=h * 0.28, lead=10, lw=1.8, z=3)
    S = (cs[1][0] + u[0] * w / 2, cs[1][1] + u[1] * w / 2)
    Tp = tangent_pt(S, Pc, pr, upper=True)
    line(ax, [S, Tp], lw=1.8, z=3)
    a_t = math.degrees(math.atan2(Tp[1] - Pc[1], Tp[0] - Pc[0]))
    ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=a_t, theta2=360, color=D, lw=1.8, zorder=5))
    ball(ax, Pc, pr, fc="white", z=4)
    px.dot(ax, Pc, 6, z=6)
    X = Pc[0] + pr
    line(ax, [(X, Pc[1]), (X, hang[0])], lw=1.8, z=3)
    px.rect(ax, X - hang[2] / 2, hang[0], hang[2], hang[1] - hang[0], fc=dv.BODY, z=4)
    return cs, u, nv, ang, X


fig, ax = px.new((391, 6, 1158, 408))
FS = FONT + 10
A, T = (459, 381), (1054, 42)
incl2(ax, A, T, (422, 1158), (1066, 34), 23, 250, 439, 54, 42, (161, 239, 30), 381)
px.angle(ax, A, 110, 0, 29.7)
tx(ax, (600, 347), r"$\alpha$", fs=FS)
done(fig, "t26_spring_incline")


fig, ax = px.new((390, 14, 1345, 478))
FS = FONT + 8
A, T = (461, 450), (1064, 106)
cs, u, nv, ang, X = incl2(ax, A, T, (418, 1155), (1065, 103), 25, 253, 438, 54, 44, (231, 306, 30), 450)
px.angle(ax, A, 105, 0, ang)
tx(ax, (536, 433), r"$\alpha$", fs=FS)
arrow(ax, (1090, 70), (1174, 44 - 2), color=GREY, lw=1.8, ms=18, z=2)
tx(ax, (1140, 25), "$x$", fs=FS, color=GREY)
arrow(ax, (1299, 138), (1299, 544), color=GREY, lw=1.8, ms=18, z=2)
tx(ax, (1328, 530), "$y$", fs=FS, color=GREY)
P = lambda c, d, L: (c[0] + d[0] * L, c[1] + d[1] * L)  # noqa: E731
c1, c2 = cs
for c in cs:
    arrow(ax, c, P(c, nv, 100), lw=2.4, ms=20, z=7)
    px.dot(ax, c, 6, z=8)
arrow(ax, c1, (c1[0], 492), lw=2.4, ms=20, z=7)
arrow(ax, c2, (c2[0], 399), lw=2.4, ms=20, z=7)
f1 = P(c1, u, 28 + 6)
arrow(ax, (c1[0] + nv[0] * -4, c1[1] + nv[1] * -4), P(c1, u, 70), color=dv.GREEN_N, lw=2.2, ms=18, z=8)
arrow(ax, c2, P(c2, u, -70), color=dv.GREEN_N, lw=2.2, ms=18, z=8)
S2 = P(c2, u, 28)
arrow(ax, S2, P(S2, u, 105), lw=2.4, ms=20, z=7)
tx(ax, (588, 190), r"$\vec{N}$", fs=FS)
tx(ax, (757, 98), r"$\vec{N}$", fs=FS)
tx(ax, (690, 222), r"$\vec{F}_{у1}$", fs=FS, color=dv.GREEN_N)
tx(ax, (738, 176), r"$\vec{F}_{у2}$", fs=FS, color=dv.GREEN_N)
tx(ax, (727, 372), r"$m\vec{g}$", fs=FS)
tx(ax, (890, 265), r"$m\vec{g}$", fs=FS)
tx(ax, (885, 120), r"$\vec{T}_1$", fs=FS)
arrow(ax, (461, 344), (542, 300), color=BLUE, lw=2.2, ms=20)
tx(ax, (480, 296), r"$\vec{a}_1$", fs=FS, color=BLUE)
Hc = (X, 269)
arrow(ax, (X, 231), (X, 165), lw=2.4, ms=20, z=7)
arrow(ax, Hc, (X, 419), lw=2.4, ms=20, z=7)
px.dot(ax, Hc, 6, z=8)
tx(ax, (1135, 192), r"$\vec{T}_2$", fs=FS)
tx(ax, (1152, 362), r"$M\vec{g}$", fs=FS)
arrow(ax, (1195, 112), (1195, 169), color=BLUE, lw=2.2, ms=20)
tx(ax, (1236, 140), r"$\vec{a}_2$", fs=FS, color=BLUE)
done(fig, "t26_spring_incline_s0")


# ───────────── брусок на вращающемся диске, пружина от оси ─────────────

def spin_arrow(ax, c, rx, ry, lw=2.2):
    """Стрелка вращения: эллиптическая дуга вокруг оси (спереди слева направо), остриё сзади справа."""
    pts = [(c[0] + rx * math.cos(math.radians(a)), c[1] + ry * math.sin(math.radians(a))) for a in range(200, 500, 6)]
    line(ax, pts[:-2], lw=lw, z=7)
    arrow(ax, pts[-3], pts[-1], lw=lw, ms=16, z=7)


def disk_scene(axis_x, ax_y, disk, spring_y, amp, block, center, spin_c, dotted):
    x0, x1, y0, y1 = disk
    if dotted:
        dash(ax, [(axis_x, y0), (x0, y0), (x0, y1), (axis_x, y1)], color=D, lw=2.4, on=3, off=3)
    else:
        dash(ax, [(axis_x, y0), (x0, y0), (x0, y1), (axis_x, y1)], color=D, lw=2.4, on=6, off=6)
    line(ax, [(axis_x, y0), (x1, y0), (x1, y1), (axis_x, y1)], lw=3.0, z=3, cap="butt")
    line(ax, [(axis_x, ax_y[0]), (axis_x, ax_y[1])], lw=7, z=5, cap="round")
    px.spring(ax, (axis_x, spring_y), (block[0], spring_y), coils=4, amp=amp, lead=30, lw=2.2, z=3)
    px.rect(ax, block[0], block[1], block[2] - block[0], block[3] - block[1], fc=dv.BODY, z=4)
    px.dot(ax, center, 8, z=8)
    spin_arrow(ax, spin_c, 52, 14)


fig, ax = px.new((359, 219, 1221, 772), k=1.2)
FS = FONT + 10
C = (934, 480)
disk_scene(531, (388, 641), (361, 1140, 547, 612), 512, 20, (834, 412, 1034, 547), C, (531, 409), False)
arrow(ax, C, (C[0], 253), lw=2.4, ms=20, z=7)
arrow(ax, C, (C[0], 700), lw=2.4, ms=20, z=7)
arrow(ax, C, (675, C[1]), lw=2.4, ms=20, z=7)
arrow(ax, C, (1128, C[1]), lw=2.4, ms=20, z=7)
arrow(ax, (828, 324), (616, 324), color=BLUE, lw=2.4, ms=20)
tx(ax, (728, 276), r"$\vec{a}_ц$", fs=FS, color=BLUE)
tx(ax, (995, 300), r"$\vec{N}$", fs=FS)
tx(ax, (1010, 671), r"$m\vec{g}$", fs=FS)
tx(ax, (765, 398), r"$\vec{F}_{упр}$", fs=FS)
tx(ax, (1095, 398), r"$\vec{F}_{тр}$", fs=FS)
tx(ax, (472, 345), r"$\nu$", fs=FS)
arrow(ax, (1173, 706), (1173, 265), color=GREY, lw=2.0, ms=20, z=2)
arrow(ax, (1173, 706), (716, 706), color=GREY, lw=2.0, ms=20, z=2)
tx(ax, (1130, 278), "$y$", fs=FS, color=GREY)
tx(ax, (728, 672), "$x$", fs=FS, color=GREY)
tx(ax, (1200, 745), "$O$", fs=FS, color=GREY)
done(fig, "t26_spring_on_disk_s0")


fig, ax = px.new((155, 179, 1142, 866), k=1.35)
FS = FONT + 10
C = (800, 523)
disk_scene(317, (367, 760), (160, 883, 604, 680), 568, 26, (720, 443, 883, 604), C, (317, 407), True)
arrow(ax, C, (C[0], 262), lw=2.4, ms=20, z=7)
arrow(ax, C, (C[0], 753), lw=2.4, ms=20, z=7)
arrow(ax, C, (640, C[1]), lw=2.4, ms=20, z=7)
arrow(ax, C, (1033, C[1]), lw=2.4, ms=20, z=7)
arrow(ax, (720, 360), (480, 360), color=BLUE, lw=2.4, ms=20)
tx(ax, (580, 300), r"$\vec{a}$", fs=FS, color=BLUE)
tx(ax, (757, 250), r"$\vec{N}$", fs=FS)
tx(ax, (870, 755), r"$m\vec{g}$", fs=FS)
tx(ax, (645, 468), r"$\vec{F}_{тр}$", fs=FS)
tx(ax, (995, 470), r"$\vec{F}_{упр}$", fs=FS)
tx(ax, (233, 370), r"$\nu$", fs=FS)
arrow(ax, (1127, 847), (1127, 280), color=GREY, lw=2.0, ms=20, z=2)
arrow(ax, (1127, 847), (640, 847), color=GREY, lw=2.0, ms=20, z=2)
tx(ax, (1082, 258), "$y$", fs=FS, color=GREY)
tx(ax, (595, 825), "$x$", fs=FS, color=GREY)
done(fig, "t26_spring_on_disk_s1")


# ───────────── брусок M на столе, через блок — два бруска m, соединённые пружиной ─────────────

PINK = "#be185d"


def table_corner(ax, x0, xw, y, y_bot, Pc, pr):
    hatch(ax, x0, xw, y, step=24, L=20, color=GREY)
    vhatch_left(ax, xw, y, y_bot)
    ball(ax, Pc, pr, fc="white", z=4)
    px.dot(ax, Pc, 8, z=6)
    line(ax, [Pc, (xw, y)], lw=2.0, z=3)


def vhatch_left(ax, x, y0, y1, step=24, L=20):
    line(ax, [(x, y0), (x, y1)], color=GREY, lw=2.2, z=2, cap="butt")
    y = y0 + L + 4
    while y <= y1 - 1:
        ax.plot([x, x - L], [y, y - L], color=GREY, lw=1.6, zorder=2, solid_capstyle="butt")
        y += step


fig, ax = px.new((246, 7, 1440, 765), k=1.3)
FS = FONT + 12
Pc, pr = (1348, 112), 35
table_corner(ax, 268, 1315, 146, 762, Pc, pr)
px.rect(ax, 656, 8, 320, 138, fc=px.FILLC, z=4)
tx(ax, (816, 77), "$M$", fs=FS)
line(ax, [(976, Pc[1] - pr), Pc[0:1] + (Pc[1] - pr,)], lw=2.0, z=3)
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=270, theta2=360, color=D, lw=2.0, zorder=5))
X = Pc[0] + pr
line(ax, [(X, Pc[1]), (X, 228)], lw=2.0, z=3)
px.rect(ax, 1335, 228, 103, 103, fc=px.FILLC, z=4)
px.spring(ax, (X, 331), (X, 612), coils=6, amp=18, lead=24, lw=2.2)
px.rect(ax, 1335, 612, 103, 100, fc=px.FILLC, z=4)
tx(ax, (1386, 280), "$m$", fs=FS)
tx(ax, (1386, 662), "$m$", fs=FS)
done(fig, "t26_spring_two_blocks_table")


fig, ax = px.new((107, 7, 1578, 935), k=1.3)
FS = FONT + 7
Pc, pr = (1208, 240), 36
table_corner(ax, 117, 1181, 273, 840, Pc, pr)
px.rect(ax, 517, 136, 318, 137, fc=px.FILLC, z=4)
line(ax, [(835, Pc[1] - pr), (Pc[0], Pc[1] - pr)], lw=2.0, z=3)
ax.add_patch(px.Arc(Pc, 2 * pr, 2 * pr, theta1=270, theta2=360, color=D, lw=2.0, zorder=5))
X = Pc[0] + pr
line(ax, [(X, Pc[1]), (X, 358)], lw=2.0, z=3)
px.rect(ax, 1192, 358, 104, 102, fc=px.FILLC, z=4)
px.spring(ax, (X, 460), (X, 742), coils=7, amp=11, lead=20, lw=1.8)
px.rect(ax, 1192, 742, 104, 98, fc=px.FILLC, z=4)
# силы на M
Cm, Bm, Rm = (676, 205), (676, 273), (835, 205)
arrow(ax, Cm, (676, 33), lw=2.4, ms=20, z=7)
arrow(ax, Cm, (676, 373), lw=2.4, ms=20, z=7)
arrow(ax, Bm, (399, 273), lw=2.4, ms=20, z=7)
arrow(ax, (835, Pc[1] - pr), (990, Pc[1] - pr), lw=2.4, ms=20, z=7)
for p in (Cm, Bm, (835, Pc[1] - pr)):
    px.dot(ax, p, 7, z=8)
tx(ax, (725, 42), r"$\vec{N}$", fs=FS)
tx(ax, (692, 352), r"$M\vec{g}$", fs=FS, ha="left")
tx(ax, (445, 228), r"$\vec{F}_{тр}$", fs=FS)
tx(ax, (950, 150), r"$\vec{T}_1$", fs=FS)
arrow(ax, (217, 109), (363, 109), color=BLUE, lw=2.2, ms=20)
tx(ax, (290, 58), r"$\vec{a}_1$", fs=FS, color=BLUE)
# силы на верхний m (синие)
arrow(ax, (X, 358), (X, 291), color=BLUE, lw=2.4, ms=20, z=7)
px.dot(ax, (X, 358), 7, color=BLUE, z=8)
px.dot(ax, (X - 30, 409), 7, color=BLUE, z=8)
arrow(ax, (X - 30, 409), (X - 30, 530), color=BLUE, lw=2.4, ms=20, z=7)
px.dot(ax, (X + 30, 460), 7, color=BLUE, z=8)
arrow(ax, (X + 30, 460), (X + 30, 575), color=BLUE, lw=2.4, ms=20, z=7)
tx(ax, (1305, 300), r"$\vec{T}_2$", fs=FS, color=BLUE)
tx(ax, (1150, 545), r"$m\vec{g}$", fs=FS, color=BLUE, ha="right")
tx(ax, (1300, 525), r"$\vec{F}_{упр2}$", fs=FS, color=BLUE, ha="left")
# силы на нижний m
px.dot(ax, (X + 30, 742), 7, color=PINK, z=8)
arrow(ax, (X + 30, 742), (X + 30, 640), color=PINK, lw=2.4, ms=20, z=7)
px.dot(ax, (X, 791), 7, color=PINK, z=8)
arrow(ax, (X, 791), (X, 927), color=PINK, lw=2.4, ms=20, z=7)
tx(ax, (1300, 680), r"$\vec{F}_{упр3}$", fs=FS, color=PINK, ha="left")
tx(ax, (1300, 905), r"$m\vec{g}$", fs=FS, color=PINK, ha="left")
arrow(ax, (1499, 342), (1499, 482), color=BLUE, lw=2.2, ms=20)
tx(ax, (1545, 404), r"$\vec{a}_2$", fs=FS, color=BLUE)
arrow(ax, (1499, 727), (1499, 869), color=PINK, lw=2.2, ms=20)
tx(ax, (1545, 800), r"$\vec{a}_3$", fs=FS, color=PINK)
arrow(ax, (377, 533), (626, 533), color=GREY, lw=1.8, ms=18)
arrow(ax, (377, 533), (377, 822), color=GREY, lw=1.8, ms=18)
tx(ax, (645, 533), "$x$", fs=FS, color=GREY, ha="left")
tx(ax, (355, 815), "$y$", fs=FS, color=GREY, ha="right")
done(fig, "t26_spring_two_blocks_table_s0")


# ───────────── брусок на гладком клине, клин тянут силой F ─────────────

def wedge_scene(A, T, floor, w, h, t_block):
    hatch(ax, floor[0], floor[1], A[1], step=24, L=20, color=GREY)
    px.poly(ax, [A, T, (T[0], A[1])], fc=px.FILLC, z=2)
    L = math.dist(A, T)
    u = ((T[0] - A[0]) / L, (T[1] - A[1]) / L)
    nv = (u[1], -u[0])
    ang = math.degrees(math.atan2(A[1] - T[1], T[0] - A[0]))
    c = (A[0] + u[0] * t_block + nv[0] * h / 2, A[1] + u[1] * t_block + nv[1] * h / 2)
    px.rrect(ax, c, w, h, ang, fc=dv.BODY, z=4)
    return c, u, nv, ang


fig, ax = px.new((437, 37, 1250, 290))
FS = FONT + 10
A, T = (484, 259), (1073, 44)
c, u, nv, ang = wedge_scene(A, T, (442, 1248), 78, 50, 430)
px.angle(ax, A, 169, 0, ang)
tx(ax, (680, 228), r"$\alpha$", fs=FS)
tx(ax, (853, 46), "$m$", fs=FS)
tx(ax, (931, 190), "$M$", fs=FS)
arrow(ax, (1073, 153), (1226, 153), lw=2.6, ms=22, z=6)
px.dot(ax, (1073, 153), 8, z=7)
tx(ax, (1192, 112), r"$\vec{F}$", fs=FS)
done(fig, "t26_wedge_block")


fig, ax = px.new((387, 24, 1304, 575))
FS = FONT + 8
A, T = (501, 362), (1095, 144)
c, u, nv, ang = wedge_scene(A, T, (451, 1270), 86, 50, 440)
px.angle(ax, A, 169, 0, ang)
tx(ax, (700, 327), r"$\alpha$", fs=FS)
P = lambda p, d, L: (p[0] + d[0] * L, p[1] + d[1] * L)  # noqa: E731
arrow(ax, (432, 525), (432, 19), color=GREY, lw=1.8, ms=18, z=1)
arrow(ax, (432, 525), (1264, 525), color=GREY, lw=1.8, ms=18, z=1)
tx(ax, (402, 37), "$y$", fs=FS, color=GREY)
tx(ax, (1246, 556), "$x$", fs=FS, color=GREY)
# силы на брусок
arrow(ax, c, P(c, nv, 120), lw=2.4, ms=20, z=7)
arrow(ax, c, P(c, u, 200), lw=2.4, ms=20, z=7)
arrow(ax, c, (c[0], 306), lw=2.4, ms=20, z=7)
px.dot(ax, c, 7, z=8)
tx(ax, (812, 106), r"$\vec{N}_1$", fs=FS)
tx(ax, (1020, 92), r"$\vec{F}_{тр1}$", fs=FS)
tx(ax, (c[0] + 14, 300), r"$m\vec{g}$", fs=FS, ha="left")
tx(ax, (928, 112), "$m$", fs=FS)
# силы на клин — из одной точки под бруском
Q = (c[0] - 76, 350)
arrow(ax, Q, (Q[0], 200), lw=2.4, ms=20, z=7)
arrow(ax, Q, (Q[0], 512), lw=2.4, ms=20, z=7)
arrow(ax, Q, P(Q, u, -150), lw=2.4, ms=20, z=7)
arrow(ax, Q, P(Q, nv, -125), lw=2.4, ms=20, z=7)
px.dot(ax, Q, 7, z=8)
tx(ax, (Q[0] - 40, 190), r"$\vec{N}_2$", fs=FS)
tx(ax, (650, 420), r"$\vec{F}_{тр2}$", fs=FS)
tx(ax, (Q[0] - 50, 480), r"$M\vec{g}$", fs=FS)
tx(ax, (Q[0] + 75, 455), r"$\vec{P}$", fs=FS)
tx(ax, (1032, 235), "$M$", fs=FS)
arrow(ax, (1095, 254), (1245, 254), lw=2.4, ms=20, z=7)
px.dot(ax, (1095, 254), 7, z=8)
tx(ax, (1220, 212), r"$\vec{F}$", fs=FS)
arrow(ax, (1151, 110), (1260, 110), color=BLUE, lw=2.2, ms=20)
tx(ax, (1205, 78), r"$\vec{a}$", fs=FS, color=BLUE)
done(fig, "t26_wedge_block_s0")
