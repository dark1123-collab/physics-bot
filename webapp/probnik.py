"""«Пробник» мини-приложения: полный вариант ЕГЭ на время (варианты ФИПИ из questions/variants.py
или свой — по выбранным номерам), баллы как на экзамене, вторая часть — самооценка по критериям.

Только для Premium. Попытка хранится в stats.db (probnik_attempts) и переживает закрытие приложения.
"""
import json
import logging
import random
from datetime import datetime, timedelta

from aiohttp import web

import core
from questions import QUESTION_INDEX, TRACKS
from questions.sim_links import SIM_LINKS
from questions.variants import VARIANTS
from webapp import answers as ans
from webapp import images

GRACE = timedelta(seconds=30)   # ответы, отправленные чуть позже конца времени, ещё принимаются
EXAM = "ege"

# Общие критерии ФИПИ для второй части (подробные — в решении задачи).
CRITERIA = {
    4: ["4 — полное правильное решение: обоснование, законы, преобразования, верный ответ",
        "3 — решение верное, но нет обоснования применимости законов или есть недочёт в записях",
        "2 — записаны все нужные законы, но ошибка в преобразованиях или вычислениях",
        "1 — записаны не все законы, но часть решения верна",
        "0 — всё остальное"],
    3: ["3 — полное правильное решение с верным ответом",
        "2 — все законы записаны, но ошибка в преобразованиях или вычислениях, либо нет пояснений",
        "1 — записаны не все нужные законы или есть существенная ошибка",
        "0 — всё остальное"],
    2: ["2 — полное правильное решение с верным ответом",
        "1 — законы записаны верно, но ошибка в вычислениях или не доведено до ответа",
        "0 — всё остальное"],
}


def section_key(n: int) -> str:
    return f"task{n:02d}"


def resolve_variants() -> list[dict]:
    out = []
    for v in VARIANTS:
        if v.get("questions"):
            # вариант только для пробника — задачи лежат в самом варианте (questions/probnik_only)
            out.append({**v, "qids": [q["id"] for q in v["questions"]], "nums": [q["n"] for q in v["questions"]]})
            continue
        qids = []
        for t in v["tasks"]:
            section = TRACKS.get(v.get("exam", EXAM), {}).get("sections", {}).get(t["section"])
            prefix = " ".join(t["text_prefix"].rstrip("…. ").split())
            texts = [(q["id"], " ".join(q["text"].split())) for q in (section or {}).get("questions", [])]
            found = [qid for qid, text in texts if text.startswith(prefix)]
            if len(found) > 1:
                # текст одной задачи может целиком быть началом другой — тогда берём точное совпадение
                found = [qid for qid, text in texts if text.rstrip("…. ") == prefix] or found
            if len(found) != 1:
                logging.error("variants: «%s» %s — по «%s» найдено задач: %d", v["key"], t["section"], prefix, len(found))
                break
            qids.append(found[0])
        else:
            # номер задания в варианте — его место (1–26) или явный "n": задача может лежать в разделе базы
            # с другим номером (банк разложен по темам, а нумерация вариантов по годам менялась)
            nums = [t.get("n", i + 1) for i, t in enumerate(v["tasks"])]
            out.append({**v, "qids": qids, "nums": nums})
    return out


RESOLVED = resolve_variants()


def numbers_available() -> list[int]:
    sections = TRACKS[EXAM]["sections"]
    return [n for n in range(1, 27) if sections.get(section_key(n), {}).get("questions")]


def pick_for_number(n: int) -> str:
    """Случайная задача номера; в первой части — из тех, где ответ вписывается как в бланке."""
    qs = TRACKS[EXAM]["sections"][section_key(n)]["questions"]
    if n not in ans.EGE_PART2:
        blankable = [q for q in qs if ans.blank_answer(q)]
        qs = blankable or qs
    return random.choice(qs)["id"]


def minutes_for(numbers: list[int]) -> int:
    total = sum(ans.EGE_MAX[n] for n in numbers)
    return max(10, round(ans.EGE_MINUTES * total / 45))


# ───────────── БД

def _row_to_attempt(row) -> dict:
    keys = ("id", "user_id", "exam", "variant_key", "title", "items", "started_at", "deadline",
            "answers", "self_scores", "finished_at", "primary_score", "max_score")
    a = dict(zip(keys, row))
    a["items"] = json.loads(a["items"])
    a["answers"] = json.loads(a["answers"])
    a["self_scores"] = json.loads(a["self_scores"])
    return a


