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

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "preview")
INBOX = r"C:/Users/PC/Downloads/inbox/"
DEMO26 = INBOX + "Пробный вариант ОГЭ 2026 от ФИПИ  Демоверсия_files/"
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
