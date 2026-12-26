"""Статистика для админа: пользователи, деньги, обучение, техническое; поиск ученика и подарок Premium.

Видно только ADMIN_IDS — проверка здесь, на сервере (экран в приложении — лишь отображение).
Сутки — московские. Одна сводка collect() идёт в приложение, в /admin бота и в утреннюю рассылку админу.

GET  /api/admin/stats
GET  /api/admin/user?q=<id или часть имени>
POST /api/admin/premium {"uid": int, "days": 1..365}
POST /api/report {"qid"?: str, "text": str, "screen"?: str} — ученик сообщает об ошибке (в задаче или в приложении)
POST /api/log {"msg", "src", "line", "screen"} — ошибка JavaScript на устройстве ученика (не больше 20 в час с человека)
POST /api/event {"name": "sim", "key": <сюжет>, "from": "list"|"task"} — открыли симуляцию (для статистики)
"""
import logging
import os
import re
import time
from collections import defaultdict
from datetime import date, datetime, timedelta

from aiohttp import web

import core
from questions import QUESTION_INDEX, TRACKS

ADMIN_IDS = {881618387}
STARTED = time.time()
# счётчики с момента запуска сервера (заполняет middleware в server.py)
METRICS = {"requests": 0, "ms_total": 0.0, "slow": 0, "status": defaultdict(int)}


def _init_db() -> None:
    conn = core.connect()
    conn.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
                 "kind TEXT NOT NULL, qid TEXT, text TEXT NOT NULL, ctx TEXT, created_at TEXT NOT NULL)")
    conn.execute("CREATE INDEX IF NOT EXISTS feedback_kind ON feedback (kind, id)")
    conn.execute("CREATE TABLE IF NOT EXISTS app_events (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
                 "name TEXT NOT NULL, key TEXT, src TEXT, created_at TEXT NOT NULL)")
    conn.commit()
    conn.close()


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


def _msk_now() -> datetime:
    return datetime.utcnow() + timedelta(hours=3)


def _since(days: int) -> str:
    """Начало московских суток days дней назад (0 — сегодня) в UTC, isoformat — для сравнения с полями БД."""
    d = core.msk_today() - timedelta(days=days)
    return (datetime.combine(d, datetime.min.time()) - timedelta(hours=3)).isoformat()


def _pct(a: int, b: int) -> int | None:
    return round(100 * a / b) if b else None


def _clean(text: str) -> str:
    """Без значков в названиях: «📗 7-9 класс · ⚙️ Движение» → «7-9 класс · Движение»."""
    return " · ".join(re.sub(r"^[^\wА-Яа-яЁё№]+", "", part.strip()) for part in text.split("·")).strip()


def _section_title(key: str) -> str:
    return _clean(_section_title_raw(key))


def _section_title_raw(key: str) -> str:
    if ":" in key:
        t, s = key.split(":", 1)
        track = TRACKS.get(t)
        sec = track["sections"].get(s) if track else None
        if sec:
            return f"{'ЕГЭ' if t == 'ege' else 'ОГЭ' if t == 'oge' else track['title']} · {sec['title']}"
    return key


