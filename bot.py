import asyncio
import html
import json
import logging
import os
import random
import re
import secrets
import sqlite3
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    KeyboardButton,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from formula_render import render_formula
from questions import LEGACY_SECTION_TITLES, QUESTION_INDEX, TRACKS
from questions.video_links import VIDEO_LINKS

# Токен читается из переменной окружения BOT_TOKEN (так задаётся на хостинге).
# Для удобного локального запуска, если переменной окружения нет, берётся
# значение из local_config.py — этот файл не попадает в git (см. .gitignore).
try:
    from local_config import BOT_TOKEN as _LOCAL_BOT_TOKEN
except ImportError:
    _LOCAL_BOT_TOKEN = None

BOT_TOKEN = os.environ.get("BOT_TOKEN") or _LOCAL_BOT_TOKEN
if not BOT_TOKEN:
    raise RuntimeError(
        "Не найден токен бота. Задайте переменную окружения BOT_TOKEN "
        "или создайте local_config.py с BOT_TOKEN = \"...\"."
    )

DB_PATH = "stats.db"
OPTION_LETTERS = ["А", "Б", "В", "Г", "Д", "Е"]
CHANNEL_URL = "https://t.me/nicholas_physics"
ADMIN_ID = 881618387

DONATE_BUTTON = "⭐ Поддержать бота"
DONATE_AMOUNTS = [10, 25, 50, 100, 250, 500]  # варианты суммы в Telegram Stars

QUIZ_BUTTON = "🧮 Квиз"
STATS_BUTTON = "📊 Статистика"
MISTAKES_BUTTON = "🔁 Работа над ошибками"
MAIN_KEYBOARD = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=QUIZ_BUTTON), KeyboardButton(text=STATS_BUTTON)],
        [KeyboardButton(text=MISTAKES_BUTTON), KeyboardButton(text=DONATE_BUTTON)],
    ],
    resize_keyboard=True,
)
# Telegram держит у пользователя ту нижнюю клавиатуру, которую бот прислал последней.
# При изменении MAIN_KEYBOARD увеличьте версию — старым пользователям клавиатура
# обновится сама при следующем сообщении (см. KeyboardRefreshMiddleware).
KEYBOARD_VERSION = 2

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


@dp.message.outer_middleware()
async def refresh_main_keyboard(handler, message: Message, data: dict):
    """Если у пользователя старая нижняя клавиатура (без новых кнопок) — присылаем новую."""
    user = message.from_user
    if user and not (message.text or "").startswith("/start") and keyboard_outdated(user.id):
        try:
            await message.answer(
                "🔄 Меню обновлено — внизу появилась кнопка «🔁 Работа над ошибками».",
                reply_markup=MAIN_KEYBOARD,
            )
        except Exception:
            logging.exception("Не удалось обновить клавиатуру пользователю %s", user.id)
    return await handler(message, data)

# user_id -> {"track": str, "section": str, "answers": {question_index: chosen_option_index},
#             "order": [shuffled question indices],
#             "sid": метка сессии — пишется в callback кнопок вопросов}
# «Работа над ошибками» — сессия с track = MISTAKES_TRACK и списком id вопросов "qids".
user_sessions: dict[int, dict] = {}

MISTAKES_TRACK = "mistakes"
MISTAKES_TITLE = "🔁 Работа над ошибками"
MISTAKES_LIMIT = 40  # за один заход — не больше стольких вопросов (самые свежие ошибки)

MENU_CHANGED_TEXT = "Меню обновилось — открой его заново: «🧮 Квиз»"
NO_SESSION_TEXT = "Начните тест заново: нажмите «Квиз»"


