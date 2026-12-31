"""Общее ядро: работа с stats.db (пользователи, ответы, серия, ошибки, статистика, донаты, ролики).

Этим модулем пользуются и бот (bot.py), и сервер мини-приложения (webapp/server.py),
поэтому прогресс у них общий: всё хранится по Telegram ID.
"""
import sqlite3
from datetime import datetime, timedelta

from questions import QUESTION_INDEX
from questions.video_links import VIDEO_LINKS

DB_PATH = "stats.db"


_keeper: sqlite3.Connection | None = None


def connect() -> sqlite3.Connection:
    """База в режиме WAL (включает init_db): бот и приложение не ждут друг друга, запись — без сброса диска на каждый ответ.
    Копировать stats.db простым cp нельзя (часть данных в stats.db-wal) — только deploy/ops.py snapshot."""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA synchronous = NORMAL")
    return conn


def connect_durable() -> sqlite3.Connection:
    """Для платежей: запись доходит до диска сразу, даже если через мгновение пропадёт питание."""
    conn = connect()
    conn.execute("PRAGMA synchronous = FULL")
    return conn


def record_video_hit(user_id: int, code: str, source: str) -> None:
    conn = connect()
    conn.execute("INSERT INTO video_link_hits (user_id, code, source, ts) VALUES (?, ?, ?, ?)",
                 (user_id, code, source, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def record_video_answer(user_id: int, code: str, correct: bool) -> None:
    conn = connect()
    conn.execute("INSERT INTO video_link_answers (user_id, code, correct, ts) VALUES (?, ?, ?, ?)",
                 (user_id, code, int(correct), datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_video_stats() -> dict[str, dict]:
    conn = connect()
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


def init_db() -> None:
    global _keeper
    conn = connect()
    conn.execute("PRAGMA journal_mode = WAL")
    if _keeper:
        _keeper.close()
    # одно соединение открыто всё время: иначе при закрытии последнего SQLite каждый раз сбрасывает WAL на диск
    _keeper = connect()
    _keeper.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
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
    if "mode" not in existing_columns:
        # «exam» — ответ вписан в мини-приложении в режиме «как на экзамене» (для дневного лимита).
        conn.execute("ALTER TABLE answers ADD COLUMN mode TEXT")
    conn.execute("CREATE INDEX IF NOT EXISTS answers_user ON answers (user_id, id)")
    conn.execute("CREATE INDEX IF NOT EXISTS answers_question ON answers (question_id, created_at)")   # задача дня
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
    # Флаги мини-приложения (переключатель Premium у тестировщиков и т.п.).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS app_flags (
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            value INTEGER NOT NULL,
            PRIMARY KEY (user_id, name)
        )
        """
    )
    # Попытки пробника (мини-приложение): вопросы, ответы, самооценка второй части, итог.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS probnik_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            exam TEXT NOT NULL,
            variant_key TEXT,
            title TEXT NOT NULL,
            items TEXT NOT NULL,
            started_at TEXT NOT NULL,
            deadline TEXT NOT NULL,
            answers TEXT NOT NULL DEFAULT '{}',
            self_scores TEXT NOT NULL DEFAULT '{}',
            finished_at TEXT,
            primary_score INTEGER,
            max_score INTEGER
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS probnik_user ON probnik_attempts (user_id, id)")
    # Оплаты Premium звёздами: каждая (и каждое автопродление подписки) — строка со сроком until (UTC).
    # plan: month (подписка 30 дней), season (до 30 июня), trial (3 дня бесплатно, charge_id = trial:<uid>).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS premium_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plan TEXT NOT NULL,
            stars INTEGER NOT NULL,
            charge_id TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL,
            until TEXT NOT NULL,
            refunded INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS premium_user ON premium_payments (user_id)")
    # Приглашения: кто кого привёл (invitee — новый пользователь, пришедший по ссылке ref_<inviter>).
    # rewarded_at — когда друг решил REF_ACTIVE_ANSWERS задач и оба получили дни Premium.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS referrals (
            invitee INTEGER PRIMARY KEY,
            inviter INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            rewarded_at TEXT
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS referrals_inviter ON referrals (inviter)")
    # Карточки формул: ступень по Лейтнеру (0 — не помнит) и когда показать снова.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS card_progress (
            user_id INTEGER NOT NULL,
            card_id TEXT NOT NULL,
            box INTEGER NOT NULL,
            due TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, card_id)
        )
        """
    )
    # Предзапись на курс «Фокус» (fokus.py). status: new — открыл, но не ответил на оба вопроса; active; cancelled.
    # notified_at — когда человеку дошла последняя рассылка /fokus_send.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS fokus_signups (
            user_id INTEGER PRIMARY KEY,
            tariff TEXT,
            level TEXT,
            source TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            notified_at TEXT
        )
        """
    )
    # Кому какое сообщение рассылки уже дошло: повтор /fokus_send не пришлёт его второй раз.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS fokus_deliveries (
            message_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            sent_at TEXT NOT NULL,
            PRIMARY KEY (message_id, user_id)
        )
        """
    )
    forget_names(conn)
    conn.commit()
    conn.close()


