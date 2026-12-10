"""Персональный план по слабым номерам (Premium).

Каждый номер оцениваем по последним ответам в нём (не больше RECENT): слабый, средний, сильный или
«не проверен» (меньше MIN_ANSWERS ответов). Потери — сколько первичных баллов номер «недодаёт»:
вес номера × доля ошибок (ЕГЭ — по баллам за номер, ОГЭ — пока все номера весом 1; у непроверенных
номеров считаем половину). План на сегодня — три номера с наибольшими потерями, по DAILY_GOAL задач.
План фиксируется на день (по Москве), чтобы не прыгал, пока решаешь.

GET /api/plan?exam=ege|oge
"""
import json
import re

from aiohttp import web

import core
from questions import QUESTION_INDEX, TRACKS
from webapp import answers as ans
from webapp import daily

RECENT = 20
MIN_ANSWERS = 3
DAILY_GOAL = 5
PLAN_SIZE = 3


def init_table() -> None:
    conn = core.connect()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS study_plan (user_id INTEGER NOT NULL, day TEXT NOT NULL, exam TEXT NOT NULL, "
        "sections TEXT NOT NULL, PRIMARY KEY (user_id, day, exam))"
    )
    conn.commit()
    conn.close()


def number_of(key: str) -> int:
    return int(re.match(r"task(\d+)", key).group(1))


def weight(exam: str, n: int) -> int:
    return (ans.EGE_MAX if exam == "ege" else ans.OGE_MAX).get(n, 1)


def number_key(qid: str | None, section: str, exam: str) -> str | None:
    """Номер, к которому относится ответ: по самому вопросу (так засчитываются и «Хард марафон», и бот),
    а у старых записей без id вопроса — по ключу раздела."""
    if qid in QUESTION_INDEX:
        track, key, _ = QUESTION_INDEX[qid]
    else:
        track, _, key = section.partition(":")
    return key if track == exam and key.startswith("task") else None


def _rows(user_id: int, since: str | None = None) -> list[tuple]:
    conn = core.connect()
    sql = "SELECT question_id, section, correct FROM answers WHERE user_id = ?"
    args: tuple = (user_id,)
    if since:
        sql, args = sql + " AND created_at >= ?", (user_id, since)
    rows = conn.execute(sql + " ORDER BY id DESC", args).fetchall()
    conn.close()
    return rows


def numbers_state(user_id: int, exam: str) -> list[dict]:
    recent: dict[str, list[int]] = {}
    for qid, section, correct in _rows(user_id):
        key = number_key(qid, section, exam)
        if key:
            lst = recent.setdefault(key, [])
            if len(lst) < RECENT:
                lst.append(correct)
    out = []
    for key, s in TRACKS[exam]["sections"].items():
        if not s.get("group") in ("part1", "part2") or not s["questions"]:
            continue
        n = number_of(key)
        r = recent.get(key, [])
        acc = sum(r) / len(r) if r else None
        if len(r) < MIN_ANSWERS:
            status, loss = "new", 0.5 * weight(exam, n)
        else:
            status = "weak" if acc < 0.6 else "mid" if acc < 0.8 else "strong"
            loss = weight(exam, n) * (1 - acc)
        out.append({"key": key, "n": n, "title": core_title(s), "part2": s["group"] == "part2",
                    "answered": len(r), "pct": None if acc is None else round(100 * acc),
                    "status": status, "loss": round(loss, 2), "max": weight(exam, n)})
    return out


def core_title(section: dict) -> str:
    # «№5 Механика» без значков (как в сетке номеров)
    return re.sub(r"^[^\w№]+", "", section["title"]).strip()


def pick(states: list[dict]) -> list[str]:
    """Три номера: сначала проверенные слабые и средние — по потерям; потом непроверенные первой части
    по порядку, и только затем второй (новичку не начинать с №26). Сильные не берём."""
    def order(s):
        if s["status"] != "new":
            return (0, -s["loss"], s["n"])
        return (1 if not s["part2"] else 2, s["n"])
    cand = sorted((s for s in states if s["status"] != "strong"), key=order)
    return [s["key"] for s in cand[:PLAN_SIZE]]


def todays_plan(user_id: int, exam: str, states: list[dict]) -> list[str]:
    day = (daily.today_msk() + daily.MSK).date().isoformat()
    conn = core.connect()
    row = conn.execute("SELECT sections FROM study_plan WHERE user_id = ? AND day = ? AND exam = ?",
                       (user_id, day, exam)).fetchone()
    if row:
        conn.close()
        return json.loads(row[0])
    keys = pick(states)
    conn.execute("INSERT OR REPLACE INTO study_plan (user_id, day, exam, sections) VALUES (?, ?, ?, ?)",
                 (user_id, day, exam, json.dumps(keys)))
    conn.commit()
    conn.close()
    return keys


def done_today(user_id: int, exam: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for qid, section, _ in _rows(user_id, daily.today_msk().isoformat()):
        key = number_key(qid, section, exam)
        if key:
            out[key] = out.get(key, 0) + 1
    return out


async def api_plan(request: web.Request) -> web.Response:
    uid = request.app["auth"](request)["id"]
    exam = "oge" if request.query.get("exam") == "oge" else "ege"
    states = numbers_state(uid, exam)
    weak = sum(1 for s in states if s["status"] == "weak")
    if not request.app["premium"](uid):
        return web.json_response({"premium": False, "exam": exam, "weak": weak})
    by_key = {s["key"]: s for s in states}
    done = done_today(uid, exam)
    today = [{**by_key[k], "done": min(done.get(k, 0), DAILY_GOAL), "goal": DAILY_GOAL}
             for k in todays_plan(uid, exam, states) if k in by_key]
    lost = sum(s["loss"] for s in states if s["status"] != "new")
    return web.json_response({
        "premium": True, "exam": exam, "weak": weak, "today": today,
        "completed": sum(1 for t in today if t["done"] >= t["goal"]),
        "numbers": sorted(states, key=lambda s: s["n"]),
        "lost": round(lost), "total": 45 if exam == "ege" else 39,
        "unchecked": sum(1 for s in states if s["status"] == "new"),
    })


def add_routes(app: web.Application) -> None:
    init_table()
    app.router.add_get("/api/plan", api_plan)