def save_session(user_id: int) -> None:
    """Сессия дублируется в БД, чтобы начатый тест переживал перезапуск бота (деплой)."""
    s = user_sessions[user_id]
    data = {**s, "answers": {str(k): v for k, v in s["answers"].items()}}
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR REPLACE INTO quiz_sessions (user_id, data, updated_at) VALUES (?, ?, ?)",
        (user_id, json.dumps(data, ensure_ascii=False), datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_session(user_id: int) -> dict | None:
    """Сессия из памяти, а после перезапуска — из БД. Если раздел за это время
    исчез или из него убрали вопросы, старую сессию не восстанавливаем."""
    if user_id in user_sessions:
        return user_sessions[user_id]
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT data FROM quiz_sessions WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    if not row:
        return None
    try:
        s = json.loads(row[0])
        s["answers"] = {int(k): int(v) for k, v in s["answers"].items()}
        questions = get_session_section(s)["questions"]
        n = len(questions)
        if not s["order"] or any(not 0 <= i < n for i in s["order"]) or any(
            i not in s["order"] or not 0 <= c < len(questions[i]["options"])
            for i, c in s["answers"].items()
        ):
            return None
    except (KeyError, TypeError, ValueError):
        return None
    user_sessions[user_id] = s
    return s


def get_section(track_key: str, section_key: str) -> dict:
    return TRACKS[track_key]["sections"][section_key]


def get_session_section(session: dict) -> dict:
    if session["track"] == MISTAKES_TRACK:
        # KeyError, если вопрос из списка ошибок с тех пор удалили/переписали.
        return {"title": MISTAKES_TITLE, "questions": [QUESTION_INDEX[qid][2] for qid in session["qids"]]}
    return get_section(session["track"], session["section"])


def db_section_key(track_key: str, section_key: str) -> str:
    return f"{track_key}:{section_key}"


def answer_section_key(session: dict, q: dict) -> str:
    """Раздел, в который записать ответ. В «Работе над ошибками» — родной раздел
    вопроса, чтобы статистика по номерам оставалась правильной."""
    if session["track"] == MISTAKES_TRACK and q.get("id") in QUESTION_INDEX:
        track_key, section_key, _ = QUESTION_INDEX[q["id"]]
        return db_section_key(track_key, section_key)
    return db_section_key(session["track"], session["section"])


def question_origin(q: dict) -> str:
    """«🎓 ЕГЭ · №9 …» — откуда вопрос (показываем в работе над ошибками)."""
    if q.get("id") not in QUESTION_INDEX:
        return ""
    track_key, section_key, _ = QUESTION_INDEX[q["id"]]
    track = TRACKS[track_key]
    return f"{track['title']} · {track['sections'][section_key]['title']}"


def section_title(db_key: str) -> str:
    """Резолвит человекочитаемое название раздела по ключу из БД. Новые записи
    хранятся как "track:section" (например "ege:mechanics"); записи, сделанные
    до появления уровней ЕГЭ/ОГЭ, хранят просто "section" — такие считаем ЕГЭ."""
    if ":" in db_key:
        track_key, section_key = db_key.split(":", 1)
        track = TRACKS.get(track_key)
        section = track["sections"].get(section_key) if track else None
        if track and section:
            return f"{track['title']} · {section['title']}"
    # Разделы до перехода на номера заданий (ege:mechanics и т.п.) и совсем старые
    # записи без префикса — названия из LEGACY_SECTION_TITLES.
    return LEGACY_SECTION_TITLES.get(db_key, db_key)


# ───────────── задачи из роликов (кодовые слова, questions/video_links.py) ─────────────

VIDEO_EXTRA = 2          # сколько ещё задач того же номера добавить к задаче из ролика
VIDEO_FUZZY_MIN = 5      # для слов от стольких букв прощается одна опечатка


def normalize_word(text: str) -> str:
    """«  „Трубка“ » → «трубка»: регистр, ё/е, пробелы, кавычки и знаки препинания не важны."""
    return re.sub(r"[^0-9a-zа-я]", "", (text or "").lower().replace("ё", "е"))


def within_one_edit(a: str, b: str) -> bool:
    """Расстояние Левенштейна между a и b не больше 1."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:]      # замена
    return a[i:] == b[i + 1:]              # вставка / удаление


def _edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def resolve_video_links() -> dict[str, tuple[str, str, int]]:
    """code -> (трек, раздел, индекс вопроса). Ссылка, которая не находит ровно один
    вопрос, пропускается с понятной ошибкой в логе (бот при этом работает)."""
    resolved = {}
    for code, link in VIDEO_LINKS.items():
        section = TRACKS.get(link["track"], {}).get("sections", {}).get(link["section"])
        if not section:
            logging.error("video_links: «%s» — нет раздела %s:%s", code, link["track"], link["section"])
            continue
        prefix = " ".join(link["text_prefix"].rstrip("…. ").split())
        found = [i for i, q in enumerate(section["questions"]) if " ".join(q["text"].split()).startswith(prefix)]
        if len(found) != 1:
            logging.error("video_links: «%s» — по началу «%s» в %s:%s найдено вопросов: %d (нужен ровно 1)",
                          code, prefix, link["track"], link["section"], len(found))
            continue
        resolved[code] = (link["track"], link["section"], found[0])
    # Слова разных роликов не должны путаться даже с опечаткой.
    words = [(normalize_word(w), code) for code, link in VIDEO_LINKS.items() for w in link["keywords"]]
    for k, (w1, c1) in enumerate(words):
        for w2, c2 in words[k + 1:]:
            if c1 != c2 and (w1 == w2 or (min(len(w1), len(w2)) >= VIDEO_FUZZY_MIN and _edit_distance(w1, w2) <= 2)):
                logging.error("video_links: слова «%s» (%s) и «%s» (%s) слишком похожи", w1, c1, w2, c2)
    return resolved


VIDEO_INDEX = resolve_video_links()


def match_video_word(text: str) -> str | None:
    """Код ролика по присланному слову: сначала точное совпадение, затем одна опечатка
    (только для слов от VIDEO_FUZZY_MIN букв)."""
    word = normalize_word(text)
    if not word:
        return None
    candidates = [(normalize_word(w), code) for code, link in VIDEO_LINKS.items()
                  if code in VIDEO_INDEX for w in link["keywords"]]
    for w, code in candidates:
        if word == w:
            return code
    fuzzy = {code for w, code in candidates
             if len(w) >= VIDEO_FUZZY_MIN and len(word) >= VIDEO_FUZZY_MIN - 1 and within_one_edit(word, w)}
    return fuzzy.pop() if len(fuzzy) == 1 else None


def record_video_hit(user_id: int, code: str, source: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO video_link_hits (user_id, code, source, ts) VALUES (?, ?, ?, ?)",
                 (user_id, code, source, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def record_video_answer(user_id: int, code: str, correct: bool) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO video_link_answers (user_id, code, correct, ts) VALUES (?, ?, ?, ?)",
                 (user_id, code, int(correct), datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_video_stats() -> dict[str, dict]:
    conn = sqlite3.connect(DB_PATH)
    stats = {code: {"word": 0, "deeplink": 0, "people": 0, "answered": 0, "correct": 0} for code in VIDEO_LINKS}
    for code, source, n in conn.execute("SELECT code, source, COUNT(*) FROM video_link_hits GROUP BY code, source"):
        stats.setdefault(code, {"word": 0, "deeplink": 0, "people": 0, "answered": 0, "correct": 0})[source] = n
    for code, n in conn.execute("SELECT code, COUNT(DISTINCT user_id) FROM video_link_hits GROUP BY code"):
        stats[code]["people"] = n
    for code, n, ok in conn.execute("SELECT code, COUNT(*), SUM(correct) FROM video_link_answers GROUP BY code"):
        if code in stats:
            stats[code]["answered"], stats[code]["correct"] = n, ok or 0
    conn.close()
    return stats


def all_tasks_button(session: dict) -> InlineKeyboardButton:
    """«📚 Все задачи №26» — обычный раздел номера, из которого задача из ролика."""
    title = get_section(session["track"], session["section"])["title"]
    return InlineKeyboardButton(text=f"📚 Все задачи {title.split()[0]}",
                                callback_data=f"section:{session['track']}:{session['section']}")


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            section TEXT NOT NULL,
            correct INTEGER NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT,
            first_seen TEXT NOT NULL,
            last_seen TEXT NOT NULL,
            current_streak INTEGER NOT NULL DEFAULT 0,
            longest_streak INTEGER NOT NULL DEFAULT 0,
            last_activity_date TEXT,
            last_reminder_sent TEXT
        )
        """
    )
    existing_columns = [row[1] for row in conn.execute("PRAGMA table_info(answers)")]
    if "created_at" not in existing_columns:
        conn.execute("ALTER TABLE answers ADD COLUMN created_at TEXT")
    if "question_id" not in existing_columns:
        # id вопроса (см. questions.QUESTION_INDEX); у старых ответов — NULL.
        conn.execute("ALTER TABLE answers ADD COLUMN question_id TEXT")
    conn.execute("CREATE INDEX IF NOT EXISTS answers_user ON answers (user_id, id)")
    existing_user_columns = [row[1] for row in conn.execute("PRAGMA table_info(users)")]
    if "current_streak" not in existing_user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN current_streak INTEGER NOT NULL DEFAULT 0")
    if "longest_streak" not in existing_user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN longest_streak INTEGER NOT NULL DEFAULT 0")
    if "last_activity_date" not in existing_user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN last_activity_date TEXT")
    if "last_reminder_sent" not in existing_user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN last_reminder_sent TEXT")
    if "keyboard_version" not in existing_user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN keyboard_version INTEGER NOT NULL DEFAULT 0")
    # Текущий тест пользователя (порядок вопросов и ответы) — переживает перезапуск.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quiz_sessions (
            user_id INTEGER PRIMARY KEY,
            data TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    # Донаты звёздами. charge_id нужен для возврата (refundStarPayment).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            full_name TEXT,
            stars INTEGER NOT NULL,
            charge_id TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL,
            refunded INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    # Входы по кодовым словам из роликов: source = "word" (слово в чате) или "deeplink" (/start <code>).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS video_link_hits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            source TEXT NOT NULL,
            ts TEXT NOT NULL
        )
        """
    )
    # Ответы на саму задачу из ролика (первую в такой сессии).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS video_link_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            correct INTEGER NOT NULL,
            ts TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def record_donation(user_id: int, full_name: str, stars: int, charge_id: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR IGNORE INTO donations (user_id, full_name, stars, charge_id, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, full_name, stars, charge_id, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def mark_donation_refunded(charge_id: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE donations SET refunded = 1 WHERE charge_id = ?", (charge_id,))
    conn.commit()
    conn.close()


def get_donation_stats() -> dict:
    conn = sqlite3.connect(DB_PATH)
    count, stars = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(stars), 0) FROM donations WHERE refunded = 0"
    ).fetchone()
    last = conn.execute(
        "SELECT full_name, stars, created_at FROM donations WHERE refunded = 0 ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return {"count": count, "stars": stars, "last": last}


def keyboard_outdated(user_id: int) -> bool:
    """True, если у пользователя старая нижняя клавиатура; сразу помечает её обновлённой."""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT keyboard_version FROM users WHERE user_id = ?", (user_id,)).fetchone()
    outdated = row is not None and row[0] < KEYBOARD_VERSION
    if outdated:
        conn.execute("UPDATE users SET keyboard_version = ? WHERE user_id = ?", (KEYBOARD_VERSION, user_id))
        conn.commit()
    conn.close()
    return outdated


def mark_keyboard_sent(user_id: int) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE users SET keyboard_version = ? WHERE user_id = ?", (KEYBOARD_VERSION, user_id))
    conn.commit()
    conn.close()


def touch_user(user_id: int, full_name: str) -> None:
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        INSERT INTO users (user_id, full_name, first_seen, last_seen) VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET last_seen = excluded.last_seen, full_name = excluded.full_name
        """,
        (user_id, full_name, now, now),
    )
    conn.commit()
    conn.close()


