"""Лабораторные приборы «как на картинке»: координаты в пикселях оригинала, ось y вниз.

canvas_px(w, h) → fig, ax с перевёрнутой осью y; дальше функции рисуют по координатам оригинала,
чтобы расположение совпадало с ним один в один.
"""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

from style import FONT, INK, _num

BODY = "#cbd5e1"     # светлая грань
SIDE = "#64748b"     # тёмная боковая грань
TOP = "#e2e8f0"
COIL_DARK = "#334155"
RED = "#dc2626"
BLUE = "#3b82f6"
GREEN = "#16a34a"


def canvas_px(w, h, scale=150):
    fig, ax = plt.subplots(figsize=(w / scale, h / scale))
    fig.subplots_adjust(0, 0, 1, 1)
    fig._px = True
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def box3d(ax, x, y, w, h, d=30, up=20, fc=BODY, side=SIDE, top=TOP, lw=1.6, z=2, rounded=0):
    """Ящик: передняя грань (x, y, w, h), глубина d вправо и up вверх."""
    ax.add_patch(Polygon([(x, y), (x + d, y - up), (x + w + d, y - up), (x + w, y)], fc=top, ec=INK, lw=lw,
                         zorder=z))
    ax.add_patch(Polygon([(x + w, y), (x + w + d, y - up), (x + w + d, y + h - up), (x + w, y + h)], fc=side,
                         ec=INK, lw=lw, zorder=z))
    if rounded:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rounded}", fc=fc, ec=INK,
                                    lw=lw, zorder=z + 0.1))
    else:
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=INK, lw=lw, zorder=z + 0.1))


