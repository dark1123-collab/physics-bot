"""Проверка сервера мини-приложения (webapp/server.py) на временной базе.

    PYTHONIOENCODING=utf-8 python tools/test_webapp.py

Проверяет подпись initData, все запросы API, запись ответов в общую stats.db
(серия, ошибки — те же, что у бота) и разбор ответа в режиме «как на экзамене».
"""
import asyncio
import hashlib
import hmac
import json
import os
import re
import sys
import tempfile
import time
from urllib.parse import urlencode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from aiohttp.test_utils import TestClient, TestServer  # noqa: E402

import core  # noqa: E402
from questions import QUESTION_INDEX, TRACKS  # noqa: E402
from webapp import server  # noqa: E402

TOKEN = "123456:TEST-token"
errors = []


def fail(msg):
    errors.append(msg)
    print("FAIL", msg)


def init_data(user_id, token=TOKEN, age=0, tamper=False):
    fields = {"auth_date": str(int(time.time()) - age), "query_id": "AAA",
              "user": json.dumps({"id": user_id, "first_name": "Тест"}, ensure_ascii=False)}
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if tamper:
        fields["user"] = fields["user"].replace("Тест", "Взлом")
    return urlencode(fields)


def check_signature():
    if (server.check_init_data(init_data(7), TOKEN) or {}).get("id") != 7:
        fail("верная подпись не принята")
    if server.check_init_data(init_data(7, tamper=True), TOKEN):
        fail("подделанные данные приняты")
    if server.check_init_data(init_data(7, token="other:token"), TOKEN):
        fail("подпись чужим токеном принята")
    if server.check_init_data(init_data(7, age=2 * 86400), TOKEN):
        fail("данные двухдневной давности приняты")
    if server.check_init_data("", TOKEN):
        fail("пустые данные приняты")


def check_exam_parse():
    cases = {"6 кДж": (6.0, "кДж"), "4,5 кДж": (4.5, "кДж"), "−2 м/с": (-2.0, "м/с"), "120": (120.0, ""),
             "2 м/с²": (2.0, "м/с²"), "Вариант 2": None, "2·10⁻⁶ Кл": None, "3 и 4": None, "F = ma": None}
    for text, want in cases.items():
        got = server.exam_answer({"options": [text], "correct": 0})
        if got != want:
            fail(f"разбор «{text}»: {got}, ожидалось {want}")
    for typed, want in {"6": 6.0, " 4,5 ": 4.5, "−2": -2.0, "abc": None, "": None}.items():
        if server.parse_number(typed) != want:
            fail(f"ввод «{typed}» → {server.parse_number(typed)}")
    n = sum(1 for _, _, q in QUESTION_INDEX.values() if server.exam_answer(q))
    print(f"задач с числовым ответом (режим экзамена без вариантов): {n} из {len(QUESTION_INDEX)}")


