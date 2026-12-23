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
DEMO27 = INBOX + "done/Пробный вариант ОГЭ 2027 от ФИПИ  Демоверсия_files/"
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


# ═════════════ Тренировочный вариант ОГЭ 2026 № 1 ═════════════
TR1 = INBOX + "done/Тренировочный вариант ОГЭ 2026 от ФИПИ  Вариант № 1_files/"

# №3: магнит в катушке и при выдвижении — стрелка амперметра отклоняется (иллюстрация, оставляем)
if want("o3_magnet_coil"):
    crop(TR1 + "f-oge-3-3-9.png", "o3_magnet_coil")

# №18: опыт Галилея с фонарями (иллюстрация, оставляем)
if want("o18_galileo_lanterns"):
    crop(TR1 + "393.png", "o18_galileo_lanterns", pad=8)

# №7: подвижный блок с грузом 1 (нить: потолок → под блоком → через неподвижный блок → груз 2)
if want("o7_pulleys_m1_m2"):
    fig, ax = px.new((900, 10, 1680, 1060), k=1.5)
    px.ceiling(ax, 907, 1590, 65, step=24, L=22, lw=2.4, hlw=1.8)
    r = 106
    M, F = (1204, 580), (1416, 235)
    line(ax, [(M[0] - r, 65), (M[0] - r, M[1])], lw=2.4, z=2)
    line(ax, [(M[0] + r, M[1]), (F[0] - r, F[1])], lw=2.4, z=2)
    line(ax, [(F[0] + r, F[1]), (F[0] + r, 540)], lw=2.4, z=2)
    px.ball(ax, M, r, fc="white", ec=D, lw=2.4, z=3)
    px.ball(ax, F, r, fc="white", ec=D, lw=2.4, z=3)
    px.rect(ax, 1395, 65, 42, 338, fc=D, ec=D, lw=1.0, z=4)
    px.ball(ax, F, 13, fc="white", ec="white", lw=0.5, z=5)
    px.rect(ax, 1184, 415, 40, 333, fc="white", ec=D, lw=2.2, z=4)
    px.ball(ax, M, 18, fc=D, ec=D, lw=0.5, z=5)
    line(ax, [M, (M[0], 883)], lw=2.2, z=5)
    px.rect(ax, 1145, 883, 115, 169, lw=2.4, z=4)
    px.rect(ax, 1484, 540, 76, 83, lw=2.4, z=4)
    texts(ax, [(1105, 965, "1"), (1628, 580, "2")], 30)
    done(fig, "o7_pulleys_m1_m2")

# №8: t(Q): 100 °C при Q = 0 → 400 °C при Q = 300 кДж, m = 5 кг
if want("o8_graph_100_400"):
    fig, ax = px.new((800, 10, 1770, 645), k=1.6)
    O = (958, 567)
    XS, YS = [958, 1195, 1425], [567, 460, 354, 247, 141]
    grid(ax, XS, YS[::-1])
    axes(ax, O, 1683, 15, 1.6, 22)
    line(ax, [(958, 460), (1425, 141)], color=SBLUE, lw=3.0, z=4)
    texts(ax, [(912, 615, "0"), (1195, 615, "150"), (1425, 615, "300"), (1680, 615, "$Q$, кДж"), (935, 40, "$t$, °C", D, "right")]
          + [(935, y, str(v), D, "right") for y, v in zip(YS[1:], (100, 200, 300, 400))], 17)
    done(fig, "o8_graph_100_400")

