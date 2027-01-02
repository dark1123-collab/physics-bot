"""Предварительная запись на курс «Фокус»: заявка из двух вопросов, список и таблица для админа, рассылка.

Только заявка — без оплаты, счетов и платёжных ссылок. Все тексты, цены и даты — в константах ниже.
Входы: /start fokus[_метка], /fokus, слово «фокус», кнопка в приветствии (см. bot.py).
Таблицы: fokus_signups (заявки) и fokus_deliveries (кому какая рассылка дошла) — создаёт core.init_db.
"""
import asyncio
import csv
import html
import io
import logging
import os
from datetime import date, datetime, timedelta

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, CallbackQuery, FSInputFile, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

import core
import who
from webapp.admin import _d

# ───────────── тексты, цены, даты ─────────────

START_DATE = date(2027, 1, 12)      # с этого дня (по Москве) — тексты «старт уже был»
START_LABEL = "12 января"
PRICE_SELF = "990 ₽/мес"
PRICE_CHECK = "1890 ₽/мес"

TARIFFS = {"self": f"Сам, {PRICE_SELF}", "check": f"С проверкой, {PRICE_CHECK}", "think": "Пока думаю"}
LEVELS = {"zero": "С нуля", "base": "База есть", "part2": "Нужна вторая часть"}

BUTTON = "🎯 Курс «Фокус»"
COMMAND_DESCRIPTION = "🎯 Курс «Фокус»"
IMAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "fokus.png")

START_BEFORE = f"Старт {START_LABEL}."
START_AFTER = "Старт уже был, оставь заявку, и я напишу, как присоединиться."
INTRO = (
    "🎯 <b>Фокус: курс по физике для тех, кто готовится к ЕГЭ сам</b>\n"
    "Только то, что бывает на ЕГЭ. {start}\n\n"
    "Первый месяц, механика:\n"
    "• 12 занятий: теория, разборы, домашка\n"
    "• 214 прототипов из банка ФИПИ и прошлых ЕГЭ\n"
    "• подробные решения и пробник\n"
    "Всё в PDF, в своём темпе, по плану с датами.\n\n"
    "{kind} бесплатная и ни к чему не обязывает. Выбери, что ближе:"
)
ASK_LEVEL = "С чего начинаешь?"
DONE_HEAD = "Готово, ты в списке ✅"
AGAIN_HEAD = "Ты уже в списке ✅"
DONE_BEFORE = "Перед стартом напишу сюда, как начать."
DONE_AFTER = "Напишу сюда, как присоединиться."
DONE_TAIL = "Не блокируй бота, иначе сообщение не дойдёт."
PRIVACY = "Сохраняю только номер (id) в Telegram и твой выбор. Имя и ник не храню."
CANCELLED = "Запись отменена. Передумаешь — записаться можно в любой момент."
STALE = "Меню обновилось — открой его заново: /fokus"

# Метки ссылок ?start=fokus_<метка> → источник; незнакомая метка → other.
LABELS = {"reels", "tt", "tg"}
SOURCES = {"reels": "Reels", "tt": "TikTok", "tg": "Telegram", "other": "другая метка", "link": "ссылка без метки",
           "bot": "кнопка в боте", "news": "рассылка 2 января", "command": "команда /fokus", "word": "слово «фокус»"}

SEND_PAUSE = 0.1        # пауза между сообщениями рассылки, с (Telegram разрешает до 30 в секунду)
SEND_RETRIES = 5        # сколько раз подряд ждать по TelegramRetryAfter для одного человека

router = Router()
bot = None              # эти три значения задаёт bot.py через setup()
ADMIN_ID = 0
CHANNEL_URL = ""
image_id: str | None = None      # file_id картинки после первой отправки — дальше Telegram берёт её у себя


def setup(bot_, admin_id: int, channel_url: str) -> Router:
    global bot, ADMIN_ID, CHANNEL_URL
    bot, ADMIN_ID, CHANNEL_URL = bot_, admin_id, channel_url
    return router