def wire(ax, *pts, r=10):
    """Провод по точкам с чуть скруглёнными углами."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la = math.dist(a, b)
        lc = math.dist(b, c)
        k1 = min(r, la / 2) / la if la else 0
        k2 = min(r, lc / 2) / lc if lc else 0
        p1 = (b[0] + (a[0] - b[0]) * k1, b[1] + (a[1] - b[1]) * k1)
        p2 = (b[0] + (c[0] - b[0]) * k2, b[1] + (c[1] - b[1]) * k2)
        for i in range(9):
            t = i / 8
            out.append(((1 - t) ** 2 * p1[0] + 2 * t * (1 - t) * b[0] + t * t * p2[0],
                        (1 - t) ** 2 * p1[1] + 2 * t * (1 - t) * b[1] + t * t * p2[1]))
    out.append(pts[-1])
    xs, ys = zip(*out)
    ax.plot(xs, ys, color=INK, lw=2.0, zorder=6, solid_capstyle="round", solid_joinstyle="round")


def battery(ax, x, y, w=148, h=170, d=32):
    box3d(ax, x, y, w, h, d=d, up=20, z=2)
    for tx in (x + 42, x + 135):
        ax.add_patch(Rectangle((tx - 5, y - 18), 10, 16, fc=TOP, ec=INK, lw=1.2, zorder=4))
    ax.plot([x + 37, x + 140], [y - 10, y - 10], color=INK, lw=1.2, zorder=3)
    ax.text(x + 37, y + 28, "+", color=RED, ha="center", va="center", fontsize=FONT + 10, fontweight="bold",
            zorder=4)
    ax.text(x + 120, y + 26, "−", color=BLUE, ha="center", va="center", fontsize=FONT + 10, fontweight="bold",
            zorder=4)
    return (x + 42, y - 18), (x + 135, y - 18)


def key(ax, x, y, w=176, d=30):
    """Ключ на подставке: плита (x, y) — левый верхний угол передней грани."""
    box3d(ax, x, y, w - d, 14, d=d, up=14, z=2, lw=1.4)
    for px in (x + 25, x + 36, x + 120, x + 130):
        ax.add_patch(Rectangle((px - 4, y - 24), 8, 20, fc="white", ec=INK, lw=1.2, zorder=4))
    ax.add_patch(Rectangle((x + 58, y - 34), 26, 32, fc="white", ec=INK, lw=1.2, zorder=4))
    ax.plot([x + 30, x + 70], [y - 72, y - 22], color=BLUE, lw=5, solid_capstyle="round", zorder=5)
    ax.plot([x + 30, x + 70], [y - 72, y - 22], color=INK, lw=0.8, zorder=5)
    ax.plot([x + 54, x + 90], [y - 18, y - 30], color=BLUE, lw=4, zorder=5)


def coil(ax, x, y, w, label=None, step=6, color=COIL_DARK, label_dy=50):
    """Проволочный резистор на подставке. (x, y) — левый верхний угол основания, w — ширина основания."""
    box3d(ax, x, y, w - 28, 18, d=28, up=14, z=2, lw=1.4)
    cx1, cx2 = x + 22, x + w - 40
    ax.add_patch(Rectangle((cx1, y - 58), cx2 - cx1, 44, fc="#cbd5e1", ec="none", zorder=3))
    xx = cx1 + 2
    while xx < cx2:
        ax.plot([xx, xx], [y - 60, y - 13], color=color, lw=max(0.9, step * 0.3), solid_capstyle="round",
                zorder=3.5)
        xx += step
    for px in (x + 10, x + w - 38):
        ax.add_patch(Polygon([(px, y - 8), (px, y - 80), (px + 24, y - 95), (px + 24, y - 20)], fc="white", ec=INK,
                             lw=1.4, zorder=4))
    rx = x + w - 26
    ax.add_patch(Rectangle((rx - 2, y - 66), 20, 8, fc="white", ec=INK, lw=1.2, zorder=5))
    ax.add_patch(Rectangle((rx - 2, y - 38), 20, 8, fc="white", ec=INK, lw=1.2, zorder=5))
    if label:
        ax.text(x + (w - 28) / 2, y + label_dy, label, ha="center", va="center", fontsize=FONT + 4,
                fontweight="bold", zorder=5)
    return (x + 10, y - 40), (rx + 18, y - 62), (rx + 18, y - 34)


def rheostat(ax, x, y, w, label):
    """Реостат: (x, y) — низ левой стойки, w — расстояние между стойками."""
    for px, flip in ((x, 1), (x + w, -1)):
        ax.add_patch(Polygon([(px, y), (px, y - 95), (px + 24, y - 108), (px + 24, y - 12)], fc="white", ec=INK,
                             lw=1.4, zorder=4))
        ax.add_patch(Polygon([(px - 28 * flip if flip > 0 else px, y), (px + 24, y - 12),
                              (px + 50 if flip < 0 else px + 24, y - 12), (px + 22 if flip < 0 else px - 4, y)],
                             fc="white", ec=INK, lw=1.2, zorder=3))
    ax.add_patch(FancyBboxPatch((x + 12, y - 52), w - 2, 44, boxstyle="round,pad=0,rounding_size=18", fc=COIL_DARK,
                                ec=INK, lw=1.4, zorder=3))
    for xx in range(int(x + 16), int(x + w + 8), 3):
        ax.plot([xx, xx], [y - 50, y - 10], color="#475569", lw=0.6, zorder=3.2)
    ax.plot([x + 10, x + w + 10], [y - 70, y - 70], color="#94a3b8", lw=4, zorder=4.5)
    sx = x + w * 0.47
    ax.add_patch(Polygon([(sx - 25, y - 72), (sx + 15, y - 72), (sx + 25, y - 80), (sx - 15, y - 80)], fc=TOP,
                         ec=INK, lw=1.2, zorder=5))
    ax.add_patch(Rectangle((sx - 25, y - 72), 40, 14, fc="#94a3b8", ec=INK, lw=1.2, zorder=5))
    ax.add_patch(Rectangle((sx - 9, y - 58), 10, 30, fc="#94a3b8", ec=INK, lw=1.2, zorder=5))
    ax.add_patch(Circle((x + w + 10, y - 72), 3, fc=INK, zorder=6))
    for ty in (y - 58, y - 28):
        ax.add_patch(Rectangle((x + w + 12, ty - 4), 20, 8, fc="white", ec=INK, lw=1.2, zorder=6))
    ax.text(x + w / 2 + 10, y + 45, label, ha="center", va="center", fontsize=FONT + 4, fontweight="bold")
    return (x - 4, y - 28), (x + w + 32, y - 58)


def _pt(cx, cy, R, th):
    return cx + R * math.sin(th), cy - R * math.cos(th)


def scale_arc(ax, cx, cy, R, vmin, vmax, span, major, minor, labels, needle, fs, tick=14, clip=None,
              lab_out=22, lw_major=1.6, lw_minor=1.1, needle_r=(0.2, 0.97), needle_lw=2.2):
    """Дуговая шкала: значения vmin..vmax на угле ±span (рад) от вертикали. labels — {значение: текст}."""
    arts = []

    def ang(v):
        return -span + 2 * span * (v - vmin) / (vmax - vmin)

    n = round((vmax - vmin) / minor)
    for k in range(n + 1):
        v = vmin + k * minor
        is_major = abs(v / major - round(v / major)) < 1e-6
        L = tick if is_major else tick * 0.6
        th = ang(v)
        a, b = _pt(cx, cy, R, th), _pt(cx, cy, R + L, th)
        arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=lw_major if is_major else lw_minor, zorder=8)
    for v, s in labels.items():
        th = ang(v)
        q = _pt(cx, cy, R + tick + lab_out, th)
        arts.append(ax.text(q[0], q[1], s, ha="center", va="center", fontsize=fs, rotation=-math.degrees(th),
                            zorder=8))
    th = ang(needle)
    a, b = _pt(cx, cy, R * needle_r[0], th), _pt(cx, cy, (R + tick) * needle_r[1], th)
    arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=needle_lw, solid_capstyle="round", zorder=9)
    if clip is not None:
        for art in arts:
            art.set_clip_path(clip.get_path(), clip.get_transform())
            art.set_clip_on(True)
    return arts


def meter(ax, x, y, letter, vmin, vmax, major, minor, labels, needle, w=245, h=305, d=30):
    """Стрелочный прибор: корпус (x, y, w, h), окно шкалы, панель с клеммами «+» слева и «−» справа.
    Возвращает координаты клемм."""
    box3d(ax, x, y, w, h, d=d, up=22, z=2, rounded=8)
    wx, wy, ww, wh = x + 13, y + 20, w - 26, 145
    win = FancyBboxPatch((wx, wy), ww, wh, boxstyle="round,pad=0,rounding_size=14", fc="white", ec=INK, lw=1.4,
                         zorder=3)
    ax.add_patch(win)
    cx, cy, R = wx + ww / 2, wy + wh + 30, 140
    scale_arc(ax, cx, cy, R - 18, vmin, vmax, math.radians(40), major, minor, labels, needle,
              FONT - 3 if all("," not in t for t in labels.values()) else FONT - 7, tick=11, clip=win, lab_out=17, lw_major=1.2, lw_minor=0.8, needle_r=(0.25, 0.98), needle_lw=1.6)
    ax.text(cx, wy + 88, letter, ha="center", va="center", fontsize=FONT + 1, zorder=8)
    ax.plot([cx - 9, cx + 9], [wy + 100, wy + 100], color=INK, lw=1.4, zorder=8)
    px, py = x + 15, y + 182
    ax.add_patch(FancyBboxPatch((px, py), w - 30, 112, boxstyle="round,pad=0,rounding_size=8", fc="white", ec=INK,
                                lw=1.4, zorder=3))
    terms = []
    for tx, sign, col in ((x + 45, "+", RED), (x + 182, "−", BLUE)):
        ax.add_patch(Polygon([(tx - 9, y + 240), (tx + 18, y + 226), (tx + 26, y + 236), (tx + 1, y + 250)],
                             fc=COIL_DARK, ec=INK, lw=1, zorder=4))
        ax.add_patch(Circle((tx + 22, y + 231), 9, fc=COIL_DARK, ec=INK, lw=1, zorder=4))
        ax.add_patch(Circle((tx - 3, y + 243), 11, fc=COIL_DARK, ec=INK, lw=1, zorder=5))
        ax.add_patch(Circle((tx - 3, y + 243), 4, fc=INK, zorder=6))
        ax.text(tx + 10, y + 270, sign, color=col, ha="center", va="center", fontsize=FONT + 10, fontweight="bold",
                zorder=5)
        terms.append((tx - 3, y + 243))
    return terms


def zoom(ax, cx, cy, r, vmin, vmax, major, minor, labels, needle, letter=None, arrow_to=None, span_deg=26):
    """Увеличенный фрагмент шкалы в зелёном круге со стрелкой-указателем к прибору."""
    circ = Circle((cx, cy), r, fc="white", ec=GREEN, lw=2.6, zorder=10)
    ax.add_patch(circ)
    R = 3.2 * r
    acy = cy - 0.2 * r + R
    for art in scale_arc(ax, cx, acy, R, vmin, vmax, math.radians(span_deg), major, minor, labels, needle, FONT + 1,
                         tick=20, clip=circ, lab_out=26, lw_major=2.0, lw_minor=1.6, needle_r=(0.6, 0.985),
                         needle_lw=3):
        art.set_zorder(11)
    if letter:
        t = ax.text(cx - 0.5 * r, cy + 0.28 * r, letter, ha="center", va="center", fontsize=FONT + 9, zorder=11,
                    fontweight="bold")
        t.set_clip_path(circ.get_path(), circ.get_transform())
        ax.plot([cx - 0.5 * r - 15, cx - 0.5 * r + 15], [cy + 0.48 * r, cy + 0.48 * r], color=INK, lw=2.5, zorder=11)
    if arrow_to:
        a = math.radians(205)
        sx, sy = cx + r * math.cos(a) * 1.0, cy - r * math.sin(a) * 1.0
        ax.plot(sx, sy, "o", color=GREEN, ms=5, zorder=12)
        ax.annotate("", xy=arrow_to, xytext=(sx, sy),
                    arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.2, mutation_scale=18, shrinkA=0, shrinkB=0),
                    zorder=12)


# ───────── ЕГЭ №19: лампа со свечением и школьный прибор с полочкой клемм ─────────
# Координаты сняты с оригинала t19_ammeter_two_scales (1687×879); dx, dy — сдвиг всей детали.
LAMP_YEL = "#f6d06f"
GLOW = "#fbe3a3"
DARK = "#0f1f2c"
GREEN_N = "#16a34a"


def glow_lamp(ax, dx=0, dy=0):
    cx, cy = 335 + dx, 470 + dy
    pts = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        r = 205 if k % 2 == 0 else 135
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ax.add_patch(Polygon(pts, fc=GLOW, ec="none", zorder=1))
    bx, by, R = 333 + dx, 478 + dy, 118
    outline = []
    for k in range(0, 181, 6):                       # верхняя полуокружность колбы
        a = math.radians(180 + k)
        outline.append((bx + R * math.cos(a), by + R * math.sin(a)))
    right = [(bx + 118, by + 10), (bx + 108, by + 60), (bx + 88, by + 110), (bx + 72, by + 150), (bx + 70, by + 180),
             (bx + 68, by + 190), (bx + 50, by + 200), (bx - 50, by + 200), (bx - 68, by + 190), (bx - 70, by + 180),
             (bx - 72, by + 150), (bx - 88, by + 110), (bx - 108, by + 60), (bx - 118, by + 10)]
    ax.add_patch(Polygon(outline + right, closed=True, fc=LAMP_YEL, ec=DARK, lw=1.6, zorder=2,
                         joinstyle="round"))
    # нить накала
    ax.plot([bx - 22, bx - 42, bx - 45, bx - 30, bx, bx + 30, bx + 45, bx + 42, bx + 25],
            [by + 195, by + 60, by + 10, by - 25, by - 32, by - 25, by + 10, by + 60, by + 195],
            color=DARK, lw=1.4, zorder=3)
    ax.add_patch(Rectangle((bx - 53, by + 200), 102, 26, fc="white", ec=DARK, lw=1.4, zorder=3))
    ax.plot([bx - 53, bx + 49], [by + 213, by + 213], color=DARK, lw=1.0, zorder=3)
    ax.add_patch(Polygon([(bx - 63, by + 226), (bx + 59, by + 226), (bx + 70, by + 248), (bx + 70, by + 322),
                          (bx - 73, by + 322), (bx - 73, by + 248)], fc=DARK, ec=DARK, zorder=3))
    ax.add_patch(Rectangle((bx - 173, by + 322), 340, 68, fc=DARK, ec=DARK, zorder=3))
    terms = []
    for tx in (bx - 120, bx + 112):
        ax.add_patch(Polygon([(tx - 25, by + 264), (tx + 25, by + 264), (tx + 19, by + 320), (tx - 19, by + 320)],
                             fc="#64748b", ec=DARK, lw=1.4, zorder=4))
        terms.append((tx, by + 266))
    for sgn, tx in ((-1, bx - 140), (1, bx + 132)):            # хвостики проводов
        xs = [tx + sgn * t for t in range(0, 110, 4)]
        ys = [by + 300 + 14 * math.sin(t / 110 * 2 * math.pi) * (-1) for t in range(0, 110, 4)]
        ax.plot(xs, ys, color=DARK, lw=6, solid_capstyle="round", zorder=3.5)
    return terms


def thick_wire(ax, pts, alpha=1.0, z=7):
    """Толстый тёмный провод по точкам (со скруглением)."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        r = 40
        k1, k2 = min(r, la / 2) / la, min(r, lc / 2) / lc
        p1 = (b[0] + (a[0] - b[0]) * k1, b[1] + (a[1] - b[1]) * k1)
        p2 = (b[0] + (c[0] - b[0]) * k2, b[1] + (c[1] - b[1]) * k2)
        for i in range(13):
            t = i / 12
            out.append(((1 - t) ** 2 * p1[0] + 2 * t * (1 - t) * b[0] + t * t * p2[0],
                        (1 - t) ** 2 * p1[1] + 2 * t * (1 - t) * b[1] + t * t * p2[1]))
    out.append(pts[-1])
    xs, ys = zip(*out)
    ax.plot(xs, ys, color=DARK, lw=7, solid_capstyle="round", solid_joinstyle="round", alpha=alpha, zorder=z)


