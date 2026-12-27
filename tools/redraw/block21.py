"""Блок 21: картинки №12, №13 и №19 ЕГЭ — открытый банк ФИПИ, страницы 1–61.

Расположение и подписи — как в оригиналах (inbox, страницы банка), стиль — наш.
Запуск: python tools/redraw/block21.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

import devices as dv  # noqa: E402
from kit import cap, dot, txt, wire  # noqa: E402
from style import ACCENT, FILL, FONT, GRID, INK, LW, MUTED, Plot, _num, canvas, dial_meter, hatch, save  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview")
ONLY = set(sys.argv[1:])


def out(name):
    return os.path.join(OUT, name + ".png")


def want(name):
    return not ONLY or name in ONLY


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


# ═════════════ №12 ═════════════

# Ф(t): 4 Вб до 2 с, −8 Вб в 4 с, 0 в 6 с, 4 Вб в 10 с
if want("t12_flux_4_minus8"):
    p = Plot((0, 10), (-8, 8), size=(6.4, 4.6), grid_x=range(0, 11, 2), grid_y=range(-8, 9, 4), aspect="auto")
    p.axes("t, с", "Ф, Вб", yneg=-8)
    p.xticks([2, 4, 6, 8, 10])
    p.yticks([-8, -4, 4, 8])
    p.line([(0, 4), (2, 4), (4, -8), (6, 0), (10, 4)])
    p.finish(out("t12_flux_4_minus8"))

# ═════════════ №13 ═════════════

# Контур: катушка L слева, конденсатор C справа
if want("t13_LC_simple"):
    fig, ax = canvas((3.6, 3.6))
    wire(ax, (0, 2.6), (0, 3.6), (2.8, 3.6), (2.8, 1.9))
    wire(ax, (2.8, 1.7), (2.8, 0), (0, 0), (0, 1.0))
    for i in range(5):
        ax.add_patch(Arc((0, 1.16 + 0.32 * i), 0.55, 0.32, theta1=-90, theta2=90, color=INK, lw=LW))
    cap(ax, 2.8, 1.8, h=0.9, vertical_plates=False)
    txt(ax, 0.55, 1.8, "$L$", size=4)
    txt(ax, 3.55, 1.8, "$C$", size=4)
    ax.set_xlim(-0.4, 4.0)
    ax.set_ylim(-0.2, 3.8)
    save(fig, out("t13_LC_simple"))

# Отражённый луч под 25° к зеркалу
if want("t13_mirror_ray_25"):
    fig, ax = canvas((5.2, 2.8))
    ax.plot([-1.0, 4.6], [0, 0], color=INK, lw=LW)
    hatch(ax, -1.0, 4.6, 0, down=True)
    x, y = polar(0, 0, 4.2, 25)
    ax.plot([0, x], [0, y], color=ACCENT, lw=LW + 0.4, zorder=3)
    mx, my = polar(0, 0, 2.6, 25)
    ax.annotate("", xy=(mx, my), xytext=(mx - 0.1, my - 0.047), arrowprops=dict(arrowstyle="-|>", color=ACCENT, mutation_scale=22))
    ax.add_patch(Arc((0, 0), 2.4, 2.4, theta1=0, theta2=25, color=INK, lw=1.4))
    txt(ax, 1.65, 0.32, "25°")
    ax.set_xlim(-1.3, 4.8)
    ax.set_ylim(-0.5, 2.1)
    save(fig, out("t13_mirror_ray_25"))

# Ключ К: 1 — катушка L (внизу), 2 — катушка Lx (вверху), общий конденсатор C
if want("t13_key_L_Lx_C"):
    fig, ax = canvas((4.8, 4.2))

    def coil(x1, x2, y):
        w = (x2 - x1) / 5
        for i in range(5):
            ax.add_patch(Arc((x1 + w * (i + 0.5), y), w, w * 1.5, theta1=0, theta2=180, color=INK, lw=LW))
    wire(ax, (0.9, 2.2), (0, 2.2), (0, 0), (1.0, 0))
    wire(ax, (1.2, 0), (4.6, 0), (4.6, 2.2), (4.1, 2.2))
    wire(ax, (4.1, 3.0), (4.1, 1.4))
    for y, lab, num in ((3.0, "$L_x$", "2"), (1.4, "$L$", "1")):
        wire(ax, (1.8, y), (2.2, y))
        coil(2.2, 3.7, y)
        wire(ax, (3.7, y), (4.1, y))
        dot(ax, 1.8, y)
        txt(ax, 2.95, y + 0.52, lab, size=2)
        txt(ax, 1.72, y + 0.33, num, weight="bold")
    dot(ax, 0.9, 2.2)
    wire(ax, (0.9, 2.2), (1.8, 1.4))
    txt(ax, 0.85, 2.55, "К")
    cap(ax, 1.1, 0, h=0.8)
    txt(ax, 1.6, 0.42, "$C$", size=2)
    ax.set_xlim(-0.3, 4.9)
    ax.set_ylim(-0.6, 3.9)
    save(fig, out("t13_key_L_Lx_C"))


def lens(name, size, xl, yl, fs, S, pts):
    """Тонкая собирающая линза в x = 0; fs — подписи на оси {x: текст}; S и точки 1–4 — в единицах F."""
    fig, ax = canvas(size)
    ax.plot(xl, [0, 0], color=INK, lw=1.4, ls=(0, (9, 3, 2, 3)))
    ax.annotate("", xy=(0, yl[1]), xytext=(0, yl[0]), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.0, mutation_scale=18))
    for x, s in fs.items():
        ax.plot([x, x], [-0.07, 0.07], color=INK, lw=1.4)
        ax.text(x, -0.15, s, ha="center", va="top", fontsize=FONT - 1)
    ax.text(S[0], S[1], "✱", ha="center", va="center", color=ACCENT, fontsize=FONT + 4, zorder=5)
    ax.text(S[0] + 0.14, S[1] - 0.06, "$S$", ha="left", va="top")
    for k, (x, y, dx, dy) in pts.items():
        dot(ax, x, y, r=0.055, color=INK)
        ax.text(x + dx, y + dy, k, ha="center", va="center", weight="bold", color=INK)
    ax.set_xlim(xl[0] - 0.1, xl[1] + 0.15)
    ax.set_ylim(yl[0] - 0.1, yl[1] + 0.1)
    save(fig, out(name))


F4 = {-2: "$2F$", -1: "$F$", 1: "$F$", 2: "$2F$"}
F2 = {-1: "$F$", 1: "$F$"}
if want("t13_lens_S_right_1_5F"):        # d = 1,5F справа: f = 3F слева, увеличение 2 → точка 1
    lens("t13_lens_S_right_1_5F", (7.4, 3.6), (-3.3, 3.0), (-1.4, 1.25), F4, (1.5, 0.6),
         {"1": (-3.0, -1.2, 0.2, -0.08), "2": (-1.5, 0.6, 0, 0.24), "3": (-0.5, -0.2, 0.02, -0.24), "4": (2.5, 1.0, 0.2, 0.05)})
if want("t13_lens_S_inside_F"):          # d = F/2 справа: мнимое, f = F справа, увеличение 2 → точка 4
    lens("t13_lens_S_inside_F", (6.2, 4.4), (-1.7, 1.75), (-1.1, 1.1), F2, (0.5, 0.35),
         {"1": (-1.0, 0.7, -0.17, -0.03), "2": (-1.0, -0.7, -0.2, 0.03), "3": (0.5, -0.35, 0.05, -0.17), "4": (1.0, 0.7, 0.15, -0.09)})
if want("t13_lens_S_left_2_8F"):         # d = 2,8F слева: f = 1,56F справа, увеличение 0,556 → точка 4
    lens("t13_lens_S_left_2_8F", (7.4, 3.4), (-3.2, 3.2), (-1.25, 1.25), F2, (-2.8, 1.0),
         {"1": (-1.45, 0.52, -0.25, 0.2), "2": (1.56, 0.52, 0.14, 0.2), "3": (2.8, -1.0, 0, 0.26), "4": (1.56, -0.556, 0.14, -0.18)})
if want("t13_lens_S_on_axis_3F"):        # S на оси, d = 3F справа: f = 1,5F слева → точка 2
    lens("t13_lens_S_on_axis_3F", (7.4, 3.0), (-3.3, 3.3), (-1.2, 1.2), F4, (3.0, 0),
         {"1": (-3.0, 0, 0, 0.24), "2": (-1.5, 0, 0, 0.24), "3": (-1.0, 0, 0, 0.24), "4": (1.5, 0, 0, 0.24)})

# Два луча от точки A через линзу; клетка 2 см. F = 3 клетки: A в 4 клетках слева и на 2/3 ниже оси
if want("t13_lens_two_rays_grid"):
    fig, ax = canvas((8.4, 3.2))
    for x in range(-7, 20):
        ax.plot([x, x], [-4, 5], color=GRID, lw=1, zorder=0)
    for y in range(-4, 6):
        ax.plot([-7, 19], [y, y], color=GRID, lw=1, zorder=0)
    ax.plot([-7, 19], [0, 0], color=INK, lw=1.4, ls=(0, (9, 3, 2, 3)))
    ax.annotate("", xy=(0, 4), xytext=(0, -4), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.0, mutation_scale=16))
    A = (-4, -2 / 3)
    image = (12, 2)
    ray = dict(color=ACCENT, lw=LW, zorder=3)

    def head(p, q, t=0.55):
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        d = math.dist(p, q)
        ax.annotate("", xy=(x + (q[0] - p[0]) / d * 0.3, y + (q[1] - p[1]) / d * 0.3), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, mutation_scale=18), zorder=4)
    for y0, end in ((2, (18.6, 2)), (-1, (14.4, 2.6))):       # после линзы: параллельно оси; через изображение (12; 2)
        ax.plot([A[0], 0, end[0]], [A[1], y0, end[1]], **ray)
        head(A, (0, y0))
        head((0, y0), end, 0.32)
    dot(ax, *A, r=0.16, color=INK)
    ax.text(-4.35, -1.35, "$A$", ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
    ax.plot([14, 15], [-2, -2], color=INK, lw=2.4)
    for x in (14, 15):
        ax.plot([x, x], [-2.3, -1.7], color=INK, lw=1.6)
    ax.text(14.5, -2.95, "2 см", ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
    ax.set_xlim(-7.2, 19.2)
    ax.set_ylim(-4.3, 5.2)
    save(fig, out("t13_lens_two_rays_grid"))

# ═════════════ №19 ═════════════


def dial(name, size, center, R, ang, ticks, labels, value, letter, view, below, minor_len=0.28, major_len=0.5):
    """Фрагмент дуговой шкалы. ang(v) — угол в градусах, ticks — [(v, крупное?)], below — шкала под осью стрелки."""
    fig, ax = canvas(size)
    cx, cy = center
    frame = FancyBboxPatch((view[0], view[2]), view[1] - view[0], view[3] - view[2], boxstyle="round,pad=0,rounding_size=0.15",
                           fc="#f8fafc", ec=INK, lw=LW)
    ax.add_patch(frame)
    arts = []
    for v, big in ticks:
        a, b = polar(cx, cy, R, ang(v)), polar(cx, cy, R + (major_len if big else minor_len), ang(v))
        arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=2.6 if big else 1.6, zorder=3)
    for v in labels:
        q = polar(cx, cy, R + major_len + 0.42, ang(v))
        arts.append(ax.text(q[0], q[1], _num(v), ha="center", va="center", fontsize=FONT + 3))
    a, b = polar(cx, cy, R * 0.2, ang(value)), polar(cx, cy, R + minor_len * 0.8, ang(value))
    arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=ACCENT, lw=2.6, zorder=4)
    for art in arts:
        art.set_clip_path(frame.get_path(), frame.get_transform())
    ax.text(letter[1], letter[2], letter[0], ha="center", va="center", fontsize=FONT + 12, fontweight="bold")
    ax.set_xlim(view[0] - 0.05, view[1] + 0.05)
    ax.set_ylim(view[2] - 0.05, view[3] + 0.05)
    save(fig, out(name))


if want("t19_ammeter_046"):              # цена деления 0,02 А, стрелка 0,46 А
    dial("t19_ammeter_046", (5.4, 5.0), (0, 0), 5, lambda v: 215 + v * 110,
         [(round(k * 0.02, 2), k % 5 == 0) for k in range(27)], (0, 0.2, 0.4), 0.46, ("A", -1.3, -1.6), (-5.2, 0.6, -6.3, -0.9), True)
if want("t19_ammeter_030"):              # цена деления 0,05 А, стрелка 0,30 А
    dial("t19_ammeter_030", (5.4, 5.0), (0, 0), 5, lambda v: 215 + v * 55,
         [(round(k * 0.05, 2), k % 10 == 0) for k in range(22)], (0, 0.5, 1), 0.30, ("A", 0.0, -1.6), (-5.2, 0.7, -6.3, -0.9), True)
if want("t19_voltmeter_12"):             # цена деления 0,2 В, стрелка 1,2 В
    dial("t19_voltmeter_12", (5.0, 4.6), (0, 0), 6, lambda v: 122 - v * 13,
         [(round(k * 0.2, 1), k % 5 == 0) for k in range(2, 18)], (1, 2, 3), 1.2, ("V", 1.6, 3.6), (-3.2, 2.6, 2.2, 7.5), False)

if want("t19_ammeter_06A_014"):          # клеммы 0 и 0,6 А: нижняя шкала, цена деления 0,02 А, стрелка 0,14 А
    fig, _ = dial_meter(scales=[(-1, 3, 1, 10), (-0.2, 0.6, 0.2, 10)], needle_value=0.14, scale_index=1,
                        letter="A", terminals=["0", "0,6 А", "3 А"], connected=["0", "0,6 А"])
    next(t for t in fig.axes[0].texts if t.get_text() == "A").set_position((1.0, -0.1))      # чтобы стрелка не шла по букве
    save(fig, out("t19_ammeter_06A_014"))


def ruler(ax, x, sgn, lo, hi, yv, major, labels_x, lab_dy=0.0, longs=0.75, mids=0.55, minor=0.4, fs=FONT):
    """Вертикальная шкала динамометра, цена деления 0,1 Н: деления от x в сторону sgn."""
    for k in range(round(lo * 10), round(hi * 10) + 1):
        L = longs if k % major == 0 else mids if k % 5 == 0 else minor
        ax.plot([x, x + sgn * L], [yv(k / 10)] * 2, color=INK, lw=2.0 if k % major == 0 else 1.5, zorder=3)
        if k % major == 0:
            s = f"{k / 10:.1f}".replace(".", ",") if major == 5 and k else str(k // 10)
            ax.text(labels_x, yv(k / 10) + lab_dy, s, ha="center", va="center", fontsize=fs, zorder=3)


def spring_v(ax, x, top, bot, w, n):
    xs, ys = [x], [top]
    for i in range(n):
        xs.append(x + (w if i % 2 else -w))
        ys.append(top + (bot - top) * (i + 0.5) / n)
    ax.plot(xs + [x], ys + [bot], color=INK, lw=1.8, zorder=4, solid_joinstyle="round")


def pointer(ax, x, y, w, h=0.16):
    ax.add_patch(Polygon([(x - w, y), (x - w * 0.35, y + h), (x + w * 0.35, y + h), (x + w, y), (x + w * 0.35, y - h), (x - w * 0.35, y - h)],
                         fc=ACCENT, ec=INK, lw=1.2, zorder=6))


if want("t19_dynamometer_18"):           # две шкалы 0–2,5 Н, указатель 1,8 Н
    fig, ax = canvas((4.0, 6.0))
    yv = lambda v: -v * 2.6
    ax.add_patch(Rectangle((-2.3, -7.35), 4.6, 9.0, fc="#f8fafc", ec=INK, lw=LW))
    for s in (-1, 1):
        ruler(ax, s * 2.1, -s, 0, 2.7, yv, 5, s * 1.05, lab_dy=0.0, longs=0.62, minor=0.42, mids=0.62)
        ax.text(s * 1.5, 0.95, "Н", ha="center", va="center", fontsize=FONT + 2, fontweight="bold")
    spring_v(ax, 0, 1.55, -2.45, 0.42, 22)
    ax.plot([0, 0], [-2.45, -7.3], color=MUTED, lw=4, zorder=3)
    pointer(ax, 0, yv(1.8), 1.66)
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-7.45, 1.75)
    save(fig, out("t19_dynamometer_18"))

if want("t19_dynamometer_14"):           # фрагмент шкалы с отметками 1 и 2, указатель 1,4 Н
    fig, ax = canvas((4.8, 4.6))
    yv = lambda v: -(v - 1) * 4.2
    ax.add_patch(Rectangle((-0.3, -4.9), 5.6, 6.3, fc="#f8fafc", ec=INK, lw=LW))
    ruler(ax, 0, 1, 0.7, 2.1, yv, 10, 2.0, lab_dy=0.42, longs=1.9, mids=1.25, minor=0.9, fs=FONT + 8)
    y = yv(1.4)
    spring_v(ax, 3.4, 1.35, y + 0.25, 0.75, 9)
    ax.plot([1.35, 5.1], [y, y], color=ACCENT, lw=4, zorder=6, solid_capstyle="round")
    ax.plot([3.4, 3.4], [y + 0.25, -4.85], color=INK, lw=2.4, zorder=5)
    ax.set_xlim(-0.4, 5.4)
    ax.set_ylim(-5.0, 1.5)
    save(fig, out("t19_dynamometer_14"))

if want("t19_dynamometer_weight_11"):    # динамометр 0–5 Н с бруском, лупа слева, указатель 1,1 Н
    fig, ax = canvas((5.6, 8.4))
    yv = lambda v: 9.2 - v * 1.05
    hatch(ax, 1.6, 4.4, 12.6, down=False)
    ax.plot([1.6, 4.4], [12.6, 12.6], color=INK, lw=LW)
    ax.plot([3, 3], [12.6, 12.0], color=INK, lw=2)
    ax.add_patch(Rectangle((1.9, 3.4), 2.2, 8.6, fc="#f8fafc", ec=INK, lw=LW, zorder=1))
    for s in (-1, 1):
        for k in range(51):
            L = 0.32 if k % 5 == 0 else 0.2
            ax.plot([3 + s * 1.02, 3 + s * (1.02 - L)], [yv(k / 10)] * 2, color=INK, lw=1.2 if k % 5 == 0 else 0.7, zorder=2)
            if k % 10 == 0:
                ax.text(3 + s * 0.52, yv(k / 10), str(k // 10), ha="center", va="center", fontsize=FONT - 5, zorder=2)
        ax.text(3 + s * 0.75, 10.0, "Н", ha="center", va="center", fontsize=FONT - 3, fontweight="bold")
    spring_v(ax, 3, 11.8, yv(0.75), 0.25, 26)
    ax.plot([3, 3], [yv(0.75), 2.6], color=INK, lw=1.8, zorder=3)
    pointer(ax, 3, yv(1.1), 0.95, 0.07)
    ax.add_patch(Rectangle((2.4, 0), 1.2, 2.6, fc=FILL, ec=INK, lw=LW, zorder=3))
    for y in (0.6, 1.3, 2.0):
        ax.add_patch(Circle((3, y), 0.17, fc=INK, zorder=4))
    cx, cy, r = -0.7, 8.6, 1.75
    lens_c = Circle((cx, cy), r, fc="white", ec=INK, lw=LW, zorder=8)
    ax.add_patch(lens_c)
    zy = lambda v: cy - (v - 1.1) * 3.4
    arts = []
    for k in range(5, 18):
        L = 1.3 if k % 5 == 0 else 0.85
        arts += ax.plot([cx - 1.45, cx - 1.45 + L], [zy(k / 10)] * 2, color=INK, lw=2.2 if k % 5 == 0 else 1.6, zorder=9)
    for v, s in ((1.0, "1,0"), (1.5, "1,5")):
        arts.append(ax.text(cx + 0.3, zy(v) + 0.27, s, ha="center", va="center", fontsize=FONT + 1, zorder=9))
    arts += ax.plot([cx + 1.15] * 2, [cy - 2, cy + 2], color=MUTED, lw=4, zorder=9)
    arts.append(ax.add_patch(Polygon([(cx - 1.4, cy), (cx - 0.5, cy - 0.17), (cx + 2, cy - 0.17), (cx + 2, cy + 0.17), (cx - 0.5, cy + 0.17)],
                                     fc=ACCENT, ec=INK, lw=1.2, zorder=10)))
    for art in arts:
        art.set_clip_path(lens_c.get_path(), lens_c.get_transform())
    ax.annotate("", xy=(1.85, yv(1.1)), xytext=(cx + r, yv(1.1)), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, mutation_scale=14))
    ax.set_xlim(-2.6, 4.6)
    ax.set_ylim(-0.2, 13.1)
    save(fig, out("t19_dynamometer_weight_11"))

if want("t19_barometer_998"):            # шкалы кПа (снаружи) и мм рт. ст. (внутри), стрелка 99,8 кПа; справа лупа
    fig, ax = canvas((9.0, 4.8))
    K = 7.50062                          # мм рт. ст. в 1 кПа

    def scales(cx, cy, R, deg, span, fs, k, clip=None, step=1):
        """deg — градусов на 1 кПа; 100 кПа чуть правее верха, стрелка 99,8 — вертикально."""
        ang = lambda p: 90 - (p - 99.8) * deg
        arts = []
        for r in (R, R * 0.955):
            arts.append(ax.add_patch(Arc((cx, cy), 2 * r, 2 * r, theta1=ang(span[1]), theta2=ang(span[0]), color=INK, lw=1.3, zorder=9)))
        for i in range(round(span[0] * 10), round(span[1] * 10) + 1):
            L = 0.09 if i % 10 == 0 else 0.065 if i % 5 == 0 else 0.045
            a, b = polar(cx, cy, R, ang(i / 10)), polar(cx, cy, R * (1 + L), ang(i / 10))
            arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=k * (1.8 if i % 10 == 0 else 1.1), zorder=9)
            if i % (10 * step) == 0:
                q = polar(cx, cy, R * 1.145, ang(i / 10))
                arts.append(ax.text(*q, str(i // 10), ha="center", va="center", fontsize=fs, rotation=ang(i / 10) - 90, zorder=9))
        for m in range(math.ceil(span[0] * K), math.floor(span[1] * K) + 1):
            L = 0.09 if m % 10 == 0 else 0.065 if m % 5 == 0 else 0.045
            a, b = polar(cx, cy, R * 0.955, ang(m / K)), polar(cx, cy, R * (0.955 - L), ang(m / K))
            arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=k * (1.8 if m % 10 == 0 else 1.1), zorder=9)
            if m % (10 * step) == 0:
                q = polar(cx, cy, R * 0.8, ang(m / K))
                arts.append(ax.text(*q, str(m), ha="center", va="center", fontsize=fs, rotation=ang(m / K) - 90, zorder=9))
        return arts
    ax.add_patch(Circle((0, 0), 3.4, fc="#f8fafc", ec=INK, lw=LW * 1.3))
    scales(0, 0, 2.55, 34, (97.0, 102.6), FONT - 5, 0.6)
    ax.plot([0, 0], [-0.6, 2.75], color=ACCENT, lw=2.6, zorder=10)
    ax.add_patch(Circle((0, 0), 0.16, fc=INK, zorder=11))
    ax.text(0, -1.2, "кПа — внешняя шкала\nмм рт. ст. — внутренняя", ha="center", va="center", fontsize=FONT - 6, color=MUTED)
    zx, zy, zr = 7.6, 0, 3.4
    c = Circle((zx, zy), zr, fc="white", ec=INK, lw=LW, zorder=8)
    ax.add_patch(c)
    arts = scales(zx, zy - 8.2, 8.6, 14.5, (98.2, 101.6), FONT + 2, 1.2)
    arts += ax.plot([zx, zx], [-4, zy + 1.15], color=ACCENT, lw=5, zorder=10)
    for art in arts:
        if hasattr(art, "get_text") and art.get_text() in ("101", "760"):    # упираются в край лупы
            art.set_visible(False)
        art.set_clip_on(True)
        art.set_clip_path(c.get_path(), c.get_transform())
    a = polar(zx, zy, zr, 135)
    ax.annotate("", xy=(0.75, 2.95), xytext=a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, mutation_scale=16), zorder=12)
    ax.set_xlim(-3.6, 11.2)
    ax.set_ylim(-3.6, 3.6)
    save(fig, out("t19_barometer_998"))

# Шприц с манометром (корпус и шприц — как в t19_manometer_94), показание 196 мм рт. ст.
if want("t19_manometer_196"):
    fig, ax = dv.canvas_px(1687, 959)
    hx = [552 + (1130 - 552) * t / 60 for t in range(61)]
    hy = [150 - 128 * math.sin(math.pi * t / 60) ** 0.45 for t in range(61)]
    ax.plot(hx, hy, color=dv.DARK, lw=17, solid_capstyle="butt", zorder=1)
    ax.plot(hx, hy, color="#64748b", lw=13, solid_capstyle="butt", zorder=1.1)
    for x_ in (552, 1130):
        ax.add_patch(Rectangle((x_ - 18, 146), 36, 11, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((467, 447), 171, 261, fc="#bfdbfe", ec="none", zorder=1))
    ax.add_patch(Rectangle((467, 400), 171, 47, fc="#64748b", ec=dv.DARK, lw=1.4, zorder=2))
    ax.add_patch(Rectangle((467, 157), 171, 551, fc="none", ec=dv.DARK, lw=2, zorder=3))
    for i in range(26):
        y = 163 + i * 15.7
        big = i % 5 == 0
        ax.plot([467, 545 if big else 513], [y, y], color=dv.DARK, lw=2 if big else 1.4, zorder=3)
        if big and i:
            ax.text(551, y, f"{i * 2}" + ("ml" if i == 25 else ""), ha="left", va="center", fontsize=FONT + 3,
                    family="DejaVu Serif", color=dv.DARK, zorder=3)
    ax.add_patch(FancyBboxPatch((398, 696), 309, 33, boxstyle="round,pad=0,rounding_size=6", fc="#e2e8f0", ec=dv.DARK, lw=1.6, zorder=2))
    ax.add_patch(Rectangle((521, 729), 64, 18, fc=dv.DARK, zorder=2))
    ax.add_patch(Rectangle((541, 747), 22, 205, fc=dv.DARK, zorder=2))
    dv.manometer_body(ax, 1129, 157, bulge=0.5)
    dv.gauge(ax, 1129, 399, 134, 196, FONT - 8)
    ia = dv.inset_px(fig, ax, 760, 600, 1118, 950)
    ia.add_patch(Rectangle((760, 600), 358, 350, fc="#2563eb", ec="none"))
    dv.gauge(ia, 790, 928, 134 * 2.4, 196, FONT + 4, lw_k=2.0, lab_r=0.68)
    ax.add_patch(FancyBboxPatch((760, 600), 358, 350, boxstyle="round,pad=0,rounding_size=8", fc="none", ec=dv.DARK, lw=2, zorder=8))
    save(fig, out("t19_manometer_196"))

# Манометр (0–300 мм рт. ст.) справа, увеличенный фрагмент слева внизу, показание 244 мм рт. ст.
if want("t19_manometer_244"):
    fig, ax = dv.canvas_px(1500, 1250)
    ax.add_patch(Rectangle((985, 560), 270, 330, fc="#2563eb", ec=dv.DARK, lw=2, zorder=1))
    ax.add_patch(Rectangle((1090, 890), 60, 90, fc="#64748b", ec=dv.DARK, lw=2, zorder=1))
    ax.add_patch(Rectangle((1100, 980), 40, 220, fc="#cbd5e1", ec=dv.DARK, lw=2, zorder=1))
    ax.add_patch(Circle((1120, 345), 315, fc="#94a3b8", ec=dv.DARK, lw=2.4, zorder=2))
    dv.gauge(ax, 1120, 345, 285, 244, FONT + 1, lw_k=1.5, lab_r=0.68, family="DejaVu Sans")
    ax.text(1120, 245, "мм рт. ст.", ha="center", va="center", fontsize=FONT - 5, color=dv.DARK, zorder=4)
    ia = dv.inset_px(fig, ax, 40, 480, 740, 1180)
    ia.add_patch(Rectangle((40, 480), 700, 700, fc="#94a3b8", ec="none"))
    dv.gauge(ia, 190, 760, 510, 244, FONT + 10, lw_k=2.2, lab_r=0.68, family="DejaVu Sans")
    ax.add_patch(FancyBboxPatch((40, 480), 700, 700, boxstyle="round,pad=0,rounding_size=8", fc="none", ec=dv.DARK, lw=2.4, zorder=8))
    save(fig, out("t19_manometer_244"))

# Цепь: батарейка 1, реостат 2, ключ 3, амперметр 4 (1 А), вольтметр 5 (2,6 В) с лупами
if want("t19_circuit_battery_26V"):
    fig, ax = dv.canvas_px(1700, 1330)
    vp, vm = dv.meter(ax, 735, 45, "V", 0, 6, 1, 0.2, {v: str(v) for v in range(7)}, 2.6)
    bp, bm = dv.battery(ax, 760, 620)
    ap, am = dv.meter(ax, 160, 760, "A", 0, 2, 0.5, 0.05, {0: "0", 0.5: "0,5", 1: "1", 1.5: "1,5", 2: "2"}, 1.0)
    rl, rr = dv.rheostat(ax, 760, 1130, 330, "")
    dv.box3d(ax, 1300, 880, 146, 14, d=30, up=14, z=2, lw=1.4)       # ключ замкнут: ток идёт
    for px in (1325, 1425):
        ax.add_patch(Rectangle((px - 9, 846), 18, 30, fc="white", ec=INK, lw=1.4, zorder=4))
    ax.plot([1318, 1452], [852, 852], color="#3b82f6", lw=6, solid_capstyle="round", zorder=5)
    f0, dv.FONT = dv.FONT, dv.FONT + 12        # цифры в лупах должны читаться на телефоне
    dv.zoom(ax, 1400, 265, 240, 1.6, 3.4, 1, 0.2, {2: "2", 3: "3"}, 2.6, letter=None, arrow_to=(1015, 150), span_deg=20)
    dv.zoom(ax, 300, 390, 130, 0.7, 1.3, 0.5, 0.05, {1: "1"}, 1.0, letter=None, arrow_to=(290, 775), span_deg=20)
    dv.FONT = f0
    dv.wire(ax, bp, (bp[0], 520), (690, 520), (690, vp[1]), vp)
    dv.wire(ax, bm, (bm[0], 520), (1050, 520), (1050, vm[1]), vm)
    dv.wire(ax, bp, (bp[0], 560), (110, 560), (110, ap[1]), ap)
    dv.wire(ax, am, (560, am[1]), (560, rl[1]), rl)
    dv.wire(ax, rr, (1560, rr[1]), (1560, 870), (1434, 866))
    dv.wire(ax, (1316, 866), (1220, 866), (1220, 560), (bm[0], 560), bm)
    for x, y, n in ((835, 860, 1), (930, 1220, 2), (1490, 960, 3), (485, 850, 4), (690, 95, 5)):
        dv.num_badge(ax, x, y, n, r=26, fs=FONT + 4)
    save(fig, out("t19_circuit_battery_26V"))