def started() -> bool:
    return (datetime.utcnow() + timedelta(hours=3)).date() >= START_DATE


def source_from_code(code: str) -> str | None:
    """Код из /start: fokus → link, fokus_reels → reels, fokus_что-то → other; не наш код → None."""
    if code == "fokus":
        return "link"
    if code.startswith("fokus_"):
        label = code[len("fokus_"):]
        return label if label in LABELS else "other"
    return None


# ───────────── данные ─────────────

FIELDS = ("user_id", "tariff", "level", "source", "created_at", "updated_at", "status", "notified_at")


def _now() -> str:
    return datetime.utcnow().isoformat()


def _rows(where: str = "", args: tuple = ()) -> list[dict]:
    conn = core.connect()
    rows = conn.execute(f"SELECT {', '.join(FIELDS)} FROM fokus_signups {where}", args).fetchall()
    conn.close()
    return [dict(zip(FIELDS, r)) for r in rows]


def get(user_id: int) -> dict | None:
    rows = _rows("WHERE user_id = ?", (user_id,))
    return rows[0] if rows else None


def _write(sql: str, args: tuple) -> None:
    conn = core.connect()
    conn.execute(sql, args)
    conn.commit()
    conn.close()


def remember(user_id: int, source: str) -> dict:
    """Строка заявки создаётся при первом входе (status=new); источник потом не меняется."""
    now = _now()
    _write("INSERT OR IGNORE INTO fokus_signups (user_id, source, created_at, updated_at, status) "
           "VALUES (?, ?, ?, ?, 'new')", (user_id, source, now, now))
    return get(user_id)


def set_tariff(user_id: int, tariff: str) -> None:
    """У активной заявки меняется только тариф; у новой и отменённой второй вопрос надо пройти (заново)."""
    _write("UPDATE fokus_signups SET tariff = ?, updated_at = ?, level = CASE WHEN status = 'active' THEN level END "
           "WHERE user_id = ?", (tariff, _now(), user_id))


def set_level(user_id: int, level: str) -> None:
    _write("UPDATE fokus_signups SET level = ?, status = 'active', updated_at = ? WHERE user_id = ?",
           (level, _now(), user_id))


def cancel(user_id: int) -> None:
    _write("UPDATE fokus_signups SET status = 'cancelled', updated_at = ? WHERE user_id = ? AND status = 'active'",
           (_now(), user_id))


# ───────────── экраны ─────────────

def _markup(*buttons):
    builder = InlineKeyboardBuilder()
    for text, target in buttons:
        builder.button(text=text, **({"url": target} if target.startswith("http") else {"callback_data": target}))
    builder.adjust(1)
    return builder.as_markup()


def screen_intro():
    after = started()
    text = INTRO.format(start=START_AFTER if after else START_BEFORE, kind="Заявка" if after else "Предзапись")
    return text, _markup(*((title, f"fk:t:{key}") for key, title in TARIFFS.items()))


def screen_level():
    return ASK_LEVEL, _markup(*((title, f"fk:l:{key}") for key, title in LEVELS.items()))


def screen_done(row: dict, again: bool = False):
    head = DONE_HEAD
    if again:
        head = f"{AGAIN_HEAD}\nФормат: {TARIFFS.get(row['tariff'], '—')}\nУровень: {LEVELS.get(row['level'], '—')}\n\n"
    text = f"{head}{'' if again else ' '}{DONE_AFTER if started() else DONE_BEFORE} {DONE_TAIL}\n\n<i>{PRIVACY}</i>"
    return text, _markup(("Изменить выбор", "fk:edit"), ("Отменить запись", "fk:cancel"), ("📢 Канал", CHANNEL_URL))


