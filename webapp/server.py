"""Сервер мини-приложения: отдаёт страницу приложения и API над теми же задачами и stats.db, что и бот.

Запуск:  python -m webapp.server            (порт WEBAPP_PORT, по умолчанию 8080, только 127.0.0.1)
Локально без Telegram: WEBAPP_DEV=1 python -m webapp.server, затем http://127.0.0.1:8080/?dev_user=1

Каждый запрос к API несёт initData из Telegram (заголовок X-Init-Data). Подпись проверяется
токеном бота — так сервер знает, что запрос пришёл от этого пользователя Telegram.
"""
import hashlib
import hmac
import json
import os
import random
import re
import time
from urllib.parse import parse_qsl

from aiohttp import web

import core
from formula_render import render_formula
from webapp import answers as ans
from webapp import probnik
from questions import AGGREGATE_SECTIONS, QUESTION_INDEX, TRACKS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "webapp", "static")
DEV = os.environ.get("WEBAPP_DEV") == "1"
# Тестировщики: могут включать себе Premium переключателем в приложении (пока нет оплаты).
TESTERS = {881618387} | {int(x) for x in os.environ.get("WEBAPP_TESTERS", "").split(",") if x.strip().isdigit()}
INIT_DATA_MAX_AGE = 24 * 3600
# Тренировка бесплатна без ограничений; Premium — пробник, свой вариант, прогноз балла, повтор ошибок.
# Лимиты можно включить обратно числом: задач в день «как на экзамене» / ошибок в «Работе над ошибками».
FREE_EXAM_PER_DAY: int | None = None
FREE_MISTAKES: int | None = None
TRACK_ORDER = ["ege", "oge", "grades_7_9"]


def bot_token() -> str:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        try:
            from local_config import BOT_TOKEN as token
        except ImportError:
            token = ""
    return token


# ───────────── проверка initData (https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app)

def check_init_data(init_data: str, token: str, now: float | None = None) -> dict | None:
    """Пользователь Telegram из initData, если подпись верна и данные не старше суток; иначе None."""
    if not init_data or not token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received = pairs.pop("hash", "")
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        return None
    try:
        if (now or time.time()) - int(pairs.get("auth_date", "0")) > INIT_DATA_MAX_AGE:
            return None
        user = json.loads(pairs.get("user", "{}"))
        return user if isinstance(user.get("id"), int) else None
    except (ValueError, TypeError):
        return None


def current_user(request: web.Request) -> dict:
    user = check_init_data(request.headers.get("X-Init-Data", ""), request.app["token"])
    if user:
        return user
    if DEV and request.query.get("dev_user", "").isdigit():
        return {"id": int(request.query["dev_user"]), "first_name": "Dev"}
    raise web.HTTPUnauthorized(text="Откройте приложение из Telegram")


# ───────────── названия без значков: «🎓 ЕГЭ» → «ЕГЭ», «⚙️ №20–22» → «№20–22»

def plain(text: str) -> str:
    return re.sub(r"^[^\wА-Яа-яЁё№]+", "", re.sub(r"\s[^\w\s№().,·–-]+\s", " ", f" {text} ")).strip()


def is_premium(user_id: int) -> bool:
    # Подписка появится вместе с оплатой звёздами; пока Premium — только переключатель тестировщика.
    return user_id in TESTERS and core.get_flag(user_id, "premium_override") == 1


def exam_left(user_id: int) -> int | None:
    """Сколько ещё задач «как на экзамене» можно сегодня; None — без лимита (Premium)."""
    if FREE_EXAM_PER_DAY is None or is_premium(user_id):
        return None
    return max(0, FREE_EXAM_PER_DAY - len(core.exam_questions_today(user_id)))


# ───────────── что отдаём клиенту

def image_url(path: str | None) -> str | None:
    if not path:
        return None
    return "/" + path.replace("\\", "/").lstrip("/")


def question_payload(qid: str, mode: str) -> dict:
    """Вопрос без ответа. В режиме экзамена — поле для ответа вместо вариантов, если ответ можно вписать."""
    track_key, section_key, q = QUESTION_INDEX[qid]
    section = TRACKS[track_key]["sections"][section_key]
    blank = ans.blank_answer(q) if mode == "exam" else None
    return {
        "id": qid,
        "origin": plain(f"{TRACKS[track_key]['title']} · {section['title']}"),
        "text": ans.question_text_for_blank(q, blank),
        "image": image_url(q.get("image")),
        "options": None if blank else q["options"],
        "kind": blank["kind"] if blank else None,
        "unit": blank["unit"] if blank else None,
        "hint": ans.hint(blank) if blank else None,
    }


