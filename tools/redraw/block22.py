"""Блок 22: картинки №7, №8 и №11 ЕГЭ — открытый банк ФИПИ, страницы 1–61.

Расположение, сетки и подписи — как в оригиналах (inbox, страницы банка), стиль — наш.
Запуск: python tools/redraw/block22.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.patches import Circle, Rectangle  # noqa: E402

from kit import arrow, battery, dot, meter, out, resistor, term, txt, wire  # noqa: E402
from style import ACCENT, INK, MUTED, Plot, canvas, save  # noqa: E402

ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def process(p, *pts, arrows=True, frac=0.5):
    """Ломаная процесса со стрелкой посередине каждого участка."""
    p.line(pts)
    if arrows:
        for a, b in zip(pts, pts[1:]):
            p.arrow_mid(a, b, frac=frac)


# ═════════════ №7 ═════════════
if want("t7_pV_states_4_8"):
    p = Plot((0, 5), (0, 5), size=(4.8, 4.4), grid_x=range(6), grid_y=range(6), aspect="auto")
    p.axes("V", "p")
    p.xticks([2, 4], ["2V₀", "4V₀"])
    p.yticks([2, 4], ["2p₀", "4p₀"])
    p.point(4, 2, "1", dx=0.15, dy=0.12)
    p.point(1, 4, "2", dx=0.15, dy=0.12)
    p.finish(out("t7_pV_states_4_8"))

if want("t7_pV_line_1_2_3"):
    p = Plot((0, 5), (0, 3), size=(6, 4), grid_x=range(6), grid_y=range(4), aspect="auto")
    p.axes("V", "p")
    p.xticks([1, 2, 3, 4, 5], ["V₀", "2V₀", "3V₀", "4V₀", "5V₀"])
    p.yticks([1, 2, 3], ["p₀", "2p₀", "3p₀"])
    process(p, (1, 1), (5, 3), frac=0.68)
    for x, y, n in ((1, 1, "1"), (3, 2, "2"), (5, 3, "3")):
        p.point(x, y, n, dx=-0.1, dy=0.1, ha="right")
    p.finish(out("t7_pV_line_1_2_3"))

# ═════════════ №8 ═════════════
if want("t8_boil_6kg"):
    p = Plot((0, 20), (0, 5), size=(6, 4), aspect="auto")
    p.axes("Q, 10⁵ Дж", "t")
    p.xticks([4, 8, 12, 16, 20])
    for x, y in ((4, 3.1), (8, 3.1), (12, 3.1), (16, 3.1), (20, 4.5)):
        p.guide(x, y, to_y=False)
    p.line([(0, 1.9), (4, 3.1), (16, 3.1), (20, 4.5)])
    p.finish(out("t8_boil_6kg"))

if want("t8_cooling_T_Q"):
    p = Plot((0, 80), (290, 410), size=(5.6, 4.2), y0=290, grid_x=range(0, 81, 20), grid_y=(290, 320, 350, 380, 410), aspect="auto")
    p.axes("Q, кДж", "T, К")
    p.xticks([20, 40, 60])
    p.yticks([320, 350, 380, 410])
    p.break_y(303)
    p.line([(0, 380), (68, 312)])
    p.finish(out("t8_cooling_T_Q"))

if want("t8_melting_2kg"):
    p = Plot((0, 8), (0, 2500), size=(6.2, 4), grid_x=range(9), grid_y=range(0, 2501, 500), aspect="auto")
    p.axes("Q, 10⁵ Дж", "t, °C")
    p.xticks([2, 4, 6, 8])
    p.yticks([500, 1500, 2500])
    p.line([(0, 300), (1, 1500), (6, 1500), (7.43, 2500)])
    p.finish(out("t8_melting_2kg"))

for name, nx, ny, pts in (("t8_pV_work_3_2", 6, 4, ((1, 4), (3, 2), (5, 2))),
                          ("t8_pV_work_1_2", 5, 4, ((1, 1), (3, 1), (5, 3)))):
    if want(name):
        p = Plot((0, nx), (0, ny), size=(5, 3.8), grid_x=range(nx + 1), grid_y=range(ny + 1), aspect="auto")
        p.axes("V", "p")
        process(p, *pts)
        for (x, y), n in zip(pts, "123"):
            low = name == "t8_pV_work_3_2" and n == "2"      # над точкой 2 проходит график
            p.point(x, y, n, dx=-0.08, dy=-0.12 if low else 0.12, ha="right", va="top" if low else "bottom")
        p.finish(out(name))

if want("t8_pV_two_isobars"):
    p = Plot((0, 4), (0, 1.15), size=(5.4, 4.2), grid_x=range(5), grid_y=(0, 0.25, 0.5, 0.75, 1), aspect="auto")
    p.axes("V, л", "p, 10⁵ Па")
    p.xticks([1, 2, 3, 4])
    p.yticks([0.5, 1], ["0,5", "1,0"])
    for (x1, x2, y, a, b) in ((1, 3, 0.5, "1", "2"), (1, 2, 1, "3", "4")):
        process(p, (x1, y), (x2, y))
        p.point(x1, y, a, dx=-0.06, dy=0.03, ha="right")
        p.point(x2, y, b, dx=0.06, dy=0.03)
    p.finish(out("t8_pV_two_isobars"))

if want("t8_pV_cycle_through_origin"):
    p = Plot((0, 5), (0, 4), size=(5, 4.2), aspect="auto")
    p.axes("V", "p")
    k1, k2 = 4 / 4.6, 1.6 / 4.6
    pB = 1.12
    A, B, C, D = (pB / k1, pB), (4.6, 4.0), (4.6, 1.6), (pB / k2, pB)
    p.line([(0, 0), A], color=MUTED, lw=1.2, dashed=True)
    p.line([(0, 0), D], color=MUTED, lw=1.2, dashed=True)
    process(p, A, B, C, D, A)
    for q in (A, B, C, D):
        p.point(*q)
    for x, y, n in ((2.7, 2.75, "1"), (4.85, 2.8, "2"), (4.0, 1.08, "3"), (2.2, 1.4, "4")):
        p.text(x, y, n, ha="center", va="center")
    p.finish(out("t8_pV_cycle_through_origin"))

if want("t8_pV_cycle_min_work"):
    p = Plot((0, 5), (0, 4), size=(5.4, 4.2), aspect="auto")
    p.axes("V", "p")
    A, B, C, D = (0.45, 1.2), (1.1, 3.2), (4.9, 3.2), (2.95, 1.2)
    process(p, A, B, C, D, A)
    for q in (A, B, C, D):
        p.point(*q)
    for x, y, n in ((2.9, 3.5, "1"), (4.2, 2.0, "2"), (1.7, 0.85, "3"), (0.5, 2.35, "4")):
        p.text(x, y, n, ha="center", va="center")
    p.finish(out("t8_pV_cycle_min_work"))

if want("t8_Vp_isochore_5"):
    p = Plot((0, 6), (0, 7.5), size=(5.4, 3.6), grid_x=(0, 2, 4, 6), grid_y=(0, 2.5, 5, 7.5), aspect="auto")
    p.axes("p, 10⁵ Па", "V, 10⁻³ м³")
    p.xticks([2, 4, 6])
    p.yticks([2.5, 5, 7.5], ["2,5", "5,0", "7,5"])
    process(p, (2, 5), (6, 5))
    p.point(2, 5, "1", dx=-0.1, dy=0.25, ha="right")
    p.point(6, 5, "2", dx=0.12, dy=0.25)
    p.finish(out("t8_Vp_isochore_5"))

if want("t8_VT_compression"):
    p = Plot((0, 4), (0, 2.4), size=(4.8, 4.2), aspect="auto")
    p.axes("T", "V")
    p.xticks([2], ["T₀"])
    p.yticks([1, 2], ["V₀", "2V₀"])
    p.guide(2, 2)
    p.guide(2, 1)
    process(p, (2, 2), (2, 1))
    p.point(2, 2, "1", dx=0.12, dy=0.04)
    p.point(2, 1, "2", dx=0.12, dy=-0.02, va="top")
    p.finish(out("t8_VT_compression"))

if want("t8_VT_rect_cycle"):
    p = Plot((0, 5), (0, 4), size=(5.2, 4), aspect="auto")
    p.axes("T", "V")
    A, B, C, D = (0.9, 3.2), (4.2, 3.2), (4.2, 0.9), (0.9, 0.9)
    process(p, A, B, C, D, A)
    for q in (A, B, C, D):
        p.point(*q)
    for x, y, n in ((2.6, 3.55, "1"), (4.6, 2.1, "2"), (2.6, 0.5, "3"), (0.5, 2.1, "4")):
        p.text(x, y, n, ha="center", va="center")
    p.finish(out("t8_VT_rect_cycle"))

# ═════════════ №11 ═════════════
if want("t11_I_t_16_12_4"):
    p = Plot((0, 12), (0, 20), size=(5.8, 4.2), grid_x=range(0, 13, 2), grid_y=range(0, 21, 4), aspect="auto")
    p.axes("t, с", "I, А")
    p.xticks([2, 4, 6, 8, 10, 12])
    p.yticks([4, 8, 12, 16, 20])
    p.line([(0, 16), (4, 12), (10, 12), (12, 4)])
    p.finish(out("t11_I_t_16_12_4"))

if want("t11_I_t_mA_30_20"):
    p = Plot((0, 20), (0, 30), size=(5.8, 4.2), grid_x=range(0, 21, 5), grid_y=range(0, 31, 10), aspect="auto")
    p.axes("t, с", "I, мА")
    p.xticks([5, 10, 15, 20])
    p.yticks([10, 20, 30])
    p.line([(0, 0), (5, 30), (10, 20), (15, 20), (20, 0)])
    p.finish(out("t11_I_t_mA_30_20"))


def R(ax, x, y, label=None, above=True, **kw):
    resistor(ax, x, y, **kw)
    if label:
        txt(ax, x, y + (0.42 if above else -0.44), label)


def lead(ax, x1, x2, y, label=True):
    """Подводящий провод: пунктир и стрелка тока I."""
    wire(ax, (x1, y), (x2, y), ls=(0, (4, 3)), lw=1.6)
    arrow(ax, ((x1 + x2) / 2 - 0.1, y), ((x1 + x2) / 2 + 0.25, y), color=ACCENT)
    if label:
        txt(ax, (x1 + x2) / 2 + 0.05, y + 0.32, "$I$", color=ACCENT, size=1)


if want("t11_A_parallel_3_1_5"):
    fig, ax = canvas((5.4, 4.8))
    wire(ax, (1.0, 3.0), (1.0, 3.7), (5.0, 3.7), (5.0, 2.3), (1.0, 2.3), (1.0, 3.0))
    wire(ax, (1.0, 3.0), (0.2, 3.0), (0.2, 0), (2.92, 0))
    wire(ax, (3.08, 0), (5.6, 0), (5.6, 3.0), (5.0, 3.0))
    resistor(ax, 2.2, 3.7, w=1.3, h=0.5)
    resistor(ax, 2.2, 2.3, w=1.3, h=0.5)
    resistor(ax, 0.2, 1.5, w=1.3, h=0.5, vertical=True)
    meter(ax, 4.0, 3.7, "A", r=0.4)
    battery(ax, 3.0, 0, plus="right")
    dot(ax, 1.0, 3.0)
    dot(ax, 5.0, 3.0)
    txt(ax, 2.2, 4.3, "$R_1$ = 3 Ом")
    txt(ax, 2.2, 2.9, "$R_2$ = 1 Ом")
    txt(ax, 0.65, 1.5, "$R_3$ = 5 Ом", ha="left")
    save(fig, out("t11_A_parallel_3_1_5"))


def eight(ax, lab):
    """Восемь резисторов: r — [r+r ∥ (r — (r+r ∥ r+r))]. Возвращает ключевые координаты."""
    lead(ax, -1.0, 0.0, 1.8)
    wire(ax, (0, 1.8), (1.6, 1.8), (1.6, 3.0), (7.6, 3.0), (7.6, 0.6), (7.0, 0.6))
    wire(ax, (1.6, 1.8), (1.6, 0.6), (3.6, 0.6))
    wire(ax, (3.6, 0.6), (3.6, 1.35), (7.0, 1.35), (7.0, -0.25), (3.6, -0.25), (3.6, 0.6))
    lead(ax, 7.6, 8.9, 1.8)
    for x, y in ((0.8, 1.8), (3.2, 3.0), (5.6, 3.0), (2.6, 0.6), (4.5, 1.35), (6.1, 1.35), (4.5, -0.25), (6.1, -0.25)):
        R(ax, x, y, "$r$" if lab else None)
    for q in ((1.6, 1.8), (3.6, 0.6), (7.0, 0.6), (7.6, 1.8)):
        dot(ax, *q)


# вольтметр: от входного узла до середины нижней ветви (r + r)
if want("t11_eight_V_across_two"):
    fig, ax = canvas((8.6, 4.4))
    eight(ax, True)
    wire(ax, (1.6, 0.6), (1.6, -1.35), (5.3, -1.35), (5.3, -0.25))
    dot(ax, 1.6, 0.6)
    dot(ax, 5.3, -0.25)
    meter(ax, 3.4, -1.35, "V", r=0.36)
    save(fig, out("t11_eight_V_across_two"))

# вольтметр на одном из резисторов нижней ветви
if want("t11_eight_V_across_quarter"):
    fig, ax = canvas((8.6, 4.4))
    eight(ax, False)
    wire(ax, (3.6, -0.25), (3.6, -1.2), (5.3, -1.2), (5.3, -0.25))
    dot(ax, 3.6, -0.25)
    dot(ax, 5.3, -0.25)
    meter(ax, 4.45, -1.2, "V", r=0.36)
    txt(ax, 3.85, -1.5, "+")
    txt(ax, 5.05, -1.5, "−")
    save(fig, out("t11_eight_V_across_quarter"))

# вольтметр на резисторе, стоящем перед разветвлением нижней ветви
if want("t11_eight_V_across_half"):
    fig, ax = canvas((8.6, 4.4))
    eight(ax, True)
    wire(ax, (1.85, 0.6), (1.85, -0.75), (3.35, -0.75), (3.35, 0.6))
    dot(ax, 1.85, 0.6)
    dot(ax, 3.35, 0.6)
    meter(ax, 2.6, -0.75, "V", r=0.36)
    save(fig, out("t11_eight_V_across_half"))

if want("t11_AB_half_r_2r"):
    fig, ax = canvas((7, 3.4))
    wire(ax, (0, 1), (2.0, 1), (2.0, 1.9), (6.0, 1.9), (6.0, 0.1), (2.0, 0.1), (2.0, 1))
    wire(ax, (6.0, 1), (6.7, 1))
    resistor(ax, 1.1, 1)
    txt(ax, 1.1, 1.62, r"$\dfrac{1}{2}r$")
    R(ax, 4.0, 1.9, "$2r$")
    R(ax, 3.2, 0.1, "$r$")
    R(ax, 4.8, 0.1, "$r$")
    dot(ax, 2.0, 1)
    dot(ax, 6.0, 1)
    term(ax, 0, 1)
    term(ax, 6.7, 1)
    txt(ax, -0.05, 0.6, "$A$")
    txt(ax, 6.75, 0.6, "$B$")
    save(fig, out("t11_AB_half_r_2r"))

if want("t11_AB_2_6_3_ohm"):
    fig, ax = canvas((6, 3.2))
    wire(ax, (0, 1), (2.4, 1), (2.4, 1.7), (4.6, 1.7), (4.6, 0.3), (2.4, 0.3), (2.4, 1))
    wire(ax, (4.6, 1), (5.4, 1))
    R(ax, 1.3, 1, "2 Ом")
    R(ax, 3.5, 1.7, "6 Ом")
    R(ax, 3.5, 0.3, "3 Ом", above=False)
    for x in (0, 2.4, 4.6, 5.4):
        dot(ax, x, 1)
    txt(ax, -0.1, 0.6, "$A$")
    txt(ax, 5.5, 0.6, "$B$")
    save(fig, out("t11_AB_2_6_3_ohm"))

if want("t11_A_three_r_parallel"):
    fig, ax = canvas((8, 3.2))
    wire(ax, (0, 1), (2.2, 1), (2.2, 1.8), (6.6, 1.8), (6.6, 0.1), (2.2, 0.1), (2.2, 1))
    wire(ax, (6.6, 1), (7.7, 1))
    for x, y in ((1.35, 1), (3.0, 1.8), (4.4, 1.8), (5.8, 1.8), (5.8, 0.1)):
        R(ax, x, y, "$r$")
    meter(ax, 3.6, 0.1, "A", r=0.36)
    dot(ax, 2.2, 1)
    dot(ax, 6.6, 1)
    term(ax, 0, 1)
    term(ax, 7.7, 1)
    for x in (0.3, 6.95):
        arrow(ax, (x, 1), (x + 0.4, 1), color=ACCENT)
        txt(ax, x + 0.2, 1.33, "$I$", color=ACCENT, size=1)
    save(fig, out("t11_A_three_r_parallel"))

# «Фото» цепи с цифровыми приборами: ключ, амперметр 0,8, 1 Ом, «?», 3 Ом, реостат 0–6 Ом; вольтметр 1,6 на «?»
if want("t11_circuit_digital_08_16"):
    fig, ax = canvas((9, 5))
    GR, DK = "#cbd5e1", "#64748b"

    def coil_res(x, y, w, label, slider=False):
        ax.add_patch(Rectangle((x - 0.15, y - 0.25), w + 0.3, 0.25, fc=GR, ec=INK, lw=1.2, zorder=2))
        for xx in (x, x + w):
            ax.add_patch(Rectangle((xx - 0.07, y), 0.14, 1.0, fc="white", ec=INK, lw=1.2, zorder=3))
        ax.add_patch(Rectangle((x + 0.1, y + 0.2), w - 0.2, 0.6, fc=DK, ec=INK, lw=1.0, zorder=2))
        for k in range(int((w - 0.2) / 0.09)):
            xx = x + 0.12 + k * 0.09
            ax.plot([xx, xx], [y + 0.2, y + 0.8], color="#334155", lw=0.8, zorder=2)
        if slider:
            ax.plot([x, x + w], [y + 1.0, y + 1.0], color=DK, lw=2.0, zorder=3)
            ax.add_patch(Rectangle((x + w * 0.45, y + 0.85), 0.5, 0.3, fc=GR, ec=INK, lw=1.0, zorder=4))
        txt(ax, x + w / 2, y - 0.62, label, weight="bold", size=1)

    def digital(x, y, letter, value):
        """Цифровой прибор: табло сверху, знак прибора снизу; клеммы — на уровне y."""
        ax.add_patch(Rectangle((x - 1.05, y - 0.45), 2.1, 2.1, fc=GR, ec=INK, lw=1.4, zorder=2))
        ax.add_patch(Rectangle((x - 0.9, y + 0.55), 1.8, 0.95, fc=INK, ec=INK, zorder=3))
        txt(ax, x + 0.75, y + 1.0, value, ha="right", color="white", weight="bold", size=9, family="DejaVu Sans Mono")
        ax.add_patch(Circle((x, y), 0.32, fc="white", ec=INK, lw=1.6, zorder=4))
        txt(ax, x, y, letter)
        for s in (-1, 1):
            ax.add_patch(Circle((x + s * 0.85, y), 0.09, fc=INK, ec=INK, zorder=4))

    W = dict(lw=1.6, z=1)
    Y = 3.0
    # батарея слева внизу, ключ над ней
    ax.add_patch(Rectangle((0, 0.2), 1.4, 1.5, fc=GR, ec=INK, lw=1.4, zorder=2))
    txt(ax, 0.35, 1.35, "+", color="#dc2626", weight="bold", size=6)
    txt(ax, 1.05, 1.35, "−", color="#2563eb", weight="bold", size=6)
    ax.add_patch(Rectangle((0.2, Y - 0.2), 1.6, 0.2, fc=GR, ec=INK, lw=1.2, zorder=2))
    for x in (0.4, 1.6):
        ax.add_patch(Rectangle((x - 0.08, Y), 0.16, 0.25, fc="white", ec=INK, lw=1.2, zorder=3))
    ax.plot([0.35, 1.65], [Y + 0.25] * 2, color=ACCENT, lw=4, solid_capstyle="round", zorder=4)
    wire(ax, (0.35, 1.7), (0.35, Y - 0.2), **W)
    wire(ax, (1.6, Y + 0.12), (2.75, Y + 0.12), **W)
    digital(3.6, Y + 0.12, "A", "0.8")
    wire(ax, (4.45, Y + 0.12), (13.6, Y + 0.12), **W)
    coil_res(5.3, Y - 0.38, 2.0, "1 Ом")
    coil_res(8.2, Y - 0.38, 2.0, "?")
    coil_res(11.1, Y - 0.38, 2.0, "3 Ом")
    wire(ax, (13.1, Y + 0.12), (14.0, Y + 0.12), (14.0, 0.5), (10.0, 0.5), **W)
    coil_res(6.8, 0.0, 3.2, "0–6 Ом", slider=True)
    wire(ax, (6.8, 0.5), (2.2, 0.5), (2.2, 2.05), (1.05, 2.05), (1.05, 1.7), **W)
    # вольтметр на неизвестном резисторе
    digital(9.2, 4.9, "V", "1.6")
    wire(ax, (8.35, 4.9), (7.75, 4.9), (7.75, Y + 0.12), **W)
    wire(ax, (10.05, 4.9), (10.65, 4.9), (10.65, Y + 0.12), **W)
    dot(ax, 7.75, Y + 0.12, r=0.09)
    dot(ax, 10.65, Y + 0.12, r=0.09)
    save(fig, out("t11_circuit_digital_08_16"))