def load(attempt_id: int, user_id: int) -> dict:
    conn = core.connect()
    row = conn.execute("SELECT * FROM probnik_attempts WHERE id = ? AND user_id = ?", (attempt_id, user_id)).fetchone()
    conn.close()
    if not row:
        raise web.HTTPNotFound(text="Попытка не найдена")
    return _row_to_attempt(row)


def save(a: dict) -> None:
    conn = core.connect()
    conn.execute(
        "UPDATE probnik_attempts SET answers = ?, self_scores = ?, finished_at = ?, primary_score = ?, max_score = ? WHERE id = ?",
        (json.dumps(a["answers"], ensure_ascii=False), json.dumps(a["self_scores"]), a["finished_at"],
         a["primary_score"], a["max_score"], a["id"]))
    conn.commit()
    conn.close()


def active_attempt(user_id: int) -> dict | None:
    conn = core.connect()
    row = conn.execute("SELECT * FROM probnik_attempts WHERE user_id = ? AND finished_at IS NULL ORDER BY id DESC LIMIT 1",
                       (user_id,)).fetchone()
    conn.close()
    return _row_to_attempt(row) if row else None


def expired(a: dict, now: datetime | None = None) -> bool:
    return (now or datetime.utcnow()) > datetime.fromisoformat(a["deadline"]) + GRACE


# ───────────── подсчёт

# Задания части 1, где у нас в базе варианты ответа, а на экзамене вписывают число.
# Варианты в пробнике — подсказка, поэтому для них бланк задан вручную.
BLANK_OVERRIDES = {
    "ege:8b8ae6917f": {"kind": "number", "value": 6.0, "unit": "клеток", "shown": "6"},
    "ege:5ef79c8a38": {"kind": "number", "value": 1430.0, "unit": "", "shown": "Z = 14, A = 30 (в бланке: 1430)",
                       "hint": "Сначала Z, потом A — цифры подряд, без пробелов (например, 1225)"},
    "ege:9656d78534": {"kind": "number", "value": 3.0, "unit": "", "shown": "3"},
}


def exam_blank(q: dict) -> dict | None:
    return BLANK_OVERRIDES.get(q.get("id")) or ans.blank_answer(q)


def item_view(i: int, item: dict) -> dict:
    q = QUESTION_INDEX[item["qid"]][2]
    n = item["n"]
    part2 = n in ans.EGE_PART2
    blank = None if part2 else exam_blank(q)
    return {
        "i": i, "n": n, "max": ans.EGE_MAX[n], "part2": part2,
        "text": ans.question_text_for_blank(q, blank),
        "image": images.url(q.get("image")),
        "image_size": images.size(q.get("image")),
        "kind": blank["kind"] if blank else None,
        "unit": blank["unit"] if blank else None,
        "hint": (blank.get("hint") or ans.hint(blank)) if blank else None,
        "options": q["options"] if not part2 and not blank else None,
    }


def score_item(item: dict, answer) -> int:
    q = QUESTION_INDEX[item["qid"]][2]
    n = item["n"]
    blank = exam_blank(q)
    if answer is None:
        return 0
    if isinstance(answer, dict) and "choice" in answer:
        return ans.EGE_MAX[n] if answer["choice"] == q["correct"] else 0
    if not blank:
        return 0
    return ans.points(ans.errors(blank, answer), ans.EGE_MAX[n])


def shown_answer(item: dict, answer) -> str:
    q = QUESTION_INDEX[item["qid"]][2]
    if answer is None or answer == "":
        return "—"
    if isinstance(answer, dict) and "choice" in answer:
        k = answer["choice"]
        return q["options"][k] if 0 <= k < len(q["options"]) else "—"
    if isinstance(answer, list):
        return f"{answer[0]} ± {answer[1]}"
    return str(answer)


def results(a: dict) -> dict:
    rows, primary, max_total = [], 0, 0
    for i, item in enumerate(a["items"]):
        q = QUESTION_INDEX[item["qid"]][2]
        n = item["n"]
        mx = ans.EGE_MAX[n]
        max_total += mx
        answer = a["answers"].get(str(i))
        blank = exam_blank(q)
        if n in ans.EGE_PART2:
            pts = a["self_scores"].get(str(i))
        else:
            pts = score_item(item, answer)
        primary += pts or 0
        rows.append({
            "i": i, "n": n, "max": mx, "part2": n in ans.EGE_PART2, "points": pts,
            "your": shown_answer(item, answer),
            "correct": (blank or {}).get("shown") or q["options"][q["correct"]],
            "explanation": q["explanation"],
            "solution": q.get("solution"),
            "solution_images": [images.url(p) for p in q.get("solution_images", [])],
            "criteria": CRITERIA.get(mx) if n in ans.EGE_PART2 else None,
            "sim": SIM_LINKS.get(item["qid"]),
        })
    full = sorted(it["n"] for it in a["items"]) == list(range(1, 27))
    return {
        "rows": rows, "primary": primary, "max": max_total,
        "test": ans.test_score(primary) if full else None,
        "pass": ans.EGE_PASS, "full": full,
        "self_pending": sum(1 for r in rows if r["part2"] and r["points"] is None),
    }


