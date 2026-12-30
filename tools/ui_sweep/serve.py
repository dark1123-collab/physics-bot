"""Локальный стенд Mini App: временная БД, заглушка Telegram.WebApp с подписанным initData (?uid=...)."""
import hashlib, hmac, json, os, sys, tempfile, time
from urllib.parse import urlencode
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import core
from aiohttp import web
from webapp import server
TOKEN = "123456:TEST-token"
tmp = tempfile.mkdtemp(); core.DB_PATH = os.path.join(tmp, "stats.db"); core.init_db()
core.touch_user(6001)
core.record_premium_payment(6001, "month", 149, "test-charge-6001")
for _u in range(6100, 6160):  # отдельный Premium-ученик на каждый экран для crawl.py: попытки пробника не мешают друг другу
    core.touch_user(_u); core.record_premium_payment(_u, "month", 149, f"test-charge-{_u}")
# SEED_ADMIN: выдуманные ученики за 40 дней — для экрана «Админ»
import random as _r
from datetime import datetime as _dt, timedelta as _td
from questions import QUESTION_INDEX as _QI
_r.seed(5); _ids = [k for k, v in _QI.items() if not v[2].get("probnik_only")]
_c = core.connect()
for _u in range(9000, 9120):
    _first = _dt.utcnow() - _td(days=_r.randint(0, 40), hours=_r.randint(0, 23))
    _c.execute("INSERT OR IGNORE INTO users (user_id, first_seen, last_seen) VALUES (?, ?, ?)",
               (_u, _first.isoformat(), (_first + _td(days=_r.randint(0, 10))).isoformat()))
    for _k in range(_r.randint(0, 60)):
        _q = _r.choice(_ids); _t, _s, _ = _QI[_q]
        _at = _first + _td(days=_r.choice([0, 0, 0, 1, 2, 7, 8, 30]), minutes=_k)
        if _at < _dt.utcnow():
            _c.execute("INSERT INTO answers (user_id, section, correct, created_at, question_id) VALUES (?, ?, ?, ?, ?)",
                       (_u, f"{_t}:{_s}", int(_r.random() < 0.65), _at.isoformat(), _q))
    if _u % 7 == 0:
        _c.execute("INSERT INTO premium_payments (user_id, plan, stars, charge_id, created_at, until) VALUES (?, 'trial', 0, ?, ?, ?)",
                   (_u, f"trial:{_u}", _first.isoformat(), (_first + _td(days=3)).isoformat()))
    if _u % 14 == 0:
        _c.execute("INSERT INTO premium_payments (user_id, plan, stars, charge_id, created_at, until) VALUES (?, 'month', 149, ?, ?, ?)",
                   (_u, f"m:{_u}", (_first + _td(days=3)).isoformat(), (_first + _td(days=33)).isoformat()))
_c.commit(); _c.close()
core.touch_user(881618387)

def init_data(uid, start=None):
    f = {"auth_date": str(int(time.time())), "query_id": "AAA",
         "user": json.dumps({"id": uid, "first_name": "Ученик"}, ensure_ascii=False)}
    if start: f["start_param"] = start
    check = "\n".join(f"{k}={v}" for k, v in sorted(f.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    f["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(f), f

async def index(request):
    uid = int(request.query.get("uid", "5001")); start = request.query.get("start")
    data, f = init_data(uid, start)
    plat = "android" if request.query.get("tgback") else "unknown"
    stub = f"""<script>
window.__alerts=[]; window.alert=(m)=>window.__alerts.push(String(m)); window.prompt=(m)=>{{window.__alerts.push('prompt:'+m);return null;}}; window.confirm=(m)=>{{window.__alerts.push('confirm:'+m);return true;}};
window.__events=[];
window.Telegram={{WebApp:{{initData:{json.dumps(data)}, initDataUnsafe:{{user:{f['user']}, start_param:{json.dumps(start)} }},
 platform:{json.dumps(plat)}, isVersionAtLeast(){{return true}},
 ready(){{}}, expand(){{}}, setHeaderColor(){{}}, setBackgroundColor(){{}},
 BackButton:{{cb:null, show(){{window.__events.push('back:show')}}, hide(){{window.__events.push('back:hide')}}, onClick(f){{this.cb=f}} }},
 HapticFeedback:{{notificationOccurred(){{}}, impactOccurred(){{}} }},
 openInvoice(u,cb){{window.__events.push('invoice:'+u)}}, openLink(u){{window.__events.push('link:'+u)}}, openTelegramLink(u){{window.__events.push('tglink:'+u)}} }} }};
window.onerror=(m,s,l)=>window.__events.push('ERR '+m+' @'+l);
</script>"""
    html = server.index_html().replace('<script src="https://telegram.org/js/telegram-web-app.js"></script>', stub)
    return web.Response(text=html, content_type="text/html")

server.index = index
async def fake_invoice(token, plan): return "https://t.me/$invoice-test"
app = server.make_app(TOKEN)
app["invoice_link"] = fake_invoice
async def fake_notify(*a): print("NOTIFY", a[1:], flush=True)
app["notify"] = fake_notify
async def fake_name(token, uid): return f"Ученик {uid}"
app["chat_name"] = fake_name
web.run_app(app, host="127.0.0.1", port=8099, print=None)