def collect() -> dict:
    conn = core.connect()
    q = lambda sql, *a: conn.execute(sql, a).fetchall()
    one = lambda sql, *a: conn.execute(sql, a).fetchone()[0]
    now = datetime.utcnow().isoformat()
    today, d7, d30 = _since(0), _since(6), _since(29)

    # ── пользователи
    users = {
        "total": one("SELECT COUNT(*) FROM users"),
        "new": {"today": one("SELECT COUNT(*) FROM users WHERE first_seen >= ?", today),
                "d7": one("SELECT COUNT(*) FROM users WHERE first_seen >= ?", d7),
                "d30": one("SELECT COUNT(*) FROM users WHERE first_seen >= ?", d30)},
        "active": {"today": one("SELECT COUNT(*) FROM users WHERE last_seen >= ?", today),
                   "d7": one("SELECT COUNT(*) FROM users WHERE last_seen >= ?", d7),
                   "d30": one("SELECT COUNT(*) FROM users WHERE last_seen >= ?", d30)},
    }
    new_by_day = dict(q("SELECT date(first_seen, '+3 hours') d, COUNT(*) FROM users WHERE first_seen >= ? GROUP BY d", d30))
    act_by_day = dict(q("SELECT date(created_at, '+3 hours') d, COUNT(DISTINCT user_id) FROM answers "
                        "WHERE created_at >= ? GROUP BY d", d30))
    days = [(core.msk_today() - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]
    users["by_day"] = [{"day": d, "new": new_by_day.get(d, 0), "active": act_by_day.get(d, 0)} for d in days]

    # удержание: вернулся на следующий день / на 7–13 день / на 30–59 день после первого дня
    first = {u: date.fromisoformat(d) for u, d in q("SELECT user_id, date(first_seen, '+3 hours') FROM users")}
    seen = defaultdict(set)
    for u, d in q("SELECT DISTINCT user_id, date(created_at, '+3 hours') FROM answers WHERE created_at IS NOT NULL"):
        if d:
            seen[u].add(date.fromisoformat(d))
    t = core.msk_today()
    ret = {}
    for name, lo, hi in (("d1", 1, 1), ("d7", 7, 13), ("d30", 30, 59)):
        cohort = [u for u, f in first.items() if (t - f).days >= hi]
        back = sum(1 for u in cohort if any(lo <= (d - first[u]).days <= hi for d in seen.get(u, ())))
        ret[name] = {"cohort": len(cohort), "back": back, "pct": _pct(back, len(cohort))}
    users["retention"] = ret

    # откуда пришли и что сдают
    invited = one("SELECT COUNT(*) FROM referrals")
    from_video = one("SELECT COUNT(DISTINCT user_id) FROM video_link_hits")
    users["sources"] = {"referral": invited, "video": from_video,
                        "other": max(0, users["total"] - invited - from_video)}
    tracks = defaultdict(set)
    for u, sec in q("SELECT DISTINCT user_id, substr(section, 1, instr(section, ':') - 1) FROM answers WHERE section LIKE '%:%'"):
        tracks[u].add(sec)
    users["exams"] = {"ege": sum(1 for s in tracks.values() if s == {"ege"}),
                      "oge": sum(1 for s in tracks.values() if s == {"oge"}),
                      "both": sum(1 for s in tracks.values() if {"ege", "oge"} <= s),
                      "none": max(0, users["total"] - len(tracks))}

    # ── деньги
    plans = {p: {"count": c, "stars": s or 0} for p, c, s in
             q("SELECT plan, COUNT(*), SUM(stars) FROM premium_payments WHERE refunded = 0 GROUP BY plan")}
    stars_by_day = dict(q("SELECT date(created_at, '+3 hours') d, SUM(stars) FROM premium_payments "
                          "WHERE refunded = 0 AND stars > 0 AND created_at >= ? GROUP BY d", d30))
    active = dict(q("SELECT kind, COUNT(*) FROM (SELECT user_id, CASE WHEN SUM(plan IN ('month','season')) > 0 THEN 'paid' "
                    "WHEN SUM(plan = 'trial') > 0 THEN 'trial' ELSE 'bonus' END kind FROM premium_payments "
                    "WHERE refunded = 0 AND until > ? GROUP BY user_id) GROUP BY kind", now))
    trials = one("SELECT COUNT(*) FROM premium_payments WHERE plan = 'trial'")
    converted = one("SELECT COUNT(DISTINCT t.user_id) FROM premium_payments t JOIN premium_payments p "
                    "ON p.user_id = t.user_id AND p.plan IN ('month','season') AND p.refunded = 0 AND p.created_at >= t.created_at "
                    "WHERE t.plan = 'trial'")
    payers = one("SELECT COUNT(DISTINCT user_id) FROM premium_payments WHERE plan IN ('month','season') AND refunded = 0")
    lapsed = one("SELECT COUNT(*) FROM (SELECT user_id, MAX(until) u FROM premium_payments WHERE refunded = 0 "
                 "AND plan IN ('month','season') GROUP BY user_id) WHERE u <= ?", now)
    money = {
        "plans": plans,
        "stars_total": sum(v["stars"] for v in plans.values()),
        "stars_d30": sum(stars_by_day.values()),
        "stars_by_day": [{"day": d, "stars": stars_by_day.get(d, 0)} for d in days],
        "active": {"paid": active.get("paid", 0), "trial": active.get("trial", 0), "bonus": active.get("bonus", 0)},
        "trials": trials, "trial_converted": converted, "trial_conv_pct": _pct(converted, trials),
        "payers": payers, "lapsed": lapsed,
        "referrals": {"invited": invited, "rewarded": one("SELECT COUNT(*) FROM referrals WHERE rewarded_at IS NOT NULL"),
                      "bonus_grants": one("SELECT COUNT(*) FROM premium_payments WHERE plan = 'referral'")},
        "donations": {"count": one("SELECT COUNT(*) FROM donations WHERE refunded = 0"),
                      "stars": one("SELECT COALESCE(SUM(stars), 0) FROM donations WHERE refunded = 0")},
    }

    # ── обучение
    ans_by_day = dict(q("SELECT date(created_at, '+3 hours') d, COUNT(*) FROM answers WHERE created_at >= ? GROUP BY d", d30))
    total, correct = conn.execute("SELECT COUNT(*), COALESCE(SUM(correct), 0) FROM answers").fetchone()
    by_number = [{"key": s, "title": _section_title(s), "n": n, "pct": _pct(c, n)} for s, n, c in
                 q("SELECT section, COUNT(*), SUM(correct) FROM answers WHERE section LIKE '%:%' GROUP BY section")]
    by_number.sort(key=lambda x: (x["key"].split(":")[0], _num(x["key"])))
    hardest = []
    for qid, n, c in q("SELECT question_id, COUNT(*) n, SUM(correct) FROM answers WHERE question_id IS NOT NULL "
                       "GROUP BY question_id HAVING n >= 10 ORDER BY 1.0 * SUM(correct) / COUNT(*) LIMIT 12"):
        item = QUESTION_INDEX.get(qid)
        hardest.append({"id": qid, "n": n, "pct": _pct(c, n), "section": _section_title(f"{item[0]}:{item[1]}") if item else "",
                        "text": (item[2]["text"][:140] if item else "")})
    learning = {
        "answers": {"total": total, "today": one("SELECT COUNT(*) FROM answers WHERE created_at >= ?", today),
                    "d7": one("SELECT COUNT(*) FROM answers WHERE created_at >= ?", d7), "pct": _pct(correct, total),
                    "exam_mode_d7": one("SELECT COUNT(*) FROM answers WHERE mode = 'exam' AND created_at >= ?", d7)},
        "answers_by_day": [{"day": d, "n": ans_by_day.get(d, 0)} for d in days],
        "by_number": by_number,
        "hardest": hardest,
        "probnik": {"started": one("SELECT COUNT(*) FROM probnik_attempts"),
                    "finished": one("SELECT COUNT(*) FROM probnik_attempts WHERE finished_at IS NOT NULL"),
                    "users": one("SELECT COUNT(DISTINCT user_id) FROM probnik_attempts"),
                    "avg_full": _avg(one("SELECT AVG(primary_score) FROM probnik_attempts WHERE finished_at IS NOT NULL AND exam = 'ege' AND max_score = 45"))},
        "cards": {"users": one("SELECT COUNT(DISTINCT user_id) FROM card_progress"),
                  "learned": one("SELECT COUNT(*) FROM card_progress WHERE box >= ?", core.CARD_LEARNED_BOX),
                  "d7": one("SELECT COUNT(*) FROM card_progress WHERE updated_at >= ?", d7)},
    }
    _init_db()
    reports = [{"uid": u, "qid": qid, "text": t, "ctx": c, "at": _d(at)} for u, qid, t, c, at in
               q("SELECT user_id, qid, text, ctx, created_at FROM feedback WHERE kind = 'report' ORDER BY id DESC LIMIT 15")]
    js_errors = [{"text": t, "ctx": c, "n": n, "at": _d(at)} for t, c, n, at in
                 q("SELECT text, MAX(ctx), COUNT(*), MAX(created_at) FROM feedback WHERE kind = 'js' AND created_at >= ? "
                   "GROUP BY text ORDER BY COUNT(*) DESC LIMIT 10", d7)]
    sims = [{"key": k, "n": n, "users": u, "from_task": ft} for k, n, u, ft in
            q("SELECT key, COUNT(*), COUNT(DISTINCT user_id), SUM(src = 'task') FROM app_events WHERE name = 'sim' AND created_at >= ? "
              "GROUP BY key ORDER BY COUNT(*) DESC", d30)]
    learning["sims"] = sims
    feedback = {"reports": reports, "reports_d7": one("SELECT COUNT(*) FROM feedback WHERE kind = 'report' AND created_at >= ?", d7),
                "js_errors": js_errors, "js_d1": one("SELECT COUNT(*) FROM feedback WHERE kind = 'js' AND created_at >= ?", _since(0))}
    conn.close()

    # ── техническое
    m = METRICS
    tech = {
        "db_mb": round(os.path.getsize(core.DB_PATH) / 1e6, 1) if os.path.exists(core.DB_PATH) else None,
        "uptime_h": round((time.time() - STARTED) / 3600, 1),
        "requests": m["requests"], "avg_ms": round(m["ms_total"] / m["requests"], 1) if m["requests"] else None,
        "slow": m["slow"], "errors_4xx": sum(v for k, v in m["status"].items() if 400 <= k < 500 and k not in (401, 402, 404)),
        "errors_5xx": sum(v for k, v in m["status"].items() if k >= 500),
    }
    return {"at": _msk_now().strftime("%d.%m.%Y %H:%M"), "users": users, "money": money, "learning": learning,
            "feedback": feedback, "tech": tech}


def _num(key: str) -> int:
    digits = "".join(ch for ch in key.split(":", 1)[-1] if ch.isdigit())
    return int(digits) if digits else 999


def _avg(x) -> float | None:
    return round(x, 1) if x is not None else None


def _fokus_line() -> str:
    """Заявки на курс «Фокус» (fokus.py) для сводки."""
    conn = core.connect()
    active, today = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(date(created_at, '+3 hours') = date('now', '+3 hours')), 0) "
        "FROM fokus_signups WHERE status = 'active'").fetchone()
    unfinished = conn.execute("SELECT COUNT(*) FROM fokus_signups WHERE status = 'new'").fetchone()[0]
    conn.close()
    return f"🎯 Фокус: заявок <b>{active}</b>, сегодня {today} · не дошли до конца {unfinished}"


