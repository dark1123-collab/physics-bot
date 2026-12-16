"""WebP-копии рисунков для мини-приложения: images/*.png → images/*.webp (без потерь, в ~3 раза легче).

Бот по-прежнему шлёт PNG. Приложение отдаёт WebP, только если копия сделана из текущего PNG:
в images/webp.json хранится хэш исходника и размеры. Запускать после любой правки рисунков:

    python tools/make_webp.py
"""
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "images")
MANIFEST = os.path.join(IMAGES, "webp.json")


def sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def convert(name: str) -> tuple[str, dict]:
    src = os.path.join(IMAGES, name)
    im = Image.open(src)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if im.mode in ("LA", "P") or "transparency" in im.info else "RGB")
    im.save(os.path.splitext(src)[0] + ".webp", "WEBP", lossless=True, method=6)
    return name, {"sha": sha(src), "w": im.width, "h": im.height}


def main() -> None:
    manifest = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    names = sorted(n for n in os.listdir(IMAGES) if n.lower().endswith(".png"))
    todo = [n for n in names
            if manifest.get(n, {}).get("sha") != sha(os.path.join(IMAGES, n))
            or not os.path.exists(os.path.join(IMAGES, os.path.splitext(n)[0] + ".webp"))]
    for n in list(manifest):
        if n not in names:
            del manifest[n]
    with ProcessPoolExecutor() as pool:
        for name, meta in pool.map(convert, todo):
            manifest[name] = meta
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"рисунков: {len(names)}, пересобрано WebP: {len(todo)}")


if __name__ == "__main__":
    sys.exit(main())