def _days_word(n: int) -> str:
    if 11 <= n % 100 <= 14:
        return "дней"
    last = n % 10
    if last == 1:
        return "день"
    if 2 <= last <= 4:
        return "дня"
    return "дней"


def update_streak(user_id: int) -> int:
    """Обновляет серию пользователя при ответе на вопрос и возвращает текущую
    длину серии. Серия растёт, если пользователь отвечал вчера, сохраняется,
    если уже отвечал сегодня, и сбрасывается до 1 при любом другом раскладе."""
    today = datetime.utcnow().date()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT current_streak, longest_streak, last_activity_date FROM users WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    current_streak, longest_streak, last_date_str = row if row else (0, 0, None)
    current_streak = current_streak or 0
    longest_streak = longest_streak or 0
    last_date = datetime.strptime(last_date_str, "%Y-%m-%d").date() if last_date_str else None

    if last_date == today:
        pass
    elif last_date == today - timedelta(days=1):
        current_streak += 1
    else:
        current_streak = 1
    longest_streak = max(longest_streak, current_streak)

    conn.execute(
        "UPDATE users SET current_streak = ?, longest_streak = ?, last_activity_date = ? WHERE user_id = ?",
        (current_streak, longest_streak, today.isoformat(), user_id),
    )
    conn.commit()
    conn.close()
    return current_streak


def get_streak(user_id: int) -> dict:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT current_streak, longest_streak, last_activity_date FROM users WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    conn.close()
    if not row:
        return {"current": 0, "longest": 0}
    current, longest, last_date_str = row
    current = current or 0
    longest = longest or 0
    if last_date_str:
        last_date = datetime.strptime(last_date_str, "%Y-%m-%d").date()
        if last_date < datetime.utcnow().date() - timedelta(days=1):
            current = 0  # серия прервалась, но ещё не сброшена в БД до следующего ответа
    return {"current": current, "longest": longest}


INACTIVITY_THRESHOLD_DAYS = 3
INACTIVITY_REPEAT_DAYS = 7

MOTIVATIONAL_MESSAGES = [
    "Привет! 👋 Соскучились по формулам? Загляни на пару вопросов — займёт 5 минут, а прогресс не остановится.",
    "🎯 Экзамен не ждёт, а вот пара вопросов по физике точно не займёт много времени. Возвращайся, когда будет момент!",
    "🔥 Даже 3 вопроса в день — это уже привычка, которая сработает на экзамене. Не теряй темп!",
    "📚 Физика не забывается сама — но и не выучивается без повторения. Загляни в квиз, когда будет минутка.",
    "💪 Маленькие шаги каждый день дают большой результат на ЕГЭ. Формулы ждут!",
    "⏰ Давно не заходил — как насчёт освежить пару тем прямо сейчас?",
    "🚀 Каждый решённый вопрос — на шаг ближе к высокому баллу. Не откладывай надолго!",
]


def get_inactive_users() -> list[int]:
    """Пользователи, которые не заходили INACTIVITY_THRESHOLD_DAYS дней и которым
    не отправляли напоминание последние INACTIVITY_REPEAT_DAYS дней (чтобы не
    надоедать тем, кто уже давно ушёл и не отвечает)."""
    now = datetime.utcnow()
    inactive_before = (now - timedelta(days=INACTIVITY_THRESHOLD_DAYS)).isoformat()
    repeat_before = (now - timedelta(days=INACTIVITY_REPEAT_DAYS)).isoformat()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        """
        SELECT user_id FROM users
        WHERE last_seen < ?
        AND (last_reminder_sent IS NULL OR last_reminder_sent < ?)
        """,
        (inactive_before, repeat_before),
    ).fetchall()
    conn.close()
    return [row[0] for row in rows]


def mark_reminder_sent(user_id: int) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "UPDATE users SET last_reminder_sent = ? WHERE user_id = ?",
        (datetime.utcnow().isoformat(), user_id),
    )
    conn.commit()
    conn.close()


def get_streak_reminder_users() -> list[tuple[int, int]]:
    """Пользователи, у которых серия жива, но сегодня они ещё не отвечали —
    им и напоминаем не терять серию."""
    yesterday = (datetime.utcnow().date() - timedelta(days=1)).isoformat()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT user_id, current_streak FROM users WHERE last_activity_date = ?",
        (yesterday,),
    ).fetchall()
    conn.close()
    return rows


def record_answer(user_id: int, section: str, correct: bool, question_id: str | None = None) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO answers (user_id, section, correct, created_at, question_id) VALUES (?, ?, ?, ?, ?)",
        (user_id, section, int(correct), datetime.utcnow().isoformat(), question_id),
    )
    conn.commit()
    conn.close()


