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
from datetime import datetime, timedelta
from urllib.parse import urlencode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from aiohttp.test_utils import TestClient, TestServer  # noqa: E402

import core  # noqa: E402
from questions import QUESTION_INDEX, TRACKS  # noqa: E402
from webapp import answers, probnik, server  # noqa: E402

TOKEN = "123456:TEST-token"
errors = []


def fail(msg):
    errors.append(msg)
    print("FAIL", msg)


def init_data(user_id, token=TOKEN, age=0, tamper=False, start=None):
    fields = {"auth_date": str(int(time.time()) - age), "query_id": "AAA",
              "user": json.dumps({"id": user_id, "first_name": "Тест"}, ensure_ascii=False)}
    if start:
        fields["start_param"] = start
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
    def kind(text, body=""):
        b = answers.blank_answer({"options": [text], "correct": 0, "text": body})
        return b and (b["kind"], b["value"], b["unit"])
    cases = {"6 кДж": ("number", 6.0, "кДж"), "4,5 кДж": ("number", 4.5, "кДж"), "−2 м/с": ("number", -2.0, "м/с"),
             "120": ("number", 120.0, ""), "2 м/с²": ("number", 2.0, "м/с²"), "2·10⁻⁶ Кл": ("number", 2e-06, "Кл"), "F = ma": None,
             "В 2 раза": ("number", 2.0, ""), "Уменьшится в 3 раза": ("number", 3.0, ""), "Точка 4": ("number", 4.0, ""),
             "156 000 Дж": ("number", 156000.0, "Дж"), "1·10⁵ Па": ("number", 100000.0, "Па"),
             "1 и 5": ("set", "15", ""), "0,2": ("number", 0.2, ""), "1,8": ("number", 1.8, ""), "(3,4 ± 0,2) В": ("pm", [3.4, 0.2], "В"), "Вариант 2": None}
    for text, want in cases.items():
        if kind(text) != want:
            fail(f"разбор «{text}»: {kind(text)}, ожидалось {want}")
    if kind("Вариант 2", "Вариант 1: 1, 2\nВариант 2: 3, 1, 4") != ("set", "134", ""):
        fail("Вариант 2 → set 134")
    if kind("Вариант 1", "Вариант 1: Энергия — 2, Работа — 3") != ("seq", "23", ""):
        fail("Вариант 1 → seq 23")
    b = {"kind": "set", "value": "134"}
    for typed, want in {"134": 0, "4 3 1": 0, "13": 1, "1345": 1, "135": 2, "1134": 99, "abc": None}.items():
        if answers.errors(b, typed) != want:
            fail(f"set 134 ← «{typed}»: {answers.errors(b, typed)}")
    b = {"kind": "seq", "value": "21"}
    for typed, want in {"21": 0, "23": 1, "12": 2, "2": 99}.items():
        if answers.errors(b, typed) != want:
            fail(f"seq 21 ← «{typed}»: {answers.errors(b, typed)}")
    if answers.errors({"kind": "pm", "value": [3.4, 0.2]}, ["3,4", "0,2"]) != 0:
        fail("pm 3,4 ± 0,2")
    # округление: 0,628 → «0,63»; одна значащая цифра, «посередине» и неточное целое — нет
    for value, typed, want in [(0.628, "0,63", 0), (0.628, "0,6", 99), (6.28, "6,3", 0), (12.5, "13", 99), (12.5, "12", 99),
                               (121, "120", 99), (6.28e-19, "6,3·10^-19", 0), (0.628, "0,64", 99), (0.25, "0,3", 99)]:
        if answers.errors({"kind": "number", "value": value}, typed, rounded=True) != want:
            fail(f"округление {value} ← «{typed}»: {answers.errors({'kind': 'number', 'value': value}, typed, rounded=True)}")
    # в первой части округлённый ответ не засчитывается
    if answers.errors({"kind": "number", "value": 1.44}, "1,4") != 99 or answers.errors({"kind": "number", "value": 1.44}, "1,44") != 0:
        fail("часть 1: «1,4» при 1,44")
    if not answers.part2_section("ege", "task23") or answers.part2_section("ege", "task04") \
            or not answers.part2_section("oge", "task20m") or answers.part2_section("oge", "task06"):
        fail("part2_section")
    # маленькие ответы: допуск относительный — «0» или 5·10⁻¹⁹ вместо 4·10⁻¹⁹ не засчитываются
    b = {"kind": "number", "value": 4e-19}
    for typed, want in {"4·10^-19": 0, "4*10^(-19)": 0, "0": 99, "5e-19": 99, "1e-12": 99}.items():
        if answers.errors(b, typed) != want:
            fail(f"4·10⁻¹⁹ ← «{typed}»: {answers.errors(b, typed)}")
    if (answers.points(0, 2), answers.points(1, 2), answers.points(1, 1), answers.points(2, 2)) != (2, 1, 0, 0):
        fail("баллы за ошибки")
    if sum(answers.OGE_MAX.values()) != 39 or sorted(answers.OGE_MAX) != list(range(1, 23)):
        fail("баллы ОГЭ по номерам: 22 задания, всего 39")
    if sum(answers.EGE_MAX.values()) != 45 or answers.test_score(45) != 100 or answers.test_score(8) != 36:
        fail("шкала ЕГЭ")
    # минус с телефона: «-», «−», «–» (iOS: долгое нажатие), «—»; и в показателе степени
    for typed, want in {"6": 6.0, " 4,5 ": 4.5, "−2": -2.0, "–2,5": -2.5, "—3": -3.0, "-0,5": -0.5, "2·10^–3": 2e-3, "abc": None, "": None}.items():
        if answers.parse_number(typed) != want:
            fail(f"ввод «{typed}» → {answers.parse_number(typed)}")
    n = sum(1 for _, _, q in QUESTION_INDEX.values() if answers.blank_answer(q))
    print(f"задач, где ответ вписывается как в бланке: {n} из {len(QUESTION_INDEX)}")