def digest(s: dict | None = None) -> str:
    """Короткая сводка (HTML для Telegram): /admin и утреннее сообщение админу."""
    s = s or collect()
    u, mo, le = s["users"], s["money"], s["learning"]
    yesterday = u["by_day"][-2] if len(u["by_day"]) > 1 else {"new": 0, "active": 0}
    r = u["retention"]
    pc = lambda x: "—" if x is None else f"{x}%"
    return (
        f"🛠 <b>Сводка · {s['at']} МСК</b>\n\n"
        f"👥 Всего: <b>{u['total']}</b> · новых сегодня <b>{u['new']['today']}</b>, вчера {yesterday['new']}, за 7 дней {u['new']['d7']}\n"
        f"🔥 Активных: сегодня <b>{u['active']['today']}</b> · 7 дней {u['active']['d7']} · 30 дней {u['active']['d30']}\n"
        f"↩️ Вернулись: на 2-й день {pc(r['d1']['pct'])} · через неделю {pc(r['d7']['pct'])} · через месяц {pc(r['d30']['pct'])}\n\n"
        f"⭐ Premium сейчас: оплачен <b>{mo['active']['paid']}</b>, пробный {mo['active']['trial']}, бонусный {mo['active']['bonus']}\n"
        f"💰 Выручка: {mo['stars_d30']} ⭐ за 30 дней · всего {mo['stars_total']} ⭐ · донаты {mo['donations']['stars']} ⭐\n"
        f"🎁 Пробных: {mo['trials']} → купили {mo['trial_converted']} ({pc(mo['trial_conv_pct'])}) · не продлили {mo['lapsed']}\n"
        f"🤝 Приглашено: {mo['referrals']['invited']}, дошли до награды {mo['referrals']['rewarded']}\n\n"
        f"📝 Ответов: сегодня <b>{le['answers']['today']}</b> · 7 дней {le['answers']['d7']} · верно {pc(le['answers']['pct'])}\n"
        f"🕓 Пробников: начато {le['probnik']['started']}, закончено {le['probnik']['finished']}"
        + (f", средний первичный {le['probnik']['avg_full']}" if le["probnik"]["avg_full"] is not None else "")
        + f"\n\n{_fokus_line()}"
        + f"\n\n🐞 Жалоб за неделю: {s['feedback']['reports_d7']} · ошибок JS сегодня: {s['feedback']['js_d1']}"
    )


