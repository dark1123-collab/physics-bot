"""Открытие мини-приложения ученикам: режим переключает админ командой /launch, без выкладки кода.

  Демо physics112.space/demo ведёт на ?start=demo: в режимах 1 и 2 — сразу в приложение, в режиме 0 — в список ожидания.

  0 закрыто — кнопка «Открыть» только у админа;
  1 первые ученики — у тех, кто пришёл по ссылке ?start=early (мест: EARLY_SEATS);
  2 открыто всем — кнопка меню и /app у каждого.
Сам режим ничего не рассылает."""
import html
import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    BotCommand, CallbackQuery, MenuButtonCommands, MenuButtonDefault, MenuButtonWebApp, Message, WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

import core
import legal

CLOSED, EARLY, OPEN = 0, 1, 2
NAMES = {CLOSED: "закрыто, только ты", EARLY: "первые ученики по ссылке", OPEN: "открыто всем"}
EARLY_CODE, EARLY_SEATS = "early", 30
DEMO_CODE = "demo"
APP_BUTTON = "📱 Открыть приложение"

# Тексты профиля бота: «О боте» (до 120 знаков) и экран перед кнопкой «Старт» (до 512)
ABOUT = "Физика ЕГЭ и ОГЭ: задачи с решениями, работа над ошибками, пробники. Канал @nicholas_physics"
WELCOME = (
    "Подготовка к ЕГЭ и ОГЭ по физике ⚡️\n\n"
    "• больше 1900 вопросов по номерам экзамена\n"
    "• разбор сразу после ответа\n"
    "• работа над ошибками: они вернутся, пока не решишь верно\n"
    "• серия дней и напоминания, чтобы не бросить\n"
    "{app}\nРешать задачи можно бесплатно. Нажми «Старт» и начни с первой 👇")
WELCOME_APP = "• приложение внутри Telegram: пробники на время, карточки формул, симуляции\n"

router = Router()
bot = None
ADMIN_ID = 0
WEBAPP_URL = ""
COMMANDS: list[BotCommand] = []


def setup(bot_, admin_id: int, url: str, commands: list[BotCommand]) -> Router:
    global bot, ADMIN_ID, WEBAPP_URL, COMMANDS
    bot, ADMIN_ID, WEBAPP_URL, COMMANDS = bot_, admin_id, url, commands
    return router


def mode() -> int:
    return core.get_flag(0, "launch_mode") or CLOSED


def early_users() -> list[int]:
    conn = core.connect()
    rows = conn.execute("SELECT user_id FROM app_flags WHERE name = 'early' AND value = 1").fetchall()
    conn.close()
    return [r[0] for r in rows]


def has_access(user_id: int) -> bool:
    m = mode()
    return user_id == ADMIN_ID or m == OPEN or (m == EARLY and core.get_flag(user_id, "early") == 1)


def app_markup(*extra: tuple[str, dict]):
    b = InlineKeyboardBuilder()
    b.button(text=APP_BUTTON, web_app=WebAppInfo(url=WEBAPP_URL))
    for text, kw in extra:
        b.button(text=text, **kw)
    b.adjust(1)
    return b.as_markup()


async def _menu(button, chat_id: int | None = None) -> None:
    try:
        await bot.set_chat_menu_button(chat_id=chat_id, menu_button=button)
    except Exception:  # noqa: BLE001
        logging.exception("Не удалось поставить кнопку меню (%s)", chat_id)


async def _profile(m: int) -> None:
    """Описание бота меняем, только если текст другой; прежний остаётся в журнале."""
    try:
        text = WELCOME.format(app=WELCOME_APP if m == OPEN else "")
        old = (await bot.get_my_description()).description
        if old != text:
            logging.info("описание бота было: %r", old)
            await bot.set_my_description(text)
        old = (await bot.get_my_short_description()).short_description
        if old != ABOUT:
            logging.info("«О боте» было: %r", old)
            await bot.set_my_short_description(ABOUT)
    except Exception as e:  # noqa: BLE001 — из-за описания бот не должен не запуститься
        logging.warning("Описание бота не обновилось: %s", e)


