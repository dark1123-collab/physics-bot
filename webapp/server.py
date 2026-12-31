"""Сервер мини-приложения: отдаёт страницу приложения и API над теми же задачами и stats.db, что и бот.

Запуск:  python -m webapp.server            (порт WEBAPP_PORT, по умолчанию 8080, только 127.0.0.1)
Локально без Telegram: WEBAPP_DEV=1 python -m webapp.server, затем http://127.0.0.1:8080/?dev_user=1

Каждый запрос к API несёт initData из Telegram (заголовок X-Init-Data). Подпись проверяется
токеном бота — так сервер знает, что запрос пришёл от этого пользователя Telegram.
"""
import hashlib
import hmac
import json
import logging
import os
import random
import re
import time
from urllib.parse import parse_qsl

from datetime import timedelta

from aiohttp import ClientSession, ClientTimeout, web

import core
import legal
from formula_render import render_formula
from webapp import answers as ans
from webapp import images
from webapp import achievements, admin, cards, daily, plan, probnik, profile
from questions import AGGREGATE_SECTIONS, QUESTION_INDEX, TRACKS
from questions.sim_links import SIM_LINKS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "webapp", "static")
DEV = os.environ.get("WEBAPP_DEV") == "1"
# Тестировщики: могут включать себе Premium переключателем в приложении (без оплаты).
TESTERS = {881618387} | {int(x) for x in os.environ.get("WEBAPP_TESTERS", "").split(",") if x.strip().isdigit()}
INIT_DATA_MAX_AGE = 24 * 3600
# Квиз бесплатен без ограничений; «как на экзамене» — 20 разных задач в день бесплатно, с Premium без лимита.
# None — без лимита. FREE_MISTAKES — лимит ошибок в «Работе над ошибками» (выключен).
FREE_EXAM_PER_DAY: int | None = 20
FREE_MISTAKES: int | None = None
TRACK_ORDER = ["ege", "oge", "grades_7_9"]
BOT_USERNAME = os.environ.get("BOT_USERNAME", "physics112_bot")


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


def start_param(request: web.Request) -> str:
    """start_param из initData (ссылка t.me/<бот>?startapp=…); подпись уже проверила current_user."""
    return dict(parse_qsl(request.headers.get("X-Init-Data", ""), keep_blank_values=True)).get("start_param", "")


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
    """Premium: оплачен звёздами (или идут пробные дни); тестировщикам — ещё и переключатель."""
    if user_id in TESTERS and core.get_flag(user_id, "premium_override") == 1:
        return True
    return core.premium_until(user_id) is not None


def msk_date(dt) -> str:
    return (dt + timedelta(hours=3)).strftime("%d.%m.%Y") if dt else ""


def premium_info(user_id: int) -> dict:
    until = core.premium_until(user_id)
    return {
        "premium": is_premium(user_id),
        "premium_until": msk_date(until),
        "subscribed": core.has_active_subscription(user_id),
        "paid": core.paid_premium(user_id),
        "trial_available": core.trial_available(user_id),
        "trial_days": core.TRIAL_DAYS,
        "prices": core.PREMIUM_PLANS,
        "season_until": msk_date(core.season_end()),
    }


INVOICE_TEXT = {
    "month": ("Premium на месяц", "Пробник с вариантами ФИПИ, свой вариант, прогноз балла и повтор ошибок. "
                                  "Подписка продлевается каждые 30 дней, отменить можно в любой момент."),
    "season": ("Premium до экзамена", "Пробник с вариантами ФИПИ, свой вариант, прогноз балла и повтор ошибок — "
                                     "один платёж, доступ до 30 июня."),
}


async def telegram_invoice_link(token: str, plan: str) -> str:
    """Ссылка на оплату звёздами (createInvoiceLink); оплату ловит бот — successful_payment."""
    title, description = INVOICE_TEXT[plan]
    params = {
        "title": title,
        "description": description,
        "payload": f"premium:{plan}",
        "currency": "XTR",
        "prices": json.dumps([{"label": title, "amount": core.PREMIUM_PLANS[plan]}]),
    }
    if plan == "month":
        params["subscription_period"] = core.SUBSCRIPTION_PERIOD
    async with ClientSession() as http:
        async with http.post(f"https://api.telegram.org/bot{token}/createInvoiceLink", data=params) as r:
            data = await r.json()
    if not data.get("ok"):
        raise web.HTTPBadGateway(text="Не получилось создать счёт, попробуй ещё раз")
    return data["result"]


def exam_left(user_id: int) -> int | None:
    """Сколько ещё задач «как на экзамене» можно сегодня; None — без лимита (Premium)."""
    if FREE_EXAM_PER_DAY is None or is_premium(user_id):
        return None
    return max(0, FREE_EXAM_PER_DAY - len(core.exam_questions_today(user_id)))


# ───────────── что отдаём клиенту

def image_url(path: str | None) -> str | None:
    return images.url(path)  # WebP-копия, если есть свежая


