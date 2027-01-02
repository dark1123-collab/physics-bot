"""Сквозной тест бота без Telegram: настоящие обработчики из bot.py, поддельные
сообщения/кнопки и временная база.

Запуск из корня проекта:  python tools/test_bot.py
Что проверяется:
  * обход всех меню — каждую кнопку можно нажать, обработчик не падает;
  * в каждом разделе каждый вопрос открывается, на него отвечается, итог считается;
  * всё, что бот отправляет, проходит ограничения Telegram: HTML-разметка, длина
    текста/подписи, длина текста кнопки и callback_data, файлы картинок существуют;
  * кнопки из старых сообщений (другой раздел, до перезапуска, старый формат);
  * статистика, серия дней, напоминания, донаты, админ-команды;
  * запись на курс «Фокус»: все входы, путь, изменение, отмена, админ-команды, рассылка;
  * кодовые слова из роликов: слово в чате (регистр, опечатка), /start <code>, /video_stats.
Код выхода 1, если есть ошибки.
"""
import asyncio
import html
import json
import os
import random
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html.parser import HTMLParser
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.setdefault("BOT_TOKEN", "123456:TEST-TOKEN-NOT-REAL-aaaaaaaaaaaaaaaaaaaa")

from aiogram.client.session.base import BaseSession  # noqa: E402
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter  # noqa: E402
from aiogram.types import (  # noqa: E402
    BotDescription, BotShortDescription,
    CallbackQuery, Chat, MessageEntity, MessageId, PhotoSize, Update, Message as TgMessage, User as TgUser,
)

import bot  # noqa: E402
import core  # noqa: E402

failures: list[str] = []
checked = {"messages": 0, "buttons": 0}


def fail(msg: str) -> None:
    failures.append(msg)


# ───────────── проверка исходящих сообщений ─────────────

TG_TAGS = {"b", "strong", "i", "em", "u", "ins", "s", "strike", "del", "a", "code", "pre",
           "tg-spoiler", "span", "blockquote", "tg-emoji"}


class TgHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.text = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag not in TG_TAGS:
            self.errors.append(f"тег <{tag}> Telegram не поддерживает")
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"лишний/непарный </{tag}>")
        else:
            self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


def tg_len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2  # Telegram считает длину в UTF-16


def check_html(where: str, text: str, limit: int) -> None:
    checked["messages"] += 1
    # Всё, что похоже на «<», но не тег, Telegram отвергает ("can't parse entities").
    for m in re.finditer(r"<", text):
        if not re.match(r"</?[a-z][a-z0-9-]*(\s[^<>]*)?>", text[m.start():]):
            fail(f"{where}: неэкранированный «<» → «{text[max(0, m.start() - 20):m.start() + 20]}»")
    for m in re.finditer(r"&", text):
        if not re.match(r"&(#\d+|#x[0-9a-fA-F]+|lt|gt|amp|quot);", text[m.start():]):
            fail(f"{where}: неэкранированный «&» → «{text[max(0, m.start() - 20):m.start() + 20]}»")
    p = TgHTML()
    p.feed(text)
    p.close()
    if p.stack:
        p.errors.append(f"незакрытые теги {p.stack}")
    for e in p.errors:
        fail(f"{where}: {e}")
    visible = "".join(p.text)
    if tg_len(visible) > limit:
        fail(f"{where}: длина {tg_len(visible)} > {limit}")
    if not visible.strip():
        fail(f"{where}: пустое сообщение")


def check_markup(where: str, markup) -> None:
    if markup is None or not hasattr(markup, "inline_keyboard"):
        return
    for row in markup.inline_keyboard:
        for b in row:
            checked["buttons"] += 1
            if tg_len(b.text) > 64:
                fail(f"{where}: текст кнопки длиннее 64: {b.text[:40]}…")
            if "&lt;" in b.text or "&amp;" in b.text or "<b>" in b.text:
                fail(f"{where}: HTML в тексте кнопки (покажется как есть): {b.text}")
            if b.callback_data is not None and len(b.callback_data.encode()) > 64:
                fail(f"{where}: callback_data длиннее 64 байт: {b.callback_data}")


class Sent:
    def __init__(self, kind, text, markup, photo=None):
        self.kind, self.text, self.markup, self.photo = kind, text, markup, photo

    def callbacks(self):
        if self.markup is None or not hasattr(self.markup, "inline_keyboard"):
            return []
        return [b.callback_data for row in self.markup.inline_keyboard for b in row if b.callback_data]


outbox: list[Sent] = []
context = ["?"]


class FakeMessage:
    def __init__(self, user):
        self.from_user = user
        self.successful_payment = None
        self.text = ""

    async def answer(self, text, reply_markup=None, **_):
        where = f"[{context[0]}] текст"
        check_html(where, text, 4096)
        check_markup(where, reply_markup)
        outbox.append(Sent("text", text, reply_markup))

    async def answer_photo(self, photo, caption=None, reply_markup=None, **_):
        where = f"[{context[0]}] фото"
        path = getattr(photo, "path", None)
        if not path or not os.path.exists(path):
            fail(f"{where}: нет файла картинки {path}")
        if caption:
            check_html(where + " (подпись)", caption, 1024)
        check_markup(where, reply_markup)
        outbox.append(Sent("photo", caption or "", reply_markup, path))

    async def edit_text(self, text, reply_markup=None, **_):
        await self.answer(text, reply_markup=reply_markup)

    async def edit_reply_markup(self, reply_markup=None, **_):
        pass


USER = SimpleNamespace(id=1001, full_name="Тест <Тестович> & Ко")
alerts: list[str] = []


class FakeCallback:
    def __init__(self, data, user=USER):
        self.data = data
        self.from_user = user
        self.message = FakeMessage(user)

    async def answer(self, text=None, show_alert=False, **_):
        if text:
            alerts.append(text)


# callback_data → обработчик (повторяет фильтры декораторов в bot.py)
ROUTES = [
    (lambda d: d == "tracks", bot.back_to_tracks),
    (lambda d: d.startswith("track:"), bot.choose_track),
    (lambda d: d.startswith("group:"), bot.choose_group),
    (lambda d: d == "soon", bot.soon_section),
    (lambda d: d.startswith("section:"), bot.choose_section),
    (lambda d: d.startswith("q:"), bot.goto_question),
    (lambda d: d == "map", bot.goto_map),
    (lambda d: d.startswith("ans:"), bot.check_answer),
    (lambda d: d == "finish", bot.finish_quiz),
    (lambda d: d == "donate", bot.choose_donation),
    (lambda d: d == "mistakes", bot.mistakes_callback),
    (lambda d: d.startswith("sol:"), bot.show_full_solution),
    (lambda d: d.startswith("donate:"), bot.send_donation_invoice),
]


async def press(data, user=USER) -> list[Sent]:
    start = len(outbox)
    for match, handler in ROUTES:
        if match(data):
            try:
                await handler(FakeCallback(data, user))
            except Exception:
                fail(f"[{context[0]}] кнопка «{data}» уронила обработчик:\n{traceback.format_exc()}")
            return outbox[start:]
    fail(f"[{context[0]}] на кнопку «{data}» нет обработчика")
    return []


async def send_text(handler, text="", user=USER) -> list[Sent]:
    start = len(outbox)
    msg = FakeMessage(user)
    msg.text = text
    try:
        await handler(msg)
    except Exception:
        fail(f"[{context[0]}] команда {handler.__name__} упала:\n{traceback.format_exc()}")
    return outbox[start:]


# ───────────── сценарии ─────────────

async def test_menus() -> list[str]:
    """Обходит меню начиная с «Квиз», возвращает все кнопки разделов."""
    context[0] = "меню"
    sent = await send_text(bot.cmd_quiz)
    queue = [c for s in sent for c in s.callbacks()]
    seen, sections = set(), []
    while queue:
        data = queue.pop(0)
        if data in seen:
            continue
        seen.add(data)
        if data.startswith("section:"):
            sections.append(data)
            continue
        for s in await press(data):
            queue.extend(s.callbacks())
    if "soon" in seen:
        alerts.clear()
        await press("soon")
        if not alerts:
            fail("[меню] кнопка ⏳ не показывает сообщение")
    for key, track in bot.TRACKS.items():
        for skey, section in track["sections"].items():
            if section["questions"] and f"section:{key}:{skey}" not in sections:
                fail(f"[меню] раздел {key}:{skey} с вопросами недоступен из меню")
    return sections