async def check_api():
    tmp = tempfile.mkdtemp()
    core.DB_PATH = os.path.join(tmp, "stats.db")
    core.init_db()
    app = server.make_app(TOKEN)
    invoices = []

    async def fake_invoice(token, plan):
        invoices.append(plan)
        return f"https://t.me/$invoice-{plan}"
    app["invoice_link"] = fake_invoice
    client = TestClient(TestServer(app))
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
        total23 = sum(1 for q in TRACKS["ege"]["sections"]["task23"]["questions"] if q.get("id") in QUESTION_INDEX)
        if len(qs) != total23 or any(q["options"] is None for q in qs):
            fail(f"сессия квиза: {len(qs)} вопросов")
        if any("correct" in q or "explanation" in q for q in qs):
            fail("в сессии виден правильный ответ")
        # отпечаток верного варианта (для мгновенного вердикта в приложении) совпадает ровно с одним вариантом
        import hashlib
        for q in qs:
            hits = [k for k in range(len(q["options"]))
                    if hashlib.sha256(f"{q['id']}:{k}".encode()).hexdigest()[:12] == q["ck"]]
            if hits != [QUESTION_INDEX[q["id"]][2]["correct"]]:
                fail(f"отпечаток ответа {q['id']}: {hits}")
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

        # следующий заход в номер: весь номер, нерешённые сначала, две решённые — в конце
        nxt = await (await client.get("/api/session?track=ege&section=task23&mode=quiz", headers=h)).json()
        ids = [q["id"] for q in nxt["questions"]]
        if len(ids) != total23 or set(ids[-2:]) != {qs[0]["id"], qs[1]["id"]} or nxt["total"] != total23 \
                or nxt["done"] != 2 or len(nxt["fresh"]) != total23 - 2 or set(nxt["fresh"]) & set(ids[-2:]):
            fail(f"следующий заход: total {nxt['total']}, done {nxt['done']}, fresh {nxt['fresh']}")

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
            blank = answers.blank_answer(QUESTION_INDEX[q["id"]][2])
            if q["unit"] != blank["unit"] or q["kind"] != blank["kind"]:
                fail(f"бланк: {q['kind']} {q['unit']} ≠ {blank}")
            value = blank["value"] if blank["kind"] == "number" else 1
            good = f"{value:g}".replace(".", ",") if blank["kind"] == "number" else blank["shown"]
            res = await (await client.post("/api/answer", json={"id": q["id"], "typed": good}, headers=h)).json()
            if not res["correct"]:
                fail(f"вписанный верный ответ «{good}» не засчитан")
            res = await (await client.post("/api/answer", json={"id": q["id"], "typed": str(value + 1) if blank["kind"] == "number" else "99999"}, headers=h)).json()
            if res["correct"]:
                fail("вписанный неверный ответ засчитан")
            r = await client.post("/api/answer", json={"id": q["id"], "typed": "abc"}, headers=h)
            if r.status != 400:
                fail(f"ввод «abc»: {r.status}")
            # огромная степень не вешает сервер и не даёт 500; единицы в ответе отрезаются
            t0 = time.time()
            for big in ("1*10^400", "1·10^10000000", "10^100000000"):
                r = await client.post("/api/answer", json={"id": q["id"], "typed": big}, headers=h)
                if r.status not in (200, 400):
                    fail(f"ввод «{big}»: {r.status}")
            if time.time() - t0 > 2:
                fail("ответ с огромной степенью считается слишком долго")
            if blank["kind"] == "number":
                res = await (await client.post("/api/answer", json={"id": q["id"], "typed": good + " м/с"}, headers=h)).json()
                if not res["correct"]:
                    fail(f"«{good} м/с» не засчитан")
        # кривые тела запросов — 400, не 500
        for path, body in (("/api/answer", [1, 2]), ("/api/answer", None), ("/api/answer", "s"), ("/api/answer", {"id": [1]}),
                           ("/api/cards/mark", {"id": ["x"]}), ("/api/profile", [1]), ("/api/premium/invoice", "x"),
                           ("/api/answer", {"id": qs[0]["id"], "choice": True})):
            r = await client.post(path, json=body, headers=h)
            if r.status != 400:
                fail(f"{path} {body!r}: {r.status}")
        r = await client.post("/api/answer", data="not json", headers=h)
        if r.status != 400:
            fail(f"не-JSON: {r.status}")
        r = await client.get("/api/probnik/99999999999999999999999", headers=h)
        if r.status not in (400, 404):
            fail(f"огромный id пробника: {r.status}")
        # задачи «только для пробника» через /api/answer не отдаются
        po = next((k for k, v in QUESTION_INDEX.items() if v[2].get("probnik_only")), None)
        if po:
            r = await client.post("/api/answer", json={"id": po, "choice": 0}, headers=h)
            if r.status != 404:
                fail(f"задача только для пробника через /api/answer: {r.status}")
        # переписанные задачи (ege/retired.py): прежняя версия из «Работы над ошибками» открывается и принимает ответ
        old = next(k for k, v in QUESTION_INDEX.items() if v[2].get("retired"))
        h3 = {"X-Init-Data": init_data(79)}
        for choice, left in (((QUESTION_INDEX[old][2]["correct"] + 1) % 4, True), (QUESTION_INDEX[old][2]["correct"], False)):
            r = await client.post("/api/answer", json={"id": old, "choice": choice}, headers=h3)
            if r.status != 200 or (old in core.get_mistakes(79)) != left:
                fail(f"прежняя версия задачи в работе над ошибками: {r.status}, {left}")

        # «как на экзамене» — 20 задач в день бесплатно (у Premium — без лимита); «Работа над ошибками» без лимита
        if server.FREE_EXAM_PER_DAY != 20 or server.FREE_MISTAKES is not None:
            fail(f"лимиты: {server.FREE_EXAM_PER_DAY}, {server.FREE_MISTAKES}")
        saved_limit = server.FREE_EXAM_PER_DAY
        # если лимит включить — FREE_EXAM_PER_DAY разных задач в день, дальше 402
        server.FREE_EXAM_PER_DAY = 5
        h2 = {"X-Init-Data": init_data(77)}
        numeric = [qid for qid, (_, _, q) in QUESTION_INDEX.items() if (answers.blank_answer(q) or {}).get("kind") == "number"][:server.FREE_EXAM_PER_DAY + 1]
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
        server.FREE_EXAM_PER_DAY = saved_limit

        # названия без значков-эмодзи
        for t in tracks:
            for s in [t] + t["sections"]:
                for key in ("title", "button"):
                    if key in s and re.search(r"[\U0001F300-\U0001FAFF☀-➿]", s[key]):
                        fail(f"значок в названии: {s[key]}")
        if server.plain("🎓 ЕГЭ · №5 Механика") != "ЕГЭ · №5 Механика":
            fail(f"plain: {server.plain('🎓 ЕГЭ · №5 Механика')}")

        # пробник: без Premium закрыт; тестировщик включает Premium переключателем
        if (await (await client.get("/api/probnik", headers=h)).json())["premium"]:
            fail("пробник открыт без Premium")
        if (await client.post("/api/probnik/start", json={"numbers": [1]}, headers=h)).status != 402:
            fail("старт пробника без Premium не 402")
        # без Premium — один вариант ФИПИ бесплатно; свой вариант и второй вариант — 402
        hf = {"X-Init-Data": init_data(78)}
        home_f = await (await client.get("/api/probnik", headers=hf)).json()
        if home_f["premium"] or home_f["free_left"] != 1 or not home_f["variants"] or home_f["numbers"]:
            fail(f"пробник без Premium: {home_f}")
        r = await client.post("/api/probnik/start", json={"variant": home_f["variants"][0]["key"]}, headers=hf)
        if r.status != 200:
            fail(f"бесплатный вариант: {r.status}")
        free_id = (await r.json())["id"]
        if (await client.post(f"/api/probnik/{free_id}/finish", json={}, headers=hf)).status != 200:
            fail("бесплатный вариант не завершается")
        if (await client.get(f"/api/probnik/{free_id}", headers=hf)).status != 200:
            fail("свой бесплатный вариант не открывается")
        if (await client.post(f"/api/probnik/{free_id}", headers=h)).status not in (404, 405):
            fail("чужая попытка открылась")
        if (await client.get(f"/api/probnik/{free_id}", headers=h)).status != 404:
            fail("чужая попытка открылась")
        if (await client.post("/api/probnik/start", json={"variant": home_f["variants"][0]["key"]}, headers=hf)).status != 402:
            fail("второй бесплатный вариант не 402")
        home_f = await (await client.get("/api/probnik", headers=hf)).json()
        if home_f["free_left"] != 0 or len(home_f["history"]) != 1:
            fail(f"после бесплатного варианта: {home_f}")
        if (await client.post("/api/tester/premium", json={"on": True}, headers=h)).status != 403:
            fail("не-тестировщик включил себе Premium")
        # админка: только ADMIN_IDS, проверка на сервере
        from webapp import admin
        for path in ("/api/admin/stats", "/api/admin/user?q=1"):
            if (await client.get(path, headers=h)).status != 403:
                fail(f"{path} открылся не админу")
        if (await client.post("/api/admin/premium", json={"uid": 1, "days": 30}, headers=h)).status != 403:
            fail("не админ подарил Premium")
        ha = {"X-Init-Data": init_data(next(iter(admin.ADMIN_IDS)))}
        await client.get("/api/me", headers=ha)
        st = await (await client.get("/api/admin/stats", headers=ha)).json()
        if st["users"]["total"] < 2 or len(st["users"]["by_day"]) != 30 or st["learning"]["answers"]["total"] < 1:
            fail(f"админ-сводка: {st['users']['total']} {st['learning']['answers']}")
        GIFT_UID = 4242  # отдельный ученик — остальные проверки идут с бесплатным 78
        hg = {"X-Init-Data": init_data(GIFT_UID)}
        await client.get("/api/me", headers=hg)
        async def chat_name(token, uid): return f"Имя {uid}"
        client.server.app["chat_name"] = chat_name
        found = (await (await client.get("/api/admin/user?q=" + str(GIFT_UID), headers=ha)).json())["users"]
        if len(found) != 1 or found[0]["id"] != GIFT_UID or found[0]["name"] != f"Имя {GIFT_UID}":
            fail(f"поиск ученика: {found}")
        for bad in ({"uid": GIFT_UID, "days": 0}, {"uid": GIFT_UID, "days": 400}, {"uid": True, "days": 5}, {"uid": 123456789, "days": 5}):
            if (await client.post("/api/admin/premium", json=bad, headers=ha)).status not in (400, 404):
                fail(f"подарок принят: {bad}")
        if (await client.post("/api/admin/premium", json={"uid": GIFT_UID, "days": 7}, headers=ha)).status != 200 \
                or not (await (await client.get("/api/me", headers=hg)).json())["premium"]:
            fail("подарок Premium не сработал")
        if not core.trial_available(GIFT_UID):
            fail("подарок съел пробные дни")
        # сообщения об ошибках и ошибки JS: пустое и кривое — 400, нормальное — сохраняется и видно в сводке
        sent = []
        async def grab(token, chat, text): sent.append((chat, text))
        old_notify = client.server.app["notify"]; client.server.app["notify"] = grab
        for bad in ([], {"text": ""}, {"text": "   "}, {"text": True}):
            if (await client.post("/api/report", json=bad, headers=hg)).status != 400:
                fail(f"сообщение принято: {bad}")
        qid0 = next(iter(QUESTION_INDEX))
        if (await client.post("/api/report", json={"qid": qid0, "text": "опечатка", "screen": "ЕГЭ №4"}, headers=hg)).status != 200:
            fail("сообщение об ошибке не принято")
        if not sent or sent[0][0] not in admin.ADMIN_IDS or qid0 not in sent[0][1]:
            fail(f"админу не пришло: {sent}")
        client.server.app["notify"] = old_notify
        await client.post("/api/log", json={"msg": "TypeError: x is undefined", "src": "app.js", "line": "1:2"}, headers=hg)
        st = await (await client.get("/api/admin/stats", headers=ha)).json()
        if st["feedback"]["reports_d7"] != 1 or st["feedback"]["reports"][0]["qid"] != qid0 or st["feedback"]["js_d1"] != 1:
            fail(f"сводка сообщений: {st['feedback']}")
        for bad in ({"name": "sim", "key": "nope"}, {"name": "x", "key": "lever"}, []):
            if (await client.post("/api/event", json=bad, headers=hg)).status != 400:
                fail(f"событие принято: {bad}")
        await client.post("/api/event", json={"name": "sim", "key": "lever", "from": "task"}, headers=hg)
        st = await (await client.get("/api/admin/stats", headers=ha)).json()
        if st["learning"]["sims"] != [{"key": "lever", "n": 1, "users": 1, "from_task": 1}]:
            fail(f"симуляции в сводке: {st['learning']['sims']}")
        if "Сводка" not in admin.digest() or not admin.users_csv().decode("utf-8").startswith("\ufeffid;"):
            fail("сводка / CSV")
        tester = next(iter(server.TESTERS))
        ht = {"X-Init-Data": init_data(tester)}
        if not (await (await client.post("/api/tester/premium", json={"on": True}, headers=ht)).json())["premium"]:
            fail("тестировщик не включил Premium")
        home = await (await client.get("/api/probnik", headers=ht)).json()
        if [x["n"] for x in home["numbers"]] != list(range(1, 27)):
            fail(f"номера пробника: {[x['n'] for x in home['numbers']]}")
        me_t = await (await client.get("/api/me", headers=ht)).json()
        if me_t["exam_left"] is not None or not me_t["tester"]:
            fail(f"Premium-тестировщик: {me_t}")

        # Premium звёздами: пробные дни один раз, счёт по тарифу, оплата открывает Premium до срока
        hp = {"X-Init-Data": init_data(91)}
        me_p = await (await client.get("/api/me", headers=hp)).json()
        if me_p["premium"] or not me_p["trial_available"] or me_p["prices"] != {"month": 149, "season": 590}:
            fail(f"Premium до оплаты: {me_p}")
        r = await client.post("/api/premium/invoice", json={"plan": "month"}, headers=hp)
        if r.status != 200 or (await r.json())["url"] != "https://t.me/$invoice-month" or invoices != ["month"]:
            fail(f"счёт на месяц: {r.status}, {invoices}")
        if (await client.post("/api/premium/invoice", json={"plan": "year"}, headers=hp)).status != 400:
            fail("счёт на несуществующий тариф")
        tr = await (await client.post("/api/premium/trial", json={}, headers=hp)).json()
        if not tr["premium"] or tr["trial_available"] or not tr["premium_until"]:
            fail(f"пробные дни: {tr}")
        if (await client.post("/api/premium/trial", json={}, headers=hp)).status != 409:
            fail("пробные дни второй раз")
        if not (await (await client.get("/api/probnik", headers=hp)).json())["premium"]:
            fail("пробник закрыт в пробные дни")
        hs = {"X-Init-Data": init_data(92)}
        core.record_premium_payment(92, "month", 149, "charge-92", datetime.utcnow() + timedelta(days=30))
        core.record_premium_payment(92, "month", 149, "charge-92")  # повтор того же платежа
        me_s = await (await client.get("/api/me", headers=hs)).json()
        if not me_s["premium"] or not me_s["subscribed"] or me_s["trial_available"]:
            fail(f"после оплаты подписки: {me_s}")
        if (await client.post("/api/premium/invoice", json={"plan": "month"}, headers=hs)).status != 409:
            fail("вторая подписка поверх действующей")
        conn = core.connect()
        if conn.execute("SELECT COUNT(*) FROM premium_payments WHERE user_id = 92").fetchone()[0] != 1:
            fail("повтор платежа записан дважды")
        conn.close()
        core.mark_premium_refunded("charge-92")
        if (await (await client.get("/api/me", headers=hs)).json())["premium"]:
            fail("Premium остался после возврата")
        core.record_premium_payment(93, "season", 590, "charge-93")
        if core.premium_until(93) != core.season_end():
            fail("сезон не до 30 июня")
        if core.season_end(datetime(2027, 3, 1)) != datetime(2027, 6, 30, 20, 59, 59) \
                or core.season_end(datetime(2027, 7, 5)) != datetime(2028, 6, 30, 20, 59, 59):
            fail("конец сезона")
        conn = core.connect()
        conn.execute("UPDATE premium_payments SET until = ? WHERE user_id = 93", ((datetime.utcnow() - timedelta(days=1)).isoformat(),))
        conn.commit()
        conn.close()
        if server.is_premium(93):
            fail("истёкший Premium действует")

        # Приглашения: новый пользователь по ссылке ref_<id>; после 10 задач обоим по 7 дней Premium
        notified = []

        async def fake_notify(token, chat_id, text):
            notified.append(chat_id)
        app["notify"] = fake_notify
        hr = lambda uid, start=None: {"X-Init-Data": init_data(uid, start=start)}  # noqa: E731
        me_inv = await (await client.get("/api/me", headers=hr(8500))).json()
        if me_inv["referral"]["invited"] or not me_inv["referral"]["link"].endswith("?startapp=ref_8500"):
            fail(f"ссылка приглашения: {me_inv['referral']}")
        await client.get("/api/me", headers=hr(8501, "ref_8500"))
        await client.get("/api/me", headers=hr(8501, "ref_8500"))  # повторный заход ничего не меняет
        await client.get("/api/me", headers=hr(8502, "ref_8502"))  # себя пригласить нельзя
        await client.get("/api/me", headers=hr(8500, "ref_8501"))  # уже был в базе — не засчитывается
        await client.get("/api/me", headers=hr(8503, "ref_999999"))  # пригласивший неизвестен
        conn = core.connect()
        rows = conn.execute("SELECT invitee, inviter FROM referrals ORDER BY invitee").fetchall()
        conn.close()
        if rows != [(8501, 8500)]:
            fail(f"записанные приглашения: {rows}")
        if (await (await client.get("/api/me", headers=hr(8500))).json())["referral"]["invited"] != 1:
            fail("счётчик приглашённых")
        ids = [qid for qid, (_, _, q) in QUESTION_INDEX.items() if q.get("options")][:11]
        bonuses = []
        for k, qid in enumerate(ids):
            res = await (await client.post("/api/answer", json={"id": qid, "choice": 0}, headers=hr(8501, "ref_8500"))).json()
            bonuses.append(res["referral_bonus"])
            if k == 8 and (server.is_premium(8501) or server.is_premium(8500)):
                fail("Premium за приглашение раньше 10 задач")
        if bonuses != [0] * 9 + [7, 0] or notified != [8500]:
            fail(f"начисление за приглашение: {bonuses}, уведомления {notified}")
        if not server.is_premium(8500) or not server.is_premium(8501):
            fail("Premium за приглашение не включился")
        until = core.premium_until(8500)
        if not timedelta(days=6, hours=23) < until - datetime.utcnow() <= timedelta(days=7):
            fail(f"срок за приглашение: {until}")
        me_f = await (await client.get("/api/me", headers=hr(8501))).json()
        if not me_f["trial_available"]:
            fail("бонус за приглашение съел пробные дни")
        r8500 = (await (await client.get("/api/me", headers=hr(8500))).json())["referral"]
        if (r8500["invited"], r8500["rewarded"], r8500["bonus_days"]) != (1, 1, 7):
            fail(f"статистика приглашений: {r8500}")
        # дни прибавляются к оплаченному сроку, а не теряются внутри него
        core.record_premium_payment(8504, "season", 590, "charge-8504")
        core.grant_bonus_days(8504, 7, "ref-test-8504")
        if core.premium_until(8504) != core.season_end() + timedelta(days=7):
            fail("бонусные дни не добавились к сезону")
        # пригласившему — не больше чем за REF_MAX_REWARDS друзей, другу — всегда
        conn = core.connect()
        now = datetime.utcnow().isoformat()
        conn.execute("INSERT INTO users (user_id, first_seen, last_seen) VALUES (8600, ?, ?)", (now, now))
        conn.executemany("INSERT INTO referrals (invitee, inviter, created_at, rewarded_at) VALUES (?, 8600, ?, ?)",
                         [(17000 + i, now, now) for i in range(core.REF_MAX_REWARDS)])
        conn.commit()
        conn.close()
        core.add_referral(8601, 8600)
        for qid in ids[:10]:
            core.record_answer(8601, "ege:task01", True, qid)
        if not server.is_premium(8601) or server.is_premium(8600):
            fail("лимит наград за приглашения")
        if core.referral_stats(8600)["bonus_days"] != 7 * core.REF_MAX_REWARDS:
            fail(f"дни за приглашения сверх лимита: {core.referral_stats(8600)}")

        # карточки формул: колоды, заход, «помню / не помню», выученные
        hc = {"X-Init-Data": init_data(95)}
        d = await (await client.get("/api/cards?exam=ege", headers=hc)).json()
        if d["learned"] or d["total"] < 80 or any(k["new"] != k["total"] for k in d["decks"]):
            fail(f"карточки до учёбы: {d['total']}, выучено {d['learned']}")
        oge = await (await client.get("/api/cards?exam=oge", headers=hc)).json()
        if not 30 <= oge["total"] < d["total"]:
            fail(f"колода ОГЭ: {oge['total']}")
        ses = await (await client.get("/api/cards/session?exam=ege&deck=kinematics&mode=choose", headers=hc)).json()
        c0 = ses["cards"][0]
        if not ses["cards"] or len(c0["options"]) != 4 or c0["options"][c0["correct"]] != c0["tex"]:
            fail(f"заход «выбери формулу»: {c0}")
        for _ in range(core.CARD_LEARNED_BOX):
            r = await (await client.post("/api/cards/mark", json={"id": "kin_a", "known": True}, headers=hc)).json()
        if not r["learned"]:
            fail(f"карточка не выучена после {core.CARD_LEARNED_BOX} «помню»: {r}")
        await client.post("/api/cards/mark", json={"id": "kin_v", "known": False}, headers=hc)
        d = await (await client.get("/api/cards?exam=ege", headers=hc)).json()
        kin = next(k for k in d["decks"] if k["key"] == "kinematics")
        states = {c["id"]: c["state"] for c in kin["cards"]}
        if states["kin_a"] != "learned" or states["kin_v"] != "due" or kin["due"] != 1:
            fail(f"состояния карточек: {states['kin_a']}, {states['kin_v']}, к повтору {kin['due']}")
        ses = await (await client.get("/api/cards/session?exam=ege&deck=all&mode=learn", headers=hc)).json()
        if ses["cards"][0]["id"] != "kin_v" or any(c["id"] == "kin_a" for c in ses["cards"]):
            fail("в общем заходе забытая карточка не первая или выученная пришла раньше срока")
        if (await client.post("/api/cards/mark", json={"id": "nope", "known": True}, headers=hc)).status != 404:
            fail("отметка несуществующей карточки")

        was = core.get_flag(0, "demo_open") or 0
        r = await client.get("/demo")       # демо: без входа, свежие версии файлов, счётчики без людей
        page = await r.text()
        if not (r.status == 200 and "no-cache" in r.headers.get("Cache-Control", "") and "demo.js?v=1" not in page): fail("демо не открывается")
        for f in set(re.findall(r"/static/[\w./-]+", page)):
            if not ((await client.get(f)).status == 200): fail(f"демо: нет файла {f}")
        if not ((await client.post("/api/demo/done")).status == 200): fail("демо: конец не засчитан")
        if not (core.get_flag(0, "demo_open") == was + 1 and core.get_flag(0, "demo_done")): fail("демо: счётчики не растут")
        for path, word in (("/privacy", "/delete_me"), ("/terms", "590")):      # документы открываются без Telegram
            r = await client.get(path)
            if r.status != 200 or word not in await r.text():
                fail(f"страница {path}: {r.status}")

        # задача дня: одна на всех, из первой части, ответ через /api/answer засчитывается
        from webapp import daily
        hd1, hd2 = {"X-Init-Data": init_data(301)}, {"X-Init-Data": init_data(302)}
        d1 = await (await client.get("/api/daily?exam=ege", headers=hd1)).json()
        d2 = await (await client.get("/api/daily?exam=ege", headers=hd2)).json()
        do = await (await client.get("/api/daily?exam=oge", headers=hd1)).json()
        qid = d1["question"]["id"]
        if qid != d2["question"]["id"] or d1["done"] or not d1["question"]["options"] or not do["question"]["id"].startswith("oge"):
            fail(f"задача дня: {qid}, {d2['question']['id']}, {do['question']['id']}")
        if TRACKS["ege"]["sections"][QUESTION_INDEX[qid][1]].get("group") != "part1":
            fail("задача дня не из первой части")
        conn = core.connect()     # задача дня может совпасть с той, на которую выше уже отвечали другие ученики
        before = {u for (u,) in conn.execute("SELECT user_id FROM answers WHERE question_id = ?", (qid,))}
        if before & {301, 302}:
            fail(f"задача дня: у новых учеников уже есть ответы {before}")
        conn.execute("DELETE FROM answers WHERE question_id = ?", (qid,))
        conn.commit()
        conn.close()
        right = QUESTION_INDEX[qid][2]["correct"]
        await client.post("/api/answer", json={"id": qid, "choice": right}, headers=hd1)
        await client.post("/api/answer", json={"id": qid, "choice": (right + 1) % 4}, headers=hd1)  # второй раз не считается
        await client.post("/api/answer", json={"id": qid, "choice": (right + 1) % 4}, headers=hd2)
        d1 = await (await client.get("/api/daily?exam=ege", headers=hd1)).json()
        if d1["done"] != {"correct": True} or d1["solvers"] != 2 or d1["correct_pct"] != 50:
            fail(f"задача дня после ответов: {d1['done']}, {d1['solvers']}, {d1['correct_pct']}")
        days = {daily.daily_qid("ege", daily.today_msk() + timedelta(days=k)) for k in range(10)}
        if len(days) < 8:
            fail(f"задача дня повторяется: {len(days)} разных за 10 дней")
        if daily.today_msk(datetime(2026, 12, 10, 21, 30)) != datetime(2026, 12, 10, 21, 0) \
                or daily.today_msk(datetime(2026, 12, 10, 20, 30)) != datetime(2026, 12, 9, 21, 0):
            fail("задача дня: смена в полночь по Москве")

        # достижения: без Premium — только счёт, с Premium — прогресс; задача дня и ответы засчитаны
        a_free = await (await client.get("/api/achievements", headers=hd1)).json()
        if a_free["premium"] or "value" in a_free["items"][0] or a_free["total"] != 25 or a_free["earned"] != 0:
            fail(f"достижения без Premium: {a_free['earned']}/{a_free['total']}")
        core.record_premium_payment(301, "season", 590, "charge-301")
        vals = {i["key"]: i for i in (await (await client.get("/api/achievements", headers=hd1)).json())["items"]}
        if vals["daily"]["value"] != 1 or vals["solved"]["value"] != 2 or vals["run"]["value"] != 1 \
                or vals["daily"]["next"] != 3 or vals["probnik_best"]["tiers"] != [80]:
            fail(f"достижения: { {k: v['value'] for k, v in vals.items()} }")
        from webapp import achievements as ach
        for _ in range(core.CARD_LEARNED_BOX):
            for cid in list(__import__("questions.formula_cards", fromlist=["CARDS"]).CARDS)[:10]:
                core.mark_card(301, cid, True)
        if ach.values(301)["cards"] != 10 or ach.build(301)[5]["level"] != 1:
            fail(f"достижение за карточки: {ach.values(301)['cards']}")

        # повтор ошибок по графику (Premium): исправил → через 1, 3, 7 дней; раньше срока не считается
        qa, qb, qc = list(QUESTION_INDEX)[:3]
        now = datetime.utcnow()

        def add(qid, correct, days_ago):
            conn = core.connect()
            conn.execute("INSERT INTO answers (user_id, section, correct, created_at, question_id) VALUES (401, 'x', ?, ?, ?)",
                         (int(correct), (now - timedelta(days=days_ago)).isoformat(), qid))
            conn.commit()
            conn.close()
        add(qa, False, 20); add(qa, True, 20)                       # исправил 20 дней назад → повтор просрочен
        add(qb, False, 10); add(qb, True, 10); add(qb, True, 9.5)   # повтор раньше срока (через полдня) не засчитан
        add(qc, False, 30); add(qc, True, 30); add(qc, True, 28); add(qc, True, 24); add(qc, True, 16)  # закреплён
        sched = core.review_schedule(401)
        if set(sched) != {qa, qb} or sched[qa][0] != 0 or sched[qb][0] != 0:
            fail(f"график повторов: { {k[:12]: v[0] for k, v in sched.items()} }")
        if set(core.get_reviews_due(401)) != {qa, qb}:
            fail("повторы к сроку")
        add(qa, True, 0)  # повторил сегодня → следующий через 3 дня
        if core.get_reviews_due(401) != [qb] or core.review_schedule(401)[qa][0] != 1:
            fail(f"после повтора: {core.get_reviews_due(401)}")
        add(qb, False, 0)  # ошибся на повторе → снова в ошибки, из графика ушёл
        if qb not in core.get_mistakes(401) or qb in core.review_schedule(401):
            fail("ошибка на повторе")
        h4 = {"X-Init-Data": init_data(401)}
        me4 = await (await client.get("/api/me", headers=h4)).json()
        s4 = await (await client.get("/api/session?section=mistakes", headers=h4)).json()
        if me4["reviews"] is not None or any(q["review"] for q in s4["questions"]):
            fail("повтор по графику без Premium")
        core.record_premium_payment(401, "season", 590, "charge-401")
        add(qa, True, -4)  # «через 4 дня» — проверяем, что повтор qa теперь не к сроку, а qb — свежая ошибка
        me4 = await (await client.get("/api/me", headers=h4)).json()
        s4 = await (await client.get("/api/session?section=mistakes", headers=h4)).json()
        if me4["reviews"] != 0 or [q["id"] for q in s4["questions"]] != [qb]:
            fail(f"Premium: повторов {me4['reviews']}, в заходе {[q['id'][:12] for q in s4['questions']]}")

        # мой план (Premium): слабые номера по потерям баллов, потом непроверенные первой части; план на день
        def add5(section, pattern):
            conn = core.connect()
            for c in pattern:
                conn.execute("INSERT INTO answers (user_id, section, correct, created_at) VALUES (501, ?, ?, ?)",
                             (section, c, datetime.utcnow().isoformat()))
            conn.commit()
            conn.close()
        add5("ege:task05", [0] * 10)          # 2 балла × 100% ошибок = потери 2
        add5("ege:task26", [1, 0, 0, 0])      # 4 балла × 75% = 3
        add5("ege:task01", [1] * 10)          # сильный — в план не идёт
        h5 = {"X-Init-Data": init_data(501)}
        p_free = await (await client.get("/api/plan?exam=ege", headers=h5)).json()
        if p_free != {"premium": False, "exam": "ege", "weak": 2}:
            fail(f"план без Premium: {p_free}")
        core.record_premium_payment(501, "month", 149, "charge-501")
        p = await (await client.get("/api/plan?exam=ege", headers=h5)).json()
        if [t["key"] for t in p["today"]] != ["task26", "task05", "task02"]:
            fail(f"план на сегодня: {[t['key'] for t in p['today']]}")
        t05 = next(t for t in p["today"] if t["key"] == "task05")
        if t05["done"] != 5 or p["completed"] != 1 or p["lost"] != 5:
            fail(f"план: сделано {t05['done']}, выполнено {p['completed']}, потери {p['lost']}")
        add5("ege:task05", [1] * 20)          # номер подтянут — но план на сегодня не меняется
        p = await (await client.get("/api/plan?exam=ege", headers=h5)).json()
        if [t["key"] for t in p["today"]] != ["task26", "task05", "task02"] or t05["status"] != "weak" \
                or next(s for s in p["numbers"] if s["key"] == "task05")["status"] != "strong":
            fail("план на день сменился или статус номера не обновился")
        # ответ из «Хард марафона» засчитывается в свой номер (по вопросу, а не по разделу)
        from webapp import plan as plan_mod
        from webapp import profile as profile_mod
        hard_q = next(q["id"] for q in TRACKS["ege"]["sections"]["hard"]["questions"] if QUESTION_INDEX[q["id"]][1] == "task03")
        conn = core.connect()
        conn.execute("INSERT INTO answers (user_id, section, correct, created_at, question_id) VALUES (501, 'ege:hard', 0, ?, ?)",
                     (datetime.utcnow().isoformat(), hard_q))
        conn.commit()
        conn.close()
        if next(s for s in plan_mod.numbers_state(501, "ege") if s["key"] == "task03")["answered"] != 1 \
                or plan_mod.done_today(501, "ege").get("task03") != 1:
            fail("ответ из «Хард марафона» не засчитан в номер")
        po = await (await client.get("/api/plan?exam=oge", headers=h5)).json()
        if [t["key"] for t in po["today"]] != ["task01", "task02", "task03"] or (po["lost"], po["total"]) != (0, 39):
            fail(f"план ОГЭ новичка: {[t['key'] for t in po['today']]}")

        # профиль: всем — карта номеров и итоги; прогноз и пробники — Premium; цель и дата сохраняются
        pr = await (await client.get("/api/profile?exam=ege", headers=h5)).json()
        cells = {c["key"]: c["status"] for c in pr["numbers"]}
        f = pr["forecast"] or {}
        st = [x for x in plan_mod.numbers_state(501, "ege") if x["status"] != "new"]
        want = round(sum(x["max"] * x["pct"] / 100 for x in st))
        if len(pr["numbers"]) != 26 or (cells["task26"], cells["task01"], cells["task02"]) != ("weak", "strong", "new") \
                or (f.get("primary"), f.get("test"), f.get("checked")) != (want, answers.test_score(want), len(st)) \
                or not 0 < want < 10 or pr["history"] != []:
            fail(f"профиль Premium: {len(pr['numbers'])} номеров, {cells['task26']}/{cells['task01']}/{cells['task02']}, прогноз {f}, ждали {want}, пробники {pr['history']}")
        bad = await client.post("/api/profile", json={"exam": "ege", "goal": 20}, headers=h5)
        bad_oge = await client.post("/api/profile", json={"exam": "oge", "goal": 6}, headers=h5)
        if bad.status != 400 or bad_oge.status != 400:
            fail("профиль: цель вне диапазона принята")
        when = (datetime.utcnow() + timedelta(days=100)).date().isoformat()
        await client.post("/api/profile", json={"exam": "ege", "goal": 80, "date": when}, headers=h5)
        await client.post("/api/profile", json={"exam": "oge", "goal": 5, "date": None}, headers=h5)
        pr = await (await client.get("/api/profile?exam=ege", headers=h5)).json()
        po = await (await client.get("/api/profile?exam=oge", headers=h5)).json()
        if (pr["goal"], pr["date"]) != (80, when) or not 99 <= pr["days_left"] <= 101 \
                or (po["goal"], po["date"], len(po["numbers"])) != (5, None, len(plan_mod.numbers_state(501, "oge"))) or "grade" not in po["forecast"]:
            fail(f"профиль: цель {pr['goal']}, дата {pr['date']}, ОГЭ {po['goal']} / {len(po['numbers'])} номеров")
        hf = {"X-Init-Data": init_data(502)}
        pf = await (await client.get("/api/profile?exam=ege", headers=hf)).json()
        if pf["premium"] or pf["forecast"] is not None or pf["history"] is not None or pf["total"] != 0:
            fail(f"профиль без Premium: {pf['forecast']}, {pf['history']}")
        if (profile_mod.oge_grade(9), profile_mod.oge_grade(10), profile_mod.oge_grade(29), profile_mod.oge_grade(30)) != (2, 3, 4, 5):
            fail("шкала оценок ОГЭ")

        # полный вариант: все верные ответы первой части + самооценка второй = 45 → 100
        att = await (await client.post("/api/probnik/start", json={"numbers": list(range(1, 27))}, headers=ht)).json()
        if (await client.post("/api/probnik/start", json={"numbers": [1]}, headers=ht)).status != 409:
            fail("второй пробник при незавершённом не 409")
        a = await (await client.get(f"/api/probnik/{att['id']}", headers=ht)).json()
        if len(a["items"]) != 26 or any(it["part2"] != (it["n"] >= 21) for it in a["items"]):
            fail("состав полного варианта")
        if a["title"] != "Прогноз ЕГЭ-2027":
            fail(f"название полного варианта: {a['title']}")
        # прогноз: темы только 2027 года — №21 без МКТ, №23 без механики и электричества, №25 без оптики; без повторов
        banned = {21: r"идеальн\w+ газ|гели[яй]|аргон|азот|диаграмм", 23: r"резистор|магнитн|конденсатор|пружин",
                  25: r"линз|решётк|фотон|фотоэффект"}
        for _ in range(300):
            used = set()
            for n in range(1, 27):
                qid = probnik.pick_for_number(n, "ege", used)
                if qid in used:
                    fail(f"прогноз: повтор задачи {qid}")
                used.add(qid)
                text = QUESTION_INDEX[qid][2]["text"]
                if n in banned and re.search(banned[n], text, re.I):
                    fail(f"прогноз №{n}: тема не 2027 года — {text[:80]}")
        for n, rows in probnik.FORECAST.items():
            if not rows or abs(sum(p for _, p, _ in rows) - 1) > 0.1:
                fail(f"прогноз №{n}: темы без задач — {[(t, round(p, 2)) for t, p, _ in rows]}")
        conn = core.connect()
        stored = json.loads(conn.execute("SELECT items FROM probnik_attempts WHERE id = ?", (att["id"],)).fetchone()[0])
        conn.close()
        for it in a["items"]:
            if it["part2"]:
                continue
            q = QUESTION_INDEX[stored[it["i"]]["qid"]][2]
            blank = answers.blank_answer(q)
            if it["options"]:
                value = {"choice": q["correct"]}
            elif blank["kind"] == "pm":
                value = [str(blank["value"][0]).replace(".", ","), str(blank["value"][1]).replace(".", ",")]
            elif blank["kind"] == "number":
                value = f"{blank['value']:g}".replace(".", ",")
            else:
                value = blank["shown"]
            r = await client.post(f"/api/probnik/{att['id']}/answer", json={"i": it["i"], "value": value}, headers=ht)
            if r.status != 200:
                fail(f"сохранение ответа №{it['n']}: {r.status}")
        res = await (await client.post(f"/api/probnik/{att['id']}/finish", json={}, headers=ht)).json()
        r1 = res["results"]
        if r1["primary"] != 28 or r1["max"] != 45 or r1["self_pending"] != 6:
            fail(f"первая часть: {r1['primary']}/{r1['max']}, не оценено {r1['self_pending']}")
        for row in r1["rows"]:
            if row["part2"]:
                res = await (await client.post(f"/api/probnik/{att['id']}/self", json={"i": row["i"], "points": row["max"]}, headers=ht)).json()
        if (res["results"]["primary"], res["results"]["test"]) != (45, 100):
            fail(f"после самооценки: {res['results']['primary']} → {res['results']['test']}")
        if (await client.post(f"/api/probnik/{att['id']}/answer", json={"i": 0, "value": "1"}, headers=ht)).status != 409:
            fail("ответ в завершённый пробник принят")
        if (await client.post(f"/api/probnik/{att['id']}/self", json={"i": 25, "points": 9}, headers=ht)).status != 400:
            fail("балл 9 за №26 принят")
        if (await client.get(f"/api/probnik/{att['id']}", headers=h)).status not in (402, 404):
            fail("чужая попытка открылась")

        # свой вариант: время по баллам, истёкший таймер завершает попытку
        att2 = await (await client.post("/api/probnik/start", json={"numbers": [5, 22]}, headers=ht)).json()
        conn = core.connect()
        conn.execute("UPDATE probnik_attempts SET deadline = '2000-01-01T00:00:00' WHERE id = ?", (att2["id"],))
        conn.commit()
        conn.close()
        if (await client.post(f"/api/probnik/{att2['id']}/answer", json={"i": 0, "value": "12"}, headers=ht)).status != 409:
            fail("ответ после конца времени принят")
        home = await (await client.get("/api/probnik", headers=ht)).json()
        if home["active"] or home["history"][0]["id"] != att2["id"] or home["history"][1]["test"] != 100:
            fail(f"история пробников: {home['history']}, активный {home['active']}")
        if probnik.minutes_for(list(range(1, 27))) != 235 or probnik.minutes_for([5, 22]) != 21:
            fail(f"время: {probnik.minutes_for(list(range(1, 27)))}, {probnik.minutes_for([5, 22])}")

        # варианты ФИПИ: каждый собирается целиком (ссылки однозначны), номера — по порядку
        from questions.variants import VARIANTS
        if len(probnik.RESOLVED) != len(VARIANTS):
            fail(f"варианты: собралось {len(probnik.RESOLVED)} из {len(VARIANTS)} (см. лог)")
        for v in probnik.RESOLVED:
            if v["exam"] == "ege" and v["nums"] != list(range(1, 27)):
                fail(f"вариант {v['key']}: номера {v['nums']}")
            if v["exam"] == "oge" and v["nums"] != list(range(1, 23)):
                fail(f"вариант ОГЭ {v['key']}: номера {v['nums']}")
        if probnik.RESOLVED:
            v = probnik.RESOLVED[0]
            att3 = await client.post("/api/probnik/start", json={"variant": v["key"]}, headers=ht)
            att3 = await att3.json()
            a = await (await client.get(f"/api/probnik/{att3['id']}", headers=ht)).json()
            if [it["n"] for it in a["items"]] != v["nums"]:
                fail(f"вариант {v['key']}: в попытке номера {[it['n'] for it in a['items']]}")
            await client.post(f"/api/probnik/{att3['id']}/finish", json={}, headers=ht)

        # ОГЭ: 22 задания, вторая часть №17–22, 180 минут, 39 первичных → «5»; история ЕГЭ и ОГЭ раздельно
        if probnik.minutes_for(list(range(1, 23)), "oge") != 180:
            fail(f"время ОГЭ: {probnik.minutes_for(list(range(1, 23)), 'oge')}")
        home_o = await (await client.get("/api/probnik?exam=oge", headers=ht)).json()
        if home_o["exam"] != "oge" or [x["n"] for x in home_o["numbers"]] != list(range(1, 23)) or home_o["history"] \
                or any(v["key"] in {x["key"] for x in probnik.RESOLVED if x["exam"] == "ege"} for v in home_o["variants"]):
            fail(f"главная пробника ОГЭ: {home_o['numbers']}, {home_o['history']}, {home_o['variants']}")
        att4 = await (await client.post("/api/probnik/start", json={"exam": "oge", "numbers": list(range(1, 23))}, headers=ht)).json()
        a = await (await client.get(f"/api/probnik/{att4['id']}", headers=ht)).json()
        if a["exam"] != "oge" or len(a["items"]) != 22 or any(it["part2"] != (it["n"] >= 17) for it in a["items"]):
            fail("состав полного варианта ОГЭ")
        conn = core.connect()
        stored = json.loads(conn.execute("SELECT items FROM probnik_attempts WHERE id = ?", (att4["id"],)).fetchone()[0])
        conn.close()
        if len({it["qid"] for it in stored}) != 22:
            fail("в варианте ОГЭ повторилась задача")
        for it in a["items"]:
            if it["part2"]:
                continue
            q = QUESTION_INDEX[stored[it["i"]]["qid"]][2]
            blank = answers.blank_answer(q)
            if it["options"]:
                value = {"choice": q["correct"]}
            elif blank["kind"] == "pm":
                value = [str(blank["value"][0]).replace(".", ","), str(blank["value"][1]).replace(".", ",")]
            elif blank["kind"] == "number":
                value = f"{blank['value']:g}".replace(".", ",")
            elif blank.get("choices"):
                value = str(blank["value"])
            else:
                value = blank["shown"]
            await client.post(f"/api/probnik/{att4['id']}/answer", json={"i": it["i"], "value": value}, headers=ht)
        res = await (await client.post(f"/api/probnik/{att4['id']}/finish", json={}, headers=ht)).json()
        r1 = res["results"]
        if r1["primary"] != 23 or r1["max"] != 39 or r1["self_pending"] != 6 or r1["test"] is not None:
            fail(f"ОГЭ, первая часть: {r1['primary']}/{r1['max']}, не оценено {r1['self_pending']}; " + str([(x["n"], x["your"], x["correct"], x["points"]) for x in r1["rows"] if not x["part2"] and x["points"] != x["max"]]))
        if r1["rows"][16]["criteria"] is None or len(r1["rows"][16]["criteria"]) != 4:
            fail("критерии ОГЭ №17")
        for row in r1["rows"]:
            if row["part2"]:
                res = await (await client.post(f"/api/probnik/{att4['id']}/self", json={"i": row["i"], "points": row["max"]}, headers=ht)).json()
        if (res["results"]["primary"], res["results"]["grade"]) != (39, 5):
            fail(f"ОГЭ после самооценки: {res['results']['primary']} → {res['results']['grade']}")
        home_o = await (await client.get("/api/probnik?exam=oge", headers=ht)).json()
        home_e = await (await client.get("/api/probnik", headers=ht)).json()
        if [h["grade"] for h in home_o["history"]] != [5] or any(h["title"].endswith("ОГЭ") for h in home_e["history"]):
            fail(f"история ОГЭ/ЕГЭ: {home_o['history']}, {home_e['history']}")

        # вариант «только для пробника» (СтатГрад): задач нет в номерах; верная первая часть — 28 баллов;
        # ответы идут в статистику номера, но без id вопроса — в «Работу над ошибками» не попадают
        from questions import PROBNIK_ONLY
        only = [v for v in probnik.RESOLVED if v.get("questions")]
        if not only:
            fail("нет варианта только для пробника")
        in_tracks = {q["id"] for t in TRACKS.values() for s in t["sections"].values() for q in s["questions"]}
        if any(q["id"] in in_tracks for q in PROBNIK_ONLY):
            fail("задача «только для пробника» попала в номера")
        for v in only:
            att4 = await (await client.post("/api/probnik/start", json={"variant": v["key"]}, headers=ht)).json()
            a = await (await client.get(f"/api/probnik/{att4['id']}", headers=ht)).json()
            for it in a["items"]:
                if it["part2"]:
                    continue
                q = QUESTION_INDEX[v["qids"][it["i"]]][2]
                blank = answers.blank_answer(q)
                if it["options"]:
                    value = {"choice": q["correct"]}
                elif blank["kind"] == "pm":
                    value = [str(blank["value"][0]).replace(".", ","), str(blank["value"][1]).replace(".", ",")]
                elif blank["kind"] == "number":
                    value = f"{blank['value']:g}".replace(".", ",")
                else:
                    value = blank["shown"]
                if (await client.post(f"/api/probnik/{att4['id']}/answer", json={"i": it["i"], "value": value}, headers=ht)).status != 200:
                    fail(f"{v['key']}: ответ №{it['n']} не сохранён")
            res = await (await client.post(f"/api/probnik/{att4['id']}/finish", json={}, headers=ht)).json()
            if res["results"]["primary"] != 28:
                fail(f"{v['key']}: первая часть {res['results']['primary']} из 28")
            conn = core.connect()
            leaked = conn.execute(
                f"SELECT COUNT(*) FROM answers WHERE user_id = ? AND question_id IN ({','.join('?' * len(v['qids']))})",
                (tester, *v["qids"])).fetchone()[0]
            conn.close()
            if leaked:
                fail(f"{v['key']}: id задач записаны в ответы ({leaked}) — попадут в «Работу над ошибками»")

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