def get_mistakes(user_id: int) -> list[str]:
    """id вопросов, на которые последний ответ пользователя был неверным
    (самые свежие ошибки первыми). Вопрос уходит из списка, как только на него
    ответили верно — в любом разделе."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT question_id, correct FROM answers WHERE user_id = ? AND question_id IS NOT NULL ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    latest: dict[str, int] = {}
    for qid, correct in rows:
        latest.setdefault(qid, correct)
    return [qid for qid, correct in latest.items() if not correct and qid in QUESTION_INDEX]


def get_admin_stats() -> dict:
    now = datetime.utcnow()
    today_start = now.strftime("%Y-%m-%d")
    week_ago = (now - timedelta(days=7)).isoformat()

    conn = sqlite3.connect(DB_PATH)
    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    new_today = conn.execute("SELECT COUNT(*) FROM users WHERE first_seen >= ?", (today_start,)).fetchone()[0]
    new_week = conn.execute("SELECT COUNT(*) FROM users WHERE first_seen >= ?", (week_ago,)).fetchone()[0]
    active_today = conn.execute("SELECT COUNT(*) FROM users WHERE last_seen >= ?", (today_start,)).fetchone()[0]
    active_week = conn.execute("SELECT COUNT(*) FROM users WHERE last_seen >= ?", (week_ago,)).fetchone()[0]
    total_answers = conn.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
    answers_today = conn.execute(
        "SELECT COUNT(*) FROM answers WHERE created_at >= ?", (today_start,)
    ).fetchone()[0]
    top_sections = conn.execute(
        "SELECT section, COUNT(*) c FROM answers GROUP BY section ORDER BY c DESC LIMIT 5"
    ).fetchall()
    conn.close()

    return {
        "total_users": total_users,
        "new_today": new_today,
        "new_week": new_week,
        "active_today": active_today,
        "active_week": active_week,
        "total_answers": total_answers,
        "answers_today": answers_today,
        "top_sections": top_sections,
    }


def get_stats(user_id: int) -> dict:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(correct), 0) FROM answers WHERE user_id = ?",
        (user_id,),
    )
    total, correct = cur.fetchone()
    conn.close()
    return {"total": total, "correct": correct}


def get_section_stats(user_id: int) -> dict[str, dict]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "SELECT section, COUNT(*), COALESCE(SUM(correct), 0) FROM answers WHERE user_id = ? GROUP BY section",
        (user_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return {section: {"total": total, "correct": correct} for section, total, correct in rows}


def progress_bar(done: int, total: int, length: int = 10) -> str:
    if total <= 0:
        return "⬜" * length
    filled = max(0, min(length, round(done / total * length)))
    return "🟩" * filled + "⬜" * (length - filled)


def result_tier(percentage: int) -> str:
    if percentage == 100:
        return "🏆 Идеально! Формулы знаешь на отлично."
    if percentage >= 80:
        return "🥇 Отличный результат!"
    if percentage >= 60:
        return "🥈 Хорошо, но есть куда расти."
    if percentage >= 40:
        return "🥉 Неплохо, но стоит повторить теорию."
    return "📚 Стоит подтянуть формулы — попробуй ещё раз."


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    touch_user(message.from_user.id, message.from_user.full_name)
    # Ссылка из ролика: t.me/<бот>?start=<code> → сразу задача из ролика.
    parts = (message.text or "").split(maxsplit=1)
    code = parts[1].strip().lower() if len(parts) > 1 else ""
    if code in VIDEO_INDEX:
        await start_video_session(message, code, "deeplink")
        return
    await message.answer(
        "⚡️ <b>Physics Bot</b>\n"
        "Тренажёр формул по физике\n\n"
        "Проверь, как хорошо ты знаешь формулы: выбирай раздел, отвечай на вопросы "
        "и сразу получай разбор с правильной формулой.\n\n"
        "Пользуйся кнопками внизу 👇",
        reply_markup=MAIN_KEYBOARD,
    )
    mark_keyboard_sent(message.from_user.id)

    channel_builder = InlineKeyboardBuilder()
    channel_builder.button(text="📢 Перейти в канал", url=CHANNEL_URL)
    await message.answer(
        "Кстати — если готовишься к ЕГЭ по физике, загляни на канал "
        "<b>@nicholas_physics</b>: разборы задач, формулы, лайфхаки и мотивация, "
        "чтобы не сдуться на финишной прямой 💪",
        reply_markup=channel_builder.as_markup(),
    )


TRACKS_TEXT = "🎯 <b>Выберите уровень подготовки:</b>"


def tracks_markup(user_id: int):
    builder = InlineKeyboardBuilder()
    for key, track in TRACKS.items():
        builder.button(text=track["title"], callback_data=f"track:{key}")
    mistakes_left = len(get_mistakes(user_id))
    if mistakes_left:
        builder.button(text=f"{MISTAKES_BUTTON} · {mistakes_left}", callback_data="mistakes")
    builder.adjust(1)
    return builder.as_markup()


async def show_menu(callback: CallbackQuery, text: str, markup) -> None:
    """Навигация по меню квиза меняет одно и то же сообщение, а не шлёт новые.
    Если отредактировать нельзя (старое сообщение, картинка) — отправляем новое."""
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except TelegramBadRequest:
        await callback.message.answer(text, reply_markup=markup)


@dp.message(Command("quiz"))
@dp.message(F.text == QUIZ_BUTTON)
async def cmd_quiz(message: Message) -> None:
    touch_user(message.from_user.id, message.from_user.full_name)
    await message.answer(TRACKS_TEXT, reply_markup=tracks_markup(message.from_user.id))


@dp.callback_query(F.data == "tracks")
async def back_to_tracks(callback: CallbackQuery) -> None:
    await callback.answer()
    await show_menu(callback, TRACKS_TEXT, tracks_markup(callback.from_user.id))


@dp.callback_query(F.data.startswith("track:"))
async def choose_track(callback: CallbackQuery) -> None:
    track_key = callback.data.split(":", 1)[1]
    track = TRACKS.get(track_key)
    if not track:
        await callback.answer(MENU_CHANGED_TEXT, show_alert=True)
        return
    sections = track["sections"]
    await callback.answer()

    if not sections:
        await callback.message.answer(
            f"🚧 Раздел «{track['title']}» пока в разработке — вопросы скоро здесь появятся.\n"
            f"А пока загляни в 🎓 ЕГЭ — там уже много вопросов по всем темам!"
        )
        return

    builder = InlineKeyboardBuilder()
    menu = track.get("menu")
    if menu:
        # ЕГЭ/ОГЭ: сначала группы (Часть 1, Часть 2, Теория), потом марафон и формулы.
        for group in menu:
            count = sum(
                len(s["questions"]) for s in sections.values() if s.get("group") == group["key"]
            )
            builder.button(
                text=f"{group['title']} · {count}", callback_data=f"group:{track_key}:{group['key']}"
            )
        top_level = {k: s for k, s in sections.items() if "group" not in s}
    else:
        top_level = sections
    for key, section in top_level.items():
        count = len(section["questions"])
        builder.button(
            text=f"{section['title']} · {count} вопросов",
            callback_data=f"section:{track_key}:{key}",
        )
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="tracks"))
    await show_menu(callback, f"📚 <b>{track['title']} · выберите раздел:</b>", builder.as_markup())


@dp.callback_query(F.data.startswith("group:"))
async def choose_group(callback: CallbackQuery) -> None:
    _, track_key, group_key = (callback.data.split(":", 2) + ["", ""])[:3]
    track = TRACKS.get(track_key)
    group = next((g for g in (track or {}).get("menu") or [] if g["key"] == group_key), None)
    if not group:
        await callback.answer(MENU_CHANGED_TEXT, show_alert=True)
        return
    await callback.answer()

    group_sections = [(k, s) for k, s in track["sections"].items() if s.get("group") == group_key]
    builder = InlineKeyboardBuilder()

    if group_key == "theory":
        # Темы теории — по одной в строке, названия короткие и целиком помещаются.
        for key, section in group_sections:
            builder.button(
                text=f"{section['title']} · {len(section['questions'])}",
                callback_data=f"section:{track_key}:{key}",
            )
        builder.adjust(1)
        text = f"📚 <b>{track['title']} · {group['title']}</b>\n\nВыберите тему:"
    else:
        # Номера заданий: полные названия — списком в тексте, кнопки — компактная
        # сетка из одних номеров (в кнопке помещается ~10 символов, названия обрезались).
        lines = []
        for key, section in group_sections:
            count = len(section["questions"])
            if count:
                lines.append(f"{section['title']} — <b>{count}</b>")
                builder.button(text=section["button"], callback_data=f"section:{track_key}:{key}")
            else:
                lines.append(f"<i>{section['title']} — скоро</i>")
                builder.button(text=f"{section['button']} ⏳", callback_data="soon")
        builder.adjust(4 if len(group_sections) > 8 else 3)
        text = (
            f"📚 <b>{track['title']} · {group['title']}</b>\n\n"
            + "\n".join(lines)
            + "\n\n👇 Выберите номер задания (⏳ — задачи скоро появятся):"
        )
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"track:{track_key}"))
    await show_menu(callback, text, builder.as_markup())


@dp.callback_query(F.data == "soon")
async def soon_section(callback: CallbackQuery) -> None:
    await callback.answer("🚧 Задачи по этому номеру скоро появятся!", show_alert=True)


@dp.callback_query(F.data.startswith("section:"))
async def choose_section(callback: CallbackQuery) -> None:
    _, track_key, section_key = (callback.data.split(":", 2) + ["", ""])[:3]
    section = TRACKS.get(track_key, {}).get("sections", {}).get(section_key)
    if not section or not section["questions"]:
        # Кнопка из старого сообщения: после перехода на номера заданий таких разделов нет.
        await callback.answer(MENU_CHANGED_TEXT, show_alert=True)
        return
    order = list(range(len(section["questions"])))
    random.shuffle(order)
    user_sessions[callback.from_user.id] = {
        "track": track_key,
        "section": section_key,
        "answers": {},
        "order": order,
        "sid": secrets.token_hex(3),
    }
    save_session(callback.from_user.id)
    await callback.answer()
    await show_map(callback.from_user.id, callback.message)


async def start_video_session(message: Message, code: str, source: str) -> None:
    """Сессия «задача из ролика + VIDEO_EXTRA задач того же номера»; первой — задача из ролика."""
    user_id = message.from_user.id
    touch_user(user_id, message.from_user.full_name)
    record_video_hit(user_id, code, source)
    track_key, section_key, video_index = VIDEO_INDEX[code]
    questions = get_section(track_key, section_key)["questions"]
    others = [i for i in range(len(questions)) if i != video_index]
    order = [video_index] + random.sample(others, min(VIDEO_EXTRA, len(others)))
    user_sessions[user_id] = {
        "track": track_key,
        "section": section_key,
        "answers": {},
        "order": order,
        "sid": secrets.token_hex(3),
        "video": code,
    }
    save_session(user_id)
    text = (f"🎬 <b>Задача из ролика: {html.escape(VIDEO_LINKS[code]['title'])}</b>\n\n"
            f"Реши её, а потом ещё {len(order) - 1} задачи того же номера — кнопка ▶️.")
    if source == "deeplink":
        # Новый пользователь пришёл по ссылке — сразу даём нижнюю клавиатуру.
        await message.answer(text, reply_markup=MAIN_KEYBOARD)
        mark_keyboard_sent(user_id)
    else:
        await message.answer(text)
    await show_question(user_id, message, video_index)


async def show_map(user_id: int, message: Message) -> None:
    session = get_session(user_id)
    section = get_session_section(session)
    questions = section["questions"]
    answers = session["answers"]
    order = session["order"]

    builder = InlineKeyboardBuilder()
    for position, i in enumerate(order):
        if i in answers:
            is_correct = answers[i] == questions[i]["correct"]
            label = f"{'✅' if is_correct else '❌'}{position + 1}"
        else:
            label = str(position + 1)
        builder.button(text=label, callback_data=f"q:{session['sid']}:{i}")
    builder.adjust(5)
    builder.row(InlineKeyboardButton(text="🏁 Завершить и посмотреть итог", callback_data="finish"))

    correct = sum(1 for i, c in answers.items() if c == questions[i]["correct"])
    text = (
        f"<b>{section['title']}</b>\n"
        f"Отвечено: {len(answers)}/{len(order)} · Правильно: {correct}\n\n"
        + (
            "📋 Сначала самые свежие ошибки. Ответишь верно — вопрос уйдёт из списка:"
            if session["track"] == MISTAKES_TRACK
            else "📋 Выберите вопрос (порядок перемешан):"
        )
    )
    await message.answer(text, reply_markup=builder.as_markup())


def nav_buttons(index: int, session: dict) -> list[InlineKeyboardButton]:
    order = session["order"]
    sid = session["sid"]
    position = order.index(index)
    buttons = []
    if position > 0:
        buttons.append(InlineKeyboardButton(text="◀️", callback_data=f"q:{sid}:{order[position - 1]}"))
    buttons.append(InlineKeyboardButton(text="📋 Список", callback_data="map"))
    if position < len(order) - 1:
        buttons.append(InlineKeyboardButton(text="▶️", callback_data=f"q:{sid}:{order[position + 1]}"))
    return buttons


STALE_BUTTON_TEXT = "Это кнопка из прошлого теста. Открой вопрос из текущего списка: «📋 Список»"


def parse_session_callback(callback: CallbackQuery) -> tuple[dict, list[int]] | None:
    """Разбирает callback вида "q:<sid>:<i>" / "ans:<sid>:<i>:<c>". Кнопки содержат
    метку сессии, чтобы нажатие в старом сообщении (из другого раздела или прошлого
    прохода) не открывало и не засчитывало чужой вопрос текущего теста."""
    session = get_session(callback.from_user.id)
    parts = callback.data.split(":")[1:]
    if not session or len(parts) < 2 or parts[0] != session["sid"]:
        return None
    try:
        return session, [int(p) for p in parts[1:]]
    except ValueError:
        return None


CAPTION_LIMIT = 1024
# Сколько символов кнопки «А) вариант» видно на телефоне без обрезки «…».
BUTTON_FIT = 30


def options_fit_buttons(options: list[str]) -> bool:
    return all(len(option) + 3 <= BUTTON_FIT for option in options)


def visible_length(html_text: str) -> int:
    """Длина текста так, как её считает Telegram: без тегов, с раскрытыми &lt; и
    в единицах UTF-16 (эмодзи вроде 💡 занимают 2)."""
    plain = html.unescape(re.sub(r"<[^<>]+>", "", html_text))
    return len(plain.encode("utf-16-le")) // 2


async def send_question_message(message: Message, q: dict, text: str, markup) -> None:
    image_path = q.get("image")
    if image_path and visible_length(text) <= CAPTION_LIMIT:
        await message.answer_photo(photo=FSInputFile(image_path), caption=text, reply_markup=markup)
    elif image_path:
        await message.answer_photo(photo=FSInputFile(image_path))
        await message.answer(text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)


async def show_question(user_id: int, message: Message, index: int) -> None:
    session = get_session(user_id)
    section = get_session_section(session)
    questions = section["questions"]
    order = session["order"]
    total = len(order)
    position = order.index(index)
    q = questions[index]
    answers = session["answers"]

    header = f"<b>{section['title']}</b> · Вопрос {position + 1}/{total}"
    if session["track"] == MISTAKES_TRACK:
        header += f"\n📍 <i>{question_origin(q)}</i>"
    header += f"\n\n❓ {q['text']}"

    if index in answers:
        chosen = answers[index]
        is_correct = chosen == q["correct"]
        if is_correct:
            result_line = "✅ <b>Отвечено верно</b>"
        else:
            result_line = (
                f"❌ <b>Отвечено неверно.</b> Ваш ответ: "
                f"{OPTION_LETTERS[chosen]}) {html.escape(q['options'][chosen])}\n"
                f"Правильный ответ: <b>{OPTION_LETTERS[q['correct']]}) {html.escape(q['options'][q['correct']])}</b>"
            )
        text = f"{header}\n\n{result_line}\n\n💡 {q['explanation']}"
        source = q.get("source")
        if source:
            text += f"\n\n📚 <i>Источник: {source}</i>"
        builder = InlineKeyboardBuilder()
        if q.get("solution") or q.get("solution_images"):
            # Задачи 2 части: подробное решение длинное — показываем по кнопке,
            # чтобы не заваливать чат (см. send_full_solution).
            builder.row(InlineKeyboardButton(
                text="📖 Полное решение", callback_data=f"sol:{session['sid']}:{index}"))
        if session.get("video") and index == order[0]:
            builder.row(all_tasks_button(session))
        builder.row(*nav_buttons(index, session))
        markup = builder.as_markup()

        # После ответа могут прийти ещё картинки: формула и решение (например, фото
        # собранной установки в ОГЭ №17). Кнопки навигации вешаем на последнее
        # сообщение, чтобы они не уезжали вверх над картинками.
        extras = []
        formula_latex = q.get("formula")
        if formula_latex:
            extras.append((render_formula(formula_latex), "📐 <b>Формула</b>"))
        solution_image = q.get("solution_image")
        if solution_image:
            extras.append((solution_image, "✏️ <b>Решение</b>"))

        await send_question_message(message, q, text, None if extras else markup)
        for k, (path, caption) in enumerate(extras):
            await message.answer_photo(
                photo=FSInputFile(path),
                caption=caption,
                reply_markup=markup if k == len(extras) - 1 else None,
            )
    else:
        builder = InlineKeyboardBuilder()
        if options_fit_buttons(q["options"]):
            for i, option in enumerate(q["options"]):
                builder.button(text=f"{OPTION_LETTERS[i]}) {option}",
                               callback_data=f"ans:{session['sid']}:{index}:{i}")
            builder.adjust(1)
        else:
            # На телефоне длинный вариант обрезается в кнопке «…». Тогда варианты
            # пишем в тексте вопроса, а кнопки — одни буквы в один ряд.
            header += "\n\n" + "\n".join(
                f"<b>{OPTION_LETTERS[i]})</b> {html.escape(option)}" for i, option in enumerate(q["options"]))
            for i in range(len(q["options"])):
                builder.button(text=OPTION_LETTERS[i], callback_data=f"ans:{session['sid']}:{index}:{i}")
            builder.adjust(len(q["options"]))
        builder.row(*nav_buttons(index, session))
        await send_question_message(message, q, header, builder.as_markup())


@dp.callback_query(F.data.startswith("q:"))
async def goto_question(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    if not get_session(user_id):
        await callback.answer(NO_SESSION_TEXT, show_alert=True)
        return
    parsed = parse_session_callback(callback)
    if not parsed or len(parsed[1]) != 1:
        await callback.answer(STALE_BUTTON_TEXT, show_alert=True)
        return
    _, (index,) = parsed
    await callback.answer()
    await show_question(user_id, callback.message, index)


MESSAGE_LIMIT = 4096


def split_message(text: str, limit: int = MESSAGE_LIMIT - 96) -> list[str]:
    """Режет длинный HTML-текст на куски по абзацам (пустая строка), не разрывая
    абзац — а значит, и теги внутри него (<pre>-таблицы пишем одним абзацем)."""
    chunks, current = [], ""
    for para in text.split("\n\n"):
        candidate = f"{current}\n\n{para}" if current else para
        if current and visible_length(candidate) > limit:
            chunks.append(current)
            current = para
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


async def send_full_solution(message: Message, q: dict, markup) -> None:
    """Подробное решение: текст (при необходимости в несколько сообщений), затем
    картинки из решения. Навигация — на последнем сообщении."""
    parts = []
    if q.get("solution"):
        chunks = split_message("📖 <b>Решение</b>\n\n" + q["solution"])
        parts += [("text", c) for c in chunks]
    images = q.get("solution_images") or []
    parts += [("photo", p) for p in images]
    for k, (kind, value) in enumerate(parts):
        last = markup if k == len(parts) - 1 else None
        if kind == "text":
            await message.answer(value, reply_markup=last)
        else:
            caption = "✏️ Рисунок к решению" + (f" ({images.index(value) + 1}/{len(images)})" if len(images) > 1 else "")
            await message.answer_photo(photo=FSInputFile(value), caption=caption, reply_markup=last)


@dp.callback_query(F.data.startswith("sol:"))
async def show_full_solution(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    session = get_session(user_id)
    if not session:
        await callback.answer(NO_SESSION_TEXT, show_alert=True)
        return
    parsed = parse_session_callback(callback)
    if not parsed or len(parsed[1]) != 1:
        await callback.answer(STALE_BUTTON_TEXT, show_alert=True)
        return
    _, (index,) = parsed
    if index not in session["answers"]:
        await callback.answer("Сначала выбери ответ — решение откроется после него", show_alert=True)
        return
    await callback.answer()
    builder = InlineKeyboardBuilder()
    builder.row(*nav_buttons(index, session))
    await send_full_solution(callback.message, get_session_section(session)["questions"][index], builder.as_markup())


@dp.callback_query(F.data == "map")
async def goto_map(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    if not get_session(user_id):
        await callback.answer(NO_SESSION_TEXT, show_alert=True)
        return
    await callback.answer()
    await show_map(user_id, callback.message)


@dp.callback_query(F.data.startswith("ans:"))
async def check_answer(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    session = get_session(user_id)
    if not session:
        await callback.answer(NO_SESSION_TEXT, show_alert=True)
        return

    parsed = parse_session_callback(callback)
    if not parsed or len(parsed[1]) != 2:
        await callback.answer(STALE_BUTTON_TEXT, show_alert=True)
        return
    _, (index, choice) = parsed

    if index in session["answers"]:
        await callback.answer("Вы уже отвечали на этот вопрос")
        return

    q = get_session_section(session)["questions"][index]
    is_correct = choice == q["correct"]
    session["answers"][index] = choice
    save_session(user_id)
    record_answer(user_id, answer_section_key(session, q), is_correct, q.get("id"))
    if session.get("video") and index == session["order"][0]:
        record_video_answer(user_id, session["video"], is_correct)
    touch_user(user_id, callback.from_user.full_name)
    update_streak(user_id)

    await callback.answer("Верно! ✅" if is_correct else "Неверно ❌")
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await show_question(user_id, callback.message, index)


@dp.callback_query(F.data == "finish")
async def finish_quiz(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    session = get_session(user_id)
    if not session:
        await callback.answer(NO_SESSION_TEXT, show_alert=True)
        return
    await callback.answer()

    section = get_session_section(session)
    questions = section["questions"]
    total = len(session["order"])
    answers = session["answers"]
    score = sum(1 for i, c in answers.items() if c == questions[i]["correct"])
    percentage = round(score / total * 100) if total else 0

    note = ""
    if len(answers) < total:
        note = f"\n\n⚠️ Отвечено на {len(answers)} из {total} вопросов."

    builder = InlineKeyboardBuilder()
    builder.button(text="📋 К списку вопросов", callback_data="map")
    if session.get("video"):
        builder.row(all_tasks_button(session))
    mistakes_left = len(get_mistakes(user_id))
    if mistakes_left:
        builder.row(InlineKeyboardButton(text=f"{MISTAKES_BUTTON} · {mistakes_left}", callback_data="mistakes"))
    builder.row(InlineKeyboardButton(text="📢 Канал с разборами и мотивацией", url=CHANNEL_URL))
    builder.row(InlineKeyboardButton(text=DONATE_BUTTON, callback_data="donate"))

    if session["track"] == MISTAKES_TRACK:
        title = "🏁 <b>Итог работы над ошибками</b>"
        tail = (
            f"Исправлено: <b>{score}</b>. Осталось ошибок к разбору: <b>{mistakes_left}</b>."
            if mistakes_left else "🎉 Все ошибки разобраны!"
        )
    else:
        title = f"🏁 <b>Итог по разделу «{section['title']}»</b>"
        tail = "Выбери другой раздел — кнопка 🧮 Квиз"

    await callback.message.answer(
        f"{title}\n\n"
        f"{progress_bar(score, total)}\n"
        f"Результат: <b>{score}/{total}</b> ({percentage}%){note}\n\n"
        f"{result_tier(percentage)}\n\n"
        f"{tail}\n"
        f"А чтобы не терять мотивацию между тренировками — подпишись на @nicholas_physics 👇",
        reply_markup=builder.as_markup(),
    )


async def start_mistakes(user_id: int, message: Message) -> None:
    qids = get_mistakes(user_id)[:MISTAKES_LIMIT]
    if not qids:
        await message.answer(
            "🔁 <b>Работа над ошибками</b>\n\n"
            "Ошибок к разбору нет 🎉\n\n"
            "Сюда попадают вопросы, на которые ты ответил неверно. "
            "Ответишь на такой вопрос верно — он уйдёт из списка.\n\n"
            "Жми 🧮 Квиз и тренируйся!"
        )
        return
    user_sessions[user_id] = {
        "track": MISTAKES_TRACK,
        "section": "all",
        "qids": qids,
        "answers": {},
        "order": list(range(len(qids))),
        "sid": secrets.token_hex(3),
    }
    save_session(user_id)
    await show_map(user_id, message)


@dp.message(Command("mistakes"))
@dp.message(F.text == MISTAKES_BUTTON)
async def cmd_mistakes(message: Message) -> None:
    touch_user(message.from_user.id, message.from_user.full_name)
    await start_mistakes(message.from_user.id, message)


@dp.callback_query(F.data == "mistakes")
async def mistakes_callback(callback: CallbackQuery) -> None:
    await callback.answer()
    await start_mistakes(callback.from_user.id, callback.message)


@dp.message(Command("stats"))
@dp.message(F.text == STATS_BUTTON)
async def cmd_stats(message: Message) -> None:
    stats = get_stats(message.from_user.id)
    if stats["total"] == 0:
        await message.answer(
            "У тебя пока нет статистики.\n\nНачни тест командой /quiz — и здесь появятся цифры."
        )
        return

    accuracy = round(stats["correct"] / stats["total"] * 100)
    section_stats = get_section_stats(message.from_user.id)
    streak = get_streak(message.from_user.id)
    streak_line = f"🔥 Серия: <b>{streak['current']} {_days_word(streak['current'])}</b> подряд"
    if streak["longest"] > streak["current"]:
        streak_line += f" (рекорд: {streak['longest']})"

    # Показываем только разделы, где есть ответы: номеров заданий стало много,
    # список «нет данных» по каждому был бы бесполезно длинным. Старые разделы
    # (до перехода на номера) тоже попадают сюда со своими названиями.
    lines = []
    for db_key, s in sorted(section_stats.items(), key=lambda kv: section_title(kv[0])):
        if s["total"] > 0:
            pct = round(s["correct"] / s["total"] * 100)
            lines.append(f"{section_title(db_key)}: <b>{s['correct']}/{s['total']}</b> ({pct}%)")
    # Абзацы по 20 строк: если разделов много и текст не влезает в одно
    # сообщение (4096), split_message разрежет его по этим границам.
    breakdown = "\n\n".join("\n".join(lines[i:i + 20]) for i in range(0, len(lines), 20))
    mistakes_left = len(get_mistakes(message.from_user.id))
    stats_markup = InlineKeyboardBuilder()
    if mistakes_left:
        stats_markup.button(text=f"{MISTAKES_BUTTON} · {mistakes_left}", callback_data="mistakes")
    stats_markup.button(text=DONATE_BUTTON, callback_data="donate")
    stats_markup.adjust(1)

    text = (
        "📊 <b>Твоя статистика</b>\n\n"
        f"{progress_bar(stats['correct'], stats['total'])}\n"
        f"Отвечено вопросов: <b>{stats['total']}</b>\n"
        f"Правильно: <b>{stats['correct']}</b>\n"
        f"Точность: <b>{accuracy}%</b>\n"
        f"{streak_line}\n"
        f"🔁 Ошибок к разбору: <b>{mistakes_left}</b>\n\n"
        f"{result_tier(accuracy)}\n\n"
        f"📚 <b>По разделам:</b>\n{breakdown}"
    )
    chunks = split_message(text)
    for i, chunk in enumerate(chunks):
        await message.answer(chunk, reply_markup=stats_markup.as_markup() if i == len(chunks) - 1 else None)


# ───────────── Поддержка бота звёздами (Telegram Stars) ─────────────
# Валюта XTR, provider_token не нужен. Telegram требует у платных ботов /paysupport и /terms.

DONATE_TEXT = (
    "⭐ <b>Поддержать бота</b>\n\n"
    "Сервер и пополнение базы задач стоят денег и времени. "
    "Если бот помогает готовиться — можно поддержать его звёздами Telegram. "
    "Поддержка добровольная: сейчас все задачи открыты для всех.\n\n"
    "Выбери сумму 👇"
)


def donate_markup():
    builder = InlineKeyboardBuilder()
    for amount in DONATE_AMOUNTS:
        builder.button(text=f"⭐ {amount}", callback_data=f"donate:{amount}")
    builder.adjust(3)
    return builder.as_markup()


@dp.message(Command("donate"))
@dp.message(F.text == DONATE_BUTTON)
async def cmd_donate(message: Message) -> None:
    await message.answer(DONATE_TEXT, reply_markup=donate_markup())


@dp.callback_query(F.data == "donate")
async def choose_donation(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(DONATE_TEXT, reply_markup=donate_markup())


@dp.callback_query(F.data.startswith("donate:"))
async def send_donation_invoice(callback: CallbackQuery) -> None:
    raw_amount = callback.data.split(":", 1)[1]
    amount = int(raw_amount) if raw_amount.isdigit() else 0
    if amount not in DONATE_AMOUNTS:
        await callback.answer()
        return
    await callback.answer()
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Поддержка Physics Bot",
        description=f"Добровольная поддержка бота: {amount} ⭐. Спасибо, что помогаешь проекту!",
        payload=f"donate:{amount}",
        currency="XTR",
        prices=[LabeledPrice(label="Поддержка бота", amount=amount)],
    )


@dp.pre_checkout_query()
async def process_pre_checkout(query: PreCheckoutQuery) -> None:
    # Подтверждаем только наши счета на поддержку; Telegram ждёт ответ не дольше 10 секунд.
    ok = query.currency == "XTR" and query.invoice_payload.startswith("donate:")
    await query.answer(ok=ok, error_message=None if ok else "Платёж не распознан, попробуй ещё раз.")


@dp.message(F.successful_payment)
async def process_successful_payment(message: Message) -> None:
    payment = message.successful_payment
    record_donation(
        message.from_user.id,
        message.from_user.full_name,
        payment.total_amount,
        payment.telegram_payment_charge_id,
    )
    await message.answer(
        f"💛 Спасибо за поддержку — {payment.total_amount} ⭐!\n"
        "Это правда помогает держать бота на плаву и добавлять новые задачи. Удачной подготовки!",
        reply_markup=MAIN_KEYBOARD,
    )
    try:
        await bot.send_message(
            ADMIN_ID,
            f"⭐ Донат: <b>{payment.total_amount}</b> от {html.escape(message.from_user.full_name)} "
            f"(id {message.from_user.id})\ncharge_id: <code>{payment.telegram_payment_charge_id}</code>",
        )
    except Exception:
        logging.exception("Не удалось уведомить админа о донате")


@dp.message(Command("paysupport"))
async def cmd_paysupport(message: Message) -> None:
    await message.answer(
        "💬 <b>Вопросы по оплате</b>\n\n"
        "Если с поддержкой звёздами что-то пошло не так или ты хочешь вернуть платёж — "
        "напиши автору бота через канал @nicholas_physics, указав дату и сумму. "
        "Ответим и при необходимости вернём звёзды."
    )


@dp.message(Command("terms"))
async def cmd_terms(message: Message) -> None:
    await message.answer(
        "📄 <b>Условия</b>\n\n"
        "Physics Bot — тренажёр по физике для подготовки к ОГЭ и ЕГЭ. "
        "Кнопка «Поддержать бота» — добровольный платёж в поддержку проекта; "
        "сам по себе он не открывает дополнительного доступа. "
        "Состав бесплатных и платных возможностей может меняться — об изменениях сообщаем заранее. "
        "Возврат платежа возможен по запросу через /paysupport."
    )


@dp.message(Command("refund"))
async def cmd_refund(message: Message) -> None:
    """Только для админа: /refund <user_id> <charge_id> — вернуть звёзды."""
    if message.from_user.id != ADMIN_ID:
        return
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit():
        await message.answer("Формат: /refund &lt;user_id&gt; &lt;charge_id&gt; (оба есть в уведомлении о донате)")
        return
    user_id, charge_id = int(parts[1]), parts[2]
    try:
        await bot.refund_star_payment(user_id=user_id, telegram_payment_charge_id=charge_id)
    except TelegramBadRequest as e:
        await message.answer(f"Не получилось вернуть: {e.message}")
        return
    mark_donation_refunded(charge_id)
    await message.answer("✅ Звёзды возвращены.")


@dp.message(Command("admin"))
async def cmd_admin(message: Message) -> None:
    if message.from_user.id != ADMIN_ID:
        return

    stats = get_admin_stats()
    donations = get_donation_stats()
    if stats["top_sections"]:
        top_lines = [
            f"{section_title(key)}: <b>{count}</b>" for key, count in stats["top_sections"]
        ]
        top_text = "\n".join(top_lines)
    else:
        top_text = "пока нет данных"

    await message.answer(
        "🛠 <b>Админ-статистика</b>\n\n"
        f"👥 Всего пользователей: <b>{stats['total_users']}</b>\n"
        f"🆕 Новых сегодня: <b>{stats['new_today']}</b> · за неделю: <b>{stats['new_week']}</b>\n"
        f"🔥 Активных сегодня: <b>{stats['active_today']}</b> · за неделю: <b>{stats['active_week']}</b>\n\n"
        f"📝 Всего ответов: <b>{stats['total_answers']}</b>\n"
        f"📝 Ответов сегодня: <b>{stats['answers_today']}</b>\n\n"
        f"🏆 <b>Топ разделов по числу ответов:</b>\n{top_text}\n\n"
        f"⭐ <b>Поддержка:</b> {donations['count']} платежей, всего <b>{donations['stars']}</b> звёзд"
        + "".join(
            f"\n· {html.escape(name or '?')}: {stars} ⭐ ({created[:10]})"
            for name, stars, created in donations["last"]
        )
    )


@dp.message(Command("video_stats"))
async def cmd_video_stats(message: Message) -> None:
    if message.from_user.id != ADMIN_ID:
        return
    lines = []
    for code, st in get_video_stats().items():
        title = VIDEO_LINKS.get(code, {}).get("title", "?")
        broken = "" if code in VIDEO_INDEX else " ⚠️ ссылка не работает"
        lines.append(
            f"<b>{html.escape(code)}</b> · {html.escape(title)}{broken}\n"
            f"входы: {st['word'] + st['deeplink']} (слово {st['word']} / ссылка {st['deeplink']}) · "
            f"людей: {st['people']} · ответили: {st['answered']} · верно: {st['correct']}"
        )
    await message.answer("🎬 <b>Задачи из роликов</b>\n\n" + "\n\n".join(lines))


# Слово из ролика («трубка»). Регистрируется последним, чтобы не перехватывать
# команды и кнопки нижней клавиатуры. Незнакомый текст, как и раньше, без ответа.
@dp.message(F.text, ~F.text.startswith("/"))
async def video_word(message: Message) -> None:
    if normalize_word(message.text) == "зайка":      # пасхалка
        await message.answer("Зайка, я тебя люблю ❤️")
        return
    if normalize_word(message.text) in ("любишь", "любишьменя", "тылюбишь", "тылюбишьменя", "тыменялюбишь"):  # пасхалка
        await message.answer("Дааа, зааай, люблю ❤️")
        return
    code = match_video_word(message.text)
    if code:
        await start_video_session(message, code, "word")


async def daily_reminder_loop() -> None:
    """Раз в сутки в 16:00 UTC (19:00 МСК):
    1) напоминает пользователям с живой серией, которые ещё не отвечали сегодня, не терять её;
    2) ненавязчиво напоминает о боте тем, кто не заходил INACTIVITY_THRESHOLD_DAYS+ дней,
       не чаще раза в INACTIVITY_REPEAT_DAYS дней, случайным мотивационным сообщением."""
    while True:
        now = datetime.utcnow()
        target = now.replace(hour=16, minute=0, second=0, microsecond=0)
        if now >= target:
            target += timedelta(days=1)
        await asyncio.sleep((target - now).total_seconds())

        for user_id, streak in get_streak_reminder_users():
            try:
                await bot.send_message(
                    user_id,
                    f"🔥 Не теряй серию из {streak} {_days_word(streak)} подряд — "
                    f"реши хотя бы один вопрос сегодня, иначе она обнулится!\n\n"
                    f"Жми 🧮 Квиз 👇",
                    reply_markup=MAIN_KEYBOARD,
                )
            except Exception:
                logging.exception("Не удалось отправить напоминание пользователю %s", user_id)

        for user_id in get_inactive_users():
            try:
                await bot.send_message(
                    user_id,
                    random.choice(MOTIVATIONAL_MESSAGES),
                    reply_markup=MAIN_KEYBOARD,
                )
                mark_reminder_sent(user_id)
            except Exception:
                logging.exception("Не удалось отправить напоминание неактивному пользователю %s", user_id)


async def main() -> None:
    init_db()
    await bot.set_my_commands([
        BotCommand(command="quiz", description="🧮 Квиз"),
        BotCommand(command="stats", description="📊 Статистика"),
        BotCommand(command="mistakes", description="🔁 Работа над ошибками"),
        BotCommand(command="donate", description="⭐ Поддержать бота"),
        BotCommand(command="paysupport", description="Вопросы по оплате"),
        BotCommand(command="terms", description="Условия"),
    ])
    asyncio.create_task(daily_reminder_loop())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