async def apply() -> None:
    """Привести кнопки и список команд к текущему режиму (при запуске бота и при переключении)."""
    m, app = mode(), MenuButtonWebApp(text="Открыть", web_app=WebAppInfo(url=WEBAPP_URL))
    await bot.set_my_commands(([BotCommand(command="app", description="📱 Приложение")] if m == OPEN else []) + COMMANDS)
    await _menu(app if m == OPEN else MenuButtonCommands())
    await _menu(app, ADMIN_ID)
    for uid in early_users():
        await _menu(app if m == EARLY else MenuButtonDefault(), uid)
    await _profile(m)


async def join_early(message: Message) -> bool:
    """Вход по ссылке ?start=early. False — ссылка сейчас не действует, показываем обычное приветствие."""
    uid = message.from_user.id
    if mode() != EARLY or has_access(uid):
        return False
    if len(early_users()) >= EARLY_SEATS:
        await message.answer("Места в первой группе закончились. Приложение скоро откроется для всех.")
        return False
    core.set_flag(uid, "early", 1)
    await _menu(MenuButtonWebApp(text="Открыть", web_app=WebAppInfo(url=WEBAPP_URL)), uid)
    await message.answer(
        "🚀 <b>Ты в первой группе</b>\n\n"
        "Приложение ещё никому не показывали, ты смотришь одним из первых. Порешай задачи, как обычно.\n\n"
        "Нашёл ошибку или что-то неудобно — нажми «Нашёл ошибку в задаче? Сообщи» под любой задачей. Это придёт прямо автору.",
        reply_markup=app_markup())
    return True


def waiting() -> list[int]:
    """Записались в список ожидания из демо и ещё не попали в приложение."""
    conn = core.connect()
    rows = conn.execute("SELECT user_id FROM app_flags WHERE name = 'wait' AND value = 1 AND user_id NOT IN "
                        "(SELECT user_id FROM app_flags WHERE name = 'early' AND value = 1)").fetchall()
    conn.close()
    return [r[0] for r in rows]


async def from_demo(message: Message) -> bool:
    """Вход из демо. True — ответили сами, обычное приветствие не нужно."""
    uid = message.from_user.id
    if has_access(uid):
        await message.answer("Приложение уже открыто для тебя 👇", reply_markup=app_markup())
        return True
    if mode() == EARLY and len(early_users()) < EARLY_SEATS:
        return await join_early(message)
    again = core.get_flag(uid, "wait") == 1
    core.set_flag(uid, "wait", 1)
    await message.answer(("Ты уже в списке ✅" if again else "✅ <b>Ты в списке</b>") + "\n\n"
                         "Приложение откроется в январе, напишу сюда. Не блокируй бота, иначе сообщение не дойдёт.\n\n"
                         "А пока можно решать задачи прямо здесь, кнопки внизу 👇")
    return True


# ───────────── админ: /launch ─────────────

async def _panel() -> tuple[str, object]:
    m, b = mode(), InlineKeyboardBuilder()
    for k, name in NAMES.items():
        b.button(text=("● " if k == m else "○ ") + name.capitalize(), callback_data=f"launch:ask:{k}")
    b.adjust(1)
    me = await bot.me()
    return (f"🚀 <b>Запуск приложения</b>\n\nСейчас: <b>{NAMES[m]}</b>\n"
            f"Первых учеников: {len(early_users())} из {EARLY_SEATS}\n"
            f"Ссылка для них: https://t.me/{me.username}?start={EARLY_CODE}\n"
            "(действует только в режиме «первые ученики»)\n\n"
            f"Демо: {WEBAPP_URL.rstrip('/')}/demo\n"
            f"Открыли: {core.get_flag(0, 'demo_open') or 0}, прошли до конца: {core.get_flag(0, 'demo_done') or 0}, "
            f"ждут запуска: {len(waiting())}\n\nПереключение меняет только кнопки, сообщений никому не отправляет.", b.as_markup())


