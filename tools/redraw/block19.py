"""Блок 19: картинки вариантов ОГЭ (демоверсии и тренировочные ФИПИ) — новые задачи.

Графики и схемы — в пикселях оригинала (px.new), наш стиль; рисованные иллюстрации (кувшины, схема установки №17)
оставляем как в оригинале, только обрезаем поля. Оригиналы — inbox/«… ОГЭ …_files».
Запуск: python tools/redraw/block19.py [имя …]; результат — tools/redraw/preview/ (имена как в images/).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageChops  # noqa: E402

import px  # noqa: E402
from px import D, arrow, dash, line, tx  # noqa: E402
from style import save  # noqa: E402

_argv, sys.argv = sys.argv, [sys.argv[0], "__none__"]
import block09 as b09  # noqa: E402  (только помощники: при импорте ничего не рисует)
sys.argv = _argv
grid, axes, texts, wires, resistor, battery, ammeter, K = (b09.grid, b09.axes, b09.texts, b09.wires, b09.resistor,
                                                           b09.battery, b09.ammeter, b09.K)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
INBOX = r"C:/Users/PC/Downloads/inbox/"
DEMO26 = INBOX + "done/Пробный вариант ОГЭ 2026 от ФИПИ  Демоверсия_files/"
DEMO27 = INBOX + "Пробный вариант ОГЭ 2027 от ФИПИ  Демоверсия_files/"
SBLUE = "#3b82f6"
ONLY = set(sys.argv[1:])


def want(name):
    return not ONLY or name in ONLY


def done(fig, name):
    save(fig, os.path.join(OUT, name + ".png"))


def crop(src, name, pad=30):
    """Иллюстрация как в оригинале: срезаем белые поля."""
    im = Image.open(src).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    x0, y0, x1, y1 = box
    im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad))).save(
        os.path.join(OUT, name + ".png"))


# ОГЭ 2026 демо №5: два кувшина на солнце, второй накрыт тёмной тканью
if want("o5_jugs_black_cloth"):
    crop(DEMO26 + "105624.png", "o5_jugs_black_cloth")

# ОГЭ 2026 демо №17: рычаг, два груза на 10 см и один на 15 см слева, сила F на 10 см справа
if want("o17_lever_10_15"):
    crop(DEMO26 + "81309.png", "o17_lever_10_15")

# ОГЭ 2026 демо №8: t(Q), m = 0,5 кг; нагрев 0…1, плавление 1…4, жидкость 4…5,8 (·10⁵ Дж)
if want("o8_melt_graph_1_4"):
    fig, ax = px.new((520, 10, 1970, 880), k=1.55)
    O = (690, 775)
    sx = (1569 - 868) / 4
    X = lambda q: O[0] + sx * q  # noqa: E731
    yf = 365
    arrow(ax, (O[0], O[1]), (1915, O[1]), lw=1.6, ms=22, z=3)
    arrow(ax, (O[0], O[1]), (O[0], 12), lw=1.6, ms=22, z=3)
    for q in range(1, 6):
        line(ax, [(X(q), O[1] - 22), (X(q), O[1] + 22)], lw=1.6, z=3, cap="butt")
    top = lambda q: yf if q <= 4 else yf - (yf - 42) * (q - 4) / ((1673 - X(4)) / sx)  # noqa: E731
    for q in range(1, 6):
        dash(ax, [(X(q), O[1] - 24), (X(q), top(q) + 4)], color=D, lw=1.4, on=7, off=6, z=2)
    line(ax, [(O[0], 565), (X(1), yf), (X(4), yf), (1673, 42)], color=SBLUE, lw=3.2, z=4)
    for q in range(0, 6):
        tx(ax, (X(q) - (40 if q == 0 else 0), 842), str(q), fs=19)
    tx(ax, (1815, 842), r"$Q$, $10^5$ Дж", fs=19)
    tx(ax, (590, 50), r"$t$, °C", fs=19)
    done(fig, "o8_melt_graph_1_4")


# ═════════════ Демоверсия ОГЭ 2027 ═════════════

# №7: лёгкий рычаг AB, опора; F1 на конце A (плечо 25 см), F2 на конце B (плечо 15 см), обе вниз
if want("o7_lever_F1_F2"):
    fig, ax = px.new((540, 10, 1990, 700), k=K(2558))
    A, B = 670, 1826
    O = A + (B - A) * 25 / 40
    Y = 100
    line(ax, [(A, Y), (B, Y)], lw=3.0, z=4)
    px.poly(ax, [(O, Y), (O - 60, 228), (O + 60, 228)], fc="white", ec=D, lw=2.6, z=3)
    arrow(ax, (A, Y), (A, Y + 340), lw=3.0, ms=30, z=5)
    arrow(ax, (B, Y), (B, Y + 565), lw=3.0, ms=30, z=5)
    texts(ax, [(648, 45, "$A$"), (1845, 45, "$B$"), (575, 420, r"$\vec F_1$"), (1905, 640, r"$\vec F_2$")], 30)
    done(fig, "o7_lever_F1_F2")

# №8: t(Q) при остывании, 400 → 200 °C, отдано 200 кДж (m = 4 кг, c = 250)
if want("o8_graph_400_200"):
    fig, ax = px.new((540, 10, 1100, 410))
    O = (642, 357)
    XS, YS = [642, 783, 923], [357, 286, 216, 147, 77]
    grid(ax, XS, YS[::-1])
    axes(ax, O, 1083, 18, 1.4, 20)
    for y in YS[1:]:
        line(ax, [(O[0] - 7, y), (O[0] + 7, y)], lw=1.4, z=3, cap="butt")
    for x in XS[1:]:
        line(ax, [(x, O[1] - 7), (x, O[1] + 7)], lw=1.4, z=3, cap="butt")
    line(ax, [(642, 77), (923, 216)], color=SBLUE, lw=2.6, z=4)
    for p in ((642, 77), (923, 216)):
        px.dot(ax, p, 7, color=SBLUE)
    texts(ax, [(612, 390, "0"), (783, 390, "100"), (923, 390, "200"), (1048, 390, "$Q$, кДж"), (590, 32, "$t$, °C")]
          + [(625, y, str(v), D, "right") for y, v in zip(YS[1:], (100, 200, 300, 400))], 16)
    done(fig, "o8_graph_400_200")

# №9: батарея из двух элементов, лампа; R1 с A1 и R2 с A2 параллельно
if want("o9_lamp_A1_A2"):
    fig, ax = px.new((560, 5, 1880, 860), k=K(2622))
    T, M, Bt, L, N, X = 102, 485, 777, 628, 715, 1774
    wires(ax, [(L, T), (818, T)], [(858, T), (963, T)], [(1006, T), (X, T), (X, 215)], [(X, 365), (X, Bt)],
          [(L, T), (L, M), (828, M)], [(1163, M), (1405, M)], [(1555, M), (X, M)],
          [(N, M), (N, Bt), (828, Bt)], [(1163, Bt), (1405, Bt)], [(1555, Bt), (X, Bt)], lw=2.0)
    battery(ax, 858, 12, 195, 818, 66, 138, lw=2.0)
    battery(ax, 1006, 12, 195, 963, 66, 138, lw=2.0)
    resistor(ax, 828, 422, 1163, 547, lw=2.0)
    resistor(ax, 828, 713, 1163, 838, lw=2.0)
    ammeter(ax, (1480, M), 75, "$A_1$", 30, lw=2.0)
    ammeter(ax, (1480, Bt), 75, "$A_2$", 30, lw=2.0)
    px.ball(ax, (X, 290), 75, fc="white", ec=D, lw=2.0, z=4)
    d = 75 / 2 ** 0.5
    line(ax, [(X - d, 290 - d), (X + d, 290 + d)], lw=2.0, z=5)
    line(ax, [(X - d, 290 + d), (X + d, 290 - d)], lw=2.0, z=5)
    for p in ((N, M), (X, M)):
        px.dot(ax, p, 14)
    texts(ax, [(1000, 365, "$R_1$"), (1000, 655, "$R_2$")], 30)
    done(fig, "o9_lamp_A1_A2")

# №10: собирающая линза на клетке (клетка = 2 см): точка A, луч параллельно оси через F = 8 см, второй луч
if want("o10_lens_grid_8cm"):
    S = 60
    C = lambda x, y: (40 + S * x, 40 + S * (5 - y))  # noqa: E731  клетки: x 0…18, y −6…5, ось y = 0
    fig, ax = px.new((10, 10, 40 + S * 18 + 30, 40 + S * 11 + 30))
    grid(ax, [C(i, 0)[0] for i in range(19)], [C(0, j)[1] for j in range(5, -7, -1)], color="#b8c0c8")
    line(ax, [C(0, 0), C(18, 0)], lw=2.0, z=3)
    for y0, y1 in ((0, 4.1), (0, -4.1)):
        arrow(ax, C(9, y0), C(9, y1), lw=2.0, ms=24, z=4, style="-|>")
    R = "#2563eb"
    line(ax, [C(1, -2), C(9, -2), C(18, 2.5)], color=R, lw=2.2, z=5)
    line(ax, [C(1, -2), C(9, 3), C(18, 1.875)], color=R, lw=2.2, z=5)
    for p0, p1 in ((C(5, -2), C(5.3, -2)), (C(15, 1), C(15.3, 1.15)), (C(4.6, 0.25), C(4.9, 0.4375)),
                   (C(12.6, 2.55), C(12.9, 2.5125))):
        arrow(ax, p0, p1, color=R, lw=0.1, ms=22, z=6)
    px.dot(ax, C(1, -2), 6, color=R)
    line(ax, [C(13, -1), C(14, -1)], lw=2.2, z=6, cap="butt")
    for x in (13, 14):
        line(ax, [(C(x, 0)[0], C(0, -1)[1] - 9), (C(x, 0)[0], C(0, -1)[1] + 9)], lw=2.2, z=6, cap="butt")
    texts(ax, [(C(8.6, 0)[0], C(0, -0.45)[1], "$O$"), (C(0.7, 0)[0], C(0, -2.45)[1], "$A$"),
               (C(13.5, 0)[0], C(0, -1.5)[1], "2 см")], 20)
    done(fig, "o10_lens_grid_8cm")

# №18: температура кипения воды от давления: 0,5 атм — 80 °C, 1 атм — 100 °C, 2 атм — 120 °C
if want("o18_boiling_curve"):
    import numpy as np
    fig, ax = px.new((150, 5, 940, 330), k=0.8)
    O = (358, 242)
    P = lambda p, t: (O[0] + 130.5 * p, O[1] - 1.61 * t)  # noqa: E731
    axes(ax, O, 722, 8, 1.6, 18)
    # монотонная кривая через (0; 0), (0,5; 80), (1; 100), (2; 120): кусочно-кубическая Эрмита
    K_ = [(0.0, 0.0, 240.0), (0.5, 80.0, 60.0), (1.0, 100.0, 28.0), (2.0, 120.0, 14.0)]
    pts = []
    for (x0, y0, m0), (x1, y1, m1) in zip(K_, K_[1:]):
        h = x1 - x0
        for u in np.linspace(0, 1, 40):
            h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
            pts.append(P(x0 + h * u, h00 * y0 + h10 * h * m0 + h01 * y1 + h11 * h * m1))
    line(ax, pts, color=SBLUE, lw=3.0, z=4)
    for p, t in ((0.5, 80), (1, 100), (2, 120)):
        dash(ax, [P(0, t), P(p, t), P(p, 0)], color="#9aa4ad", lw=1.4, on=6, off=5, z=2)
    for t in (50, 80, 100, 120):
        line(ax, [(O[0] - 6, P(0, t)[1]), (O[0] + 6, P(0, t)[1])], lw=1.4, z=3, cap="butt")
    for p in (0.5, 1, 2):
        line(ax, [(P(p, 0)[0], O[1] - 6), (P(p, 0)[0], O[1] + 6)], lw=1.4, z=3, cap="butt")
    texts(ax, [(358, 268, "0"), (427, 268, "0,5"), (488, 268, "1"), (619, 268, "2"), (705, 268, "$p$, атм"),
               (318, 14, "$t$, °C")] + [(342, P(0, t)[1], str(t), D, "right") for t in (50, 80, 100, 120)], 13)
    tx(ax, (540, 312), "Зависимость температуры кипения воды от давления (1 атм ≈ 10⁵ Па)", fs=12)
    done(fig, "o18_boiling_curve")
