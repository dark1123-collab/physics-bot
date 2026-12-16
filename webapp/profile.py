"""Личный профиль: шапка, цель и дата экзамена, карта номеров, итоги, пробники.

Шапку, цель, карту номеров и итоги видят все. Прогноз балла и история пробников — Premium
(без Premium приходят только флаги, что они есть, — экран показывает их под замком).

Прогноз: по каждому проверенному номеру (как в «Моём плане», последние ответы) — баллы номера × доля
верных; непроверенные номера дают 0, поэтому прогноз осторожный и растёт, когда номера проверены.
ЕГЭ — первичный балл переводим в тестовый по шкале 2026, ОГЭ — в оценку по рекомендациям Рособрнадзора 2026.

GET  /api/profile?exam=ege|oge
POST /api/profile {"exam", "goal": int|null, "date": "YYYY-MM-DD"|null}
GET  /api/scale — шкалы перевода баллов (ЕГЭ: первичные → тестовые, ОГЭ: первичные → оценка) и цели ученика
"""
import json
from datetime import date, timedelta

from aiohttp import web

import core
from questions.formula_cards import CARDS
from webapp import achievements, admin, daily, plan
from webapp import answers as ans

# ОГЭ физика 2026: перевод первичного балла (из 39) в оценку — нижние границы «3», «4», «5»
OGE_GRADES = [(30, 5), (20, 4), (10, 3)]
OGE_TOTAL = 39
EGE_TOTAL = 45
GOAL_RANGE = {"ege": (36, 100), "oge": (3, 5)}


def init_table() -> None:
    conn = core.connect()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS user_profile (user_id INTEGER NOT NULL, exam TEXT NOT NULL, goal INTEGER, "
        "exam_date TEXT, PRIMARY KEY (user_id, exam))"
    )
    conn.commit()
    conn.close()


def oge_grade(primary: int) -> int:
    return next((g for low, g in OGE_GRADES if primary >= low), 2)


def get_settings(user_id: int, exam: str) -> dict:
    conn = core.connect()
    row = conn.execute("SELECT goal, exam_date FROM user_profile WHERE user_id = ? AND exam = ?",
                       (user_id, exam)).fetchone()
    conn.close()
    return {"goal": row[0] if row else None, "date": row[1] if row else None}


def days_left(exam_date: str | None) -> int | None:
    if not exam_date:
        return None
    today = (daily.today_msk() + daily.MSK).date()
    return (date.fromisoformat(exam_date) - today).days


def forecast(states: list[dict], exam: str) -> dict:
    checked = [s for s in states if s["status"] != "new"]
    primary = round(sum(s["max"] * s["pct"] / 100 for s in checked))
    out = {"primary": primary, "max": EGE_TOTAL if exam == "ege" else OGE_TOTAL,
           "checked": len(checked), "numbers": len(states)}
    if exam == "ege":
        out["test"] = ans.test_score(primary)
    else:
        out["grade"] = oge_grade(primary)
    return out


def cards_learned(user_id: int, exam: str) -> tuple[int, int]:
    progress = core.card_progress(user_id)
    mine = [c for c in CARDS.values() if c[exam]]
    learned = sum(1 for c in mine if c["id"] in progress and progress[c["id"]][0] >= core.CARD_LEARNED_BOX)
    return learned, len(mine)


def probnik_history(user_id: int) -> list[dict]:
    """Завершённые полные варианты ЕГЭ (все 26 номеров) — по порядку, для графика."""
    conn = core.connect()
    rows = conn.execute("SELECT title, primary_score, finished_at, items FROM probnik_attempts "
                        "WHERE user_id = ? AND finished_at IS NOT NULL ORDER BY id", (user_id,)).fetchall()
    conn.close()
    out = []
    for title, p, fin, items in rows:
        if sorted(it["n"] for it in json.loads(items)) == list(range(1, 27)):
            out.append({"title": title, "primary": p, "test": ans.test_score(p), "date": fin[:10]})
    return out[-12:]