def forget_names(conn: sqlite3.Connection) -> None:
    """Имена и ники не храним (legal.PRIVACY): в базах до 30.12.2026 и в восстановленных из копий стираем.
    secure_delete — чтобы прежний текст не остался в файле базы."""
    conn.execute("PRAGMA secure_delete = ON")
    for table in ("users", "donations", "fokus_signups"):
        have = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
        for column in have & {"full_name", "username"}:
            conn.execute(f"UPDATE {table} SET {column} = NULL WHERE {column} IS NOT NULL")


# ───────────── карточки формул

# через сколько дней показать карточку снова на ступени box (после «помню» ступень растёт)
CARD_INTERVALS = [0, 1, 3, 7, 21]
CARD_LEARNED_BOX = 3  # с этой ступени карточка считается выученной


def card_progress(user_id: int) -> dict[str, tuple[int, str]]:
    """card_id → (ступень, когда показать снова — ISO UTC)."""
    conn = connect()
    rows = conn.execute("SELECT card_id, box, due FROM card_progress WHERE user_id = ?", (user_id,)).fetchall()
    conn.close()
    return {cid: (box, due) for cid, box, due in rows}


def mark_card(user_id: int, card_id: str, known: bool) -> int:
    """«Помню» — ступень +1 и показ через CARD_INTERVALS дней; «не помню» — снова с нуля. Возвращает ступень."""
    box = card_progress(user_id).get(card_id, (0, ""))[0]
    box = min(box + 1, len(CARD_INTERVALS) - 1) if known else 0
    now = datetime.utcnow()
    due = now + timedelta(days=CARD_INTERVALS[box])
    conn = connect()
    conn.execute(
        "INSERT OR REPLACE INTO card_progress (user_id, card_id, box, due, updated_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, card_id, box, due.isoformat(), now.isoformat()),
    )
    conn.commit()
    conn.close()
    return box


# ───────────── Premium

PREMIUM_PLANS = {"month": 149, "season": 590}
SUBSCRIPTION_PERIOD = 30 * 24 * 3600  # Telegram принимает для подписок только 30 дней
TRIAL_DAYS = 3


def season_end(now: datetime | None = None) -> datetime:
    """Конец «сезона» — 30 июня 23:59 по Москве (UTC+3) ближайшего экзаменационного лета."""
    now = now or datetime.utcnow()
    end = datetime(now.year, 6, 30, 20, 59, 59)
    return end if now < end else datetime(now.year + 1, 6, 30, 20, 59, 59)


def premium_until(user_id: int) -> datetime | None:
    """До какого момента (UTC) у пользователя Premium; None — не было или уже кончился."""
    conn = connect()
    row = conn.execute(
        "SELECT MAX(until) FROM premium_payments WHERE user_id = ? AND refunded = 0", (user_id,)
    ).fetchone()
    conn.close()
    until = datetime.fromisoformat(row[0]) if row and row[0] else None
    return until if until and until > datetime.utcnow() else None


def paid_premium(user_id: int) -> bool:
    """Действует ли оплаченный Premium (месяц или сезон), а не только пробные или бонусные дни."""
    conn = connect()
    row = conn.execute(
        "SELECT 1 FROM premium_payments WHERE user_id = ? AND plan IN ('month', 'season') AND refunded = 0 "
        "AND until > ?", (user_id, datetime.utcnow().isoformat())).fetchone()
    conn.close()
    return row is not None