@router.message(Command("launch"))
async def cmd_launch(message: Message) -> None:
    if message.from_user.id == ADMIN_ID:
        text, markup = await _panel()
        await message.answer(text, reply_markup=markup)


@router.callback_query(F.data.startswith("launch:"))
async def on_launch(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.from_user.id != ADMIN_ID:
        return
    _, action, value = callback.data.split(":")
    if action == "ask":
        b = InlineKeyboardBuilder()
        b.button(text="Да, переключить", callback_data=f"launch:set:{value}")
        b.button(text="Назад", callback_data="launch:show:0")
        await callback.message.edit_text(f"Переключить на «{NAMES[int(value)]}»?", reply_markup=b.as_markup())
        return
    if action == "set":
        core.set_flag(0, "launch_mode", int(value))
        await apply()
    text, markup = await _panel()
    await callback.message.edit_text(text, reply_markup=markup)


# ───────────── приложение, документы, обращения, удаление данных ─────────────

@router.message(Command("app"))
async def cmd_app(message: Message) -> None:
    if has_access(message.from_user.id):
        await message.answer("Задачи, пробники и карточки формул — в приложении 👇", reply_markup=app_markup())
    else:
        await message.answer("Приложение пока проверяем, скоро откроем для всех. А задачи уже есть здесь: /quiz")


@router.message(Command("terms"))
async def cmd_terms(message: Message) -> None:
    await message.answer(legal.telegram(legal.TERMS))


@router.message(Command("privacy"))
async def cmd_privacy(message: Message) -> None:
    await message.answer(legal.telegram(legal.PRIVACY))


@router.message(Command("paysupport"))
async def cmd_paysupport(message: Message) -> None:
    text = (message.text or "").partition(" ")[2].strip()
    if not text:
        await message.answer(
            "💬 <b>Вопросы по оплате</b>\n\n"
            "Напиши одним сообщением команду и свой вопрос, например:\n"
            "<code>/paysupport Оплатил Premium 5 января, 149 звёзд, доступ не открылся</code>\n\n"
            "Сообщение придёт автору, ответ — сюда же. Если что-то не так с платежом, вернём звёзды.")
        return
    u = message.from_user
    await bot.send_message(ADMIN_ID, f"💬 <b>Вопрос по оплате</b> от {html.escape(u.full_name)} (id <code>{u.id}</code>)\n\n"
                                     f"{html.escape(text[:3000])}\n\nОтветить: <code>/reply {u.id} текст</code>")
    await message.answer("Передал автору. Ответ придёт сюда.")


@router.message(Command("reply"))
async def cmd_reply(message: Message) -> None:
    """Только для админа: /reply <user_id> <текст>."""
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        await message.answer("Формат: /reply &lt;user_id&gt; &lt;текст&gt;")
        return
    try:
        await bot.send_message(int(parts[1]), f"💬 <b>Ответ автора</b>\n\n{html.escape(parts[2])}")
    except Exception as e:  # noqa: BLE001
        await message.answer(f"Не доставлено: {html.escape(str(e))}")
        return
    await message.answer("Отправлено.")


@router.message(Command("delete_me"))
async def cmd_delete_me(message: Message) -> None:
    b = InlineKeyboardBuilder()
    b.button(text="Удалить мои данные", callback_data="delme:yes")
    b.button(text="Оставить", callback_data="delme:no")
    b.adjust(1)
    await message.answer("⚠️ Сотру твой прогресс, пробники, карточки, профиль и запись на курс. Вернуть их будет нельзя.\n\n"
                         "Оплаченный Premium сохранится.", reply_markup=b.as_markup())


@router.callback_query(F.data.startswith("delme:"))
async def on_delete_me(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.data == "delme:yes":
        core.delete_user_data(callback.from_user.id)
        await callback.message.edit_text("Готово, данные удалены. Захочешь начать заново — /start")
    else:
        await callback.message.edit_text("Хорошо, ничего не удалил.")