async def test_section(data: str, rng: random.Random) -> None:
    context[0] = data
    sent = await press(data)
    session = bot.user_sessions.get(USER.id)
    if not session:
        fail(f"[{data}] сессия не создана")
        return
    questions = bot.get_session_section(session)["questions"]
    map_buttons = [c for s in sent for c in s.callbacks() if c.startswith("q:")]
    if len(map_buttons) != len(questions):
        fail(f"[{data}] в списке {len(map_buttons)} кнопок, вопросов {len(questions)}")
    for n, qbtn in enumerate(map_buttons):
        context[0] = f"{data} вопрос {n + 1}"
        shown = await press(qbtn)
        answer_buttons = [c for s in shown for c in s.callbacks() if c.startswith("ans:")]
        if len(answer_buttons) != 4:
            fail(f"[{context[0]}] кнопок ответа {len(answer_buttons)}, нужно 4")
            continue
        # Длинные варианты не должны обрезаться на телефоне: либо кнопка короткая,
        # либо вариант целиком напечатан в тексте вопроса.
        q_shown = questions[int(answer_buttons[0].split(":")[2])]
        texts = [b.text for s in shown if s.markup for row in s.markup.inline_keyboard for b in row
                 if (b.callback_data or "").startswith("ans:")]
        if any(len(t) > bot.BUTTON_FIT for t in texts):
            fail(f"[{context[0]}] текст кнопки ответа не влезет на телефоне: {max(texts, key=len)}")
        if not bot.options_fit_buttons(q_shown["options"]):
            body = " ".join(s.text for s in shown)
            if not all(html.escape(o) in body for o in q_shown["options"]):
                fail(f"[{context[0]}] длинные варианты не напечатаны в тексте вопроса")
        choice = rng.randrange(4)
        index = int(answer_buttons[choice].split(":")[2])
        q = questions[index]
        alerts.clear()
        after = await press(answer_buttons[choice])
        expected = "Верно! ✅" if choice == q["correct"] else "Неверно ❌"
        if alerts[:1] != [expected]:
            fail(f"[{context[0]}] всплывашка {alerts[:1]}, ожидалось {expected}")
        if session["answers"].get(index) != choice:
            fail(f"[{context[0]}] ответ не записан в сессию")
        if not after:
            fail(f"[{context[0]}] после ответа ничего не пришло")
            continue
        # кнопки навигации — на последнем сообщении (после картинок формулы/решения)
        if not any(c.startswith("q:") or c == "map" for c in after[-1].callbacks()):
            fail(f"[{context[0]}] у последнего сообщения после ответа нет навигации")
        if q.get("solution_image") and not any(s.photo and s.photo.endswith(q["solution_image"].split("/")[-1]) for s in after):
            fail(f"[{context[0]}] не показана картинка решения")
        if q.get("formula") and not any(s.kind == "photo" and "Формула" in s.text for s in after):
            fail(f"[{context[0]}] не показана формула")
        sol_buttons = [c for s in after for c in s.callbacks() if c.startswith("sol:")]
        if bool(sol_buttons) != bool(q.get("solution") or q.get("solution_images")):
            fail(f"[{context[0]}] кнопка «Полное решение» есть/нет не по данным вопроса")
        if sol_buttons:
            sol = await press(sol_buttons[0])
            photos = [s.photo for s in sol if s.kind == "photo"]
            if len(photos) != len(q.get("solution_images") or []):
                fail(f"[{context[0]}] в полном решении не все картинки")
            if q.get("solution") and not any("Решение" in s.text for s in sol if s.kind == "text"):
                fail(f"[{context[0]}] не показан текст решения")
            if not sol or not any(c.startswith("q:") or c == "map" for c in sol[-1].callbacks()):
                fail(f"[{context[0]}] после полного решения нет навигации")
        # повторное нажатие ответа не должно засчитываться второй раз
        alerts.clear()
        await press(answer_buttons[(choice + 1) % 4])
        if session["answers"][index] != choice or "уже отвечали" not in " ".join(alerts):
            fail(f"[{context[0]}] повторный ответ засчитан или нет предупреждения")
    context[0] = data
    finish = await press("finish")
    score = sum(1 for i, c in session["answers"].items() if c == questions[i]["correct"])
    if not finish or f"{score}/{len(questions)}" not in finish[-1].text:
        fail(f"[{data}] итог не совпадает со счётом {score}/{len(questions)}")


async def test_stale_buttons(sections: list[str]) -> None:
    context[0] = "старые кнопки"
    a, b = sections[0], sections[-1]
    await press(a)
    old_q = [c for c in outbox[-1].callbacks() if c.startswith("q:")][0]
    shown = await press(old_q)
    old_ans = [c for s in shown for c in s.callbacks() if c.startswith("ans:")][0]
    old_nav = [c for s in shown for c in s.callbacks() if c.startswith("q:")]
    await press(b)
    session_b = bot.user_sessions[USER.id]
    for data in [old_q, old_ans, *old_nav, "q:0", "ans:0:1", "q:zz:1", "ans:x:y", "q:", "ans:"]:
        alerts.clear()
        n = len(outbox)
        await press(data)
        if len(outbox) != n or session_b["answers"]:
            fail(f"[{context[0]}] кнопка «{data}» из чужого теста сработала")
        if not alerts:
            fail(f"[{context[0]}] на кнопку «{data}» нет объяснения пользователю")
    # кнопки текущей сессии, но с номером вопроса/варианта вне диапазона (старая версия банка)
    sid, first = session_b["sid"], session_b["order"][0]
    for data in [f"q:{sid}:99999", f"q:{sid}:-1", f"ans:{sid}:99999:0", f"ans:{sid}:{first}:9",
                 f"ans:{sid}:{first}:-1", f"sol:{sid}:99999"]:
        alerts.clear()
        n = len(outbox)
        await press(data)
        if len(outbox) != n or session_b["answers"]:
            fail(f"[{context[0]}] кнопка «{data}» с номером вне теста сработала")
        if not alerts:
            fail(f"[{context[0]}] на кнопку «{data}» нет объяснения пользователю")
    # кнопки меню, которых больше нет
    for data in ["section:ege:mechanics", "section:nope:x", "track:nope", "group:ege:nope",
                 "group:nope:x", "donate:7", "donate:abc"]:
        alerts.clear()
        await press(data)


async def test_restart(sections: list[str]) -> None:
    """Перезапуск бота (деплой) не должен ломать начатый тест."""
    context[0] = "перезапуск"
    await press(sections[0])
    q = [c for c in outbox[-1].callbacks() if c.startswith("q:")][0]
    shown = await press(q)
    ans = [c for s in shown for c in s.callbacks() if c.startswith("ans:")][0]
    await press(ans)
    before = dict(bot.user_sessions[USER.id]["answers"])
    bot.user_sessions.clear()  # так выглядит память процесса после рестарта
    alerts.clear()
    after_map = await press("map")
    if not after_map:
        fail(f"[{context[0]}] после перезапуска «📋 Список» не работает: {alerts}")
        return
    session = bot.user_sessions.get(USER.id)
    if not session or session["answers"] != before:
        fail(f"[{context[0]}] прогресс теста потерян после перезапуска")
    nxt = [c for c in shown[-1].callbacks() if c.startswith("q:")]
    if nxt:
        n = len(outbox)
        await press(nxt[-1])
        if len(outbox) == n:
            fail(f"[{context[0]}] ▶️ из сообщения до перезапуска не работает")


async def test_mistakes(sections: list[str]) -> None:
    """Работа над ошибками: ошибки попадают в список, верный ответ убирает вопрос,
    ответ пишется в родной раздел вопроса."""
    context[0] = "ошибки"
    user = SimpleNamespace(id=5005, full_name="Ошибающийся")
    out = await send_text(bot.cmd_mistakes, user=user)
    if not out or "нет" not in out[0].text:
        fail("[ошибки] без ошибок не сказано, что разбирать нечего")

    # отвечаем неверно на 3 вопроса раздела и верно на 1
    data = next(s for s in sections if s.endswith(":task09"))
    await press(data, user)
    session = bot.user_sessions[user.id]
    questions = bot.get_session_section(session)["questions"]
    wrong_ids = []
    for n, i in enumerate(session["order"][:4]):
        q = questions[i]
        choice = q["correct"] if n == 3 else (q["correct"] + 1) % 4
        await press(f"ans:{session['sid']}:{i}:{choice}", user)
        if n < 3:
            wrong_ids.append(q["id"])
    if set(bot.get_mistakes(user.id)) != set(wrong_ids):
        fail(f"[ошибки] список ошибок {bot.get_mistakes(user.id)} ≠ {wrong_ids}")

    finish = await press("finish", user)
    if not finish or "mistakes" not in finish[-1].callbacks():
        fail("[ошибки] в итоге нет кнопки «Работа над ошибками»")

    out = await press("mistakes", user)
    ms = bot.user_sessions[user.id]
    if ms["track"] != bot.MISTAKES_TRACK or ms["qids"] != bot.get_mistakes(user.id):
        fail("[ошибки] сессия работы над ошибками собрана неверно")
    if len([c for s in out for c in s.callbacks() if c.startswith("q:")]) != 3:
        fail("[ошибки] в списке не 3 вопроса")

    # проходим все вопросы режима: открыть → ответить верно, проверить заголовок и раздел записи
    for pos, i in enumerate(ms["order"]):
        context[0] = f"ошибки вопрос {pos + 1}"
        shown = await press(f"q:{ms['sid']}:{i}", user)
        if not shown or "📍" not in (shown[-1].text or shown[0].text):
            fail(f"[{context[0]}] не показано, из какого номера вопрос")
        q = bot.get_session_section(ms)["questions"][i]
        await press(f"ans:{ms['sid']}:{i}:{q['correct']}", user)
    conn = sqlite3.connect(core.DB_PATH)
    sections_written = {r[0] for r in conn.execute(
        "SELECT section FROM answers WHERE user_id=?", (user.id,))}
    conn.close()
    if sections_written != {data.split(":", 1)[1]}:
        fail(f"[ошибки] ответы записаны не в родной раздел: {sections_written}")
    if bot.get_mistakes(user.id):
        fail("[ошибки] после верных ответов ошибки остались в списке")
    finish = await press("finish", user)
    if not finish or "Все ошибки разобраны" not in finish[-1].text:
        fail("[ошибки] итог не сообщает, что всё разобрано")

    # перезапуск посреди работы над ошибками
    context[0] = "ошибки + перезапуск"
    await press(data, user)
    s2 = bot.user_sessions[user.id]
    i = s2["order"][0]
    q = bot.get_session_section(s2)["questions"][i]
    await press(f"ans:{s2['sid']}:{i}:{(q['correct'] + 1) % 4}", user)
    await press("mistakes", user)
    bot.user_sessions.clear()
    if not await press("map", user) or bot.user_sessions[user.id]["track"] != bot.MISTAKES_TRACK:
        fail("[ошибки] после перезапуска работа над ошибками не восстановилась")

    # статистика показывает число ошибок и кнопку
    out = await send_text(bot.cmd_stats, user=user)
    if not out or "Ошибок к разбору: <b>1</b>" not in out[0].text or "mistakes" not in out[0].callbacks():
        fail("[ошибки] в статистике нет числа ошибок или кнопки")