async def open_card(message: Message, user, source: str) -> None:
    """Вход в запись (любой): первый экран или текущая заявка — новым сообщением."""
    global image_id
    row = remember(user.id, source)
    text, markup = screen_done(row, again=True) if row["status"] == "active" else screen_intro()
    if os.path.exists(IMAGE):
        try:
            sent = await message.answer_photo(image_id or FSInputFile(IMAGE), caption=text, reply_markup=markup)
            image_id = sent.photo[-1].file_id if sent and sent.photo else None
            return
        except TelegramBadRequest:
            image_id = None
            logging.exception("Фокус: картинка не отправилась, шлю текст")
    await message.answer(text, reply_markup=markup)


async def show(callback: CallbackQuery, text: str, markup) -> None:
    """Следующий экран — в том же сообщении: у сообщения с картинкой меняется подпись, иначе текст."""
    message = callback.message
    try:
        if getattr(message, "photo", None):
            await message.edit_caption(caption=text, reply_markup=markup)
        else:
            await message.edit_text(text, reply_markup=markup)
    except (TelegramBadRequest, AttributeError) as e:     # AttributeError — слишком старое сообщение (InaccessibleMessage)
        if "not modified" not in str(e):
            await bot.send_message(callback.from_user.id, text, reply_markup=markup)


@router.message(Command("fokus"))
async def cmd_fokus(message: Message) -> None:
    core.touch_user(message.from_user.id)
    await open_card(message, message.from_user, "command")


@router.callback_query(F.data == "fk:open")
async def cb_open(callback: CallbackQuery) -> None:
    core.touch_user(callback.from_user.id)
    await callback.answer()
    await open_card(callback.message, callback.from_user, "bot")


@router.callback_query(F.data == "fk:news")
async def cb_news(callback: CallbackQuery) -> None:
    core.touch_user(callback.from_user.id)
    await callback.answer()
    await open_card(callback.message, callback.from_user, "news")


@router.callback_query(F.data.startswith("fk:t:"))
async def cb_tariff(callback: CallbackQuery) -> None:
    tariff = callback.data.rsplit(":", 1)[1]
    if tariff not in TARIFFS:
        await callback.answer(STALE, show_alert=True)
        return
    remember(callback.from_user.id, "other")
    set_tariff(callback.from_user.id, tariff)
    await callback.answer()
    await show(callback, *screen_level())


@router.callback_query(F.data.startswith("fk:l:"))
async def cb_level(callback: CallbackQuery) -> None:
    level = callback.data.rsplit(":", 1)[1]
    if level not in LEVELS:
        await callback.answer(STALE, show_alert=True)
        return
    before = remember(callback.from_user.id, "other")
    if not before["tariff"]:                # первый вопрос не пройден
        await callback.answer()
        await show(callback, *screen_intro())
        return
    # между чтением и записью нет await — двойное нажатие не даст двух сообщений админу
    set_level(callback.from_user.id, level)
    row = get(callback.from_user.id)
    await callback.answer()
    await show(callback, *screen_done(row))
    if before["status"] != "active":
        await notify_admin(callback.from_user, row, again=before["status"] == "cancelled")


@router.callback_query(F.data == "fk:edit")
async def cb_edit(callback: CallbackQuery) -> None:
    remember(callback.from_user.id, "other")
    await callback.answer()
    await show(callback, *screen_intro())


@router.callback_query(F.data == "fk:cancel")
async def cb_cancel(callback: CallbackQuery) -> None:
    cancel(callback.from_user.id)
    await callback.answer()
    await show(callback, CANCELLED, _markup(("Записаться снова", "fk:edit"), ("📢 Канал", CHANNEL_URL)))


# ───────────── админ ─────────────

async def notify_admin(user, row: dict, again: bool) -> None:
    try:
        await bot.send_message(ADMIN_ID, (
            f"🎯 <b>Новая заявка на «Фокус»</b>{' (снова, после отмены)' if again else ''}\n{who.label(user, user.id)}\n"
            f"Формат: {TARIFFS[row['tariff']]}\nУровень: {LEVELS[row['level']]}\n"
            f"Откуда: {SOURCES.get(row['source'], row['source'])}"))
    except Exception:  # noqa: BLE001 — заявка уже сохранена, ученику ошибку не показываем
        logging.exception("Фокус: не удалось сообщить админу о заявке %s", row["user_id"])