def school_meter(ax, dx, dy, letter, scales, needle, terminals, shelf_labels=None, italic_letter=False):
    """Корпус с аркой-окном и полочкой клемм. scales — [(vmin, vmax, major, minor, labels, outside)];
    needle — значение по первой шкале. terminals — x-координаты клемм (до сдвига) . Возвращает верх клемм."""
    X = lambda x: x + dx      # noqa: E731
    Y = lambda y: y + dy      # noqa: E731
    ax.add_patch(Polygon([(X(640), Y(47)), (X(712), Y(10)), (X(1160), Y(10)), (X(1180), Y(35)), (X(1180), Y(600)),
                          (X(1120), Y(650)), (X(1118), Y(47))], fc=SIDE, ec=DARK, lw=1.6, zorder=1))
    ax.add_patch(FancyBboxPatch((X(630), Y(47)), 488, 560, boxstyle="round,pad=0,rounding_size=14", fc=BODY,
                                ec=DARK, lw=1.6, zorder=1.5))
    win = [(X(655), Y(375))]
    for k in range(0, 101):
        t = k / 100
        x = 655 + 443 * t
        y = 160 - 75 * math.sin(math.pi * t) ** 0.55
        win.append((X(x), Y(y)))
    win.append((X(1098), Y(375)))
    wp = Polygon(win, closed=True, fc="white", ec=DARK, lw=1.6, zorder=2, joinstyle="round")
    ax.add_patch(wp)
    cx, cy, R = X(876), Y(420), 232
    span = math.radians(47)
    for vmin, vmax, major, minor, labels, outside in scales:
        def ang(v, vmin=vmin, vmax=vmax):
            return -span + 2 * span * (v - vmin) / (vmax - vmin)
        n = round((vmax - vmin) / minor)
        for k in range(n + 1):
            v = vmin + k * minor
            mj = abs(v / major - round(v / major)) < 1e-6
            th = ang(v)
            r1, r2 = (R, R + (24 if mj else 16)) if outside else (R - (14 if mj else 0), R + (24 if mj else 16))
            if not outside:
                continue
            a, b = _pt(cx, cy, r1, th), _pt(cx, cy, r2, th)
            ax.plot([a[0], b[0]], [a[1], b[1]], color=DARK, lw=2.4 if mj else 1.8, zorder=3)
        for v, s in labels.items():
            th = ang(v)
            q = _pt(cx, cy, R + 40 if outside else R - 18, th)
            ax.text(q[0], q[1], s, ha="center", va="center", fontsize=FONT - 4, rotation=-math.degrees(th), zorder=3,
                    color=DARK)
    vmin, vmax = scales[0][0], scales[0][1]
    th = -span + 2 * span * (needle - vmin) / (vmax - vmin)
    a, b = _pt(cx, cy, 45, th), _pt(cx, cy, R + 20, th)
    ln, = ax.plot([a[0], b[0]], [a[1], b[1]], color=GREEN_N, lw=2.4, zorder=4)
    ln.set_clip_path(wp.get_path(), wp.get_transform())
    ax.text(X(873), Y(290), letter, ha="center", va="center", fontsize=FONT + 14, zorder=3, color=DARK,
            fontweight="normal" if italic_letter else "bold", style="italic" if italic_letter else "normal",
            family="DejaVu Serif" if italic_letter else None)
    if not italic_letter:
        ax.plot([X(853), X(893)], [Y(312), Y(312)], color=DARK, lw=2, zorder=3)
    # полочка
    ax.add_patch(Polygon([(X(602), Y(535)), (X(632), Y(500)), (X(1100), Y(500)), (X(1122), Y(520)), (X(1122), Y(650)),
                          (X(1085), Y(662))], fc=SIDE, ec=DARK, lw=1.6, zorder=4))
    ax.add_patch(FancyBboxPatch((X(602), Y(532)), 488, 130, boxstyle="round,pad=0,rounding_size=12", fc=BODY,
                                ec=DARK, lw=1.6, zorder=4.2))
    tops = []
    for i, tx in enumerate(terminals):
        ax.add_patch(Ellipse((X(tx), Y(513)), 88, 24, fc="#475569", ec="none", zorder=4.1))
        if i < (len(terminals) if shelf_labels is None else len(terminals)):
            pass
    for tx in terminals[:2]:
        ax.add_patch(Polygon([(X(tx) - 33, Y(445)), (X(tx) + 35, Y(445)), (X(tx) + 28, Y(520)), (X(tx) - 26, Y(520))],
                             fc="#64748b", ec=DARK, lw=1.6, zorder=8))
        ax.add_patch(Polygon([(X(tx) + 35, Y(445)), (X(tx) + 45, Y(440)), (X(tx) + 38, Y(512)), (X(tx) + 28, Y(520))],
                             fc="#475569", ec=DARK, lw=1.2, zorder=8))
        tops.append((X(tx), Y(445)))
    if len(terminals) > 2:
        ax.add_patch(Ellipse((X(terminals[2]), Y(515)), 60, 18, fc=DARK, ec="none", zorder=4.3))
    if shelf_labels:
        for tx, s in zip(terminals, shelf_labels):
            ax.add_patch(FancyBboxPatch((X(tx) - 32, Y(543)), 64, 28, boxstyle="round,pad=0,rounding_size=5",
                                        fc=TOP, ec=DARK, lw=1.2, zorder=4.4))
            ax.text(X(tx), Y(557), s, ha="center", va="center", fontsize=FONT - 4, zorder=4.5, color=DARK)
    return tops, (cx, cy, R, span)