async def check_api():
    tmp = tempfile.mkdtemp()
    core.DB_PATH = os.path.join(tmp, "stats.db")
    core.init_db()
    client = TestClient(TestServer(server.make_app(TOKEN)))
    await client.start_server()
    h = {"X-Init-Data": init_data(42)}
    try:
        r = await client.get("/api/me")
        if r.status != 401:
            fail(f"/api/me без подписи: {r.status}, ожидалось 401")
        r = await client.get("/api/me", headers={"X-Init-Data": init_data(42, tamper=True)})
        if r.status != 401:
            fail(f"/api/me с подделкой: {r.status}")

        me = await (await client.get("/api/me", headers=h)).json()
        if me["total"] != 0 or me["streak"] != 0 or me["name"] != "Тест":
            fail(f"новый пользователь: {me}")

        tracks = await (await client.get("/api/tracks", headers=h)).json()
        if [t["key"] for t in tracks] != ["ege", "oge", "grades_7_9"]:
            fail(f"треки: {[t['key'] for t in tracks]}")
        ege = {s["key"]: s for s in tracks[0]["sections"]}
        if "task23" not in ege or any(k.startswith("theory") or k in ("hard", "formulas") for k in ege):
            fail(f"разделы ЕГЭ: {sorted(ege)}")

        # квиз: один верный и один неверный ответ
        sess = await (await client.get("/api/session?track=ege&section=task23&mode=quiz", headers=h)).json()
        qs = sess["questions"]
        if not 1 <= len(qs) <= server.SESSION_SIZE or any(q["options"] is None for q in qs):
            fail(f"сессия квиза: {len(qs)} вопросов")
        if any("correct" in q or "explanation" in q for q in qs):
            fail("в сессии виден правильный ответ")
        q0 = QUESTION_INDEX[qs[0]["id"]][2]
        res = await (await client.post("/api/answer", json={"id": qs[0]["id"], "choice": q0["correct"]}, headers=h)).json()
        if not res["correct"] or res["streak"] != 1:
            fail(f"верный ответ: {res['correct']}, серия {res['streak']}")
        q1 = QUESTION_INDEX[qs[1]["id"]][2]
        wrong = (q1["correct"] + 1) % len(q1["options"])
        res = await (await client.post("/api/answer", json={"id": qs[1]["id"], "choice": wrong}, headers=h)).json()
        if res["correct"] or res["correct_index"] != q1["correct"]:
            fail("неверный ответ засчитан")
        if core.get_mistakes(42) != [qs[1]["id"]]:
            fail(f"ошибки: {core.get_mistakes(42)}")

        me = await (await client.get("/api/me", headers=h)).json()
        if (me["total"], me["correct"], me["mistakes"], me["streak"], me["today"]) != (2, 1, 1, 1, 2):
            fail(f"статистика после 2 ответов: {me}")
        tracks = await (await client.get("/api/tracks", headers=h)).json()
        t23 = next(s for s in tracks[0]["sections"] if s["key"] == "task23")
        if (t23["answered"], t23["pct"]) != (2, 50):
            fail(f"процент по №23: {t23}")

        # работа над ошибками
        ms = await (await client.get("/api/session?section=mistakes", headers=h)).json()
        if [q["id"] for q in ms["questions"]] != [qs[1]["id"]] or not ms["questions"][0]["origin"]:
            fail(f"работа над ошибками: {ms}")

        # режим экзамена: числовые без вариантов, ответ вписывается
        sess = await (await client.get("/api/session?track=ege&section=task23&mode=exam", headers=h)).json()
        typed = [q for q in sess["questions"] if q["options"] is None]
        if not typed:
            fail("в №23 нет задач с вписываемым ответом")
        else:
            q = typed[0]
            value, unit = server.exam_answer(QUESTION_INDEX[q["id"]][2])
            if q["unit"] != unit:
                fail(f"единицы: {q['unit']} ≠ {unit}")
            good = f"{value:g}".replace(".", ",")
            res = await (await client.post("/api/answer", json={"id": q["id"], "typed": good}, headers=h)).json()
            if not res["correct"]:
                fail(f"вписанный верный ответ «{good}» не засчитан")
            res = await (await client.post("/api/answer", json={"id": q["id"], "typed": str(value + 1)}, headers=h)).json()
            if res["correct"]:
                fail("вписанный неверный ответ засчитан")
            r = await client.post("/api/answer", json={"id": q["id"], "typed": "abc"}, headers=h)
            if r.status != 400:
                fail(f"ввод «abc»: {r.status}")

        # лимит «как на экзамене»: FREE_EXAM_PER_DAY разных задач в день, дальше 402
        h2 = {"X-Init-Data": init_data(77)}
        numeric = [qid for qid, (_, _, q) in QUESTION_INDEX.items() if server.exam_answer(q)][:server.FREE_EXAM_PER_DAY + 1]
        for k, qid in enumerate(numeric[:-1]):
            r = await client.post("/api/answer", json={"id": qid, "typed": "0"}, headers=h2)
            body = await r.json()
            if r.status != 200 or body["exam_left"] != server.FREE_EXAM_PER_DAY - k - 1:
                fail(f"лимит: ответ {k + 1} → {r.status}, осталось {body.get('exam_left')}")
        r = await client.post("/api/answer", json={"id": numeric[-1], "typed": "0"}, headers=h2)
        if r.status != 402 or not (await r.json()).get("limit"):
            fail(f"ответ сверх лимита: {r.status}")
        if (await client.post("/api/answer", json={"id": numeric[0], "typed": "1"}, headers=h2)).status != 200:
            fail("повторный ответ на уже начатую сегодня задачу заблокирован")
        q4 = QUESTION_INDEX[numeric[-1]][2]
        if (await client.post("/api/answer", json={"id": numeric[-1], "choice": q4["correct"]}, headers=h2)).status != 200:
            fail("квиз (выбор варианта) заблокирован лимитом экзамена")
        me2 = await (await client.get("/api/me", headers=h2)).json()
        if me2["exam_left"] != 0 or me2["exam_limit"] != server.FREE_EXAM_PER_DAY:
            fail(f"/api/me после лимита: {me2}")

        # названия без значков-эмодзи
        for t in tracks:
            for s in [t] + t["sections"]:
                for key in ("title", "button"):
                    if key in s and re.search(r"[\U0001F300-\U0001FAFF☀-➿]", s[key]):
                        fail(f"значок в названии: {s[key]}")
        if server.plain("🎓 ЕГЭ · №5 Механика") != "ЕГЭ · №5 Механика":
            fail(f"plain: {server.plain('🎓 ЕГЭ · №5 Механика')}")

        # ошибки запроса
        for url in ("/api/session?track=ege&section=nope", "/api/session?track=nope&section=task01"):
            if (await client.get(url, headers=h)).status != 404:
                fail(f"{url} не 404")
        if (await client.post("/api/answer", json={"id": "nope", "choice": 0}, headers=h)).status != 404:
            fail("ответ на несуществующий вопрос не 404")
        if (await client.post("/api/answer", json={"id": qs[0]["id"], "choice": 9}, headers=h)).status != 400:
            fail("вариант 9 не 400")

        # картинки и страница отдаются
        img = next(q["image"] for _, _, q0 in QUESTION_INDEX.values() for q in [server.question_payload(q0["id"], "quiz")] if q["image"])
        if (await client.get(img)).status != 200:
            fail(f"картинка {img} не отдаётся")
        if (await client.get("/")).status != 200 or (await client.get("/static/app.js")).status != 200:
            fail("страница приложения не отдаётся")

        # все вопросы всех разделов собираются без ошибок
        n = 0
        for tk, t in TRACKS.items():
            for sk, s in t["sections"].items():
                for q in s["questions"]:
                    for mode in ("quiz", "exam"):
                        server.question_payload(q["id"], mode)
                    server.answer_payload(q, True)
                    n += 1
        print(f"вопросов проверено: {n}")
    finally:
        await client.close()


check_signature()
check_exam_parse()
asyncio.run(check_api())
print("OK" if not errors else f"ОШИБОК: {len(errors)}")
sys.exit(1 if errors else 0)