@router.message(Command("fokus_list"))
async def cmd_list(message: Message) -> None:
    if message.from_user.id != ADMIN_ID:
        return
    rows = _rows("ORDER BY created_at DESC")
    active = [r for r in rows if r["status"] == "active"]

    def block(title: str, field: str, names: dict) -> str:
        return f"\n\n<b>{title}</b>" + "".join(
            f"\n{name}: {sum(r[field] == key for r in active)}" for key, name in names.items())

    text = (f"🎯 <b>Заявки на «Фокус»: {len(active)}</b>\n"
            f"Не дошли до конца: {sum(r['status'] == 'new' for r in rows)} · отменили: {sum(r['status'] == 'cancelled' for r in rows)}"
            + block("Формат", "tariff", TARIFFS) + block("Уровень", "level", LEVELS))
    text += "\n\n<b>Откуда</b> (заявок из открывших)" + "".join(
        f"\n{name}: {sum(r['source'] == key for r in active)} из {n}"
        for key, name in SOURCES.items() if (n := sum(r["source"] == key for r in rows)))
    if active:
        names = await who.labels(bot, [r["user_id"] for r in active[:20]])
        text += "\n\n<b>Последние 20</b>" + "".join(
            f"\n{_d(r['created_at'])[:5]} · {names[r['user_id']]} · {TARIFFS.get(r['tariff'], '—').split(',')[0]} · {LEVELS.get(r['level'], '—')}"
            for r in active[:20])
    await message.answer(text)


def signups_csv() -> bytes:
    """Все заявки одной таблицей — в том же виде, что admin.users_csv (CSV с «;» и BOM для Excel)."""
    status = {"new": "не дошёл до конца", "active": "активна", "cancelled": "отменена"}
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["id", "формат", "уровень", "откуда", "статус", "открыл (МСК)", "изменил (МСК)", "последняя рассылка (МСК)"])
    for r in _rows("ORDER BY created_at"):
        w.writerow([r["user_id"], TARIFFS.get(r["tariff"], ""),
                    LEVELS.get(r["level"], ""), SOURCES.get(r["source"], r["source"]), status.get(r["status"], r["status"]),
                    _d(r["created_at"]), _d(r["updated_at"]), _d(r["notified_at"])])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


@router.message(Command("fokus_csv"))
async def cmd_csv(message: Message) -> None:
    if message.from_user.id != ADMIN_ID:
        return
    name = f"fokus_{datetime.utcnow() + timedelta(hours=3):%Y%m%d_%H%M}.csv"
    await message.answer_document(BufferedInputFile(signups_csv(), filename=name), caption="Заявки на «Фокус»")


# ───────────── рассылка ─────────────

sending: asyncio.Task | None = None     # идущая рассылка (одновременно — одна)


def recipients(message_id: int) -> list[int]:
    """Активные заявки, которым это сообщение ещё не доставлено."""
    return [r["user_id"] for r in _rows(
        "WHERE status = 'active' AND user_id NOT IN (SELECT user_id FROM fokus_deliveries WHERE message_id = ?) "
        "ORDER BY created_at", (message_id,))]


def mark_delivered(message_id: int, user_id: int) -> None:
    now = _now()
    conn = core.connect()
    conn.execute("INSERT OR IGNORE INTO fokus_deliveries (message_id, user_id, sent_at) VALUES (?, ?, ?)", (message_id, user_id, now))
    conn.execute("UPDATE fokus_signups SET notified_at = ? WHERE user_id = ?", (now, user_id))
    conn.commit()
    conn.close()