# №9: батарея (V1 параллельно), лампа, R1 и R2 последовательно, V2 на R2; три ветви параллельно
if want("o9_V1_V2_R1_R2"):
    fig, ax = px.new((660, 10, 1690, 990), k=K(2370))
    L, R, T, M, B, BV, TV = 683, 1665, 258, 509, 741, 913, 85
    wires(ax, [(L, T), (916, T)], [(956, T), (1042, T)], [(1084, T), (R, T)],
          [(842, T), (842, TV), (1135, TV)], [(1273, TV), (1318, TV), (1318, T)],
          [(L, T), (L, B), (784, B)], [(997, B), (1212, B)], [(1425, B), (R, B), (R, T)],
          [(L, M), (1161, M)], [(1299, M), (R, M)],
          [(1103, B), (1103, BV), (1248, BV)], [(1386, BV), (1531, BV), (1531, B)], lw=2.0)
    battery(ax, 956, 172, 346, 916, 228, 288, lw=2.0)
    battery(ax, 1084, 172, 346, 1042, 228, 288, lw=2.0)
    resistor(ax, 784, 696, 997, 787, lw=2.0, label="$R_1$", fs=28)
    resistor(ax, 1212, 696, 1425, 787, lw=2.0, label="$R_2$", fs=28)
    ammeter(ax, (1204, TV), 69, "$V_1$", 28, lw=2.0)
    ammeter(ax, (1317, BV), 69, "$V_2$", 28, lw=2.0)
    px.ball(ax, (1230, M), 69, fc="white", ec=D, lw=2.0, z=4)
    d = 69 / 2 ** 0.5
    line(ax, [(1230 - d, M - d), (1230 + d, M + d)], lw=2.0, z=5)
    line(ax, [(1230 - d, M + d), (1230 + d, M - d)], lw=2.0, z=5)
    for p in ((842, T), (1318, T), (L, M), (R, M), (1103, B), (1531, B)):
        px.dot(ax, p, 12)
    done(fig, "o9_V1_V2_R1_R2")

# №10: собирающая линза на клетке 1 см, четыре луча; F = 4 см
if want("o10_lens_4rays"):
    S = 60
    C = lambda x, y: (40 + S * (x + 14), 40 + S * (7 - y))  # noqa: E731  x −14…14, y −7…7, линза x = 0
    fig, ax = px.new((10, 10, 40 + S * 28 + 30, 40 + S * 14 + 30))
    grid(ax, [C(i, 0)[0] for i in range(-14, 15)], [C(0, j)[1] for j in range(7, -8, -1)], color="#b8c0c8")
    line(ax, [C(-13.9, 0), C(13.9, 0)], lw=2.2, z=3)
    for y1 in (6, -6):
        arrow(ax, C(0, 0), C(0, y1), lw=2.2, ms=24, z=4, style="-|>")
    COL = {1: "#2563eb", 2: "#16a34a", 3: "#db2777", 4: "#ea580c"}
    k3 = 4 / 7
    rays = {1: [(-10, 6), (0, -4), (12.8, -4)], 2: [(-11, 4), (0, 4), (10.3, -6.3)],
            3: [(-11.5, 3.5 * k3), (0, -8 * k3), (12.5, 4.5 * k3)], 4: [(-10, -5), (10, 5)]}
    for n, pts in rays.items():
        line(ax, [C(*p) for p in pts], color=COL[n], lw=2.4, z=5)
        x, y = pts[0]
        px.ball(ax, C(x, y), 24, fc=COL[n], ec=COL[n], lw=1.0, z=7)
        tx(ax, C(x, y), str(n), fs=15, color="white", z=8, fontweight="bold")
    for x, n in ((-8, 3), (8, 3), (-4, 1), (4, 2)):
        px.ball(ax, C(x, 0), 9, fc=COL[n], ec="white", lw=1.5, z=7)
    px.ball(ax, C(0, 0), 9, fc=D, ec="white", lw=1.5, z=7)
    tx(ax, C(0.55, -0.6), "$O$", fs=20)
    line(ax, [C(12, -5), C(13, -5)], lw=2.4, z=6, cap="butt")
    for x in (12, 13):
        line(ax, [(C(x, 0)[0], C(0, -5)[1] - 9), (C(x, 0)[0], C(0, -5)[1] + 9)], lw=2.4, z=6, cap="butt")
    tx(ax, C(12.5, -5.55), "1 см", fs=18)
    done(fig, "o10_lens_4rays")