async def api_profile(request: web.Request) -> web.Response:
    user = request.app["auth"](request)
    uid = user["id"]
    exam = "oge" if request.query.get("exam") == "oge" else "ege"
    premium = request.app["premium"](uid)
    stats, streak = core.get_stats(uid), core.get_streak(uid)
    states = plan.numbers_state(uid, exam)
    settings = get_settings(uid, exam)
    got, total = achievements.earned(achievements.build(uid))
    learned, cards_total = cards_learned(uid, exam)
    history = probnik_history(uid) if exam == "ege" else []
    until = core.premium_until(uid)
    return web.json_response({
        "exam": exam,
        "name": " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x),
        "premium": premium,
        "premium_until": (until + timedelta(hours=3)).strftime("%d.%m.%Y") if until else "",
        "subscribed": core.has_active_subscription(uid),
        "goal": settings["goal"], "date": settings["date"], "days_left": days_left(settings["date"]),
        "goal_range": GOAL_RANGE[exam],
        "numbers": [{"key": s["key"], "n": s["n"], "status": s["status"], "pct": s["pct"], "title": s["title"],
                     "answered": s["answered"], "max": s["max"]} for s in sorted(states, key=lambda s: (s["n"], s["key"]))],
        "total": stats["total"], "correct": stats["correct"],
        "pct": round(100 * stats["correct"] / stats["total"]) if stats["total"] else None,
        "streak": streak["current"], "longest": streak["longest"],
        "achievements": {"earned": got, "total": total},
        "cards": {"learned": learned, "total": cards_total},
        "forecast": forecast(states, exam) if premium else None,
        "history": history if premium else None,
        "history_count": len(history),
        "admin": admin.is_admin(uid),
    })


async def api_scale(request: web.Request) -> web.Response:
    """Перевод баллов — для всех, без Premium: шкала ФИПИ и цели ученика из профиля."""
    uid = request.app["auth"](request)["id"]
    return web.json_response({
        "ege": {"scale": ans.EGE_SCALE, "pass": ans.EGE_PASS, "total": EGE_TOTAL, "goal": get_settings(uid, "ege")["goal"]},
        "oge": {"grades": [[low, g] for low, g in OGE_GRADES], "total": OGE_TOTAL, "goal": get_settings(uid, "oge")["goal"]},
    })


async def api_save(request: web.Request) -> web.Response:
    uid = request.app["auth"](request)["id"]
    body = await request.json()
    exam = "oge" if body.get("exam") == "oge" else "ege"
    goal, when = body.get("goal"), body.get("date")
    lo, hi = GOAL_RANGE[exam]
    if goal is not None and (not isinstance(goal, int) or isinstance(goal, bool) or not lo <= goal <= hi):
        raise web.HTTPBadRequest(text=f"Цель — от {lo} до {hi}")
    if when is not None:
        try:
            when = date.fromisoformat(when).isoformat()
        except (TypeError, ValueError):
            raise web.HTTPBadRequest(text="Дата в формате ГГГГ-ММ-ДД")
    conn = core.connect()
    # поле, которого нет в запросе, не трогаем (null — явная очистка)
    old = conn.execute("SELECT goal, exam_date FROM user_profile WHERE user_id = ?", (uid,)).fetchone()
    if old:
        goal = goal if "goal" in body else old[0]
        when = when if "date" in body else old[1]
    conn.execute("INSERT OR REPLACE INTO user_profile (user_id, exam, goal, exam_date) VALUES (?, ?, ?, ?)",
                 (uid, exam, goal, when))
    conn.commit()
    conn.close()
    return web.json_response({"goal": goal, "date": when, "days_left": days_left(when)})


def add_routes(app: web.Application) -> None:
    init_table()
    app.router.add_get("/api/profile", api_profile)
    app.router.add_get("/api/scale", api_scale)
    app.router.add_post("/api/profile", api_save)