def answer_key(qid: str, idx: int) -> str:
    """Отпечаток верного варианта: приложение сверяет с ним нажатый вариант и показывает вердикт сразу,
    не дожидаясь сервера (ответ всё равно засчитывает только сервер)."""
    return hashlib.sha256(f"{qid}:{idx}".encode()).hexdigest()[:12]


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
        "image_size": images.size(q.get("image")),
        "options": None if blank else q["options"],
        "ck": None if blank else answer_key(qid, q["correct"]),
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
        "sim": SIM_LINKS.get(q.get("id")),  # симуляция к задаче (Premium) — кнопка под решением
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
    # Пришёл впервые по ссылке друга (startapp=ref_<id>) — запоминаем, до touch_user (засчитываются только новые)
    ref = re.fullmatch(r"ref_(\d+)", start_param(request) or (request.query.get("start", "") if DEV else ""))
    if ref:
        core.add_referral(uid, int(ref[1]))
    core.touch_user(uid)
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
        # Premium: сколько исправленных ошибок пора повторить сегодня (без Premium — None)
        "reviews": len(core.get_reviews_due(uid)) if is_premium(uid) else None,
        "exam_left": exam_left(uid),
        "exam_limit": FREE_EXAM_PER_DAY,
        "weak": [{"title": t, "pct": round(100 * p)} for p, t in weak[:2] if p < 0.75],
        **premium_info(uid),
        "tester": uid in TESTERS,
        "admin": admin.is_admin(uid),
        "referral": {**core.referral_stats(uid), "link": f"https://t.me/{BOT_USERNAME}?startapp=ref_{uid}"},
    })


async def api_premium_invoice(request: web.Request) -> web.Response:
    """Счёт на Premium: {"plan": "month"|"season"} → {"url"} для Telegram.WebApp.openInvoice."""
    uid = current_user(request)["id"]
    plan = (await request.json()).get("plan")
    if plan not in core.PREMIUM_PLANS:
        raise web.HTTPBadRequest(text="Нет такого тарифа")
    if plan == "month" and core.has_active_subscription(uid):
        raise web.HTTPConflict(text="Подписка уже оформлена")
    return web.json_response({"url": await request.app["invoice_link"](request.app["token"], plan)})


async def api_premium_trial(request: web.Request) -> web.Response:
    uid = current_user(request)["id"]
    if not core.start_trial(uid):
        raise web.HTTPConflict(text="Пробные дни уже были")
    return web.json_response(premium_info(uid))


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
    reviews: list[str] = []
    if request.query.get("section") == "mistakes":
        qids = core.get_mistakes(uid)
        if FREE_MISTAKES is not None and not is_premium(uid):
            qids = qids[:FREE_MISTAKES]
        if is_premium(uid):
            # Premium: после свежих ошибок — исправленные, которым подошёл срок повтора (1, 3, 7 дней)
            reviews = core.get_reviews_due(uid)
            qids = qids + reviews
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
                              "questions": [{**question_payload(i, mode), "review": i in reviews} for i in qids]})


async def api_answer(request: web.Request) -> web.Response:
    uid = current_user(request)["id"]
    body = await request.json()
    qid = body.get("id")
    if qid not in QUESTION_INDEX or QUESTION_INDEX[qid][2].get("probnik_only"):
        raise web.HTTPNotFound(text="Вопрос не найден")
    track_key, section_key, q = QUESTION_INDEX[qid]
    if "typed" in body:
        blank = ans.blank_answer(q)
        errs = ans.errors(blank, body["typed"], ans.part2_section(track_key, section_key)) if blank else None
        if errs is None:
            raise web.HTTPBadRequest(text="Ответ не распознан")
        left = exam_left(uid)
        if left == 0 and qid not in core.exam_questions_today(uid):
            return web.json_response({"limit": True, "exam_left": 0, "exam_limit": FREE_EXAM_PER_DAY}, status=402)
        correct = errs == 0
    else:
        choice = body.get("choice")
        if not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice < len(q["options"]):
            raise web.HTTPBadRequest(text="Нет такого варианта")
        correct = choice == q["correct"]
    rewards = core.record_answer(uid, core_section_key(track_key, section_key), correct, qid,
                                 "exam" if "typed" in body else None)
    streak = core.update_streak(uid)
    bonus = 0
    for user_id, days in rewards:
        if user_id == uid:
            bonus = days  # другу покажет само приложение
        else:
            await request.app["notify"](request.app["token"], user_id, referral_text(days))
    return web.json_response({**answer_payload(q, correct), "streak": streak, "exam_left": exam_left(uid),
                              "referral_bonus": bonus})


def referral_text(days: int) -> str:
    return (f"🎁 Твой друг решил {core.REF_ACTIVE_ANSWERS} задач по твоей ссылке — тебе +{days} дней Premium! "
            "Пробник, свой вариант, симуляции и всё остальное уже открыто в приложении.")


async def telegram_notify(token: str, chat_id: int, text: str) -> None:
    """Сообщение пользователю от имени бота; не дошло (заблокировал бота) — не страшно."""
    try:
        async with ClientSession() as http:
            async with http.post(f"https://api.telegram.org/bot{token}/sendMessage",
                                 data={"chat_id": chat_id, "text": text}) as r:
                await r.read()
    except Exception:  # noqa: BLE001
        pass