def answer_payload(q: dict, correct: bool) -> dict:
    extra = []
    if q.get("formula"):
        extra.append({"title": "Формула", "url": "/" + render_formula(q["formula"]).replace("\\", "/")})
    if q.get("solution_image"):
        extra.append({"title": "Решение", "url": image_url(q["solution_image"])})
    return {
        "correct": correct,
        "correct_index": q["correct"],
        "correct_text": (ans.blank_answer(q) or {}).get("shown") or q["options"][q["correct"]],
        "explanation": q["explanation"],
        "source": q.get("source"),
        "solution": q.get("solution"),
        "solution_images": [image_url(p) for p in q.get("solution_images", [])],
        "extra_images": extra,
    }


def section_list(track_key: str, stats: dict) -> list[dict]:
    track = TRACKS[track_key]
    out = []
    for key, s in track["sections"].items():
        if key in AGGREGATE_SECTIONS or key.startswith("theory") or not s["questions"]:
            continue
        st = stats.get(core_section_key(track_key, key), {"total": 0, "correct": 0})
        out.append({
            "key": key,
            "title": plain(s["title"]),
            "button": plain(s.get("button") or s["title"]),
            "group": s.get("group"),
            # ОГЭ №20–22 — три раздела по темам: в сетке подписываем тему (раньше её давал значок).
            "tag": {"task20m": "мех", "task20t": "тепл", "task20e": "эл"}.get(key),
            "count": len(s["questions"]),
            "answered": st["total"],
            "pct": round(100 * st["correct"] / st["total"]) if st["total"] else None,
        })
    return out


def core_section_key(track_key: str, section_key: str) -> str:
    return f"{track_key}:{section_key}"


# ───────────── API

async def api_me(request: web.Request) -> web.Response:
    user = current_user(request)
    uid = user["id"]
    name = " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x)
    core.touch_user(uid, name)
    stats = core.get_stats(uid)
    streak = core.get_streak(uid)
    sections = core.get_section_stats(uid)
    weak = []
    for key, st in sections.items():
        track_key, _, section_key = key.partition(":")
        section = TRACKS.get(track_key, {}).get("sections", {}).get(section_key)
        if section and st["total"] >= 5 and section_key not in AGGREGATE_SECTIONS:
            weak.append((st["correct"] / st["total"],
                         plain(f"{TRACKS[track_key]['title']} {section.get('button') or section['title']}")))
    weak.sort()
    return web.json_response({
        "name": user.get("first_name", ""),
        "streak": streak["current"],
        "longest": streak["longest"],
        "today": core.answered_today(uid),
        "total": stats["total"],
        "correct": stats["correct"],
        "mistakes": len(core.get_mistakes(uid)),
        "exam_left": exam_left(uid),
        "exam_limit": FREE_EXAM_PER_DAY,
        "weak": [{"title": t, "pct": round(100 * p)} for p, t in weak[:2] if p < 0.75],
        "premium": is_premium(uid),
        "tester": uid in TESTERS,
    })


async def api_tester_premium(request: web.Request) -> web.Response:
    """Переключатель «я Premium / я бесплатный» — только для тестировщиков."""
    uid = current_user(request)["id"]
    if uid not in TESTERS:
        raise web.HTTPForbidden(text="Только для тестировщиков")
    body = await request.json()
    core.set_flag(uid, "premium_override", 1 if body.get("on") else 0)
    return web.json_response({"premium": is_premium(uid)})


async def api_tracks(request: web.Request) -> web.Response:
    uid = current_user(request)["id"]
    stats = core.get_section_stats(uid)
    return web.json_response([
        {"key": k, "title": plain(TRACKS[k]["title"]), "sections": section_list(k, stats)} for k in TRACK_ORDER
    ])