async def test_stats_and_streak() -> None:
    context[0] = "статистика"
    new_user = SimpleNamespace(id=2002, full_name="Новичок")
    out = await send_text(bot.cmd_stats, user=new_user)
    if not out or "нет статистики" not in out[0].text:
        fail("[статистика] новичку не сказано, что статистики нет")
    out = await send_text(bot.cmd_stats)
    if not out or "Отвечено вопросов" not in out[0].text:
        fail("[статистика] после ответов нет статистики")
    bot.record_answer(USER.id, "mechanics", True)          # запись самого старого формата
    bot.record_answer(USER.id, "ege:mechanics", False)     # до перехода на номера
    bot.record_answer(USER.id, "ege:удалённый", True)      # раздел, которого уже нет
    await send_text(bot.cmd_stats)

    context[0] = "серия"
    uid = 3003
    bot.touch_user(uid)
    conn = sqlite3.connect(core.DB_PATH)

    def set_last(days_ago, streak):
        d = (core.msk_today() - timedelta(days=days_ago)).isoformat()  # серия — по московским суткам
        conn.execute("UPDATE users SET last_activity_date=?, current_streak=? WHERE user_id=?", (d, streak, uid))
        conn.commit()

    cases = [(None, 0, 1), (0, 5, 5), (1, 5, 6), (2, 5, 1), (30, 9, 1)]
    for days_ago, streak, expected in cases:
        if days_ago is None:
            conn.execute("UPDATE users SET last_activity_date=NULL, current_streak=0 WHERE user_id=?", (uid,))
            conn.commit()
        else:
            set_last(days_ago, streak)
        got = bot.update_streak(uid)
        if got != expected:
            fail(f"[серия] было {streak}, последний ответ {days_ago} дн. назад → {got}, ожидалось {expected}")
    set_last(2, 7)
    if bot.get_streak(uid)["current"] != 0:
        fail("[серия] прерванная серия показывается как живая")
    conn.close()
    for n, word in [(1, "день"), (2, "дня"), (5, "дней"), (11, "дней"), (21, "день"), (22, "дня"), (111, "дней")]:
        if bot._days_word(n) != word:
            fail(f"[серия] {n} {bot._days_word(n)}, ожидалось {word}")


async def test_misc_commands() -> None:
    context[0] = "команды"
    await send_text(bot.cmd_start)
    await send_text(bot.cmd_donate)
    invoices = []

    async def fake_invoice(**kw):
        invoices.append(kw)

    bot.bot.send_invoice = fake_invoice
    for amount in bot.DONATE_AMOUNTS:
        await press(f"donate:{amount}")
    if len(invoices) != len(bot.DONATE_AMOUNTS) or any(i["currency"] != "XTR" for i in invoices):
        fail("[донат] счета выставлены неправильно")
    await press("donate:7")
    if len(invoices) != len(bot.DONATE_AMOUNTS):
        fail("[донат] выставлен счёт на сумму не из списка")

    admin = SimpleNamespace(id=bot.ADMIN_ID, full_name="Админ")
    stranger_out = await send_text(bot.cmd_admin)
    if stranger_out:
        fail("[админ] /admin отвечает не админу")
    await send_text(bot.cmd_admin, user=admin)
    await send_text(bot.cmd_refund, "/refund", user=admin)
    if await send_text(bot.cmd_refund, "/refund 1 x"):
        fail("[админ] /refund отвечает не админу")

    bot.record_donation(5, 50, "charge-1")
    bot.record_donation(5, 50, "charge-1")  # повтор того же платежа
    if bot.get_donation_stats()["count"] != 1:
        fail("[донат] повторное уведомление о платеже посчитано дважды")
    async def donor(user_id):
        return SimpleNamespace(full_name="Донатер <script>", username=None)
    bot.bot.get_chat = donor
    out = await send_text(bot.cmd_admin, user=admin)
    if not any("Донатер &lt;script&gt;" in x.text for x in out):
        fail("[админ] в /admin нет имени из Telegram")
    del bot.bot.get_chat

    # Premium звёздами: счёт принимается только на точную цену тарифа; оплата включает Premium
    context[0] = "Premium"
    answers_pc = []

    class FakePreCheckout:
        def __init__(self, payload, amount):
            self.invoice_payload, self.total_amount, self.currency = payload, amount, "XTR"

        async def answer(self, ok, error_message=None):
            answers_pc.append(ok)

    for payload, amount in [("premium:month", 149), ("premium:season", 590), ("premium:month", 1),
                            ("premium:year", 149), ("donate:50", 50)]:
        await bot.process_pre_checkout(FakePreCheckout(payload, amount))
    if answers_pc != [True, True, False, False, True]:
        fail(f"[Premium] проверка счёта: {answers_pc}")
    sent_admin = []

    async def fake_send(chat_id, text, **_):
        sent_admin.append(text)
    bot.bot.send_message = fake_send
    payer = SimpleNamespace(id=7007, full_name="Плательщик <b>")
    for i, (recurring, first) in enumerate([(True, True), (True, False)]):
        msg = FakeMessage(payer)
        msg.successful_payment = SimpleNamespace(
            invoice_payload="premium:month", total_amount=149, telegram_payment_charge_id=f"pm-{i}",
            subscription_expiration_date=int(time.time()) + (i + 1) * 30 * 86400,
            is_recurring=recurring, is_first_recurring=first)
        outbox.clear()
        await bot.process_successful_payment(msg)
        if not outbox or ("продлена" in outbox[0].text) != (i == 1):
            fail(f"[Premium] сообщение об оплате {i}: {outbox and outbox[0].text}")
    until = core.premium_until(7007)
    if not until or until < datetime.utcnow() + timedelta(days=55):
        fail(f"[Premium] продление не сдвинуло срок: {until}")
    if len(sent_admin) != 2 or bot.get_donation_stats()["count"] != 1:
        fail("[Premium] оплата посчитана как донат или админ не уведомлён")

    # напоминания: не трогаем активных, не повторяем чаще раза в неделю
    context[0] = "напоминания"
    conn = sqlite3.connect(core.DB_PATH)
    old = (datetime.utcnow() - timedelta(days=10)).isoformat()
    conn.execute("INSERT OR REPLACE INTO users (user_id, first_seen, last_seen) VALUES (4004,?,?)", (old, old))
    conn.commit()
    conn.close()
    if 4004 not in bot.get_inactive_users() or USER.id in bot.get_inactive_users():
        fail("[напоминания] неверный список неактивных")
    bot.mark_reminder_sent(4004)
    if 4004 in bot.get_inactive_users():
        fail("[напоминания] напоминание повторяется сразу")

    # старая нижняя клавиатура обновляется один раз, у новых пользователей — не дублируется
    context[0] = "клавиатура"
    calls = []

    async def handler(message, data):
        calls.append(message.text)

    old_user = SimpleNamespace(id=5005, full_name="Старый")
    bot.touch_user(old_user.id)  # keyboard_version = 0, как у старых
    for _ in range(2):
        msg = FakeMessage(old_user)
        msg.text = bot.QUIZ_BUTTON
        start = len(outbox)
        await bot.refresh_main_keyboard(handler, msg, {})
        sent = outbox[start:]
        if _ == 0 and not any(bot.MISTAKES_BUTTON in str(x.__dict__) for x in sent):
            fail("[клавиатура] старому пользователю не пришла новая клавиатура")
        if _ == 1 and sent:
            fail("[клавиатура] новая клавиатура приходит повторно")
    if len(calls) != 2:
        fail("[клавиатура] после обновления клавиатуры команда не выполнилась")
    start = len(outbox)
    await send_text(bot.cmd_start, "/start")  # USER: /start уже прислал клавиатуру
    msg = FakeMessage(USER)
    msg.text = bot.QUIZ_BUTTON
    await bot.refresh_main_keyboard(handler, msg, {})
    if len(outbox) - start != 2:
        fail("[клавиатура] после /start клавиатура прислана ещё раз")


