"""Обслуживание сервера: копия базы и наблюдение. Запускают таймеры systemd (см. deploy/README.md).

  python deploy/ops.py backup [--no-send]   — снимок stats.db → проверка восстановлением → /root/backups → файл админу
  python deploy/ops.py snapshot             — быстрый снимок перед выкладкой (в /root/backups, без отправки)
  python deploy/ops.py watch                — приложение отвечает? службы живы? ошибки, диск, память, сертификат, копия

Сообщения приходят админу от бота. О каждой неполадке — одно сообщение при появлении и одно, когда прошла.
Если выключился сам сервер, сообщить некому: это видно только снаружи.
"""
import gzip
import json
import os
import shutil
import socket
import sqlite3
import ssl
import subprocess
import sys
import time
import urllib.request
import uuid
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.environ.get("OPS_DB", os.path.join(ROOT, "stats.db"))
BACKUPS = os.environ.get("OPS_BACKUPS", "/root/backups")
STATE = os.path.join(BACKUPS, "watch_state.json")
LAST = os.path.join(BACKUPS, "last_backup.json")
ADMIN_ID = 881618387
HOST = "physics112.space"
SERVICES = ("physics-bot", "physics-webapp", "nginx")
KEEP_DAILY, KEEP_WEEKLY, KEEP_SNAPSHOTS = 14, 12, 20


