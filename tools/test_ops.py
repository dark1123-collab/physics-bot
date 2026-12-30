"""Тревоги сервера без сервера: второй бот с токеном, отказ токена, досылка неотправленного."""
import importlib.util
import os
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["OPS_BACKUPS"] = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location("ops", os.path.join(ROOT, "deploy", "ops.py"))
ops = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ops)

LINE = "ERROR:aiogram.dispatcher:Failed to fetch updates - {}: Telegram server says"
log = lambda name, n: [LINE.format(name)] * n  # noqa: E731
for lines, want in ((log("TelegramConflictError", 2), []), (log("TelegramConflictError", 3), ["second_bot"]),
                    (log("TelegramUnauthorizedError", 3), ["token"]), (log("TelegramNetworkError", 3), []),
                    (log("TelegramNetworkError", 15), ["telegram"]), (["INFO: ok"] * 50, [])):
    assert list(ops.polling_trouble(lines)) == want, (want, ops.polling_trouble(lines))

sent, works, bad = [], [False], {"second_bot": "второй бот"}
ops.telegram = lambda method, fields, file=None: sent.append(fields["text"]) or ({"result": {}} if works[0] else None)
ops.problems = lambda state: dict(bad)
ops.watch()                                    # Telegram недоступен — тревога ждёт
bad.clear(); works[0] = True
ops.watch()                                    # связь вернулась — досылаем, хотя неполадки уже нет
assert len(sent) == 2 and "второй бот" in sent[1], sent
ops.watch()
assert len(sent) == 2, sent                    # второй раз не шлём
print("OK")
