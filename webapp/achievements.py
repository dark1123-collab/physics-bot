"""Достижения (Premium): считаются для всех по уже накопленным данным, показываются с Premium.

Бесплатный пользователь видит только, сколько уже заработал, — после покупки сразу открывается всё.
Каждое достижение — три ступени (бронза, серебро, золото); «Отличник пробника» — одна.

GET /api/achievements
"""
from datetime import timedelta

from aiohttp import web

import core
from questions import AGGREGATE_SECTIONS, QUESTION_INDEX, TRACKS
from questions.formula_cards import CARDS
from webapp import daily

# key, название, что считаем (подпись к «N из цели»), ступени, значок (имя SVG в app.js)
GROUPS = [
    ("streak", "Без пропусков", "Дней подряд", [3, 7, 30], "fire"),
    ("solved", "Трудолюбие", "Решено задач", [50, 300, 1000], "check"),
    ("run", "Точность", "Верных ответов подряд", [10, 25, 50], "target"),
    ("exam", "Как на экзамене", "Задач с вписанным ответом", [20, 100, 300], "pen"),
    ("sections", "Номер за номером", "Номеров пройдено целиком", [1, 5, 15], "grid"),
    ("cards", "Формулы наизусть", "Выучено карточек формул", [10, 40, 100], "cards"),
    ("daily", "Каждый день", "Решено задач дня", [3, 10, 30], "sun"),
    ("probnik", "Пробники", "Завершено пробников", [1, 3, 10], "clock"),
    ("probnik_best", "Отличник пробника", "Лучший пробник, % первичных баллов", [80], "star"),
]
DAILY_LOOKBACK_DAYS = 400


def _answers(user_id: int) -> list[tuple]:
    conn = core.connect()
    rows = conn.execute(
        "SELECT question_id, correct, created_at, mode FROM answers WHERE user_id = ? ORDER BY id", (user_id,)
    ).fetchall()
    conn.close()
    return rows


def _probniks(user_id: int) -> list[tuple]:
    conn = core.connect()
    rows = conn.execute(
        "SELECT primary_score, max_score FROM probnik_attempts WHERE user_id = ? AND finished_at IS NOT NULL",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def _daily_solved(rows: list[tuple]) -> int:
    """Сколько дней решал задачу дня (ЕГЭ или ОГЭ) именно в её день."""
    by_day: dict = {}
    for qid, _, created, _ in rows:
        if qid:
            by_day.setdefault(created[:10], set()).add(qid)
    if not by_day:
        return 0
    today = daily.today_msk()
    n = 0
    for k in range(DAILY_LOOKBACK_DAYS):
        start = today - timedelta(days=k)
        end = start + timedelta(days=1)
        # день по Москве — это кусок двух суток UTC
        seen = by_day.get(start.date().isoformat(), set()) | by_day.get(end.date().isoformat(), set())
        if not seen:
            continue
        targets = {daily.daily_qid(e, start) for e in ("ege", "oge")}
        lo, hi = start.isoformat(), end.isoformat()
        if any(q in targets and lo <= c < hi for q, _, c, _ in rows if q in seen):
            n += 1
    return n


def values(user_id: int) -> dict[str, int]:
    rows = _answers(user_id)
    run = best_run = 0
    for _, correct, _, _ in rows:
        run = run + 1 if correct else 0
        best_run = max(best_run, run)
    answered = {q for q, _, _, _ in rows if q}
    sections = 0
    for tk in ("ege", "oge", "grades_7_9"):
        for key, s in TRACKS[tk]["sections"].items():
            ids = [q["id"] for q in s["questions"] if q.get("id") in QUESTION_INDEX]
            if key not in AGGREGATE_SECTIONS and not key.startswith("theory") and ids and answered.issuperset(ids):
                sections += 1
    progress = core.card_progress(user_id)
    probs = _probniks(user_id)
    return {
        "streak": core.get_streak(user_id)["longest"],
        "solved": len(rows),
        "run": best_run,
        "exam": sum(1 for r in rows if r[3] == "exam"),
        "sections": sections,
        "cards": sum(1 for cid, (box, _) in progress.items() if cid in CARDS and box >= core.CARD_LEARNED_BOX),
        "daily": _daily_solved(rows),
        "probnik": len(probs),
        "probnik_best": max((round(100 * p / m) for p, m in probs if p is not None and m), default=0),
    }


def build(user_id: int) -> list[dict]:
    v = values(user_id)
    out = []
    for key, title, need, tiers, icon in GROUPS:  # need — подпись счётчика
        cur = v[key]
        level = sum(1 for t in tiers if cur >= t)
        nxt = tiers[level] if level < len(tiers) else None
        out.append({
            "key": key, "title": title, "icon": icon, "tiers": tiers, "level": level, "value": cur,
            "next": nxt, "label": need,
        })
    return out


def earned(items: list[dict]) -> tuple[int, int]:
    return sum(i["level"] for i in items), sum(len(i["tiers"]) for i in items)


async def api_achievements(request: web.Request) -> web.Response:
    uid = request.app["auth"](request)["id"]
    items = build(uid)
    got, total = earned(items)
    if not request.app["premium"](uid):
        # без Premium — только сколько заработано и что вообще бывает, без прогресса
        return web.json_response({"premium": False, "earned": got, "total": total,
                                  "items": [{"key": i["key"], "title": i["title"], "icon": i["icon"],
                                             "tiers": len(i["tiers"])} for i in items]})
    return web.json_response({"premium": True, "earned": got, "total": total, "items": items})


def add_routes(app: web.Application) -> None:
    app.router.add_get("/api/achievements", api_achievements)
