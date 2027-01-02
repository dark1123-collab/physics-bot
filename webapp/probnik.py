"""«Пробник» мини-приложения: полный вариант ЕГЭ или ОГЭ на время (варианты ФИПИ из questions/variants.py
или свой — по выбранным номерам), баллы как на экзамене, вторая часть — самооценка по критериям.
ЕГЭ: 26 заданий, 45 первичных → тестовые баллы. ОГЭ: 22 задания, 39 первичных → оценка.

Только для Premium. Попытка хранится в stats.db (probnik_attempts) и переживает закрытие приложения.
"""
import json
import logging
import random
from datetime import datetime, timedelta

from aiohttp import web

import core
from questions import QUESTION_INDEX, TRACKS, forecast
from questions.sim_links import SIM_LINKS
from questions.variants import VARIANTS
from webapp import answers as ans
from webapp import images

GRACE = timedelta(seconds=30)   # ответы, отправленные чуть позже конца времени, ещё принимаются
EXAM = "ege"   # по умолчанию (старые клиенты и попытки)

# Экзамены: баллы за номера, номера второй части (самооценка), число заданий, время полного варианта.
EXAMS = {
    "ege": {"max": ans.EGE_MAX, "part2": ans.EGE_PART2, "count": 26, "minutes": ans.EGE_MINUTES, "total": 45},
    "oge": {"max": ans.OGE_MAX, "part2": ans.OGE_PART2, "count": 22, "minutes": ans.OGE_MINUTES, "total": 39},
}
# ОГЭ №20–22 в базе не разложены по номерам: это расчётные задачи по темам (механика, тепло, электричество)
OGE_CALC_SECTIONS = ("task20m", "task20t", "task20e")


def exam_of(value) -> str:
    return value if value in EXAMS else EXAM

