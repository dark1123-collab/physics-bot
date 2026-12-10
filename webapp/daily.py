"""Задача дня: одна на всех в каждый день (по Москве), своя для ЕГЭ и ОГЭ. Бесплатно.

Задача берётся из первой части: сначала номер, потом задача в нём — так номера с большим банком
(ОГЭ №6) не выпадают чаще других. Выбор детерминирован датой, поэтому у всех одна и та же задача.
Ответ идёт через обычный /api/answer (засчитывается в серию и статистику).

GET /api/daily?exam=ege|oge
"""
import hashlib
from functools import lru_cache
from datetime import datetime, timedelta

from aiohttp import web

import core
from questions import QUESTION_INDEX, TRACKS

MSK = timedelta(hours=3)


def today_msk(now: datetime | None = None) -> datetime:
    """Начало сегодняшнего дня по Москве — в UTC."""
    now = now or datetime.utcnow()
    return datetime.combine((now + MSK).date(), datetime.min.time()) - MSK


@lru_cache(maxsize=None)
def _pools(exam: str) -> tuple:
    sections = [s for s in TRACKS[exam]["sections"].values() if s.get("group") == "part1"]
    pools = [tuple(sorted(q["id"] for q in s["questions"] if q.get("id") in QUESTION_INDEX)) for s in sections]
    return tuple(p for p in pools if p)


def daily_qid(exam: str, day: datetime) -> str:
    pools = _pools(exam)
    h = int(hashlib.sha256(f"{exam}:{(day + MSK).date().isoformat()}".encode()).hexdigest(), 16)
    pool = pools[h % len(pools)]
    return pool[(h // len(pools)) % len(pool)]


def daily_stats(qid: str, since: datetime, user_id: int) -> dict:
    """Первый ответ каждого пользователя на задачу сегодня: сколько решали, сколько верно, как ответил ты."""
    conn = core.connect()
    rows = conn.execute(
        "SELECT user_id, correct FROM answers WHERE question_id = ? AND created_at >= ? ORDER BY id",
        (qid, since.isoformat()),
    ).fetchall()
    conn.close()
    first: dict[int, int] = {}
    for uid, correct in rows:
        first.setdefault(uid, correct)
    mine = first.get(user_id)
    return {
        "solvers": len(first),
        "correct_pct": round(100 * sum(first.values()) / len(first)) if first else None,
        "done": None if mine is None else {"correct": bool(mine)},
    }


async def api_daily(request: web.Request) -> web.Response:
    uid = request.app["auth"](request)["id"]
    exam = "oge" if request.query.get("exam") == "oge" else "ege"
    day = today_msk()
    qid = daily_qid(exam, day)
    payload = request.app["question_payload"](qid, "quiz")
    return web.json_response({
        "exam": exam,
        "date": (day + MSK).strftime("%d.%m"),
        "origin": payload["origin"],
        "question": payload,
        **daily_stats(qid, day, uid),
    })


def add_routes(app: web.Application) -> None:
    app.router.add_get("/api/daily", api_daily)