def finish(a: dict) -> None:
    if a["finished_at"]:
        return
    a["finished_at"] = datetime.utcnow().isoformat()
    r = results(a)
    a["primary_score"], a["max_score"] = r["primary"], r["max"]
    save(a)
    # Первая часть идёт в общую статистику и «Работу над ошибками», как обычные ответы.
    answered = False
    for i, item in enumerate(a["items"]):
        if item["n"] in ans.EGE_PART2 or str(i) not in a["answers"]:
            continue
        track_key, sec, q = QUESTION_INDEX[item["qid"]]
        ok = score_item(item, a["answers"][str(i)]) == ans.EGE_MAX[item["n"]]
        # задачи «только для пробника» в «Работу над ошибками» не попадают — без id вопроса
        qid = None if q.get("probnik_only") else item["qid"]
        core.record_answer(a["user_id"], f"{track_key}:{sec}", ok, qid, "probnik")
        answered = True
    if answered:
        core.update_streak(a["user_id"])


def attempt_payload(a: dict) -> dict:
    out = {
        "id": a["id"], "title": a["title"], "deadline": a["deadline"] + "Z", "now": datetime.utcnow().isoformat() + "Z",
        "finished": bool(a["finished_at"]), "answers": a["answers"],
        "items": [item_view(i, it) for i, it in enumerate(a["items"])],
    }
    if a["finished_at"]:
        out["results"] = results(a)
    return out


# ───────────── API
# Без Premium — один вариант ФИПИ бесплатно (попробовать и увидеть прогноз балла), дальше варианты и
# «свой вариант» — Premium. Свои начатые и решённые попытки открываются всегда.

FREE_TRIES = 1


def free_left(user_id: int) -> int:
    conn = core.connect()
    used = conn.execute("SELECT COUNT(*) FROM probnik_attempts WHERE user_id = ?", (user_id,)).fetchone()[0]
    conn.close()
    return max(0, FREE_TRIES - used)


def auth_user(request: web.Request) -> int:
    return request.app["auth"](request)["id"]


async def api_home(request: web.Request) -> web.Response:
    uid = request.app["auth"](request)["id"]
    premium = request.app["premium"](uid)
    out = {"premium": premium, "free_left": None if premium else free_left(uid),
           "variants": [], "numbers": [], "active": None, "history": []}
    a = active_attempt(uid)
    if a and expired(a):
        finish(a)
        a = None
    conn = core.connect()
    best = dict(conn.execute("SELECT variant_key, MAX(primary_score) FROM probnik_attempts WHERE user_id = ? "
                             "AND finished_at IS NOT NULL AND variant_key IS NOT NULL GROUP BY variant_key", (uid,)).fetchall())
    hist = conn.execute("SELECT id, title, primary_score, max_score, finished_at, items FROM probnik_attempts "
                        "WHERE user_id = ? AND finished_at IS NOT NULL ORDER BY id DESC LIMIT 5", (uid,)).fetchall()
    conn.close()
    out["variants"] = [{"key": v["key"], "title": v["title"], "source": v.get("source", ""), "count": len(v["qids"]),
                        "minutes": minutes_for(v["nums"]), "best": best.get(v["key"])}
                       for v in RESOLVED]
    out["numbers"] = [{"n": n, "max": ans.EGE_MAX[n], "part2": n in ans.EGE_PART2} for n in numbers_available()] if premium else []
    out["active"] = {"id": a["id"], "title": a["title"], "deadline": a["deadline"] + "Z"} if a else None
    out["history"] = []
    for hid, title, p, mx, fin, items in hist:
        full = sorted(it["n"] for it in json.loads(items)) == list(range(1, 27))
        out["history"].append({"id": hid, "title": title, "primary": p, "max": mx, "date": fin[:10],
                               "test": ans.test_score(p) if full else None})
    return web.json_response(out)


