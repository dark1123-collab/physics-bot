"""Лабораторные приборы «как на картинке»: координаты в пикселях оригинала, ось y вниз.

canvas_px(w, h) → fig, ax с перевёрнутой осью y; дальше функции рисуют по координатам оригинала,
чтобы расположение совпадало с ним один в один.
"""
import math

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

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