def find_users(text: str) -> list[dict]:
    text = (text or "").strip()
    conn = core.connect()
    if text.isdigit():
        rows = conn.execute("SELECT user_id, full_name, first_seen, last_seen, current_streak FROM users WHERE user_id = ?",
                            (int(text),)).fetchall()
    else:
        rows = conn.execute("SELECT user_id, full_name, first_seen, last_seen, current_streak FROM users "
                            "WHERE full_name LIKE ? ORDER BY last_seen DESC LIMIT 10", (f"%{text}%",)).fetchall() if text else []
    out = []
    for uid, name, first_seen, last_seen, streak in rows:
        total, correct = conn.execute("SELECT COUNT(*), COALESCE(SUM(correct), 0) FROM answers WHERE user_id = ?", (uid,)).fetchone()
        weak = conn.execute("SELECT section, COUNT(*) n, SUM(correct) FROM answers WHERE user_id = ? AND section LIKE '%:%' "
                            "GROUP BY section HAVING n >= 5 AND 1.0 * SUM(correct) / COUNT(*) < 0.7 ORDER BY 1.0 * SUM(correct) / COUNT(*) LIMIT 3", (uid,)).fetchall()
        last = conn.execute("SELECT question_id, section, correct, created_at FROM answers WHERE user_id = ? "
                            "ORDER BY id DESC LIMIT 8", (uid,)).fetchall()
        pays = conn.execute("SELECT plan, stars, created_at, until FROM premium_payments WHERE user_id = ? AND refunded = 0 "
                            "ORDER BY id DESC LIMIT 6", (uid,)).fetchall()
        prob = conn.execute("SELECT title, primary_score, max_score, finished_at FROM probnik_attempts WHERE user_id = ? "
                            "ORDER BY id DESC LIMIT 5", (uid,)).fetchall()
        until = core.premium_until(uid)
        out.append({
            "id": uid, "name": name or "", "first_seen": _d(first_seen), "last_seen": _d(last_seen), "streak": streak,
            "answers": total, "pct": _pct(correct, total),
            "premium_until": (until + timedelta(hours=3)).strftime("%d.%m.%Y") if until else None,
            "weak": [{"title": _section_title(s), "pct": _pct(c, n), "n": n} for s, n, c in weak],
            "last": [{"title": _section_title(s), "correct": bool(c), "at": _d(at)} for _, s, c, at in last],
            "payments": [{"plan": p, "stars": st, "at": _d(at), "until": _d(un)} for p, st, at, un in pays],
            "probnik": [{"title": t, "score": f"{ps}/{mx}" if ps is not None else "не закончен", "at": _d(f)} for t, ps, mx, f in prob],
        })
    conn.close()
    return out