# №16: два маятника в таблице: l = 0,25 м и 1 м, m = 100 г, T = 1 с и 2 с
if want("o16_pendulums_l_T"):
    import math
    fig, ax = px.new((12, 27, 1385, 838), k=1.0)
    line(ax, [(12, 27), (1385, 27), (1385, 838), (12, 838), (12, 27)], lw=1.8, z=3)
    line(ax, [(697, 27), (697, 838)], lw=1.8, z=3)
    line(ax, [(12, 685), (1385, 685)], lw=1.8, z=3)
    for cx, L, lab_l, lab_m in ((254, 138, (282, 210, "$l_1 = 0{,}25$ м"), (300, 343, "$m_1 = 100$ г")),
                                (1054, 413, (1076, 366, "$l_2 = 1$ м"), (1080, 630, "$m_2 = 100$ г"))):
        px.ceiling(ax, cx - 68, cx + 68, 158, step=14, L=14, lw=2.0, hlw=1.4)
        line(ax, [(cx, 158), (cx, 158 + L)], lw=1.8, z=3)
        a = math.asin(76 / L)
        arc = [(cx + L * math.sin(t), 158 + L * math.cos(t)) for t in
               [-a + 2 * a * i / 40 for i in range(41)]]
        dash(ax, arc, color=D, lw=1.4, on=6, off=6, z=2)
        px.ball(ax, (cx, 158 + L), 31, fc=D, ec=D, lw=1.0, z=4)
        tx(ax, lab_l[:2], lab_l[2], fs=15, ha="left")
        tx(ax, lab_m[:2], lab_m[2], fs=15, ha="left")
    texts(ax, [(354, 728, "Опыт 1"), (354, 795, "$T_1 = 1$ с"), (1040, 728, "Опыт 2"), (1040, 795, "$T_2 = 2$ с")], 17)
    done(fig, "o16_pendulums_l_T")


# ═════════════ Тренировочный вариант ОГЭ 2026 № 2 ═════════════
TR2 = INBOX + "done/Тренировочный вариант ОГЭ 2026 от ФИПИ  Вариант № 2_files/"
ORANGE = "#f59e0b"


def bez(p0, p1, p2, p3, n=60):
    """Кубическая кривая Безье (для проводов)."""
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


# №12: шарик холодный проходит сквозь кольцо, горячий — застревает (иллюстрация, оставляем)
if want("o12_ball_ring_heat"):
    crop(TR2 + "f-oge-11-6-3.png", "o12_ball_ring_heat")

# №16: цилиндр на динамометре в жидкостях ρ1 и ρ2 (рисунок уже в векторном стиле, оставляем)
if want("o16_cylinder_rho1_rho2"):
    crop(TR2 + "f-oge-16-1-26.1.png", "o16_cylinder_rho1_rho2")

# №7: x(t) = 2 cos(2πt/4) см, T = 4 с, t до 13 с
if want("o7_x_t_T4"):
    import math
    fig, ax = px.new((470, 5, 2100, 650), k=1.5)
    O = (642, 372)
    X = lambda t: O[0] + 100 * t  # noqa: E731
    Y = lambda x: O[1] - 107 * x  # noqa: E731
    arrow(ax, (O[0], O[1]), (2090, O[1]), lw=1.8, ms=24, z=3)
    arrow(ax, (O[0], 645), (O[0], 10), lw=1.8, ms=24, z=3)
    for t in range(2, 13, 2):
        line(ax, [(X(t), O[1] - 26), (X(t), O[1])], lw=1.8, z=3, cap="butt")
    for v in (2, 1, -1, -2):
        line(ax, [(O[0] - 24, Y(v)), (O[0], Y(v))], lw=1.8, z=3, cap="butt")
    pts = [(X(t), Y(2 * math.cos(2 * math.pi * t / 4))) for t in [13 * i / 600 for i in range(601)]]
    line(ax, pts, color=SBLUE, lw=3.4, z=4)
    texts(ax, [(X(t), 425, str(t)) for t in range(2, 13, 2)] + [(2050, 425, "$t$, с"), (560, 30, "$x$, см")]
          + [(605, Y(v), ("−" if v < 0 else "") + str(abs(v)), D, "right") for v in (2, 1, 0, -1, -2)], 22)
    done(fig, "o7_x_t_T4")