def trial_available(user_id: int) -> bool:
    """Пробные дни — один раз и только тем, кто ещё ни разу не оформлял Premium (бонус за приглашения не в счёт)."""
    conn = connect()
    n = conn.execute("SELECT COUNT(*) FROM premium_payments WHERE user_id = ? AND plan NOT IN ('referral', 'gift')",
                     (user_id,)).fetchone()[0]
    conn.close()
    return n == 0


def start_trial(user_id: int) -> datetime | None:
    if not trial_available(user_id):
        return None
    now = datetime.utcnow()
    until = now + timedelta(days=TRIAL_DAYS)
    conn = connect()
    conn.execute(
        "INSERT OR IGNORE INTO premium_payments (user_id, plan, stars, charge_id, created_at, until) "
        "VALUES (?, 'trial', 0, ?, ?, ?)",
        (user_id, f"trial:{user_id}", now.isoformat(), until.isoformat()),
    )
    conn.commit()
    conn.close()
    return until


def record_premium_payment(user_id: int, plan: str, stars: int, charge_id: str,
                           expires: datetime | None = None) -> datetime:
    """Записать оплату; срок: для подписки — дата из Telegram (иначе +30 дней), для сезона — 30 июня.
    Повтор того же charge_id ничего не меняет. Возвращает, до какого момента теперь Premium."""
    now = datetime.utcnow()
    if plan == "month":
        until = expires or now + timedelta(seconds=SUBSCRIPTION_PERIOD)
    else:
        until = season_end(now)
    conn = connect_durable()
    conn.execute(
        "INSERT OR IGNORE INTO premium_payments (user_id, plan, stars, charge_id, created_at, until) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, plan, stars, charge_id, now.isoformat(), until.isoformat()),
    )
    conn.commit()
    conn.close()
    return premium_until(user_id) or until


def premium_plan_of(charge_id: str) -> str | None:
    """План оплаты Premium по charge_id (None — это не оплата Premium)."""
    conn = connect()
    row = conn.execute("SELECT plan FROM premium_payments WHERE charge_id = ?", (charge_id,)).fetchone()
    conn.close()
    return row[0] if row else None


def mark_premium_refunded(charge_id: str) -> None:
    conn = connect_durable()
    conn.execute("UPDATE premium_payments SET refunded = 1 WHERE charge_id = ?", (charge_id,))
    conn.commit()
    conn.close()


def has_active_subscription(user_id: int) -> bool:
    """Есть ли действующая месячная подписка (чтобы не оформить вторую поверх первой)."""
    conn = connect()
    row = conn.execute(
        "SELECT MAX(until) FROM premium_payments WHERE user_id = ? AND plan = 'month' AND refunded = 0", (user_id,)
    ).fetchone()
    conn.close()
    return bool(row and row[0] and datetime.fromisoformat(row[0]) > datetime.utcnow())


# ───────────── приглашения друзей

REF_BONUS_DAYS = 7       # дней Premium и другу, и пригласившему
REF_ACTIVE_ANSWERS = 10  # сколько задач должен решить друг, чтобы приглашение засчиталось
REF_MAX_REWARDS = 10     # за сколько друзей максимум получает дни пригласивший


def user_exists(user_id: int) -> bool:
    conn = connect()
    row = conn.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return row is not None