def _d(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        return (datetime.fromisoformat(iso) + timedelta(hours=3)).strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return iso


def _require_admin(request: web.Request) -> int:
    uid = request.app["auth"](request)["id"]
    if not is_admin(uid):
        raise web.HTTPForbidden(text="Только для администратора")
    return uid


async def api_stats(request: web.Request) -> web.Response:
    _require_admin(request)
    return web.json_response(collect())


async def api_user(request: web.Request) -> web.Response:
    _require_admin(request)
    return web.json_response({"users": find_users(request.query.get("q", ""))})


async def api_premium(request: web.Request) -> web.Response:
    admin = _require_admin(request)
    body = await request.json()
    uid, days = body.get("uid"), body.get("days")
    if not isinstance(uid, int) or isinstance(uid, bool) or not isinstance(days, int) or isinstance(days, bool) or not 1 <= days <= 365:
        raise web.HTTPBadRequest(text="uid — число, days — от 1 до 365")
    conn = core.connect()
    known = conn.execute("SELECT 1 FROM users WHERE user_id = ?", (uid,)).fetchone()
    conn.close()
    if not known:
        raise web.HTTPNotFound(text="Такого пользователя нет")
    until = core.grant_bonus_days(uid, days, f"gift:{admin}:{uid}:{time.time_ns()}", plan="gift")
    return web.json_response({"until": (until + timedelta(hours=3)).strftime("%d.%m.%Y")})


_LOG_RATE: dict[int, list[float]] = defaultdict(list)


def _rate_ok(uid: int, limit: int) -> bool:
    now = time.time()
    hits = _LOG_RATE[uid] = [t for t in _LOG_RATE[uid] if now - t < 3600]
    if len(hits) >= limit:
        return False
    hits.append(now)
    return True


def _save_feedback(uid: int, kind: str, text: str, qid: str | None, ctx: str | None) -> None:
    _init_db()
    conn = core.connect()
    conn.execute("INSERT INTO feedback (user_id, kind, qid, text, ctx, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                 (uid, kind, qid, text, ctx, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def _str(body: dict, key: str, limit: int) -> str | None:
    v = body.get(key)
    return str(v)[:limit] if isinstance(v, (str, int, float)) and not isinstance(v, bool) and str(v).strip() else None


async def api_report(request: web.Request) -> web.Response:
    """Ученик сообщает об ошибке: в задаче (qid) или вообще в приложении. Админу — сразу сообщение в бот."""
    user = request.app["auth"](request)
    uid = user["id"]
    body = await request.json()
    if not isinstance(body, dict):
        raise web.HTTPBadRequest(text="Некорректный запрос")
    text = _str(body, "text", 1000)
    if not text:
        raise web.HTTPBadRequest(text="Опиши, что не так")
    if not _rate_ok(-uid, 10):
        raise web.HTTPTooManyRequests(text="Слишком много сообщений — попробуй позже")
    qid = _str(body, "qid", 40)
    qid = qid if qid in QUESTION_INDEX else None
    ctx = _str(body, "screen", 200)
    _save_feedback(uid, "report", text, qid, ctx)
    name = " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x) or str(uid)
    msg = f"🐞 Сообщение об ошибке от {name} (id {uid})\n" + (f"Задача: {qid}\n" if qid else "") + (f"Экран: {ctx}\n" if ctx else "") + f"\n{text}"
    for admin in ADMIN_IDS:
        try:  # сообщение уже сохранено; не дошло в бот — ученику всё равно «спасибо»
            await request.app["notify"](request.app["token"], admin, msg[:4000])
        except Exception:  # noqa: BLE001
            logging.exception("Не удалось переслать сообщение об ошибке админу")
    return web.json_response({"ok": True})


async def api_log(request: web.Request) -> web.Response:
    """Ошибка JavaScript с устройства ученика — чтобы видеть баги, которые у нас не воспроизводятся."""
    uid = request.app["auth"](request)["id"]
    body = await request.json()
    if not isinstance(body, dict):
        raise web.HTTPBadRequest(text="Некорректный запрос")
    msg = _str(body, "msg", 300)
    if msg and _rate_ok(uid, 20):
        ctx = " · ".join(x for x in (_str(body, "src", 120), _str(body, "line", 12), _str(body, "screen", 80),
                                     request.headers.get("User-Agent", "")[:160]) if x)
        _save_feedback(uid, "js", msg, None, ctx)
    return web.json_response({"ok": True})


_SIM_KEYS = {"hemisphere", "ballistic", "pendulum", "spring", "incline", "projectile", "loop", "pulley", "buoyancy",
             "circle", "collide", "explode", "board", "lever"}


async def api_event(request: web.Request) -> web.Response:
    """Открыли симуляцию: какой сюжет и откуда (из списка или из разбора задачи)."""
    uid = request.app["auth"](request)["id"]
    body = await request.json()
    if not isinstance(body, dict) or body.get("name") != "sim" or body.get("key") not in _SIM_KEYS:
        raise web.HTTPBadRequest(text="Некорректный запрос")
    if _rate_ok(uid + 10**12, 120):
        _init_db()
        conn = core.connect()
        conn.execute("INSERT INTO app_events (user_id, name, key, src, created_at) VALUES (?, 'sim', ?, ?, ?)",
                     (uid, body["key"], "task" if body.get("from") == "task" else "list", datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
    return web.json_response({"ok": True})


def add_routes(app: web.Application) -> None:
    app.router.add_post("/api/event", api_event)
    app.router.add_post("/api/report", api_report)
    app.router.add_post("/api/log", api_log)
    app.router.add_get("/api/admin/stats", api_stats)
    app.router.add_get("/api/admin/user", api_user)
    app.router.add_post("/api/admin/premium", api_premium)


def users_csv() -> bytes:
    """Все пользователи одной таблицей (CSV с «;» и BOM — Excel открывает кириллицу и столбцы сразу)."""
    import csv
    import io
    conn = core.connect()
    stats = {u: (n, c) for u, n, c in conn.execute("SELECT user_id, COUNT(*), COALESCE(SUM(correct), 0) FROM answers GROUP BY user_id")}
    paid = dict(conn.execute("SELECT user_id, SUM(stars) FROM premium_payments WHERE refunded = 0 GROUP BY user_id"))
    until = dict(conn.execute("SELECT user_id, MAX(until) FROM premium_payments WHERE refunded = 0 GROUP BY user_id"))
    inviter = dict(conn.execute("SELECT invitee, inviter FROM referrals"))
    rows = conn.execute("SELECT user_id, full_name, first_seen, last_seen, current_streak, longest_streak FROM users "
                        "ORDER BY first_seen").fetchall()
    conn.close()
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["id", "имя", "пришёл (МСК)", "заходил (МСК)", "серия", "лучшая серия", "ответов", "% верных",
                "звёзд заплатил", "Premium до (МСК)", "пригласил его"])
    now = datetime.utcnow().isoformat()
    for uid, name, first_seen, last_seen, streak, longest in rows:
        n, c = stats.get(uid, (0, 0))
        u = until.get(uid)
        w.writerow([uid, name or "", _d(first_seen), _d(last_seen), streak, longest, n, _pct(c, n) if n else "",
                    paid.get(uid) or 0, _d(u) if u and u > now else "", inviter.get(uid, "")])
    return ("﻿" + buf.getvalue()).encode("utf-8")