async def test_video_links() -> None:
    """Кодовые слова из роликов: слово в чате (регистр, кавычки, опечатка), /start <code>,
    сессия «задача из ролика + 2», кнопка «Все задачи №…», статистика /video_stats."""
    context[0] = "ролики"
    if set(bot.VIDEO_INDEX) != set(bot.VIDEO_LINKS):
        fail(f"[ролики] не найдены вопросы для ссылок: {sorted(set(bot.VIDEO_LINKS) - set(bot.VIDEO_INDEX))}")
    for code, (track_key, section_key, idx) in bot.VIDEO_INDEX.items():
        link = bot.VIDEO_LINKS[code]
        questions = bot.get_section(track_key, section_key)["questions"]
        same = [q for q in questions if " ".join(q["text"].split()).startswith(" ".join(link["text_prefix"].split()))]
        if len(same) != 1 or questions[idx] is not same[0]:
            fail(f"[ролики] {code}: ссылка находит не ровно один вопрос")
        if len(bot.VIDEO_SIMILAR.get(code, [])) != len(link.get("similar", [])):
            fail(f"[ролики] {code}: найдены не все похожие задачи")

    def typo(word: str) -> str:
        mid = len(word) // 2
        return word[:mid] + ("о" if word[mid] != "о" else "а") + word[mid + 1:]

    async def enter(code: str, sent: list[Sent], user, how: str) -> None:
        track_key, section_key, idx = bot.VIDEO_INDEX[code]
        title = bot.VIDEO_LINKS[code]["title"]
        q = bot.get_section(track_key, section_key)["questions"][idx]
        if not sent or "🎬" not in sent[0].text or html.escape(title) not in sent[0].text:
            fail(f"[ролики] {how}: нет сообщения «🎬 Задача из ролика: {title}»")
            return
        if len(sent) < 2 or q["text"][:40] not in html.unescape(sent[1].text):
            fail(f"[ролики] {how}: после заголовка не пришла задача из ролика")
        s = bot.user_sessions.get(user.id)
        if not s or s.get("video") != code or s["order"][0] != idx or len(s["order"]) != 3 \
                or len(set(s["order"])) != 3 or (s["track"], s["section"]) != (track_key, section_key):
            fail(f"[ролики] {how}: неверная сессия {s}")
        similar = bot.VIDEO_SIMILAR.get(code, [])[:bot.VIDEO_EXTRA]
        if s and s["order"][1:1 + len(similar)] != similar:
            fail(f"[ролики] {how}: после задачи из ролика идут не похожие задачи: {s['order']}")

    # слово в чате: разный регистр, кавычки/пробелы, ё, одна опечатка
    for n, (code, link) in enumerate(bot.VIDEO_LINKS.items()):
        user = SimpleNamespace(id=7000 + n, full_name="Зритель")
        for kw in link["keywords"]:
            variants = [kw, kw.upper(), kw.capitalize(), f"  «{kw}» ", kw.replace("е", "ё")]
            if len(bot.normalize_word(kw)) >= bot.VIDEO_FUZZY_MIN:
                if link.get("exact"):
                    # короткое слово — только точное совпадение: опечатку не узнаём
                    if bot.match_video_word(typo(kw)) is not None:
                        fail(f"[ролики] «{typo(kw)}» узнан как {bot.match_video_word(typo(kw))}, а у {code} только точное слово")
                else:
                    variants.append(typo(kw))
            for v in variants:
                sent = await send_text(bot.video_word, v, user=user)
                await enter(code, sent, user, f"слово «{v}»")
        # две опечатки — уже не узнаём
        kw0 = bot.normalize_word(link["keywords"][0])
        far = kw0[0] + "ъ" + kw0[2:-2] + "ъ" + kw0[-1]
        if bot.match_video_word(far) is not None:
            fail(f"[ролики] «{far}» (две опечатки) узнан как {bot.match_video_word(far)}")

    # deep link для каждого code — в том числе новым пользователем
    for n, code in enumerate(bot.VIDEO_LINKS):
        user = SimpleNamespace(id=7100 + n, full_name="Новичок по ссылке")
        sent = await send_text(bot.cmd_start, f"/start {code}", user=user)
        await enter(code, sent, user, f"/start {code}")
        if sent and sent[0].markup is not bot.MAIN_KEYBOARD:
            fail(f"[ролики] /start {code}: новому пользователю не пришла нижняя клавиатура")
        conn = sqlite3.connect(core.DB_PATH)
        known = conn.execute("SELECT 1 FROM users WHERE user_id = ?", (user.id,)).fetchone()
        conn.close()
        if not known:
            fail(f"[ролики] /start {code}: пользователь не зарегистрирован")

    # прохождение: задача из ролика → кнопка «Все задачи №…» → ещё 2 → итог
    user = SimpleNamespace(id=7200, full_name="Решатель")
    code = "trubka"
    await send_text(bot.cmd_start, f"/start {code}", user=user)
    s = bot.user_sessions[user.id]
    track_key, section_key, idx = bot.VIDEO_INDEX[code]
    questions = bot.get_section(track_key, section_key)["questions"]
    all_cb = f"section:{track_key}:{section_key}"
    sent = await press(f"ans:{s['sid']}:{idx}:{questions[idx]['correct']}", user)
    if not any(all_cb in x.callbacks() for x in sent):
        fail("[ролики] после задачи из ролика нет кнопки «📚 Все задачи №…»")
    label = [b.text for x in sent if x.markup is not None and hasattr(x.markup, "inline_keyboard")
             for row in x.markup.inline_keyboard for b in row if b.callback_data == all_cb]
    if label and label[0] != "📚 Все задачи №26":
        fail(f"[ролики] подпись кнопки: {label[0]}")
    if not any(f"sol:{s['sid']}:{idx}" in x.callbacks() for x in sent):
        fail("[ролики] у задачи из ролика нет «📖 Полное решение»")
    await press(f"sol:{s['sid']}:{idx}", user)
    for i in s["order"][1:]:
        sent = await press(f"q:{s['sid']}:{i}", user)
        if not sent or "Вопрос" not in sent[-1].text or "/3" not in sent[-1].text:
            fail("[ролики] в сессии из ролика номер вопроса не «…/3»")
        sent = await press(f"ans:{s['sid']}:{i}:{(questions[i]['correct'] + 1) % len(questions[i]['options'])}", user)
        if any(all_cb in x.callbacks() for x in sent):
            fail("[ролики] кнопка «Все задачи» у обычной задачи сессии")
    sent = await press("finish", user)
    if not sent or "1/3" not in sent[-1].text:
        fail(f"[ролики] итог сессии из ролика посчитан не из 3: {sent[-1].text[:120] if sent else ''}")
    if not any(all_cb in x.callbacks() for x in sent):
        fail("[ролики] в итоге нет кнопки «📚 Все задачи №…»")
    if not any("mistakes" in x.callbacks() for x in sent):
        fail("[ролики] ошибки из сессии ролика не попали в «Работу над ошибками»")
    await press(all_cb, user)
    s2 = bot.user_sessions[user.id]
    if s2.get("video") or len(s2["order"]) != len(questions):
        fail("[ролики] «Все задачи №…» не открыли обычный раздел номера")

    # /start без параметра и с чужим параметром — как раньше
    for text in ("/start", "/start unknown_code"):
        newbie = SimpleNamespace(id=7300 + len(text), full_name="Обычный")
        sent = await send_text(bot.cmd_start, text, user=newbie)
        if not sent or "Physics Bot" not in sent[0].text or newbie.id in bot.user_sessions:
            fail(f"[ролики] «{text}» работает не как обычный /start")

    # приглашение друга: /start ref_<id> засчитывается только новому пользователю и не мешает обычному /start
    friend = SimpleNamespace(id=7400, full_name="Друг")
    sent = await send_text(bot.cmd_start, f"/start ref_{USER.id}", user=friend)
    if not sent or "Physics Bot" not in sent[0].text:
        fail("[приглашения] /start ref_… работает не как обычный /start")
    await send_text(bot.cmd_start, "/start ref_7400", user=USER)  # старый пользователь — не засчитывается
    conn = core.connect()
    rows = conn.execute("SELECT invitee, inviter FROM referrals").fetchall()
    conn.close()
    if rows != [(7400, USER.id)]:
        fail(f"[приглашения] записано: {rows}")

    # похожие слова разных роликов не путаются: «пуля» (4 буквы, без опечаток) и «петля» (расстояние 2)
    for text, want in (("пуля", "pulya"), ("ПУЛЯ", "pulya"), ("пулька", "pulya"), ("пулка", "pulya"),
                       ("петля", "petlya"), ("петла", "petlya"), ("путля", "petlya"),
                       ("пеля", "petlya"), ("пулля", None), ("пула", None)):
        got = bot.match_video_word(text)
        if got != want:
            fail(f"[ролики] «{text}» → {got}, ожидалось {want}")
    if bot._edit_distance("пуля", "петля") != 2:
        fail("[ролики] расстояние «пуля»–«петля» не 2")
    # «шарики», «полусфера»: все формы и одна опечатка ведут к своему ролику, задача — в ЕГЭ №26
    for text, want in (("шарики", "shariki"), ("Шарик", "shariki"), ("шарички", "shariki"), ("шарикы", "shariki"),
                       ("шар", None), ("полусфера", "polusfera"), ("ПОЛУСФЕРУ", "polusfera"),
                       ("полусферы", "polusfera"), ("полусфира", "polusfera"), ("сфера", None)):
        got = bot.match_video_word(text)
        if got != want:
            fail(f"[ролики] «{text}» → {got}, ожидалось {want}")
    task26 = bot.TRACKS["ege"]["sections"]["task26"]["questions"]
    for code, start in (("shariki", "На двух тонких вертикальных нитях"), ("polusfera", "Пуля массой 10 г, летящая")):
        where = bot.VIDEO_INDEX.get(code)
        if not where or where[:2] != ("ege", "task26") or not task26[where[2]]["text"].startswith(start):
            fail(f"[ролики] {code} → {where}")

    # пасхалка «зайка»
    for text in ("зайка", "Зайка", " ЗАЙКА! "):
        sent = await send_text(bot.video_word, text, user=SimpleNamespace(id=7500, full_name="x"))
        if len(sent) != 1 or sent[0].text != "Зайка, я тебя люблю ❤️":
            fail(f"[пасхалка] на «{text}» ответ: {[x.text for x in sent]}")
    if await send_text(bot.video_word, "зайки", user=SimpleNamespace(id=7500, full_name="x")):
        fail("[пасхалка] «зайки» тоже сработало")
    for text in ("любишь?", "Любишь", "ты меня любишь?", "Любишь меня?!"):
        sent = await send_text(bot.video_word, text, user=SimpleNamespace(id=7500, full_name="x"))
        if len(sent) != 1 or sent[0].text != "Дааа, зааай, люблю ❤️":
            fail(f"[пасхалка] на «{text}» ответ: {[x.text for x in sent]}")

    # незнакомые слова и кнопки нижней клавиатуры словом из ролика не считаются
    for text in ("привет", "квиз", "ок", bot.QUIZ_BUTTON, bot.STATS_BUTTON, bot.MISTAKES_BUTTON, bot.DONATE_BUTTON):
        if bot.match_video_word(text):
            fail(f"[ролики] «{text}» принят за слово из ролика")
        if await send_text(bot.video_word, text, user=SimpleNamespace(id=7400, full_name="x")):
            fail(f"[ролики] на «{text}» бот ответил как на слово из ролика")
    names = [h.callback.__name__ for h in bot.dp.message.handlers]
    if names[-1] != "video_word":
        fail(f"[ролики] обработчик слов не последний: {names[-3:]}")
    for button in (bot.QUIZ_BUTTON, bot.STATS_BUTTON, bot.MISTAKES_BUTTON, bot.DONATE_BUTTON):
        owner = None
        for h in bot.dp.message.handlers:
            msg = FakeMessage(USER)
            msg.text = button
            try:
                ok, _ = await h.check(msg, bot=bot.bot)
            except Exception:
                ok = False
            if ok:
                owner = h.callback.__name__
                break
        if owner in (None, "video_word"):
            fail(f"[ролики] кнопку «{button}» перехватывает {owner}")

    # статистика
    st = bot.get_video_stats()
    if st["trubka"]["deeplink"] < 2 or st["trubka"]["word"] < 1 or st["trubka"]["answered"] != 1 \
            or st["trubka"]["correct"] != 1:
        fail(f"[ролики] статистика trubka: {st['trubka']}")
    admin = SimpleNamespace(id=bot.ADMIN_ID, full_name="Админ")
    sent = await send_text(bot.cmd_video_stats, "/video_stats", user=admin)
    if not sent or not all(code in sent[0].text for code in bot.VIDEO_LINKS):
        fail("[ролики] /video_stats показывает не все ролики")
    if await send_text(bot.cmd_video_stats, "/video_stats"):
        fail("[ролики] /video_stats отвечает не админу")