def check_latex_plain():
    from latex_plain import to_plain
    cases = {
        r"$\frac{p_1 V_1}{T_1} = \frac{m}{M}R$": "(p₁ V₁)/T₁ = m/M·R",
        r"$v_0 = 10$ м/с": "v₀ = 10 м/с",
        r"$E = mc^2$": "E = mc²",
        r"$10^{-6}$ Кл": "10⁻⁶ Кл",
        r"$\Delta U = \frac{3}{2}\nu R \Delta T$": "ΔU = 3/2·νR ΔT",
        r"$\sqrt{2gh}$": "√(2gh)",
        r"$F_{\text{тр}} = \mu N$": "Fтр = μN",
        "без формул, цена 5 $": "без формул, цена 5 $",
    }
    for src, want in cases.items():
        if to_plain(src) != want:
            fail(f"LaTeX → текст: «{src}» → «{to_plain(src)}», ожидалось «{want}»")


def check_formula_cards():
    from questions.formula_cards import CARDS, DECKS
    ids = [c["id"] for d in DECKS for c in d["cards"]]
    if len(ids) != len(set(ids)):
        fail("карточки формул: повторяющиеся id")
    for c in CARDS.values():
        forms = [c["tex"]] + c["wrong"]
        if len(c["wrong"]) != 3 or len(set(forms)) != 4:
            fail(f"карточка {c['id']}: нужны 3 разные неверные формулы")
        if not (c["ege"] or c["oge"]) or "<" in c["legend"] or c["legend"].count("$") % 2:
            fail(f"карточка {c['id']}: экзамен или пояснение")