def telegram(method: str, fields: dict, file: tuple[str, bytes] | None = None) -> dict | None:
    """Ответ Telegram ({"result": …}) или None, если не вышло."""
    boundary, body = uuid.uuid4().hex, b""
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if file:
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{file[0]}"\r\n'
                 "Content-Type: application/gzip\r\n\r\n").encode() + file[1] + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{os.environ['BOT_TOKEN']}/{method}", body,
                                 {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001 — в текст ошибки адрес с токеном не попадает
            print("telegram:", type(e).__name__, getattr(e, "code", ""))
            if getattr(e, "code", 0) == 400:
                break
            time.sleep(5 * (attempt + 1))
    return None


def read_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def write_json(path: str, data: dict) -> None:
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(path + ".tmp", path)


def counts(path: str) -> dict[str, int]:
    conn = sqlite3.connect(path)
    try:
        if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("копия базы повреждена")
        tables = [t for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        return {t: conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}
    finally:
        conn.close()


def make_copy(name: str) -> tuple[str, dict[str, int]]:
    """Согласованный снимок (sqlite backup, а не cp), сжатие и пробное восстановление из сжатого файла."""
    os.makedirs(BACKUPS, mode=0o700, exist_ok=True)
    raw, packed, trial = (os.path.join(BACKUPS, name + e) for e in (".tmp", ".db.gz", ".trial"))
    try:
        src, dst = sqlite3.connect(DB, timeout=30), sqlite3.connect(raw)
        src.backup(dst)
        src.close(); dst.close()
        want = counts(raw)
        with open(raw, "rb") as a, gzip.open(packed + ".part", "wb") as b:
            shutil.copyfileobj(a, b)
        with gzip.open(packed + ".part", "rb") as a, open(trial, "wb") as b:
            shutil.copyfileobj(a, b)
        if counts(trial) != want or not want.get("answers"):
            raise RuntimeError("пробное восстановление не совпало с базой")
        os.chmod(packed + ".part", 0o600)
        os.replace(packed + ".part", packed)
        return packed, want
    finally:
        for p in (raw, trial, packed + ".part"):
            if os.path.exists(p):
                os.remove(p)


def prune(prefix: str, keep: int) -> None:
    for f in sorted(x for x in os.listdir(BACKUPS) if x.startswith(prefix) and x.endswith(".db.gz"))[:-keep]:
        os.remove(os.path.join(BACKUPS, f))


def backup(send: bool) -> None:
    now = datetime.utcnow() + timedelta(hours=3)
    try:
        path, n = make_copy(f"daily-{now:%Y%m%d}")
    except Exception as e:  # noqa: BLE001
        telegram("sendMessage", {"chat_id": ADMIN_ID, "text": f"⚠️ Копия базы не сделана: {e}"})
        raise
    last = read_json(LAST)
    if n["answers"] < 0.9 * last.get("answers", 0):      # /delete_me столько не сотрёт — похоже на потерю данных
        telegram("sendMessage", {"chat_id": ADMIN_ID, "text": f"🚨 В базе стало меньше ответов: было {last['answers']}, сейчас {n['answers']}. "
                                                              "Вчерашнюю копию в чате не трогаю."})
        send = False
    if now.weekday() == 6:
        shutil.copy2(path, os.path.join(BACKUPS, f"weekly-{now:%Y%m%d}.db.gz"))
    prune("daily-", KEEP_DAILY)
    prune("weekly-", KEEP_WEEKLY)
    print("копия", path, os.path.getsize(path), "байт; ответов", n["answers"])
    if send:
        with open(path, "rb") as f:
            data = f.read()
        sent = telegram("sendDocument", {"chat_id": ADMIN_ID, "disable_notification": "true",
                                       "caption": f"💾 Копия базы за {now:%d.%m.%Y}, проверена восстановлением. Ответов: {n['answers']}. "
                                                  "Внутри данные учеников — никому не пересылай."},
                      (f"stats-{now:%Y%m%d}.db.gz", data))
        if not sent:
            sys.exit("копия сделана, но не отправлена")
        # в чате держим одну последнюю копию: меньше чужих данных лежит без нужды (старые есть на сервере)
        if last.get("message_id"):
            telegram("deleteMessage", {"chat_id": ADMIN_ID, "message_id": last["message_id"]})
        write_json(LAST, {"answers": n["answers"], "message_id": sent["result"]["message_id"]})


def run(*cmd: str) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout


def polling_trouble(log: list[str]) -> dict[str, str]:
    """Повторяющиеся отказы Telegram выдать боту сообщения. Разовые обрывы связи и перезапуск службы (1–2 строки) — норма."""
    lines = [x for x in log if "Failed to fetch updates" in x]
    conflict = sum("TelegramConflictError" in x for x in lines)
    denied = sum("TelegramUnauthorizedError" in x for x in lines)
    bad = {}
    if conflict >= 3:
        bad["second_bot"] = ("кто-то ещё подключился к боту с твоим токеном, часть сообщений учеников может уходить туда. "
                             "Если это не ты запустил бота на другом компьютере — смени токен в @BotFather (Revoke) и впиши новый на сервере")
    if denied >= 3:
        bad["token"] = "Telegram не принимал токен бота, бот молчал. Если ты не менял токен — проверь @BotFather"
    if len(lines) - conflict - denied >= 15:
        bad["telegram"] = "бот несколько минут не может связаться с Telegram"
    return bad


def problems(state: dict) -> dict[str, str]:
    bad = {}
    for s in SERVICES:
        if run("systemctl", "is-active", s).strip() != "active":
            bad[f"service:{s}"] = f"служба {s} не работает"
    for name, url in (("app", "http://127.0.0.1:8080/"), ("https", f"https://{HOST}/")):
        err = None
        for _ in range(2):
            try:
                with urllib.request.urlopen(url, timeout=15) as r:
                    err = None if r.status == 200 else f"код {r.status}"
            except Exception as e:  # noqa: BLE001
                err = str(e)[:120]
            if not err:
                break
            time.sleep(5)
        if err:
            bad[name] = f"приложение не открывается ({'изнутри' if name == 'app' else 'по адресу'}): {err}"
    # перезапуски служб systemd (упали и поднялись)
    seen = state.setdefault("restarts", {})
    for s in SERVICES[:2]:
        n = int(run("systemctl", "show", s, "-p", "NRestarts", "--value").strip() or 0)
        if n > seen.get(s, n):
            bad[f"restart:{s}:{n}"] = f"служба {s} упала и перезапустилась"
        seen[s] = n
    # ошибки в журнале с прошлого запуска; разовые обрывы связи с Telegram не считаем
    since = state.get("journal_since") or time.time() - 300
    state["journal_since"] = time.time()
    log = run("journalctl", "-u", "physics-bot", "-u", "physics-webapp", "--since", f"@{int(since)}", "-o", "cat", "--no-pager")
    bad.update(polling_trouble(log.splitlines()))
    errs = [x for x in log.splitlines() if x.startswith(("ERROR:", "CRITICAL:")) and "Failed to fetch updates" not in x]
    if errs:
        bad["errors"] = f"ошибок в журнале: {len(errs)}. Последняя: {errs[-1][:200]}"
    disk = shutil.disk_usage("/")
    if disk.free / disk.total < 0.12:
        bad["disk"] = f"на диске осталось {disk.free // 2**20} МБ"
    mem = {k: int(v.split()[0]) for k, v in (x.split(":") for x in open("/proc/meminfo"))}
    if mem["MemAvailable"] < 60_000:
        bad["memory"] = f"свободной памяти {mem['MemAvailable'] // 1024} МБ"
    try:
        with socket.create_connection((HOST, 443), 10) as s, ssl.create_default_context().wrap_socket(s, server_hostname=HOST) as t:
            days = (ssl.cert_time_to_seconds(t.getpeercert()["notAfter"]) - time.time()) / 86400
        if days < 14:
            bad["cert"] = f"сертификат сайта истекает через {int(days)} дн."
    except Exception:  # noqa: BLE001 — недоступность уже отмечена выше
        pass
    daily = [os.path.getmtime(os.path.join(BACKUPS, f)) for f in os.listdir(BACKUPS) if f.startswith("daily-")]
    if daily and time.time() - max(daily) > 27 * 3600:
        bad["backup"] = "копия базы не делалась больше суток"
    return bad


def watch() -> None:
    os.makedirs(BACKUPS, mode=0o700, exist_ok=True)
    state = read_json(STATE)
    bad, active, now = problems(state), state.setdefault("active", {}), time.time()
    fresh = [t for k, t in bad.items() if k not in active]
    for k in bad:
        active[k] = now
    # ошибки журнала и перезапуски — разовые события: «прошло» о них не пишем, повтор — не чаще раза в час
    gone = []
    for k in [k for k in active if k not in bad]:
        once = k in ("errors", "second_bot", "token", "telegram") or k.startswith("restart:")
        if not once:
            gone.append(k)
        if not once or now - active[k] > 3600:
            del active[k]
    # не дошло (нет связи, токен не принят) — досылаем при следующих проверках
    fresh = list(dict.fromkeys(state.pop("unsent", []) + fresh))[-10:]
    if fresh and not telegram("sendMessage", {"chat_id": ADMIN_ID, "text": "🚨 Сервер Physics:\n• " + "\n• ".join(fresh)}):
        state["unsent"] = fresh
    if gone:
        telegram("sendMessage", {"chat_id": ADMIN_ID, "text": "✅ Снова в порядке: " + ", ".join(gone)})
    write_json(STATE, state)
    print("неполадки:", bad or "нет")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "backup":
        backup("--no-send" not in sys.argv)
    elif mode == "snapshot":
        p, n_ = make_copy(f"deploy-{datetime.utcnow():%Y%m%d-%H%M%S}")
        prune("deploy-", KEEP_SNAPSHOTS)
        print("снимок", p, "ответов", n_["answers"])
    elif mode == "watch":
        watch()
    else:
        sys.exit(__doc__)