async def api_start(request: web.Request) -> web.Response:
    uid = auth_user(request)
    body = await request.json()
    if not request.app["premium"](uid) and not (body.get("variant") and free_left(uid)):
        raise web.HTTPPaymentRequired(text="Ещё варианты и свой вариант — с Premium")
    a = active_attempt(uid)
    if a and not expired(a):
        return web.json_response({"active": a["id"]}, status=409)
    if a:
        finish(a)
    if body.get("variant"):
        v = next((v for v in RESOLVED if v["key"] == body["variant"]), None)
        if not v:
            raise web.HTTPNotFound(text="Нет такого варианта")
        items = [{"n": n, "qid": q} for n, q in zip(v["nums"], v["qids"])]
        title, key = v["title"], v["key"]
    else:
        nums = sorted({int(n) for n in body.get("numbers", []) if str(n).isdigit()} & set(numbers_available()))
        if not nums:
            raise web.HTTPBadRequest(text="Выберите номера")
        items = [{"n": n, "qid": pick_for_number(n)} for n in nums]
        title = "Свой вариант" if len(nums) < 26 else "Полный вариант"
        key = None
    now = datetime.utcnow()
    deadline = now + timedelta(minutes=minutes_for([it["n"] for it in items]))
    conn = core.connect()
    cur = conn.execute("INSERT INTO probnik_attempts (user_id, exam, variant_key, title, items, started_at, deadline) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (uid, EXAM, key, title, json.dumps(items), now.isoformat(), deadline.isoformat()))
    conn.commit()
    conn.close()
    return web.json_response({"id": cur.lastrowid})


async def api_get(request: web.Request) -> web.Response:
    uid = auth_user(request)
    a = load(int(request.match_info["id"]), uid)
    if not a["finished_at"] and expired(a):
        finish(a)
    return web.json_response(attempt_payload(a))


def _int(x) -> bool:
    """Целое число, но не True/False (bool в Python — подкласс int)."""
    return isinstance(x, int) and not isinstance(x, bool)


async def api_save_answer(request: web.Request) -> web.Response:
    uid = auth_user(request)
    a = load(int(request.match_info["id"]), uid)
    if a["finished_at"] or expired(a):
        raise web.HTTPConflict(text="Время вышло — пробник завершён")
    body = await request.json()
    i = body.get("i")
    if not _int(i) or not 0 <= i < len(a["items"]) or a["items"][i]["n"] in ans.EGE_PART2:
        raise web.HTTPBadRequest(text="Нет такого задания")
    value = body.get("value")
    if value in (None, "", [], ["", ""]):
        a["answers"].pop(str(i), None)
    elif isinstance(value, dict) and _int(value.get("choice")):
        a["answers"][str(i)] = {"choice": value["choice"]}
    elif isinstance(value, list) and len(value) == 2:
        a["answers"][str(i)] = [str(value[0])[:20], str(value[1])[:20]]
    else:
        a["answers"][str(i)] = str(value)[:40]
    save(a)
    return web.json_response({"ok": True})


async def api_finish(request: web.Request) -> web.Response:
    uid = auth_user(request)
    a = load(int(request.match_info["id"]), uid)
    finish(a)
    return web.json_response(attempt_payload(a))


async def api_self_score(request: web.Request) -> web.Response:
    uid = auth_user(request)
    a = load(int(request.match_info["id"]), uid)
    if not a["finished_at"]:
        raise web.HTTPConflict(text="Сначала завершите пробник")
    body = await request.json()
    i, pts = body.get("i"), body.get("points")
    if not _int(i) or not 0 <= i < len(a["items"]) or a["items"][i]["n"] not in ans.EGE_PART2:
        raise web.HTTPBadRequest(text="Нет такого задания второй части")
    if not _int(pts) or not 0 <= pts <= ans.EGE_MAX[a["items"][i]["n"]]:
        raise web.HTTPBadRequest(text="Неверный балл")
    a["self_scores"][str(i)] = pts
    r = results(a)
    a["primary_score"] = r["primary"]
    save(a)
    return web.json_response(attempt_payload(a))


def add_routes(app: web.Application) -> None:
    app.router.add_get("/api/probnik", api_home)
    app.router.add_post("/api/probnik/start", api_start)
    app.router.add_get(r"/api/probnik/{id:\d+}", api_get)
    app.router.add_post(r"/api/probnik/{id:\d+}/answer", api_save_answer)
    app.router.add_post(r"/api/probnik/{id:\d+}/finish", api_finish)
    app.router.add_post(r"/api/probnik/{id:\d+}/self", api_self_score)