def zoom_lens(ax, zx, zy, zr, arc, scales, needle, k, center_v, arrow_to, fs=FONT + 2, oy=0.0):
    """Лупа: шкала прибора (cx, cy, R, span) увеличена в k раз около значения center_v."""
    cx, cy, R, span = arc
    circ = Circle((zx, zy), zr, fc="white", ec=DARK, lw=2, zorder=10)
    ax.add_patch(circ)
    arts = []
    vmin, vmax = scales[0][0], scales[0][1]
    th_c = -span + 2 * span * (center_v - vmin) / (vmax - vmin)
    ref = _pt(cx, cy, R, th_c)

    def T(p):
        return zx + (p[0] - ref[0]) * k, zy + oy * zr + (p[1] - ref[1]) * k

    for vmin, vmax, major, minor, labels, outside in scales:
        n = round((vmax - vmin) / minor)
        for i in range(n + 1):
            v = vmin + i * minor
            mj = abs(v / major - round(v / major)) < 1e-6
            th = -span + 2 * span * (v - vmin) / (vmax - vmin)
            if outside:
                a, b = T(_pt(cx, cy, R, th)), T(_pt(cx, cy, R + (24 if mj else 16), th))
                arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=DARK, lw=2.4, zorder=11)
        for v, s in labels.items():
            th = -span + 2 * span * (v - vmin) / (vmax - vmin)
            q = T(_pt(cx, cy, R + 40 if outside else R - 18, th))
            if math.dist(q, (zx, zy)) > zr - 20:
                continue
            arts.append(ax.text(q[0], q[1], s, ha="center", va="center", fontsize=fs, rotation=-math.degrees(th),
                                zorder=11, color=DARK))
    vmin, vmax = scales[0][0], scales[0][1]
    th = -span + 2 * span * (needle - vmin) / (vmax - vmin)
    a, b = T(_pt(cx, cy, 45, th)), T(_pt(cx, cy, R + 20, th))
    arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=GREEN_N, lw=3.2, zorder=11)
    for art in arts:
        art.set_clip_path(circ.get_path(), circ.get_transform())
    a = math.radians(192)
    sx, sy = zx + zr * math.cos(a), zy - zr * math.sin(a)
    ax.plot(sx, sy, "o", color=DARK, ms=4, zorder=12)
    ax.annotate("", xy=arrow_to, xytext=(sx, sy),
                arrowprops=dict(arrowstyle="-|>", color=DARK, lw=2, mutation_scale=18, shrinkA=0, shrinkB=0),
                zorder=12)


