"""Блок 13 (финал): два графика ЕГЭ №23 в стиле ФИПИ (шрифт Times) — переводим в наш шрифт.

Рисуется в координатах оригинала (px.new(рамка)): оси, сетка, точки и подписи на тех же местах.
Результат — tools/redraw/preview/. Проверка наложением: REDRAW_EXACT=1.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px  # noqa: E402
from px import D, arrow, dash, line, tx  # noqa: E402
from style import save  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
GREEN = "#16a34a"
GRID = "#c9cfd4"
DGREY = "#64748b"
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


# p(T) запаянного сосуда: прямая через начало координат, p = 2,0·10⁴ Па при 300 К
if want("t23_pT_graph_moles"):
    fig, ax = px.new((440, 0, 1250, 497))
    O, s = (650.5, 428.5), 104.75
    GX = [O[0] + s * i for i in range(5)]
    GY = [O[1] - s * i for i in range(4)]
    for x in GX[1:]:
        line(ax, [(x, GY[-1]), (x, O[1])], color=GRID, lw=0.9, z=1, cap="butt")
    for y in GY[1:]:
        line(ax, [(O[0], y), (GX[-1], y)], color=GRID, lw=0.9, z=1, cap="butt")
    arrow(ax, O, (1224, O[1]), lw=1.2, ms=24, z=3)
    arrow(ax, O, (O[0], 14), lw=1.2, ms=24, z=3)
    for y in GY[1:]:
        line(ax, [(O[0] - 9, y), (O[0], y)], lw=1.2, z=3, cap="butt")
    T0, T1 = 290, 336

    def P(T):
        return (O[0] + (T - 290) / 10 * s, O[1] - (2.0 / 300 * T - 1.8) / 0.2 * s)
    line(ax, [P(T0), P(T1)], color=GREEN, lw=2.2, z=4, cap="butt")
    for i, v in enumerate(["1,8", "2,0", "2,2", "2,4"]):
        tx(ax, (628, GY[i]), v, fs=20, ha="right")
    for i, v in enumerate(["290", "300", "310", "320", "330"]):
        tx(ax, (GX[i], 466), v, fs=20)
    tx(ax, (1180, 466), "$T$, К", fs=20)
    tx(ax, (628, 42), "$p$, 10$^4$ Па", fs=20, ha="right")
    done(fig, "t23_pT_graph_moles")

# p ~ V: прямая из начала координат, процесс 1 → 2
if want("t23_pV_line_work"):
    fig, ax = px.new((560, 0, 1130, 522))
    O, P1, P2 = (658, 443.5), (752, 352), (971, 132)
    arrow(ax, O, (1086, O[1]), lw=1.4, ms=26, z=3)
    arrow(ax, O, (O[0], 15), lw=1.4, ms=26, z=3)
    for p in (P1, P2):
        dash(ax, [(O[0], p[1]), p, (p[0], O[1])], color=DGREY, lw=1.1, on=5, off=4, z=2)
    dash(ax, [O, P1], color=DGREY, lw=1.1, on=5, off=4, z=2)
    line(ax, [P1, P2], color=GREEN, lw=2.2, z=4)
    M = ((P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2)
    arrow(ax, (M[0] - 30, M[1] + 30.1), (M[0] + 6, M[1] - 6), color=GREEN, lw=2.2, ms=30, z=5)
    for p in (P1, P2):
        px.dot(ax, p, r=6.5, color=D, z=6)
    tx(ax, (740, 314), "1", fs=24)
    tx(ax, (969, 95), "2", fs=24)
    tx(ax, (624, 45), "$p$", fs=24)
    tx(ax, (620, 134), "$p_2$", fs=24)
    tx(ax, (620, 354), "$p_1$", fs=24)
    tx(ax, (616, 483), "0", fs=24)
    tx(ax, (752, 484), "$V_1$", fs=24)
    tx(ax, (971, 484), "$V_2$", fs=24)
    tx(ax, (1070, 481), "$V$", fs=24)
    done(fig, "t23_pV_line_work")