# №13: собирающая линза, предмет AB за 2F… (между F и 2F), действительное перевёрнутое увеличенное изображение A1B1
if want("o13_lens_AB_A1B1"):
    fig, ax = px.new((700, 5, 1900, 620), k=1.5)
    Y0, L, F = 324, 1216, 249
    A, h = 780, 136
    d = L - A
    f = d * F / (d - F)
    A1, h1 = L + f, h * f / d
    line(ax, [(712, Y0), (1893, Y0)], lw=2.0, z=2)
    for y1 in (12, 615):
        arrow(ax, (L, Y0), (L, y1), lw=2.0, ms=26, z=3, style="->")
    B, B1, Fl, M = (A, Y0 - h), (A1, Y0 + h1), (L - F, Y0), (L, Y0 + h1)
    line(ax, [B, B1], color=SBLUE, lw=2.4, z=4)
    line(ax, [B, M, B1], color=SBLUE, lw=2.4, z=4)

    def mid_arrow(p, q, s=0.55):
        x = p[0] + (q[0] - p[0]) * s
        y = p[1] + (q[1] - p[1]) * s
        ux, uy = (q[0] - p[0]), (q[1] - p[1])
        n = (ux * ux + uy * uy) ** 0.5
        arrow(ax, (x - ux / n * 30, y - uy / n * 30), (x, y), color=SBLUE, lw=0.1, ms=34, z=5)
    mid_arrow(B, (L, Y0), 0.5)
    mid_arrow((L, Y0), B1, 0.5)
    mid_arrow(B, M, 0.5)
    mid_arrow(M, B1, 0.5)
    arrow(ax, (A, Y0), B, color=ORANGE, lw=4.0, ms=30, z=6)
    arrow(ax, (A1, Y0), B1, color=ORANGE, lw=4.0, ms=30, z=6)
    for x in (L - F, L + F):
        px.dot(ax, (x, Y0), 9)
    texts(ax, [(A + 5, 140, "$B$"), (A - 10, 375, "$A$"), (L - F - 25, 375, "$F$"), (L + F + 12, 272, "$F$"),
               (A1 + 10, 272, "$A_1$"), (A1 + 15, 565, "$B_1$")], 30)
    done(fig, "o13_lens_AB_A1B1")