# Общие критерии ФИПИ для второй части (подробные — в решении задачи).
CRITERIA_EGE = {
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
CRITERIA_OGE = {
    17: ["3 — есть схема или рисунок установки, формула для расчёта, верные результаты прямых измерений и верный ответ",
         "2 — всё верно, но ошибка в одном из элементов (например, в единицах или в записи измерений)",
         "1 — записаны верные результаты прямых измерений, но расчёта нет или он неверный",
         "0 — всё остальное"],
    18: ["2 — верный ответ и достаточное обоснование без ошибок",
         "1 — верный ответ, но обоснование недостаточное или с ошибкой",
         "0 — всё остальное"],
    20: ["3 — полное решение: краткое условие, нужные законы и формулы, расчёт и верный ответ",
         "2 — решение верное, но ошибка в вычислениях, единицах или нет одного из элементов",
         "1 — записаны исходные формулы, но решение не доведено или с ошибкой",
         "0 — всё остальное"],
}
CRITERIA_OGE[19] = CRITERIA_OGE[18]
CRITERIA_OGE[21] = CRITERIA_OGE[22] = CRITERIA_OGE[20]


def criteria(exam: str, n: int) -> list[str] | None:
    if n not in EXAMS[exam]["part2"]:
        return None
    return CRITERIA_OGE.get(n) if exam == "oge" else CRITERIA_EGE.get(EXAMS[exam]["max"][n])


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


def number_questions(exam: str, n: int) -> list[dict]:
    sections = TRACKS[exam]["sections"]
    if exam == "oge" and n >= 20:
        return [q for k in OGE_CALC_SECTIONS for q in sections.get(k, {}).get("questions", [])]
    return sections.get(section_key(n), {}).get("questions", [])


def numbers_available(exam: str = EXAM) -> list[int]:
    return [n for n in range(1, EXAMS[exam]["count"] + 1) if number_questions(exam, n)]


def variant_pool(n: int, exam: str) -> list[dict]:
    """Задачи номера для своего варианта; в первой части — только с ответом, который вписывается как в бланке."""
    qs = number_questions(exam, n)
    if n not in EXAMS[exam]["part2"]:
        qs = [q for q in qs if ans.blank_answer(q)] or qs
    return qs


def build_forecast() -> dict:
    """Прогноз ЕГЭ-2027 (questions/forecast.py) с учётом реальных вариантов 2026 года."""
    real = {}
    for v in RESOLVED:
        if v["key"].startswith("ege_2026"):
            for n, qid in zip(v["nums"], v["qids"]):
                real.setdefault(n, []).append(QUESTION_INDEX[qid][2])
    return forecast.build({n: variant_pool(n, "ege") for n in range(1, 27)}, real)


FORECAST = build_forecast()


def pick_for_number(n: int, exam: str = EXAM, used: set | None = None) -> str:
    """Задача для своего варианта: ЕГЭ — по прогнозу 2027 года, ОГЭ — случайная. used — не повторять по возможности."""
    if exam == "ege" and FORECAST.get(n):
        return forecast.pick(FORECAST[n], used or ())["id"]
    qs = variant_pool(n, exam)
    fresh = [q for q in qs if q["id"] not in (used or ())]   # ОГЭ №20–22 берутся из общего набора — без повторов
    return random.choice(fresh or qs)["id"]


def minutes_for(numbers: list[int], exam: str = EXAM) -> int:
    e = EXAMS[exam]
    total = sum(e["max"][n] for n in numbers)
    return max(10, round(e["minutes"] * total / e["total"]))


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


def item_view(i: int, item: dict, exam: str = EXAM) -> dict:
    q = QUESTION_INDEX[item["qid"]][2]
    n = item["n"]
    part2 = n in EXAMS[exam]["part2"]
    blank = None if part2 else exam_blank(q)
    return {
        "i": i, "n": n, "max": EXAMS[exam]["max"][n], "part2": part2,
        "text": ans.question_text_for_blank(q, blank),
        "image": images.url(q.get("image")),
        "image_size": images.size(q.get("image")),
        "kind": blank["kind"] if blank else None,
        "unit": blank["unit"] if blank else None,
        "hint": (blank.get("hint") or ans.hint(blank)) if blank else None,
        "options": q["options"] if not part2 and not blank else None,
    }


def score_item(item: dict, answer, exam: str = EXAM) -> int:
    q = QUESTION_INDEX[item["qid"]][2]
    mx = EXAMS[exam]["max"][item["n"]]
    blank = exam_blank(q)
    if answer is None:
        return 0
    if isinstance(answer, dict) and "choice" in answer:
        return mx if answer["choice"] == q["correct"] else 0
    if not blank:
        return 0
    return ans.points(ans.errors(blank, answer), mx)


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


def is_full(exam: str, items: list[dict]) -> bool:
    return sorted(it["n"] for it in items) == list(range(1, EXAMS[exam]["count"] + 1))


def results(a: dict) -> dict:
    exam = exam_of(a.get("exam"))
    part2s = EXAMS[exam]["part2"]
    rows, primary, max_total = [], 0, 0
    for i, item in enumerate(a["items"]):
        q = QUESTION_INDEX[item["qid"]][2]
        n = item["n"]
        mx = EXAMS[exam]["max"][n]
        max_total += mx
        answer = a["answers"].get(str(i))
        blank = exam_blank(q)
        if n in part2s:
            pts = a["self_scores"].get(str(i))
        else:
            pts = score_item(item, answer, exam)
        primary += pts or 0
        rows.append({
            "i": i, "n": n, "max": mx, "part2": n in part2s, "points": pts,
            "your": shown_answer(item, answer),
            "correct": (blank or {}).get("shown") or q["options"][q["correct"]],
            "explanation": q["explanation"],
            "solution": q.get("solution"),
            "solution_images": [images.url(p) for p in q.get("solution_images", [])],
            "criteria": criteria(exam, n),
            "sim": SIM_LINKS.get(item["qid"]),
        })
    full = is_full(exam, a["items"])
    return {
        "exam": exam, "rows": rows, "primary": primary, "max": max_total,
        "test": ans.test_score(primary) if full and exam == "ege" else None,
        "grade": ans.oge_grade(primary) if full and exam == "oge" else None,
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
    exam = exam_of(a.get("exam"))
    answered = False
    for i, item in enumerate(a["items"]):
        if item["n"] in EXAMS[exam]["part2"] or str(i) not in a["answers"]:
            continue
        track_key, sec, q = QUESTION_INDEX[item["qid"]]
        ok = score_item(item, a["answers"][str(i)], exam) == EXAMS[exam]["max"][item["n"]]
        # задачи «только для пробника» в «Работу над ошибками» не попадают — без id вопроса
        qid = None if q.get("probnik_only") else item["qid"]
        core.record_answer(a["user_id"], f"{track_key}:{sec}", ok, qid, "probnik")
        answered = True
    if answered:
        core.update_streak(a["user_id"])


def attempt_payload(a: dict) -> dict:
    exam = exam_of(a.get("exam"))
    out = {
        "id": a["id"], "exam": exam, "title": a["title"], "deadline": a["deadline"] + "Z",
        "now": datetime.utcnow().isoformat() + "Z", "finished": bool(a["finished_at"]), "answers": a["answers"],
        "items": [item_view(i, it, exam) for i, it in enumerate(a["items"])],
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
    exam = exam_of(request.query.get("exam"))
    e = EXAMS[exam]
    premium = request.app["premium"](uid)
    out = {"premium": premium, "free_left": None if premium else free_left(uid), "exam": exam,
           "total": e["total"], "full_minutes": e["minutes"], "count": e["count"],
           "variants": [], "numbers": [], "active": None, "history": []}
    a = active_attempt(uid)
    if a and expired(a):
        finish(a)
        a = None
    conn = core.connect()
    best = dict(conn.execute("SELECT variant_key, MAX(primary_score) FROM probnik_attempts WHERE user_id = ? "
                             "AND finished_at IS NOT NULL AND variant_key IS NOT NULL GROUP BY variant_key", (uid,)).fetchall())
    hist = conn.execute("SELECT id, title, primary_score, max_score, finished_at, items FROM probnik_attempts "
                        "WHERE user_id = ? AND finished_at IS NOT NULL AND exam = ? ORDER BY id DESC LIMIT 5",
                        (uid, exam)).fetchall()
    conn.close()
    out["variants"] = [{"key": v["key"], "title": v["title"], "source": v.get("source", ""), "count": len(v["qids"]),
                        "minutes": minutes_for(v["nums"], exam), "best": best.get(v["key"])}
                       for v in RESOLVED if exam_of(v.get("exam")) == exam]
    out["numbers"] = [{"n": n, "max": e["max"][n], "part2": n in e["part2"]} for n in numbers_available(exam)] if premium else []
    out["active"] = {"id": a["id"], "title": a["title"], "deadline": a["deadline"] + "Z",
                     "exam": exam_of(a.get("exam"))} if a else None
    out["history"] = []
    for hid, title, p, mx, fin, items in hist:
        full = is_full(exam, json.loads(items))
        out["history"].append({"id": hid, "title": title, "primary": p, "max": mx, "date": fin[:10],
                               "test": ans.test_score(p) if full and exam == "ege" else None,
                               "grade": ans.oge_grade(p) if full and exam == "oge" else None})
    return web.json_response(out)


def recent_qids(uid: int, exam: str, last: int = 10) -> set[str]:
    """Задачи из последних пробников ученика — в новый вариант они попадают в последнюю очередь."""
    conn = core.connect()
    rows = conn.execute("SELECT items FROM probnik_attempts WHERE user_id = ? AND exam = ? ORDER BY id DESC LIMIT ?",
                        (uid, exam, last)).fetchall()
    conn.close()
    return {it["qid"] for (items,) in rows for it in json.loads(items)}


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
    exam = exam_of(body.get("exam"))
    if body.get("variant"):
        v = next((v for v in RESOLVED if v["key"] == body["variant"]), None)
        if not v:
            raise web.HTTPNotFound(text="Нет такого варианта")
        exam = exam_of(v.get("exam"))
        items = [{"n": n, "qid": q} for n, q in zip(v["nums"], v["qids"])]
        title, key = v["title"], v["key"]
    else:
        nums = sorted({int(n) for n in body.get("numbers", []) if str(n).isdigit()} & set(numbers_available(exam)))
        if not nums:
            raise web.HTTPBadRequest(text="Выберите номера")
        items, used = [], recent_qids(uid, exam)
        for n in nums:
            qid = pick_for_number(n, exam, used)
            used.add(qid)
            items.append({"n": n, "qid": qid})
        name = "ОГЭ" if exam == "oge" else "ЕГЭ"
        title = f"Свой вариант {name}" if len(nums) < EXAMS[exam]["count"] else f"Полный вариант {name}"
        if exam == "ege" and title.startswith("Полный"):
            title = "Прогноз ЕГЭ-2027"
        key = None
    now = datetime.utcnow()
    deadline = now + timedelta(minutes=minutes_for([it["n"] for it in items], exam))
    conn = core.connect()
    cur = conn.execute("INSERT INTO probnik_attempts (user_id, exam, variant_key, title, items, started_at, deadline) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (uid, exam, key, title, json.dumps(items), now.isoformat(), deadline.isoformat()))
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
    if not _int(i) or not 0 <= i < len(a["items"]) or a["items"][i]["n"] in EXAMS[exam_of(a.get("exam"))]["part2"]:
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
    e = EXAMS[exam_of(a.get("exam"))]
    if not _int(i) or not 0 <= i < len(a["items"]) or a["items"][i]["n"] not in e["part2"]:
        raise web.HTTPBadRequest(text="Нет такого задания второй части")
    if not _int(pts) or not 0 <= pts <= e["max"][a["items"][i]["n"]]:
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