async def test_reminders() -> None:
    """Ежедневные напоминания: заблокировавший бота пользователь отмечается, чтобы ему
    не писать каждый день; остальным напоминание уходит, повторно — не раньше чем через неделю."""
    context[0] = "напоминания"
    from aiogram.exceptions import TelegramForbiddenError
    blocked, normal = 8801, 8802
    for uid in (blocked, normal):
        bot.touch_user(uid)
    conn = core.connect()
    old = (datetime.utcnow() - timedelta(days=10)).isoformat()
    conn.execute("UPDATE users SET last_seen = ?, last_reminder_sent = NULL WHERE user_id IN (?, ?)", (old, blocked, normal))
    conn.commit()
    conn.close()
    tried = []

    async def fake_send(chat_id, text, **_):
        tried.append(chat_id)
        if chat_id == blocked:
            raise TelegramForbiddenError(method=None, message="Forbidden: bot was blocked by the user")
    saved = bot.bot.send_message
    bot.bot.send_message = fake_send
    try:
        await bot.send_daily_reminders()
        if blocked not in tried or normal not in tried:
            fail(f"[{context[0]}] напоминание не попыталось уйти: {tried}")
        tried.clear()
        await bot.send_daily_reminders()  # на следующий день
        if blocked in tried or normal in tried:
            fail(f"[{context[0]}] на следующий день снова пишем тем же: {tried}")
    except Exception:
        fail(f"[{context[0]}] рассылка упала:\n{traceback.format_exc()}")
    finally:
        bot.bot.send_message = saved


# ───────────── «Фокус»: через настоящий диспетчер aiogram, поддельный только сервер Telegram ─────────────

class FakeTelegram(BaseSession):
    """Принимает методы Bot API вместо серверов Telegram, проверяет разметку и помнит, что отправлено."""
    def __init__(self):
        super().__init__()
        self.calls, self.blocked, self.retry, self.broken, self.slow = [], set(), {}, set(), 0
        self.messages, self.n, self.people = {}, 5000, {}
        self.about = self.welcome = "старое"

    async def close(self):
        pass

    async def stream_content(self, *_, **__):
        yield b""

    async def make_request(self, bot_, method, timeout=None):
        kind, chat = type(method).__name__, getattr(method, "chat_id", None)
        if kind == "GetMyDescription":
            return BotDescription(description=self.welcome)
        if kind == "GetMyShortDescription":
            return BotShortDescription(short_description=self.about)
        if kind == "SetMyDescription":
            self.welcome = method.description
        if kind == "SetMyShortDescription":
            self.about = method.short_description
        if kind == "GetChat":       # имён в базе нет — бот спрашивает их у Telegram
            if chat not in self.people:
                raise TelegramBadRequest(method=method, message="Bad Request: chat not found")
            name, nick = self.people[chat]
            return Chat(id=chat, type="private", first_name=name, username=nick)
        if self.slow and kind == "CopyMessage":
            await asyncio.sleep(self.slow)
        if kind in ("SendMessage", "CopyMessage", "SendPhoto"):
            if chat in self.blocked:
                raise TelegramForbiddenError(method=method, message="Forbidden: bot was blocked by the user")
            if chat in self.broken:
                raise TelegramBadRequest(method=method, message="Bad Request: chat not found")
            if self.retry.get(chat):
                self.retry[chat] -= 1
                raise TelegramRetryAfter(method=method, message="Too Many Requests", retry_after=0)
        text = getattr(method, "text", None) if kind != "AnswerCallbackQuery" else None
        caption = getattr(method, "caption", None)
        if text or caption:
            check_html(f"[Фокус] {kind}", text or caption, 4096 if text else 1024)
        check_markup(f"[Фокус] {kind}", getattr(method, "reply_markup", None))
        self.calls.append(method)
        if kind.startswith("Send"):
            self.n += 1
            photo = [PhotoSize(file_id="PHOTO", file_unique_id="u", width=9, height=9)] if kind == "SendPhoto" else None
            self.messages[self.n] = m = TgMessage(message_id=self.n, date=datetime.now(), chat=Chat(id=chat, type="private"),
                                                  photo=photo, text=text, caption=caption)
            return m
        if kind.startswith("Edit"):
            old = self.messages[method.message_id]
            if (kind == "EditMessageText") != (old.photo is None):
                raise TelegramBadRequest(method=method, message="Bad Request: there is no text in the message to edit")
            if (text or caption) == (old.text or old.caption):
                raise TelegramBadRequest(method=method, message="Bad Request: message is not modified")
            self.messages[method.message_id] = old.model_copy(update={"text": text, "caption": caption})
        return MessageId(message_id=1) if kind == "CopyMessage" else True


