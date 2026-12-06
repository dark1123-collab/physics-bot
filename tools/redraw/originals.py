"""Оригиналы перерисованных картинок из истории git и листы «было | стало».

python tools/redraw/originals.py            — достаёт оригиналы в tools/redraw/orig/ и пишет orig/index.txt
python tools/redraw/originals.py sheets N   — листы сравнения по N пар (по умолчанию 4) в tools/redraw/pairs/

Оригинал — версия файла до первого коммита «Redraw …», который его изменил.
Порядок в index.txt — по блокам (коммитам), внутри блока — по имени.
"""
import os
import subprocess
import sys

import matplotlib
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = os.path.join(HERE, "orig")
PAIRS = os.path.join(HERE, "pairs")
FONT = ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf"), 22)


def git(*args, binary=False):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True,
                          text=not binary, encoding=None if binary else "utf-8").stdout


def extract():
    commits = [line.split(" ", 1) for line in git("log", "--reverse", "--format=%h %s").splitlines()]
    commits = [(h, s) for h, s in commits if s.startswith("Redraw")]
    os.makedirs(ORIG, exist_ok=True)
    seen, rows = set(), []
    for h, subj in commits:
        files = sorted(f for f in git("show", "--name-only", "--format=", h).splitlines()
                       if f.startswith("images/") and f.endswith(".png"))
        for f in files:
            if f in seen:
                continue
            seen.add(f)
            try:
                data = git("show", f"{h}^:{f}", binary=True)
            except subprocess.CalledProcessError:
                continue                      # файл появился в этом коммите — оригинала нет
            name = os.path.basename(f)
            with open(os.path.join(ORIG, name), "wb") as fh:
                fh.write(data)
            rows.append(f"{h}\t{name}\t{subj[:60]}")
    with open(os.path.join(ORIG, "index.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(rows) + "\n")
    print(f"оригиналов: {len(rows)}")


def flat(path, w, h):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    im = Image.alpha_composite(bg, im).convert("RGB")
    im.thumbnail((w, h))
    return im


def sheets(n=4):
    rows = [r.split("\t") for r in open(os.path.join(ORIG, "index.txt"), encoding="utf-8").read().splitlines() if r]
    os.makedirs(PAIRS, exist_ok=True)
    W, H = 760, 460
    for k in range(0, len(rows), n):
        part = rows[k:k + n]
        sheet = Image.new("RGB", (2 * W + 20, len(part) * (H + 40)), "white")
        d = ImageDraw.Draw(sheet)
        for i, (_, name, _) in enumerate(part):
            y = i * (H + 40)
            d.text((10, y + 6), f"{k + i + 1}. {name}   БЫЛО | СТАЛО", fill="#b91c1c", font=FONT)
            for j, path in enumerate((os.path.join(ORIG, name), os.path.join(ROOT, "images", name))):
                if os.path.exists(path):
                    im = flat(path, W - 20, H - 10)
                    sheet.paste(im, (j * (W + 20) + (W - im.width) // 2, y + 36))
            d.line([(W + 10, y + 30), (W + 10, y + H + 36)], fill="#999999", width=3)
            d.line([(0, y + H + 38), (2 * W + 20, y + H + 38)], fill="#999999", width=2)
        sheet.save(os.path.join(PAIRS, f"p{k // n + 1:03d}.png"))
    print(f"листов: {(len(rows) + n - 1) // n}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sheets":
        sheets(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        extract()
