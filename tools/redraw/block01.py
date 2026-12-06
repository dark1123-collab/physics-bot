"""Блок 1: фото и рисунки «от руки» → собственные рисунки. Результат — tools/redraw/preview/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Ellipse, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from style import (ACCENT, FILL, FONT, INK, LW, _num, barometer, dial_meter, dynamometer, save,  # noqa: E402
                   thermometer_h)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")


def out(name):
    return os.path.join(OUT, name + ".png")


# ЕГЭ №19 №1: вольтметр, клеммы «−» и «6 В», 3,4 В (по нижней шкале 1,7 В — ловушка)
fig, _ = dial_meter(scales=[(-2, 6, 2, 10), (-1, 3, 1, 10)], needle_value=3.4, scale_index=0,
                    letter="V", terminals=["−", "3 В", "6 В"], connected=["−", "6 В"])
save(fig, out("t19_voltmeter_div"))

# ОГЭ №15 №14: тот же прибор, клеммы «−» и «3 В», 1,4 В (по верхней шкале 2,8 — ловушка)
fig, _ = dial_meter(scales=[(-2, 6, 2, 10), (-1, 3, 1, 10)], needle_value=1.4, scale_index=1,
                    letter="V", terminals=["−", "3 В", "6 В"], connected=["−", "3 В"])
save(fig, out("o15_voltmeter_3v"))

# ОГЭ №15 №6: медицинский термометр, 39,6 °C, цена деления 0,1
fig, _ = thermometer_h(35, 42, 39.6, minor=10, mark=37)
save(fig, out("o15_med_thermometer"))

# ОГЭ №15 №17: барометр, 755 мм рт. ст., внутренняя шкала — гПа (≈1007)
fig, _ = barometer(755, "гПа")
save(fig, out("o15_barometer"))

# ЕГЭ №19 №5: барометр, 745 мм рт. ст., нижняя (внутренняя) шкала — кПа (≈99,3)
fig, _ = barometer(745, "кПа")
save(fig, out("t19_barometer"))

# ОГЭ №18 №9: три школьных динамометра 0,5 Н / 1 Н / 5 Н (как на фото оригинала):
# одинаковые планшеты, скоба с кольцом сверху, пружина, красный указатель у 0, шкала с двух сторон,
# ограничитель — планка в конце шкалы, крючок внизу
def school_dynamometer(ax, xc, hi, major, minor, label):
    w, top, bot = 1.7, 7.6, 0.0
    ax.add_patch(FancyBboxPatch((xc - w / 2, bot), w, top - bot, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#f8fafc", ec=INK, lw=1.8, zorder=1))
    # скоба с кольцом
    ax.add_patch(Polygon([(xc - 0.85, top + 0.05), (xc + 0.85, top + 0.05), (xc + 0.75, top + 0.4),
                          (xc - 0.75, top + 0.4)], closed=True, fc="#cbd5e1", ec=INK, lw=1.4, zorder=3))
    ax.add_patch(Rectangle((xc - 0.12, top + 0.4), 0.24, 0.32, fc="#cbd5e1", ec=INK, lw=1.2, zorder=3))
    ax.add_patch(Ellipse((xc, top + 0.85), 0.26, 0.36, fc="white", ec=INK, lw=1.4, zorder=3))
    # пружина — тёмная катушка
    ax.plot([xc, xc], [top, top - 0.3], color=INK, lw=1.2, zorder=2)
    ax.add_patch(FancyBboxPatch((xc - 0.2, top - 1.45), 0.4, 1.15, boxstyle="round,pad=0,rounding_size=0.1",
                                fc="#334155", ec=INK, lw=1.2, zorder=3))
    for i in range(1, 9):
        yy = top - 0.3 - i * 0.128
        ax.plot([xc - 0.2, xc + 0.2], [yy + 0.03, yy - 0.03], color="#94a3b8", lw=0.8, zorder=4)
    ax.text(xc - 0.26, top - 0.6, label, ha="right", va="center", fontsize=FONT - 6, zorder=4)
    z, length = top - 2.25, 5.0                     # ноль и длина шкалы — одинаковые у всех трёх
    ax.text(xc - 0.62, z + 0.42, "Н", ha="center", va="center", fontsize=FONT - 4)
    ax.text(xc + 0.62, z + 0.42, "Н", ha="center", va="center", fontsize=FONT - 4)
    ax.plot([xc, xc], [top - 1.45, bot - 0.35], color="#64748b", lw=1.3, zorder=2)   # стержень
    n = round(hi / minor)
    for k in range(n + 1):
        v = k * minor
        y = z - v / hi * length
        is_major = abs(v / major - round(v / major)) < 1e-6
        L = 0.17 if is_major else 0.09
        for side in (-1, 1):
            x_out = xc + side * 0.8
            ax.plot([x_out, x_out - side * L], [y, y], color=INK, lw=1.0 if is_major else 0.6, zorder=2)
            if is_major and k:
                ax.text(xc + side * 0.55, y, f"{v:.1f}".replace(".", ","), ha="left" if side < 0 else "right",
                        va="center", fontsize=FONT - 7, zorder=2)
    # красный указатель-«крылышки» у нуля
    ax.add_patch(Polygon([(xc - 0.62, z), (xc - 0.15, z + 0.09), (xc + 0.15, z + 0.09), (xc + 0.62, z),
                          (xc + 0.15, z - 0.09), (xc - 0.15, z - 0.09)], closed=True, fc="#dc2626",
                         ec="#7f1d1d", lw=0.8, zorder=5))
    # ограничитель — планка в конце шкалы
    ys = z - length - 0.2
    ax.add_patch(Rectangle((xc - 0.32, ys - 0.07), 0.64, 0.14, fc=INK, ec=INK, zorder=5))
    # крючок
    hy = bot - 0.35
    ax.add_patch(Arc((xc + 0.17, hy), 0.34, 0.4, theta1=180, theta2=360, color=INK, lw=1.6, zorder=3))
    ax.plot([xc + 0.34, xc + 0.34], [hy, hy + 0.12], color=INK, lw=1.6, zorder=3)


fig, ax = plt.subplots(figsize=(6, 7.6))
ax.set_aspect("equal")
ax.axis("off")
school_dynamometer(ax, 0.0, 0.5, 0.1, 0.01, "0,5Н")
school_dynamometer(ax, 2.2, 1.0, 0.1, 0.02, "1Н")
school_dynamometer(ax, 4.4, 5.0, 0.5, 0.1, "5Н")
ax.set_xlim(-1.1, 5.5)
ax.set_ylim(-0.9, 8.9)
save(fig, out("o18_dynamometer_stop"))


# ОГЭ №4 №13: бутылка с шариком в горячей воде (рис. 1) и надутый шарик (рис. 2)
def bottle(ax, x, y, balloon):
    body = [(x - 0.55, y), (x + 0.55, y), (x + 0.55, y + 1.5), (x + 0.2, y + 2.1), (x + 0.2, y + 2.6),
            (x - 0.2, y + 2.6), (x - 0.2, y + 2.1), (x - 0.55, y + 1.5)]
    ax.add_patch(Polygon(body, closed=True, fc="#ecfdf5", ec=INK, lw=LW, zorder=3))
    ax.add_patch(Rectangle((x - 0.24, y + 2.55), 0.48, 0.22, fc="#fde68a", ec=INK, lw=1.4, zorder=4))
    if balloon == "flat":
        ax.add_patch(Ellipse((x + 0.22, y + 3.08), 0.5, 0.75, angle=-35, fc="#fde68a", ec=INK, lw=1.6, zorder=4))
    else:
        ax.add_patch(Ellipse((x, y + 3.85), 1.9, 2.2, fc="#fde68a", ec=INK, lw=LW, zorder=4))


fig, ax = plt.subplots(figsize=(9, 4.6))
ax.set_aspect("equal")
ax.axis("off")
# сосуд с горячей водой
ax.add_patch(Rectangle((-2.1, -0.2), 4.2, 1.75, fc=FILL, ec="none", zorder=1))
ax.plot([-2.2, -2.2, 2.2, 2.2], [2.0, -0.3, -0.3, 2.0], color=INK, lw=LW, zorder=2)
ax.plot([-2.1, 2.1], [1.55, 1.55], color=ACCENT, lw=1.4, zorder=2)
bottle(ax, 0, -0.1, "flat")
for dx in (-1.5, -1.1, 1.1, 1.5):            # пар над горячей водой
    ax.plot([-0.0 + dx + 0.1 * (i % 2) for i in range(5)], [1.75 + 0.18 * i for i in range(5)], color="#94a3b8",
            lw=1.3)
ax.text(0, -0.75, "Рис. 1", ha="center", va="top", fontsize=FONT + 1)
bottle(ax, 5.2, -0.1, "full")
ax.text(5.2, -0.75, "Рис. 2", ha="center", va="top", fontsize=FONT + 1)
ax.set_xlim(-2.6, 6.8)
ax.set_ylim(-1.4, 5.1)
save(fig, out("o4_83506"))
print("ok")