@router.message(Command("fokus_send"))
async def cmd_send(message: Message) -> None:
    if message.from_user.id != ADMIN_ID or message.chat.id != ADMIN_ID:
        return
    source = message.reply_to_message
    if not source:
        await message.answer("Напиши сюда сообщение для рассылки, а потом ответь на него командой /fokus_send.")
        return
    todo = recipients(source.message_id)
    done = sum(r["status"] == "active" for r in _rows()) - len(todo)
    if not todo:
        await message.answer("Отправлять некому: " + ("все с активной записью это сообщение уже получили." if done else "активных заявок пока нет."))
        return
    await message.answer("👁 <b>Предпросмотр</b> — так увидят ученики:")
    try:
        await bot.copy_message(ADMIN_ID, ADMIN_ID, source.message_id)
    except TelegramBadRequest as e:
        await message.answer(f"Это сообщение нельзя скопировать: {html.escape(str(e))}")
        return
    await message.answer(
        f"Получателей: <b>{len(todo)}</b>" + (f" (ещё {done} уже получили — им не повторю)" if done else "")
        + ("\n⚠️ Это альбом: уйдёт только одно вложение." if getattr(source, "media_group_id", None) else ""),
        reply_markup=_markup(("Отправить", f"fk:send:{source.message_id}"), ("Отмена", f"fk:nosend:{source.message_id}")))


@router.callback_query(F.data.startswith("fk:nosend:"))
async def cb_nosend(callback: CallbackQuery) -> None:
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    await callback.answer()
    await show(callback, "Рассылка отменена, никому не отправлено.", None)


@router.callback_query(F.data.startswith("fk:send:"))
async def cb_send(callback: CallbackQuery) -> None:
    global sending
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    if sending and not sending.done():
        await callback.answer("Рассылка уже идёт — дождись отчёта.", show_alert=True)
        return
    message_id = int(callback.data.rsplit(":", 1)[1])
    todo = recipients(message_id)
    # задача создаётся до первого await: второе нажатие увидит её и не запустит вторую рассылку
    sending = asyncio.create_task(broadcast(message_id, todo))
    await callback.answer()
    await show(callback, f"⏳ Отправляю, получателей: {len(todo)}. Отчёт пришлю сюда.", None)


async def broadcast(message_id: int, todo: list[int]) -> None:
    """Рассылка в фоне: бот тем временем отвечает как обычно."""
    count = {"ok": 0, "blocked": 0, "failed": 0, "left": 0}
    try:
        for user_id in todo:
            row = get(user_id)
            if not row or row["status"] != "active":     # отменил запись, пока шла рассылка
                count["left"] += 1
                continue
            count[await deliver(message_id, user_id)] += 1
            await asyncio.sleep(SEND_PAUSE)
        head = "✅ <b>Рассылка закончена</b>"
    except Exception:  # noqa: BLE001
        logging.exception("Фокус: рассылка прервалась")
        head = "⚠️ <b>Рассылка прервалась из-за ошибки</b> — повтори /fokus_send: кому дошло, второй раз не уйдёт"
    text = f"{head}\nДоставлено: {count['ok']} из {len(todo)}\nЗаблокировали бота: {count['blocked']}\nНе отправилось: {count['failed']}"
    if count["left"]:
        text += f"\nОтменили запись по ходу: {count['left']}"
    try:
        await bot.send_message(ADMIN_ID, text)
    except Exception:  # noqa: BLE001
        logging.exception("Фокус: отчёт о рассылке не отправился: %s", count)


async def deliver(message_id: int, user_id: int) -> str:
    for _ in range(SEND_RETRIES):
        try:
            await bot.copy_message(user_id, ADMIN_ID, message_id)
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            continue
        except TelegramForbiddenError:
            return "blocked"
        except Exception:  # noqa: BLE001 — один сбой не останавливает остальных
            logging.exception("Фокус: не отправилось пользователю %s", user_id)
            return "failed"
        mark_delivered(message_id, user_id)
        return "ok"
    return "failed"


# ───────────── приглашение на курс всем, кто пользуется ботом (разово, 2 января 2027) ─────────────
# Бот отправляет его сам при запуске. Кому уже дошло, помнит fokus_deliveries: перезапуск никому не пришлёт второй раз.