def check_sim_links():
    """Симуляции к задачам: id есть в банке, сюжет и параметры есть в sim.js, сервер отдаёт поле sim."""
    import re
    from questions.sim_links import SIM_LINKS
    from webapp import server
    with open(os.path.join(ROOT, "webapp", "static", "sim.js"), encoding="utf-8") as f:
        js = f.read()
    keys = set(re.findall(r'key: "(\w+)"', js))
    for qid, link in SIM_LINKS.items():
        if qid not in QUESTION_INDEX:
            fail(f"симуляция: нет задачи {qid}")
            continue
        if link["key"] not in keys:
            fail(f"симуляция {qid}: нет сюжета {link['key']}")
        block = js[js.index(f'key: "{link["key"]}"'):]
        block = block[:block.index("solve(p)")]
        for name in link.get("params", {}):
            if f'id: "{name}"' not in block:
                fail(f"симуляция {qid}: у сюжета {link['key']} нет параметра {name}")
        if server.answer_payload(QUESTION_INDEX[qid][2], True).get("sim") != link:
            fail(f"симуляция {qid}: не попала в ответ сервера")


def check_images():
    """У каждого рисунка — свежая WebP-копия (иначе приложение отдаёт тяжёлый PNG): python tools/make_webp.py."""
    from webapp import images
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pngs = [n for n in os.listdir(os.path.join(root, "images")) if n.lower().endswith(".png")]
    stale = [n for n in pngs if "images/" + n not in images.WEBP]
    if stale:
        fail(f"нет свежего WebP для {len(stale)} рисунков ({', '.join(stale[:5])}…) — запусти tools/make_webp.py")
    for qid, (_, _, q) in QUESTION_INDEX.items():
        for path in [q.get("image"), q.get("solution_image"), *q.get("solution_images", [])]:
            u = images.url(path)
            if u and not os.path.exists(os.path.join(root, u.lstrip("/"))):
                fail(f"{qid}: рисунок {u} не найден")
        if q.get("image") and server.question_payload(qid, "quiz")["image_size"] is None and "images/" + os.path.basename(q["image"].replace("\\", "/")) in images.WEBP:
            fail(f"{qid}: нет размеров рисунка")


check_images()
check_sim_links()
check_latex_plain()
check_formula_cards()
check_signature()
check_exam_parse()
asyncio.run(check_api())
print("OK" if not errors else f"ОШИБОК: {len(errors)}")
sys.exit(1 if errors else 0)