async def test_launch() -> None:
    """Режимы запуска приложения (/launch), первые ученики по ссылке, документы, обращения, удаление данных."""
    context[0] = "Запуск"
    launch, tg, real = bot.launch, FakeTelegram(), bot.bot.session
    patched = {k: bot.bot.__dict__.pop(k) for k in ("send_message", "send_invoice") if k in bot.bot.__dict__}
    bot.bot.session = tg
    bot.bot._me = TgUser(id=1, is_bot=True, first_name="bot", username="physics112_bot")
    seats, launch.EARLY_SEATS = launch.EARLY_SEATS, 2
    upd = [90000]

    def need(ok, what) -> None:
        if not ok:
            fail(f"[запуск] {what}")

    async def feed(**kw) -> list:
        upd[0] += 1
        n = len(tg.calls)
        await bot.dp.feed_update(bot.bot, Update(update_id=upd[0], **kw))
        return tg.calls[n:]

    async def say(uid, text) -> list:
        ent = [MessageEntity(type="bot_command", offset=0, length=len(text.split()[0]))] if text.startswith("/") else None
        return await feed(message=TgMessage(message_id=1, date=datetime.now(), chat=Chat(id=uid, type="private"), text=text, entities=ent,
                                            from_user=TgUser(id=uid, is_bot=False, first_name="<Ученик>")))

    async def tap(uid, data) -> list:
        return await feed(callback_query=CallbackQuery(id="1", chat_instance="1", data=data, message=tg.messages[tg.n],
                                                       from_user=TgUser(id=uid, is_bot=False, first_name="x")))

    def has_app(calls) -> bool:
        return any(b.web_app and b.web_app.url == bot.WEBAPP_URL for c in calls
                   if hasattr(getattr(c, "reply_markup", None), "inline_keyboard") for r in c.reply_markup.inline_keyboard for b in r)

    def menus(calls) -> dict:
        return {c.chat_id: type(c.menu_button).__name__ for c in calls if type(c).__name__ == "SetChatMenuButton"}

    def texts(calls) -> str:
        return " || ".join(c.text for c in calls if getattr(c, "text", None))

    async def switch(m) -> list:
        await say(bot.ADMIN_ID, "/launch")
        return [*await tap(bot.ADMIN_ID, f"launch:ask:{m}"), *await tap(bot.ADMIN_ID, f"launch:set:{m}")]
    try:
        need(launch.mode() == 0, "по умолчанию не закрыто")
        need(has_app(await say(bot.ADMIN_ID, "/app")) and has_app(await say(bot.ADMIN_ID, "/start")), "админ не видит приложение")
        for text in ("/app", "/start", "/start early"):
            out = await say(9101, text)
            need(out and not has_app(out) and not menus(out), f"закрыто: «{text}» показал приложение")
        need(not await say(9101, "/launch"), "/launch ответил ученику")
        await say(bot.ADMIN_ID, "/launch")
        await tap(9101, "launch:set:2")
        need(launch.mode() == 0, "ученик переключил режим")

        out = await say(9120, "/start demo")
        need("Ты в списке" in texts(out) and not has_app(out) and launch.waiting() == [9120], "демо: нет записи в список ожидания")
        need("уже в списке" in texts(await say(9120, "/start demo")) and launch.waiting() == [9120], "демо: повторная запись")
        need("ждут запуска: 1" in texts(await say(bot.ADMIN_ID, "/launch")), "демо: нет числа ожидающих в /launch")
        need(has_app(await say(bot.ADMIN_ID, "/start demo")), "демо: у кого есть доступ, должен получить приложение")

        out = await switch(1)
        need(launch.mode() == 1 and menus(out)[None] == "MenuButtonCommands", f"режим 1: {menus(out)}")
        out = await say(9101, "/start early")
        need(has_app(out) and menus(out) == {9101: "MenuButtonWebApp"}, "первый ученик не получил приложение")
        need(has_app(await say(9101, "/app")) and not has_app(await say(9102, "/start")), "режим 1: доступ не у тех")
        await say(9102, "/start early")
        out = await say(9103, "/start early")
        need("закончились" in texts(out) and not has_app(out) and len(launch.early_users()) == 2, "лимит мест не работает")
        need("Ты в списке" in texts(await say(9121, "/start demo")) and 9121 in launch.waiting(), "демо: мест нет — в список ожидания")
        launch.EARLY_SEATS = 3
        need(has_app(await say(9120, "/start demo")) and launch.waiting() == [9121], "демо: место есть — сразу в приложение")
        launch.EARLY_SEATS = 2

        out = await switch(2)
        need(menus(out)[None] == "MenuButtonWebApp" and menus(out)[9101] == "MenuButtonDefault", f"режим 2: {menus(out)}")
        need(any(type(c).__name__ == "SetMyCommands" and c.commands[0].command == "app" for c in out), "режим 2: нет /app в командах")
        need(tg.about == launch.ABOUT and "приложение внутри" in tg.welcome, "режим 2: описание бота")
        n = len(tg.calls)
        await launch.apply()
        need(not any("Description" in type(c).__name__ and type(c).__name__.startswith("Set") for c in tg.calls[n:]), "описание переписано без изменений")
        need(len(launch.ABOUT) <= 120 and len(tg.welcome) <= 512 and "приложение" not in launch.WELCOME.format(app=""), "длина описания")
        need(has_app(await say(9103, "/start")) and has_app(await say(9103, "/app")), "режим 2: нет приложения у всех")
        out = await switch(0)
        need(menus(out)[None] == "MenuButtonCommands" and not has_app(await say(9101, "/app")), "не закрылось обратно")

        for text, word in (("/terms", "149"), ("/privacy", "/delete_me"), ("/paysupport", "/paysupport Оплатил")):
            need(word in texts(await say(9101, text)), f"{text}: нет «{word}»")
        out = await say(9101, "/paysupport Не открылся <b>Premium")
        need([c.chat_id for c in out] == [bot.ADMIN_ID, 9101] and "&lt;b&gt;Premium" in out[0].text, "обращение не дошло до админа")
        out = await say(bot.ADMIN_ID, "/reply 9101 Проверил, всё открыто")
        need(out[0].chat_id == 9101 and "Проверил" in out[0].text, "ответ админа не дошёл")
        need(not await say(9101, "/reply 9102 взлом"), "/reply сработал у ученика")

        core.record_answer(9101, "ege:task01", True, None)
        core.record_premium_payment(9101, "month", 149, "charge-del")
        need(len(core.PERSONAL_TABLES) == 14, "новая таблица? проверь список для /delete_me")
        await say(9101, "/delete_me")
        await tap(9101, "delme:no")
        conn = core.connect()
        count = lambda t: conn.execute(f"SELECT COUNT(*) FROM {t} WHERE user_id = 9101").fetchone()[0]  # noqa: E731
        need(count("answers") == 1, "«Оставить» удалило данные")
        await say(9101, "/delete_me")
        await tap(9101, "delme:yes")
        have = {t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")}
        left = [t for t in have - {"referrals"} if count(t)]
        need(left == ["premium_payments"], f"после /delete_me осталось: {left}")
        need(core.premium_until(9101), "пропал оплаченный Premium")
        conn.close()
    except Exception:
        fail(f"[запуск] тест упал:\n{traceback.format_exc()}")
    finally:
        launch.EARLY_SEATS = seats
        bot.bot.session = real
        for k, v in patched.items():
            setattr(bot.bot, k, v)


def test_names_not_stored() -> None:
    """Старая база с именами: после init_db их нет ни в таблицах, ни в файле, остальное цело; новая — без таких столбцов."""
    path, real = os.path.join(tempfile.mkdtemp(), "old.db"), core.DB_PATH
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE users (user_id INTEGER PRIMARY KEY, full_name TEXT, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL);
        CREATE TABLE donations (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, full_name TEXT, stars INTEGER NOT NULL,
            charge_id TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL, refunded INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE fokus_signups (user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT, tariff TEXT, level TEXT, source TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'new', notified_at TEXT);
        INSERT INTO users VALUES (1, 'SecretName', 'a', 'b');
        INSERT INTO donations (user_id, full_name, stars, charge_id, created_at) VALUES (1, 'SecretName', 50, 'c', 'a');
        INSERT INTO fokus_signups VALUES (1, 'secretnick', 'SecretName', 'self', 'base', 'tg', 'a', 'a', 'active', NULL);
    """)
    conn.close()
    try:
        core.DB_PATH = path
        core.init_db()
        core.touch_user(1)
        core.touch_user(2)
        conn = core.connect()
        rows = [conn.execute(f"SELECT * FROM {t}").fetchall() for t in ("users", "donations", "fokus_signups")]
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        conn.close()
        if [len(r) for r in rows] != [2, 1, 1] or "ecret" in str(rows) or "active" not in str(rows[2]):
            fail(f"[имена] старая база после init_db: {rows}")
        with open(path, "rb") as f:
            if b"ecret" in f.read():
                fail("[имена] имя осталось в файле базы")
    finally:
        core.DB_PATH = real
        core.init_db()
    conn = core.connect()
    for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
        if {"full_name", "username"} & {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}:
            fail(f"[имена] столбец с именем в таблице {table}")
    conn.close()


async def test_fokus() -> None:
    context[0] = "Фокус"
    fokus, tg, real = bot.fokus, FakeTelegram(), bot.bot.session
    patched = {k: bot.bot.__dict__.pop(k) for k in ("send_message", "send_invoice") if k in bot.bot.__dict__}   # подмены прошлых тестов
    bot.bot.session = tg
    saved = fokus.SEND_PAUSE, fokus.IMAGE, fokus.started
    fokus.SEND_PAUSE = 0
    upd = [0]

    def need(ok, what) -> None:
        if not ok:
            fail(f"[Фокус] {what}")

    def person(uid, name="Ученик", username=None):
        tg.people[uid] = (name, username)
        return TgUser(id=uid, is_bot=False, first_name=name, username=username)

    async def feed(**kw) -> list:
        upd[0] += 1
        n = len(tg.calls)
        try:
            await bot.dp.feed_update(bot.bot, Update(update_id=upd[0], **kw))
        except Exception:
            fail(f"[Фокус] обработчик упал:\n{traceback.format_exc()}")
        return tg.calls[n:]

    async def say(user, text, reply=None) -> list:
        chat = Chat(id=user.id, type="private")
        ent = [MessageEntity(type="bot_command", offset=0, length=len(text.split()[0]))] if text.startswith("/") else None
        old = TgMessage(message_id=reply, date=datetime.now(), chat=chat, text="Привет!") if reply else None
        return await feed(message=TgMessage(message_id=1, date=datetime.now(), chat=chat, from_user=user, text=text,
                                            entities=ent, reply_to_message=old))

    async def tap(user, data, mid=None) -> list:
        return await feed(callback_query=CallbackQuery(id="1", from_user=user, chat_instance="1", data=data,
                                                       message=tg.messages[mid or tg.n]))

    def text_of(calls) -> str:
        return " || ".join(t for c in calls if type(c).__name__ != "AnswerCallbackQuery"
                           for t in [getattr(c, "text", None) or getattr(c, "caption", None)] if t)

    def buttons(calls) -> list:
        return [b.callback_data or b.url for c in calls if hasattr(getattr(c, "reply_markup", None), "inline_keyboard")
                for r in c.reply_markup.inline_keyboard for b in r]

    def to_admin(calls) -> list:
        return [c for c in calls if type(c).__name__ == "SendMessage" and c.chat_id == bot.ADMIN_ID]

    async def sign(user, enter="/fokus", tariff="self", level="base") -> list:
        return [*await say(user, enter), *await tap(user, f"fk:t:{tariff}"), *await tap(user, f"fk:l:{level}")]

    try:
        need(not fokus.get(1) and "active" not in str(fokus._rows()), "таблица заявок не пустая в начале")
        for sample in ("Фокус", "«фокус»!", "ФОКУС"):
            need(bot.normalize_word(sample) == "фокус", f"слово «{sample}» не узнаётся")
        need(not {c for c in bot.VIDEO_INDEX if fokus.source_from_code(c)}, "код ролика похож на метку курса")

        # все входы и источники; новому по ссылке приходит и нижняя клавиатура
        for i, (enter, source) in enumerate([
                ("/start fokus", "link"), ("/start fokus_reels", "reels"), ("/start fokus_tt", "tt"), ("/start fokus_tg", "tg"),
                ("/start FOKUS_Reels", "reels"), ("/start fokus_vk", "other"), ("/start fokus_", "other"),
                ("/fokus", "command"), ("Фокус", "word"), ("«фокус»!", "word")]):
            u = person(8000 + i)
            out = await say(u, enter)
            row = fokus.get(u.id)
            need(row and row["source"] == source and row["status"] == "new", f"вход «{enter}»: {row}")
            need("Старт 12 января" in text_of(out) and buttons(out) == ["fk:t:self", "fk:t:check", "fk:t:think"], f"вход «{enter}»: не первый экран")
            need(type(out[-1]).__name__ == "SendPhoto", f"вход «{enter}»: без картинки")
            if enter.startswith("/start"):
                need(out[0].reply_markup is bot.MAIN_KEYBOARD and len(out) == 2, f"вход «{enter}»: нижняя клавиатура")
                need(len(await say(u, enter)) == 1, f"вход «{enter}»: клавиатура прислана второй раз")
            conn = core.connect()
            need(conn.execute("SELECT 1 FROM users WHERE user_id = ?", (u.id,)).fetchone(), f"вход «{enter}»: нет touch_user")
            conn.close()
        u = person(8020)
        out = await say(u, "/start")
        need("fk:open" in buttons(out) and bot.CHANNEL_URL in buttons(out), "в приветствии нет кнопки курса рядом с каналом")
        await tap(u, "fk:open")
        need(fokus.get(u.id)["source"] == "bot", "источник кнопки в приветствии")

        # полный путь: одно сообщение редактируется, админу — одно сообщение; имя с < > &, без ника
        u = person(8100, "Аня <b> & Ко")
        await say(u, "/start fokus_tt")
        card = tg.n
        out = await tap(u, "fk:t:check", card)
        need([type(c).__name__ for c in out] == ["AnswerCallbackQuery", "EditMessageCaption"] and text_of(out) == fokus.ASK_LEVEL, "экран 2")
        need(fokus.get(u.id)["status"] == "new", "активна после одного вопроса")
        need(buttons(out) == ["fk:l:zero", "fk:l:base", "fk:l:part2"], "кнопки экрана 2")
        out = await tap(u, "fk:l:part2", card)
        row = fokus.get(u.id)
        need((row["status"], row["tariff"], row["level"], row["source"]) == ("active", "check", "part2", "tt"), f"заявка: {row}")
        need("Готово, ты в списке ✅ Перед стартом напишу сюда, как начать. Не блокируй бота, иначе сообщение не дойдёт." in text_of(out), "экран 3")
        need(buttons(out) == ["fk:edit", "fk:cancel", bot.CHANNEL_URL], f"кнопки экрана 3: {buttons(out)}")
        note = to_admin(out)
        need(len(note) == 1 and all(s in note[0].text for s in ("Аня &lt;b&gt; &amp; Ко", "без ника", "1890", "вторая часть", "TikTok")), f"сообщение админу: {note}")
        need(not to_admin(await tap(u, "fk:l:part2", card)), "двойное нажатие: второе сообщение админу")

        # повторный вход, изменение, отмена, запись снова
        for enter in ("/start fokus_reels", "/fokus", "фокус"):
            out = await say(u, enter)
            need("Ты уже в списке" in text_of(out) and "С проверкой" in text_of(out), f"повторный вход «{enter}»: {text_of(out)[:80]}")
        need(len(fokus._rows("WHERE user_id = 8100")) == 1 and fokus.get(u.id)["source"] == "tt", "повтор: дубль или источник переписан")
        out = [*await tap(u, "fk:edit"), *await tap(u, "fk:t:self")]
        need(fokus.get(u.id)["status"] == "active", "изменение сняло активность")
        out += await tap(u, "fk:l:zero")
        row = fokus.get(u.id)
        need((row["tariff"], row["level"]) == ("self", "zero") and not to_admin(out), "изменение выбора")
        out = await tap(u, "fk:cancel")
        need(fokus.get(u.id)["status"] == "cancelled" and "отменена" in text_of(out), "отмена")
        need(buttons(await say(u, "/fokus"))[0] == "fk:t:self", "после отмены вход не с первого экрана")
        await tap(u, "fk:t:think")
        need(fokus.get(u.id)["status"] == "cancelled", "после отмены активна без второго вопроса")
        note = to_admin(await tap(u, "fk:l:base"))
        need(fokus.get(u.id)["status"] == "active" and len(note) == 1 and "снова" in note[0].text, "запись после отмены")
        out = await tap(person(8101), "fk:l:base")
        need(fokus.get(8101)["status"] == "new" and "fk:t:self" in buttons(out), "второй вопрос без первого")
        need(fokus.get(8000)["status"] == "new", "чужая заявка изменилась")
        for bad in ("fk:t:xxx", "fk:l:xxx"):
            await tap(u, bad)
        need(fokus.get(u.id)["tariff"] == "think", "неизвестная кнопка изменила заявку")

        # без картинки — текстом, редактируется текст; после 12 января — другие тексты
        fokus.IMAGE = "images/net-takogo.png"
        u = person(8110, username="nick_1")
        out = await sign(u, tariff="think")
        need({type(c).__name__ for c in out} == {"SendMessage", "EditMessageText", "AnswerCallbackQuery"} and fokus.get(u.id)["status"] == "active", "путь без картинки")
        need("@nick_1" in to_admin(out)[0].text, "ник в сообщении админу")
        fokus.IMAGE = saved[1]
        fokus.started = lambda: True
        out = await sign(person(8111))
        need(fokus.START_AFTER in text_of(out) and "Старт 12 января" not in text_of(out) and "Перед стартом" not in text_of(out), "тексты после старта")
        fokus.started = saved[2]

        class Clock(datetime):
            now_ = None

            @classmethod
            def utcnow(cls):
                return cls.now_
        fokus.datetime = Clock
        for moment, want in ((datetime(2027, 1, 11, 20, 59), False), (datetime(2027, 1, 11, 21, 0), True)):   # полночь по Москве
            Clock.now_ = moment
            need(fokus.started() is want, f"старт в {moment} UTC")
        fokus.datetime = datetime

        # админ-команды: чужому — тишина
        admin = person(bot.ADMIN_ID, "Админ")
        stranger = person(8200)
        for cmd in ("/fokus_list", "/fokus_csv", "/fokus_send"):
            await say(stranger, "/start")
            need(not await say(stranger, cmd, reply=77), f"{cmd} отвечает чужому")
        await say(admin, "/start")
        n = tg.n
        for data in ("fk:send:77", "fk:nosend:77"):
            out = await tap(stranger, data, n)
            need([type(c).__name__ for c in out] == ["AnswerCallbackQuery"] and fokus.sending is None, f"{data} сработала у чужого")
        text = text_of(await say(admin, "/fokus_list"))
        need("Заявки на «Фокус»: 3</b>" in text and "Аня &lt;b&gt;" in text and "TikTok: 1 из 2" in text, f"/fokus_list: {text}")
        for i in range(30):
            tg.people[8300 + i] = ("<&>" * 40, "u" * 32)
            fokus.remember(8300 + i, "reels")
            fokus.set_tariff(8300 + i, "check")
            fokus.set_level(8300 + i, "part2")
        text = text_of(await say(admin, "/fokus_list"))     # длину и разметку проверяет FakeTelegram
        need(text.count("@uuu") == 20, "последние 20")
        fokus.remember(8400, "tg")
        out = await say(admin, "/fokus_csv")
        table = out[0].document.data.decode("utf-8") if out else ""
        need(table.startswith("\ufeffid;формат") and "Аня" not in table and len(table.splitlines()) == len(fokus._rows()) + 1, "/fokus_csv")
        need("Фокус: заявок <b>33</b>" in text_of(await say(admin, "/admin")), "строка в сводке")

        # рассылка: предпросмотр, отмена, блокировка, RetryAfter, двойное нажатие, повтор
        need("ответь" in text_of(await say(admin, "/fokus_send")), "подсказка без ответа на сообщение")
        out = await say(admin, "/fokus_send", reply=77)
        need([(c.chat_id, c.message_id) for c in out if type(c).__name__ == "CopyMessage"] == [(bot.ADMIN_ID, 77)], "предпросмотр ушёл не только админу")
        need("Получателей: <b>33</b>" in text_of(out) and buttons(out) == ["fk:send:77", "fk:nosend:77"], f"предпросмотр: {text_of(out)}")
        out = await tap(admin, "fk:nosend:77")
        need("отменена" in text_of(out) and fokus.sending is None, "отмена рассылки")
        await say(admin, "/fokus_send", reply=77)
        ask = tg.n
        tg.blocked, tg.broken, tg.retry, tg.slow = {8300}, {8301}, {8302: 2}, 0.01
        n = len(tg.calls)
        saved_sleep = asyncio.sleep
        fokus.asyncio = SimpleNamespace(sleep=lambda s: saved_sleep(0), create_task=asyncio.create_task, Task=asyncio.Task)   # не ждать секунды RetryAfter
        await asyncio.gather(tap(admin, "fk:send:77", ask), tap(admin, "fk:send:77", ask))
        need(not fokus.sending.done(), "рассылка держит обработчик")
        need("Ты уже в списке" in text_of(await say(person(8110, username="nick_1"), "/fokus")), "бот не отвечает во время рассылки")
        await tap(person(8329), "fk:cancel", ask)     # отменил запись, пока идёт рассылка
        await fokus.sending
        got = [c.chat_id for c in tg.calls[n:] if type(c).__name__ == "CopyMessage"]
        need(len(got) == len(set(got)) == 30 and not {8300, 8301, 8329, 8000} & set(got) and 8302 in got, f"кому ушло: {sorted(got)}")
        report = text_of(tg.calls[-1:])
        need(all(s in report for s in ("Доставлено: 30 из 33", "Заблокировали бота: 1", "Не отправилось: 1", "по ходу: 1")), f"отчёт: {report}")
        need(fokus.get(8302)["notified_at"] and not fokus.get(8300)["notified_at"], "notified_at")
        tg.blocked = set()
        out = await say(admin, "/fokus_send", reply=77)
        need("Получателей: <b>2</b>" in text_of(out) and "30 уже получили" in text_of(out), f"повтор: {text_of(out)}")
        n = len(tg.calls)
        await tap(admin, "fk:send:77")
        await fokus.sending
        need([c.chat_id for c in tg.calls[n:] if type(c).__name__ == "CopyMessage"] == [8300], "повтор ушёл не только недополучившим")
        need("Получателей: <b>32</b>" in text_of(await say(admin, "/fokus_send", reply=78)), "новое сообщение — снова всем")

        # приглашение всем: первым админу, без записавшихся и отменивших, повторный запуск никому не пишет
        conn = core.connect()
        for uid in range(8600, 8606):
            conn.execute("INSERT OR REPLACE INTO users (user_id, first_seen, last_seen) VALUES (?, '2026-12-01', '2026-12-01')", (uid,))
        conn.execute("INSERT OR REPLACE INTO users (user_id, first_seen, last_seen) VALUES (8606, '2027-01-05', '2027-01-05')")
        conn.commit()
        conn.close()
        fokus.remember(8600, "tg"); fokus.set_tariff(8600, "self"); fokus.set_level(8600, "base")
        fokus.remember(8601, "tg"); fokus.set_level(8601, "base"); fokus.cancel(8601)
        fokus.remember(8602, "tg")
        tg.blocked, tg.broken, tg.retry = {8603}, {8604}, {8605: 2}
        hours, fokus.NEWS_HOURS = fokus.NEWS_HOURS, range(24)
        todo, n = fokus.news_recipients(), len(tg.calls)
        need({8602, 8603, 8604, 8605} <= set(todo) and not {8600, 8601, 8606, bot.ADMIN_ID} & set(todo), f"получатели приглашения: {todo}")
        await fokus.send_news()
        photos = [c for c in tg.calls[n:] if type(c).__name__ == "SendPhoto"]
        got = [c.chat_id for c in photos]
        need(got[0] == bot.ADMIN_ID and len(got) == len(set(got)) and {8602, 8605} <= set(got) and not {8600, 8601, 8606} & set(got), f"приглашение ушло: {got}")
        need("стартует 12 января" in photos[0].caption and "Осталось " in photos[0].caption and buttons(photos[:1]) == ["fk:news"], "текст приглашения")
        need("Заблокировали бота: 1" in text_of(tg.calls[-1:]) and "Не отправилось: 1" in text_of(tg.calls[-1:]), f"отчёт: {text_of(tg.calls[-1:])}")
        tg.blocked, tg.broken = set(), set()
        need(fokus.news_recipients() == [8604], f"повтор приглашения: {fokus.news_recipients()}")
        await fokus.send_news()
        n = len(tg.calls)
        await fokus.send_news()
        need(len(tg.calls) == n, "третий запуск снова пишет")
        fokus.NEWS_HOURS = hours
        out = await tap(person(8603), "fk:news")
        need(fokus.get(8603)["source"] == "news" and "fk:t:self" in buttons(out), "кнопка приглашения")

        # старое работает как раньше
        out = await say(person(8500), "/start ref_8100")
        conn = core.connect()
        need(conn.execute("SELECT inviter FROM referrals WHERE invitee = 8500").fetchone() == (8100,) and "Physics Bot" in text_of(out), "ref_")
        conn.close()
        code = next(iter(bot.VIDEO_INDEX))
        need("Задача из ролика" in text_of(await say(person(8501), f"/start {code}")), "код ролика")
        need("Задача из ролика" in text_of(await say(person(8501), bot.VIDEO_LINKS[code]["keywords"][0])), "слово ролика")
        need("люблю" in text_of(await say(person(8501), "Зайка")), "пасхалка")
        need(not await say(person(8501), "непонятный текст"), "ответ на незнакомый текст")
        need(not fokus.get(8501) and not fokus.get(8500), "заявка у того, кто на курс не заходил")
    finally:
        fokus.SEND_PAUSE, fokus.IMAGE, fokus.started = saved
        fokus.asyncio, fokus.datetime = asyncio, datetime
        bot.bot.session = real
        bot.bot.__dict__.update(patched)


PARTS = 5


async def main(part: int) -> None:
    """Часть 0: своя доля разделов и все остальные проверки; части 1…: только своя доля разделов. База у каждой своя."""
    tmp = tempfile.mkdtemp(prefix="physbot-test-")
    core.DB_PATH = os.path.join(tmp, "stats.db")
    # временной базе не нужна запись «насквозь» на диск: тысячи ответов проходят за минуту, а не за полчаса
    def fast_connect():
        c = sqlite3.connect(core.DB_PATH)
        c.execute("PRAGMA synchronous=OFF")
        return c
    core.connect = fast_connect
    bot.init_db()
    bot.init_db()  # повторный запуск на существующей базе не должен падать
    rng = random.Random(42)

    sections = await test_menus()
    for data in sections[part::PARTS]:
        await test_section(data, rng)
    if part == 0:
        await test_stale_buttons(sections)
        await test_restart(sections)
        await test_mistakes(sections)
        await test_stats_and_streak()
        await test_misc_commands()
        test_names_not_stored()
        await test_video_links()
        await test_reminders()
        await test_fokus()
        await test_launch()

    print(json.dumps({"sections": len(sections), **checked, "failures": list(dict.fromkeys(failures))}, ensure_ascii=False))


def run_all() -> None:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), str(k)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
             for k in range(PARTS)]
    with ThreadPoolExecutor(PARTS) as pool:
        outs = list(pool.map(lambda pr: pr.communicate(), procs))
    total, uniq = {"messages": 0, "buttons": 0}, []
    for k, (pr, (out, err)) in enumerate(zip(procs, outs)):
        lines = out.decode("utf-8", "replace").strip().splitlines()
        if pr.returncode or not lines:
            uniq.append(f"часть {k} упала: {err.decode('utf-8', 'replace')[-1500:]}")
            continue
        res = json.loads(lines[-1])
        for key in total:
            total[key] += res[key]
        uniq += [f for f in res["failures"] if f not in uniq]
        sections = res["sections"]
    if len(uniq) < PARTS:
        print(f"Разделов в меню: {sections}")
    print(f"Сообщений проверено: {total['messages']}, кнопок: {total['buttons']}")
    for f in uniq[:80]:
        print("✗", f)
    if len(uniq) > 80:
        print(f"… и ещё {len(uniq) - 80}")
    print("OK" if not uniq else f"Ошибок: {len(uniq)}")
    sys.exit(1 if uniq else 0)


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]))) if len(sys.argv) > 1 else run_all()