NEWS_ID = -1                            # номер рассылки в fokus_deliveries (у обычных там id сообщения, он больше нуля)
NEWS_BEFORE = "2027-01-02T12:00"        # только тем, кто пришёл в бота раньше (UTC): новые видят курс в приветствии
NEWS_HOURS = range(10, 21)              # по Москве; в другое время ждём
NEWS = (
    "🎯 <b>Курс «Фокус» стартует 12 января</b>\n\n"
    "Осталось {left}, предзапись открыта.\n\n"
    "Это курс для тех, кто готовится к ЕГЭ по физике сам. Первый месяц, механика:\n"
    "• 12 занятий: теория, разборы, домашка\n"
    "• 214 прототипов из банка ФИПИ и прошлых ЕГЭ\n"
    "• подробные решения и пробник\n\n"
    "Предзапись бесплатная и ни к чему не обязывает.\n\n"
    "📱 И ещё новость: скоро выйдет приложение. Пробники на время, карточки формул и симуляции прямо в Telegram."
)


def news_recipients() -> list[int]:
    """Все, кроме админа, уже записавшихся, отменивших запись и тех, кому отправляли."""
    conn = core.connect()
    rows = conn.execute(
        "SELECT user_id FROM users WHERE first_seen < ? AND user_id != ? "
        "AND user_id NOT IN (SELECT user_id FROM fokus_signups WHERE status IN ('active', 'cancelled')) "
        "AND user_id NOT IN (SELECT user_id FROM fokus_deliveries WHERE message_id = ?) ORDER BY last_seen DESC",
        (NEWS_BEFORE, ADMIN_ID, NEWS_ID)).fetchall()
    conn.close()
    return [r[0] for r in rows]


async def send_news() -> None:
    todo = news_recipients()
    if not todo or started():
        return
    while (datetime.utcnow() + timedelta(hours=3)).hour not in NEWS_HOURS:
        await asyncio.sleep(600)
    days = (START_DATE - (datetime.utcnow() + timedelta(hours=3)).date()).days
    text = NEWS.format(left=f"{days} {core._days_word(days)}")
    markup = _markup(("🎯 Записаться на «Фокус»", "fk:news"))
    count = {"ok": 0, "blocked": 0, "failed": 0}
    try:
        # первым — админу: если сообщение с ошибкой, дальше оно не пойдёт
        photo = (await bot.send_photo(ADMIN_ID, FSInputFile(IMAGE), caption=text, reply_markup=markup)).photo[-1].file_id
        for user_id in todo:
            row = get(user_id)
            if row and row["status"] in ("active", "cancelled"):      # ответил на вопросы, пока шла рассылка
                continue
            result = await _send_news_to(user_id, photo, text, markup)
            count[result] += 1
            if result != "failed":
                mark_delivered(NEWS_ID, user_id)
                core.mark_reminder_sent(user_id)        # ежедневное напоминание в тот же день не придёт
            await asyncio.sleep(SEND_PAUSE)
        head = "✅ <b>Приглашение на «Фокус» разослано</b>"
    except Exception:  # noqa: BLE001
        logging.exception("Фокус: приглашение прервалось")
        head = "⚠️ <b>Рассылка приглашения прервалась</b>"
    logging.warning("Фокус: приглашение, получателей %s, итог %s", len(todo), count)
    try:
        await bot.send_message(ADMIN_ID, f"{head}\nДоставлено: {count['ok']} из {len(todo)}\n"
                                         f"Заблокировали бота: {count['blocked']}\nНе отправилось: {count['failed']}")
    except Exception:  # noqa: BLE001
        logging.exception("Фокус: отчёт о приглашении не отправился")


async def _send_news_to(user_id: int, photo: str, text: str, markup) -> str:
    for _ in range(SEND_RETRIES):
        try:
            await bot.send_photo(user_id, photo, caption=text, reply_markup=markup)
            return "ok"
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
        except TelegramForbiddenError:
            return "blocked"
        except Exception:  # noqa: BLE001 — один сбой не останавливает остальных
            logging.exception("Фокус: приглашение не отправилось пользователю %s", user_id)
            return "failed"
    return "failed"