# ───────── манометр 0–300 мм рт. ст. (0 внизу, по часовой; 160 вверху) ─────────
def gauge(ax, cx, cy, r, value, fs, clip=None, lw_k=1.0, lab_r=0.66, vrange=(0, 300), labels=None,
          family="DejaVu Serif", needle=True, minor=True, lab_dy=0):
    """Круглая шкала манометра в пикселях (y вниз). θ от верха по часовой: 180° + 1,125°·v."""
    arts = []

    def P(rad, v):
        th = math.radians(180 + 1.125 * v)
        return cx + rad * math.sin(th), cy - rad * math.cos(th)

    circ = Circle((cx, cy), r, fc="white", ec=DARK, lw=2 * lw_k, zorder=3)
    ax.add_patch(circ)
    arts.append(circ)
    ax.add_patch(Circle((cx, cy), r * 0.985, fc="none", ec=DARK, lw=1.2 * lw_k, zorder=3))
    for v in range(vrange[0], vrange[1] + 1, 2):
        if v % 20 == 0:
            r1, w, c = 0.80, 1.6, DARK
        elif v % 10 == 0:
            r1, w, c = 0.86, 1.3, DARK
        else:
            if not minor:
                continue
            r1, w, c = 0.90, 1.0, "#64748b"
        a, b = P(r * r1, v), P(r * 0.97, v)
        arts += ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=w * lw_k, zorder=4)
        if v % 20 == 0 and (labels is None or v in labels):
            q = P(r * lab_r, v)
            arts.append(ax.text(q[0], q[1] + lab_dy, str(v), ha="center", va="center", fontsize=fs, color=DARK, zorder=4,
                                family=family, clip_on=True))
    if not needle:
        return arts
    a, b = P(-r * 0.22, value), P(r * 0.9, value)
    th = math.radians(180 + 1.125 * value)
    nx, ny = math.cos(th), math.sin(th)                   # нормаль к стрелке (в координатах y-вниз)
    w0 = 4.5 * lw_k
    arts.append(ax.add_patch(Polygon([(a[0] + nx * w0, a[1] + ny * w0), (b[0], b[1]), (a[0] - nx * w0, a[1] - ny * w0)],
                                     fc=DARK, ec=DARK, lw=1, zorder=5)))
    hub = Circle((cx, cy), 12 * lw_k, fc=DARK, zorder=6)
    ax.add_patch(hub)
    arts.append(hub)
    if clip is not None:
        for art in arts:
            art.set_clip_path(clip.get_path(), clip.get_transform())
    return arts