# №15: фото установки — рисуем в нашем стиле с той же раскладкой: ключ, R-1, батарея, реостат, амперметр, R-2
if want("o15_ammeter_polarity"):
    YEL, YEL_D = "#fde68a", "#b45309"
    WY, WR, WB, WK = "#eab308", "#dc2626", "#3b82f6", D
    fig, ax = px.new((90, -30, 2120, 1235), k=1.3)

    def board(x, y, w, h):
        px.rect(ax, x, y, w, h, fc=YEL, ec=YEL_D, lw=2.0, z=2)

    def jack(c, color, r=22):
        px.ball(ax, c, r, fc=color, ec=D, lw=1.8, z=7)
        px.ball(ax, c, r * 0.38, fc="#1f2937", ec=D, lw=1.0, z=8)

    def wire(pts, color):
        line(ax, pts, color=D, lw=7.0, z=5)
        line(ax, pts, color=color, lw=4.6, z=6)

    # ключ (рубильник)
    board(630, 55, 290, 150)
    jack((690, 115), WY)
    jack((865, 115), WY)
    line(ax, [(690, 115), (872, 122)], color="#9ca3af", lw=9, z=6)
    line(ax, [(690, 115), (640, 50)], color=D, lw=16, z=6)
    # R-1
    board(980, 245, 285, 135)
    px.rect(ax, 1045, 255, 150, 45, fc="white", ec=D, lw=1.6, z=3)
    tx(ax, (1120, 278), "10W4R7J", fs=9)
    tx(ax, (1120, 335), "R-1", fs=16)
    jack((1020, 275), WK)
    jack((1215, 275), WR)
    # батарея
    board(1580, 285, 520, 400)
    for i in range(4):
        px.rect(ax, 1690 + 85 * i, 330, 70, 210, fc="#334155", ec=D, lw=1.6, z=3)
        px.rect(ax, 1690 + 85 * i, 330, 70, 40, fc="#e2e8f0", ec=D, lw=1.2, z=4)
    jack((1760, 595), WR)
    jack((1960, 595), WK)
    texts(ax, [(1760, 650, "+"), (2010, 640, "−")], 22)
    # реостат
    board(110, 525, 335, 190)
    px.ball(ax, (250, 520), 70, fc="#cbd5e1", ec=D, lw=2.0, z=3)
    px.rect(ax, 100, 490, 95, 70, fc="#1f2937", ec=D, lw=1.6, z=4)
    jack((360, 480), WY)
    jack((330, 600), WB)
    # амперметр
    px.rect(ax, 560, 470, 540, 735, fc="#1f2937", ec=D, lw=2.0, z=2)
    px.rect(ax, 580, 500, 500, 400, fc="white", ec=D, lw=1.6, z=3)
    import math
    C, Rr = (840, 830), 200
    arc = [(C[0] + Rr * math.cos(math.radians(a)), C[1] - Rr * math.sin(math.radians(a))) for a in range(30, 151)]
    line(ax, arc, lw=1.6, z=4)
    for i, a in enumerate(range(150, 29, -15)):
        r0 = Rr - (22 if i % 2 == 0 else 12)
        line(ax, [(C[0] + r0 * math.cos(math.radians(a)), C[1] - r0 * math.sin(math.radians(a))),
                  (C[0] + Rr * math.cos(math.radians(a)), C[1] - Rr * math.sin(math.radians(a)))], lw=1.6, z=4)
    for i, lab in enumerate(("−0,2", "0", "0,2", "0,4", "0,6")):
        a = math.radians(150 - 30 * i)
        tx(ax, (C[0] + (Rr + 36) * math.cos(a), C[1] - (Rr + 36) * math.sin(a)), lab, fs=11)
    a0 = math.radians(127)                       # стрелка ушла левее нуля
    line(ax, [C, (C[0] + (Rr - 15) * math.cos(a0), C[1] - (Rr - 15) * math.sin(a0))], color=WR, lw=2.0, z=5)
    tx(ax, (840, 760), "A", fs=26, fontweight="bold")
    px.rect(ax, 610, 1030, 460, 115, fc="#1e3a8a", ec=D, lw=1.6, z=3)
    jack((680, 1075), WK)
    jack((850, 1075), WR)
    jack((1000, 1075), WR)
    for x, s in ((680, "−"), (850, "0,6 A"), (1000, "3 A")):
        tx(ax, (x, 1125), s, fs=12, color="white")
    # R-2
    board(1440, 940, 400, 270)
    px.rect(ax, 1540, 1000, 220, 60, fc="white", ec=D, lw=1.6, z=3)
    tx(ax, (1650, 1030), "10W5R6J", fs=9)
    tx(ax, (1700, 1120), "R-2", fs=16)
    jack((1580, 1150), WB)
    jack((1805, 1010), WR)
    # провода
    wire(bez((690, 115), (560, 60), (350, 150), (360, 480)), WY)
    wire(bez((865, 115), (900, -40), (1300, -40), (1760, 595)), WY)
    wire(bez((680, 1075), (380, 820), (560, 380), (1020, 275)), WK)
    wire(bez((330, 600), (300, 720), (470, 850), (680, 1075)), WB)
    wire(bez((1000, 1075), (1100, 950), (1500, 960), (1580, 1150)), WB)
    wire(bez((1215, 275), (1150, 560), (1250, 720), (1600, 720)) + bez((1600, 720), (1800, 720), (1820, 850), (1805, 1010))[1:], WR)
    wire(bez((1960, 595), (1900, 760), (1850, 880), (1805, 1010)), WY)
    done(fig, "o15_ammeter_polarity")