async def telegram_chat_name(token: str, user_id: int) -> str:
    """Имя и ник для экрана «Админ» — прямо из Telegram (в базе их нет); не ответил — пустая строка."""
    try:
        async with ClientSession(timeout=ClientTimeout(total=5)) as http:
            async with http.post(f"https://api.telegram.org/bot{token}/getChat", data={"chat_id": user_id}) as r:
                chat = (await r.json()).get("result") or {}
    except Exception:  # noqa: BLE001
        return ""
    return " ".join(x for x in (chat.get("first_name"), chat.get("last_name"),
                                chat.get("username") and "@" + chat["username"]) if x)


# ───────────── приложение

@web.middleware
async def bad_input(request: web.Request, handler):
    """Кривое тело запроса (не JSON, не объект, не те типы полей) — 400, а не 500."""
    try:
        return await handler(request)
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as e:
        if not request.path.startswith("/api/"):
            raise
        logging.warning("bad input %s %s: %r", request.method, request.path, e, exc_info=True)
        raise web.HTTPBadRequest(text="Некорректный запрос") from None


@web.middleware
async def metrics(request: web.Request, handler):
    """Счётчики для админ-статистики: число запросов к API, среднее время, ответы с ошибками."""
    if not request.path.startswith("/api/"):
        return await handler(request)
    t0 = time.perf_counter()
    status = 500
    try:
        resp = await handler(request)
        status = resp.status
        return resp
    except web.HTTPException as e:
        status = e.status
        raise
    finally:
        ms = (time.perf_counter() - t0) * 1000
        m = admin.METRICS
        m["requests"] += 1; m["ms_total"] += ms; m["status"][status] += 1
        if ms > 1000:
            m["slow"] += 1


@web.middleware
async def no_cache_html(request: web.Request, handler):
    resp = await handler(request)
    if request.path in ("/", "/demo") or request.path.endswith(".html"):
        resp.headers["Cache-Control"] = "no-cache"
    return resp


def asset_version(name: str) -> str:
    """Короткий хэш содержимого файла — меняется с каждой правкой, поэтому кэш Telegram не держит старое."""
    with open(os.path.join(STATIC, name), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def index_html(name: str = "index.html") -> str:
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        html = f.read()
    return re.sub(r"/static/((?:app|sim|demo)\.(?:js|css))\?v=\w+", lambda m: f"/static/{m[1]}?v={asset_version(m[1])}", html)


async def index(request: web.Request) -> web.Response:
    # статика кэшируется на 7 дней (nginx), поэтому ссылки на app.js / app.css — с версией по содержимому
    return web.Response(text=index_html(), content_type="text/html")


async def demo(request: web.Request) -> web.Response:
    """Демо «Угадай, что будет»: открывается в любом браузере, без входа. Считаем только число открытий, без данных о людях."""
    core.bump("demo_open")
    return web.Response(text=index_html("demo.html"), content_type="text/html")


async def api_demo_done(request: web.Request) -> web.Response:
    core.bump("demo_done")
    return web.json_response({"ok": True})


def make_app(token: str | None = None) -> web.Application:
    app = web.Application(middlewares=[metrics, bad_input, no_cache_html])
    app["token"] = bot_token() if token is None else token
    app["auth"] = current_user
    app["premium"] = is_premium
    app["invoice_link"] = telegram_invoice_link
    app["notify"] = telegram_notify
    app["chat_name"] = telegram_chat_name
    app["question_payload"] = question_payload
    app.router.add_get("/", index)
    app.router.add_get("/demo", demo)
    app.router.add_post("/api/demo/done", api_demo_done)
    for path, doc in (("/privacy", legal.PRIVACY), ("/terms", legal.TERMS)):
        app.router.add_get(path, lambda _, html_=legal.page(doc): web.Response(text=html_, content_type="text/html"))
    app.router.add_get("/api/me", api_me)
    app.router.add_get("/api/tracks", api_tracks)
    app.router.add_get("/api/session", api_session)
    app.router.add_post("/api/answer", api_answer)
    app.router.add_post("/api/tester/premium", api_tester_premium)
    app.router.add_post("/api/premium/invoice", api_premium_invoice)
    app.router.add_post("/api/premium/trial", api_premium_trial)
    probnik.add_routes(app)
    cards.add_routes(app)
    daily.add_routes(app)
    achievements.add_routes(app)
    plan.add_routes(app)
    profile.add_routes(app)
    admin.add_routes(app)
    app.router.add_static("/static", STATIC)
    app.router.add_static("/images", os.path.join(ROOT, "images"))
    os.makedirs(os.path.join(ROOT, "formula_cache"), exist_ok=True)
    app.router.add_static("/formula_cache", os.path.join(ROOT, "formula_cache"))
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)      # «ERROR:…» в начале строки — по нему ищет ошибки deploy/ops.py
    os.chdir(ROOT)  # stats.db, images/ и formula_cache/ — относительно корня проекта, как у бота
    core.init_db()
    web.run_app(make_app(), host="127.0.0.1", port=int(os.environ.get("WEBAPP_PORT", "8080")))