def manometer_body(ax, cx, top, w_top=142, w_mid=320, bottom=557, mid_y=400, bulge=0.8):
    """Зелёный корпус манометра: узкий плоский верх, расширяется книзу, низ скруглён."""
    pts = []
    for k in range(41):                       # левая и правая стороны (кривая), низ — полуэллипс
        t = k / 40
        y = top + (mid_y - top) * t
        half = w_top / 2 + (w_mid / 2 - w_top / 2) * math.sin(t * math.pi / 2) ** bulge
        pts.append((cx + half, y))
    for k in range(1, 40):
        a = math.pi * k / 40
        pts.append((cx + w_mid / 2 * math.cos(a), mid_y + (bottom - mid_y) * math.sin(a)))
    right = pts[:41]
    left = [(2 * cx - x, y) for x, y in reversed(right)]
    ax.add_patch(Polygon(right + pts[41:] + left, closed=True, fc="#16a34a", ec=DARK, lw=2, zorder=2,
                         joinstyle="round"))


def inset_px(fig, ax, x0, y0, x1, y1):
    """Оси поверх прямоугольника (x0, y0)–(x1, y1) основного рисунка с теми же пиксельными координатами:
    всё нарисованное в них обрезается по прямоугольнику."""
    fig.canvas.draw()
    inv = fig.transFigure.inverted()
    (fx0, fy0) = inv.transform(ax.transData.transform((x0, y1)))
    (fx1, fy1) = inv.transform(ax.transData.transform((x1, y0)))
    ia = fig.add_axes([fx0, fy0, fx1 - fx0, fy1 - fy0])
    ia.set_xlim(x0, x1)
    ia.set_ylim(y1, y0)
    ia.axis("off")
    return ia


def mask_outside_circle(ax, cx, cy, r, big=4000, z=20):
    """Белая «маска» вокруг круга: всё, что нарисовано в ax вне круга, закрывается."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    n = 120
    circle = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    outer = [(cx - big, cy - big), (cx + big, cy - big), (cx + big, cy + big), (cx - big, cy + big)]
    verts = outer + [outer[0]] + circle[::-1] + [circle[0]]
    codes = [Path.MOVETO] + [Path.LINETO] * 3 + [Path.CLOSEPOLY] + [Path.MOVETO] + [Path.LINETO] * (n - 1) + \
        [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc="white", ec="none", zorder=z))
    ax.add_patch(Circle((cx, cy), r, fc="none", ec=DARK, lw=2.4, zorder=z + 1))


def num_badge(ax, x, y, n, r=30, fc="#16a34a", fs=FONT + 8):
    ax.add_patch(Circle((x, y), r, fc=fc, ec="none", zorder=12))
    ax.text(x, y + 2, str(n), ha="center", va="center", color="white", fontsize=fs, fontweight="bold",
            zorder=13)
