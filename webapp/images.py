"""Ссылки на рисунки для мини-приложения: WebP-копия (tools/make_webp.py), если она сделана из текущего PNG,
и размеры — чтобы место под картинку было на экране сразу, а текст не прыгал при её загрузке."""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "images")


def _load() -> dict[str, dict]:
    try:
        with open(os.path.join(IMAGES, "webp.json"), encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, ValueError):
        return {}
    fresh = {}
    for name, meta in manifest.items():
        png = os.path.join(IMAGES, name)
        webp = os.path.splitext(png)[0] + ".webp"
        try:
            with open(png, "rb") as f:
                ok = hashlib.sha256(f.read()).hexdigest()[:16] == meta["sha"]
        except OSError:
            continue
        if ok and os.path.exists(webp):
            fresh["images/" + name] = meta
    return fresh


WEBP = _load()  # «images/x.png» → {"w", "h"}; PNG, поправленный после make_webp, сюда не попадает


def url(path: str | None) -> str | None:
    if not path:
        return None
    p = path.replace("\\", "/").lstrip("/")
    if p in WEBP:
        p = os.path.splitext(p)[0] + ".webp"
    return "/" + p


def size(path: str | None) -> list[int] | None:
    meta = WEBP.get((path or "").replace("\\", "/").lstrip("/"))
    return [meta["w"], meta["h"]] if meta else None