async def api_session(request: web.Request) -> web.Response:
    """Набор вопросов для захода: номер (track+section) или работа над ошибками (section=mistakes)."""
    uid = current_user(request)["id"]
    mode = "exam" if request.query.get("mode") == "exam" else "quiz"
    if request.query.get("section") == "mistakes":
        qids = core.get_mistakes(uid)
        if FREE_MISTAKES is not None and not is_premium(uid):
            qids = qids[:FREE_MISTAKES]
        total, done, fresh = len(qids), 0, []
        title = "Работа над ошибками"
    else:
        track = TRACKS.get(request.query.get("track", ""))
        section = track["sections"].get(request.query.get("section", "")) if track else None
        if not section:
            raise web.HTTPNotFound(text="Нет такого раздела")
        qids = [q["id"] for q in section["questions"] if q.get("id") in QUESTION_INDEX]
        # весь номер сразу: сначала задачи, которые ещё не решал (в случайном порядке), потом — давно решённые
        seen = core.last_answered(uid)
        random.shuffle(qids)
        qids.sort(key=lambda i: seen.get(i, 0))
        total, done = len(qids), sum(1 for i in qids if i in seen)
        fresh = [i for i in qids if i not in seen]
        label = section.get("button") or section["title"]
        title = plain(f"{track['title']} {label}" if section.get("group") else section["title"])
    return web.json_response({"title": title, "mode": mode, "exam_left": exam_left(uid), "exam_limit": FREE_EXAM_PER_DAY,
                              "total": total, "done": done, "fresh": fresh,
                              "questions": [question_payload(i, mode) for i in qids]})


async def api_answer(request: web.Request) -> web.Response:
    uid = current_user(request)["id"]
    body = await request.json()
    qid = body.get("id")
    if qid not in QUESTION_INDEX:
        raise web.HTTPNotFound(text="Вопрос не найден")
    track_key, section_key, q = QUESTION_INDEX[qid]
    if "typed" in body:
        blank = ans.blank_answer(q)
        errs = ans.errors(blank, body["typed"]) if blank else None
        if errs is None:
            raise web.HTTPBadRequest(text="Ответ не распознан")
        left = exam_left(uid)
        if left == 0 and qid not in core.exam_questions_today(uid):
            return web.json_response({"limit": True, "exam_left": 0, "exam_limit": FREE_EXAM_PER_DAY}, status=402)
        correct = errs == 0
    else:
        choice = body.get("choice")
        if not isinstance(choice, int) or not 0 <= choice < len(q["options"]):
            raise web.HTTPBadRequest(text="Нет такого варианта")
        correct = choice == q["correct"]
    core.record_answer(uid, core_section_key(track_key, section_key), correct, qid, "exam" if "typed" in body else None)
    streak = core.update_streak(uid)
    return web.json_response({**answer_payload(q, correct), "streak": streak, "exam_left": exam_left(uid)})


# ───────────── приложение

@web.middleware
async def no_cache_html(request: web.Request, handler):
    resp = await handler(request)
    if request.path == "/" or request.path.endswith(".html"):
        resp.headers["Cache-Control"] = "no-cache"
    return resp


async def index(request: web.Request) -> web.FileResponse:
    return web.FileResponse(os.path.join(STATIC, "index.html"))


def make_app(token: str | None = None) -> web.Application:
    app = web.Application(middlewares=[no_cache_html])
    app["token"] = bot_token() if token is None else token
    app["auth"] = current_user
    app["premium"] = is_premium
    app.router.add_get("/", index)
    app.router.add_get("/api/me", api_me)
    app.router.add_get("/api/tracks", api_tracks)
    app.router.add_get("/api/session", api_session)
    app.router.add_post("/api/answer", api_answer)
    app.router.add_post("/api/tester/premium", api_tester_premium)
    probnik.add_routes(app)
    app.router.add_static("/static", STATIC)
    app.router.add_static("/images", os.path.join(ROOT, "images"))
    os.makedirs(os.path.join(ROOT, "formula_cache"), exist_ok=True)
    app.router.add_static("/formula_cache", os.path.join(ROOT, "formula_cache"))
    return app


if __name__ == "__main__":
    os.chdir(ROOT)  # stats.db, images/ и formula_cache/ — относительно корня проекта, как у бота
    core.init_db()
    web.run_app(make_app(), host="127.0.0.1", port=int(os.environ.get("WEBAPP_PORT", "8080")))