def add_referral(invitee: int, inviter: int) -> bool:
    """Запомнить, что новый пользователь invitee пришёл по ссылке inviter.
    Вызывать до touch_user: засчитываются только те, кого ещё не было в базе.
    Себя пригласить нельзя, пригласивший должен быть нашим пользователем, второй раз не перезаписывается."""
    if invitee == inviter or user_exists(invitee) or not user_exists(inviter):
        return False
    conn = connect()
    cur = conn.execute("INSERT OR IGNORE INTO referrals (invitee, inviter, created_at) VALUES (?, ?, ?)",
                       (invitee, inviter, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
    return cur.rowcount == 1


def grant_bonus_days(user_id: int, days: int, charge_id: str, plan: str = "referral") -> datetime:
    """Добавить дни Premium поверх текущего срока (или с сегодняшнего дня). Повтор charge_id ничего не меняет.
    plan: referral — за приглашение, gift — подарок от админа."""
    now = datetime.utcnow()
    until = max(premium_until(user_id) or now, now) + timedelta(days=days)
    conn = connect()
    conn.execute(
        "INSERT OR IGNORE INTO premium_payments (user_id, plan, stars, charge_id, created_at, until) "
        "VALUES (?, ?, 0, ?, ?, ?)",
        (user_id, plan, charge_id, now.isoformat(), until.isoformat()),
    )
    conn.commit()
    conn.close()
    return premium_until(user_id) or until


def check_referral_reward(invitee: int) -> list[tuple[int, int]]:
    """Если приглашённый решил REF_ACTIVE_ANSWERS задач — начислить дни ему и пригласившему (тому — не больше
    чем за REF_MAX_REWARDS друзей). Возвращает [(user_id, дней)] тех, кому начислено сейчас."""
    conn = connect()
    row = conn.execute("SELECT inviter FROM referrals WHERE invitee = ? AND rewarded_at IS NULL",
                       (invitee,)).fetchone()
    if not row:
        conn.close()
        return []
    inviter = row[0]
    answered = conn.execute("SELECT COUNT(*) FROM answers WHERE user_id = ?", (invitee,)).fetchone()[0]
    if answered < REF_ACTIVE_ANSWERS:
        conn.close()
        return []
    rewarded_before = conn.execute(
        "SELECT COUNT(*) FROM referrals WHERE inviter = ? AND rewarded_at IS NOT NULL", (inviter,)).fetchone()[0]
    cur = conn.execute("UPDATE referrals SET rewarded_at = ? WHERE invitee = ? AND rewarded_at IS NULL",
                       (datetime.utcnow().isoformat(), invitee))
    conn.commit()
    conn.close()
    if cur.rowcount != 1:  # уже начислил параллельный запрос
        return []
    rewards = [(invitee, REF_BONUS_DAYS)]
    grant_bonus_days(invitee, REF_BONUS_DAYS, f"ref-friend:{invitee}")
    if rewarded_before < REF_MAX_REWARDS:
        grant_bonus_days(inviter, REF_BONUS_DAYS, f"ref:{inviter}:{invitee}")
        rewards.append((inviter, REF_BONUS_DAYS))
    return rewards


def referral_stats(user_id: int) -> dict:
    """Сколько друзей пришло по ссылке, сколько засчитано и сколько дней Premium получено за них."""
    conn = connect()
    invited, rewarded = conn.execute(
        "SELECT COUNT(*), COUNT(rewarded_at) FROM referrals WHERE inviter = ?", (user_id,)).fetchone()
    conn.close()
    paid = min(rewarded, REF_MAX_REWARDS)
    return {"invited": invited, "rewarded": rewarded, "bonus_days": paid * REF_BONUS_DAYS,
            "days": REF_BONUS_DAYS, "need": REF_ACTIVE_ANSWERS, "max": REF_MAX_REWARDS}


def get_flag(user_id: int, name: str) -> int | None:
    conn = connect()
    row = conn.execute("SELECT value FROM app_flags WHERE user_id = ? AND name = ?", (user_id, name)).fetchone()
    conn.close()
    return row[0] if row else None


def set_flag(user_id: int, name: str, value: int) -> None:
    conn = connect()
    conn.execute("INSERT OR REPLACE INTO app_flags (user_id, name, value) VALUES (?, ?, ?)", (user_id, name, value))
    conn.commit()
    conn.close()


def bump(name: str) -> None:
    """Общий счётчик без привязки к людям (открытия демо)."""
    conn = connect()
    conn.execute("INSERT INTO app_flags (user_id, name, value) VALUES (0, ?, 1) "
                 "ON CONFLICT(user_id, name) DO UPDATE SET value = value + 1", (name,))
    conn.commit()
    conn.close()


PERSONAL_TABLES = ("answers", "users", "quiz_sessions", "video_link_hits", "video_link_answers", "app_flags",
                   "probnik_attempts", "card_progress", "fokus_signups", "fokus_deliveries",
                   "user_profile", "study_plan", "feedback", "app_events")      # последние создаёт приложение при первом обращении


def delete_user_data(user_id: int) -> None:
    """/delete_me: стереть всё, кроме оплат (возвраты, действующий Premium) и приглашений (накрутка дней Premium)."""
    conn = connect_durable()
    exist = {t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    for table in exist.intersection(PERSONAL_TABLES):
        conn.execute(f"DELETE FROM {table} WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def record_donation(user_id: int, stars: int, charge_id: str) -> None:
    conn = connect_durable()
    conn.execute(
        "INSERT OR IGNORE INTO donations (user_id, stars, charge_id, created_at) VALUES (?, ?, ?, ?)",
        (user_id, stars, charge_id, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def mark_donation_refunded(charge_id: str) -> None:
    conn = connect_durable()
    conn.execute("UPDATE donations SET refunded = 1 WHERE charge_id = ?", (charge_id,))
    conn.commit()
    conn.close()


def get_donation_stats() -> dict:
    conn = connect()
    count, stars = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(stars), 0) FROM donations WHERE refunded = 0"
    ).fetchone()
    last = conn.execute(
        "SELECT user_id, stars, created_at FROM donations WHERE refunded = 0 ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return {"count": count, "stars": stars, "last": last}


def touch_user(user_id: int) -> None:
    now = datetime.utcnow().isoformat()
    conn = connect()
    conn.execute(
        """
        INSERT INTO users (user_id, first_seen, last_seen) VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET last_seen = excluded.last_seen
        """,
        (user_id, now, now),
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


def msk_today():
    """Сегодняшняя дата по Москве: «день» серии, лимитов и задачи дня — московский."""
    return (datetime.utcnow() + timedelta(hours=3)).date()


def msk_day_start_utc() -> str:
    """Начало московских суток в UTC — для сравнения с created_at (UTC, isoformat)."""
    return (datetime.combine(msk_today(), datetime.min.time()) - timedelta(hours=3)).isoformat()


def update_streak(user_id: int) -> int:
    """Обновляет серию пользователя при ответе на вопрос и возвращает текущую
    длину серии. Серия растёт, если пользователь отвечал вчера, сохраняется,
    если уже отвечал сегодня, и сбрасывается до 1 при любом другом раскладе."""
    today = msk_today()
    conn = connect()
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
    conn = connect()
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
        if last_date < msk_today() - timedelta(days=1):
            current = 0  # серия прервалась, но ещё не сброшена в БД до следующего ответа
    return {"current": current, "longest": longest}


INACTIVITY_THRESHOLD_DAYS = 3


INACTIVITY_REPEAT_DAYS = 7


def get_inactive_users() -> list[int]:
    """Пользователи, которые не заходили INACTIVITY_THRESHOLD_DAYS дней и которым
    не отправляли напоминание последние INACTIVITY_REPEAT_DAYS дней (чтобы не
    надоедать тем, кто уже давно ушёл и не отвечает)."""
    now = datetime.utcnow()
    inactive_before = (now - timedelta(days=INACTIVITY_THRESHOLD_DAYS)).isoformat()
    repeat_before = (now - timedelta(days=INACTIVITY_REPEAT_DAYS)).isoformat()
    conn = connect()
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
    conn = connect()
    conn.execute(
        "UPDATE users SET last_reminder_sent = ? WHERE user_id = ?",
        (datetime.utcnow().isoformat(), user_id),
    )
    conn.commit()
    conn.close()


def get_streak_reminder_users() -> list[tuple[int, int]]:
    """Пользователи, у которых серия жива, но сегодня они ещё не отвечали —
    им и напоминаем не терять серию."""
    yesterday = (msk_today() - timedelta(days=1)).isoformat()
    conn = connect()
    rows = conn.execute(
        "SELECT user_id, current_streak FROM users WHERE last_activity_date = ?",
        (yesterday,),
    ).fetchall()
    conn.close()
    return rows


def record_answer(user_id: int, section: str, correct: bool, question_id: str | None = None,
                  mode: str | None = None) -> list[tuple[int, int]]:
    """Записать ответ. Возвращает начисленные за приглашение дни Premium [(user_id, дней)] — обычно пусто."""
    conn = connect()
    conn.execute(
        "INSERT INTO answers (user_id, section, correct, created_at, question_id, mode) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, section, int(correct), datetime.utcnow().isoformat(), question_id, mode),
    )
    conn.commit()
    conn.close()
    # приглашённый друг мог как раз решить нужное число задач — тогда дни Premium обоим
    return check_referral_reward(user_id)


def last_answered(user_id: int) -> dict[str, int]:
    """{id вопроса: номер последнего ответа на него} — чем больше число, тем позже отвечал."""
    conn = connect()
    rows = conn.execute(
        "SELECT question_id, MAX(id) FROM answers WHERE user_id = ? AND question_id IS NOT NULL GROUP BY question_id",
        (user_id,),
    ).fetchall()
    conn.close()
    return dict(rows)


def get_mistakes(user_id: int) -> list[str]:
    """id вопросов, на которые последний ответ пользователя был неверным
    (самые свежие ошибки первыми). Вопрос уходит из списка, как только на него
    ответили верно — в любом разделе."""
    conn = connect()
    rows = conn.execute(
        "SELECT question_id, correct FROM answers WHERE user_id = ? AND question_id IS NOT NULL ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    latest: dict[str, int] = {}
    for qid, correct in rows:
        latest.setdefault(qid, correct)
    return [qid for qid, correct in latest.items() if not correct and qid in QUESTION_INDEX]


# Повтор исправленных ошибок по графику (Premium): после исправления — через 1, 3 и 7 дней.
REVIEW_INTERVALS = [1, 3, 7]


def review_schedule(user_id: int) -> dict[str, tuple[int, datetime]]:
    """Исправленные ошибки, которые ещё не закреплены: {id вопроса: (сколько повторов уже было, когда следующий)}.

    Считается по истории ответов: после последней ошибки первый верный ответ — исправление,
    дальше верный ответ засчитывается повтором, только если дан не раньше срока (1, 3, 7 дней от
    предыдущего засчитанного). После трёх повторов вопрос закреплён и из графика уходит.
    Ошибка на повторе возвращает вопрос в «Работу над ошибками» — и всё начинается сначала."""
    conn = connect()
    rows = conn.execute(
        "SELECT question_id, correct, created_at FROM answers WHERE user_id = ? AND question_id IS NOT NULL ORDER BY id",
        (user_id,),
    ).fetchall()
    conn.close()
    state: dict[str, list] = {}  # qid → [было ли ошибок, повторов, время последнего засчитанного верного] или None
    for qid, correct, created in rows:
        if not correct:
            state[qid] = [True, -1, None]  # -1: ещё не исправлено
            continue
        st = state.get(qid)
        if not st:
            continue  # верно без ошибок раньше — в график не попадает
        t = datetime.fromisoformat(created)
        if st[1] == -1:
            st[1], st[2] = 0, t
        elif st[1] < len(REVIEW_INTERVALS) and t >= st[2] + timedelta(days=REVIEW_INTERVALS[st[1]]):
            st[1], st[2] = st[1] + 1, t
    return {
        qid: (st[1], st[2] + timedelta(days=REVIEW_INTERVALS[st[1]]))
        for qid, st in state.items()
        if st[1] >= 0 and st[1] < len(REVIEW_INTERVALS) and qid in QUESTION_INDEX
    }


def get_reviews_due(user_id: int, now: datetime | None = None) -> list[str]:
    """Исправленные ошибки, которые пора повторить (самые давние сроки первыми)."""
    now = now or datetime.utcnow()
    sched = review_schedule(user_id)
    return [qid for qid, (_, due) in sorted(sched.items(), key=lambda x: x[1][1]) if due <= now]


def get_admin_stats() -> dict:
    now = datetime.utcnow()
    today_start = now.strftime("%Y-%m-%d")
    week_ago = (now - timedelta(days=7)).isoformat()

    conn = connect()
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
    conn = connect()
    cur = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(correct), 0) FROM answers WHERE user_id = ?",
        (user_id,),
    )
    total, correct = cur.fetchone()
    conn.close()
    return {"total": total, "correct": correct}


def get_section_stats(user_id: int) -> dict[str, dict]:
    conn = connect()
    cur = conn.execute(
        "SELECT section, COUNT(*), COALESCE(SUM(correct), 0) FROM answers WHERE user_id = ? GROUP BY section",
        (user_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return {section: {"total": total, "correct": correct} for section, total, correct in rows}


def answered_today(user_id: int) -> int:
    """Сколько ответов пользователь дал сегодня (по Москве) — для экрана серии."""
    conn = connect()
    n = conn.execute("SELECT COUNT(*) FROM answers WHERE user_id = ? AND created_at >= ?",
                     (user_id, msk_day_start_utc())).fetchone()[0]
    conn.close()
    return n


def exam_questions_today(user_id: int) -> set[str]:
    """Вопросы, на которые сегодня (по Москве) вписан ответ в режиме «как на экзамене»."""
    conn = connect()
    rows = conn.execute(
        "SELECT DISTINCT question_id FROM answers WHERE user_id = ? AND mode = 'exam' AND created_at >= ?",
        (user_id, msk_day_start_utc())).fetchall()
    conn.close()
    return {r[0] for r in rows}
