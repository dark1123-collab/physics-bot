"""Нагрузка на мини-приложение: N учеников сразу. Отдельный процесс-сервер, временная база (1000 учеников, 50 000 ответов).

Каждый «ученик»: открывает приложение (главная, разделы, задача дня, профиль), получает задачи номера и отвечает
раз в 2–6 секунд. Запуск: python tools/load_test.py [50 100 200 400]   (по 12 с на ступень). На бою не запускать."""
import asyncio, hashlib, hmac, json, os, random, subprocess, sys, tempfile, time
from datetime import datetime, timedelta
from urllib.parse import urlencode
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
TOKEN, PORT, SECONDS = "123456:TEST-token", 8097, 12


def serve():
    import core
    from aiohttp import web
    from questions import QUESTION_INDEX
    from webapp import server
    core.DB_PATH = os.path.join(tempfile.mkdtemp(), "stats.db"); core.init_db()
    ids = [(k, f"{v[0]}:{v[1]}") for k, v in QUESTION_INDEX.items() if not v[2].get("probnik_only")]
    c, now = core.connect(), datetime.utcnow()
    c.executemany("INSERT INTO users (user_id, full_name, first_seen, last_seen) VALUES (?, ?, ?, ?)",
                  [(u, "Ученик", now.isoformat(), now.isoformat()) for u in range(1, 1001)])
    c.executemany("INSERT INTO answers (user_id, section, correct, created_at, question_id) VALUES (?, ?, ?, ?, ?)",
                  [(random.randint(1, 1000), s, random.random() < .6, (now - timedelta(minutes=random.randint(0, 40000))).isoformat(), q)
                   for q, s in (random.choice(ids) for _ in range(50000))])
    c.commit(); c.close()
    web.run_app(server.make_app(TOKEN), host="127.0.0.1", port=PORT, print=None)


def init_data(uid):
    f = {"auth_date": str(int(time.time())), "query_id": "A", "user": json.dumps({"id": uid, "first_name": "Т"})}
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    f["hash"] = hmac.new(secret, "\n".join(f"{k}={v}" for k, v in sorted(f.items())).encode(), hashlib.sha256).hexdigest()
    return urlencode(f)


async def main(steps):
    from aiohttp import ClientSession, TCPConnector
    srv = subprocess.Popen([sys.executable, __file__, "serve"])
    base = f"http://127.0.0.1:{PORT}"
    try:
        async with ClientSession(connector=TCPConnector(limit=0)) as http:
            for _ in range(60):
                try:
                    await (await http.get(base + "/")).read(); break
                except Exception: await asyncio.sleep(0.5)
            times, bad = {}, []

            async def call(uid, path, body=None):
                t = time.perf_counter()
                try:
                    async with http.request("POST" if body else "GET", base + path, json=body, headers={"X-Init-Data": init_data(uid)}) as r:
                        d = await r.read()
                        if r.status != 200: bad.append((path, r.status))
                        return json.loads(d) if r.status == 200 and path.startswith("/api") else None
                except Exception as e: bad.append((path, type(e).__name__))
                finally: times.setdefault(path.split("?")[0], []).append((time.perf_counter() - t) * 1000)

            print("запросы по одному, мс:")
            for path in ("/", "/api/me", "/api/tracks", "/api/daily?exam=ege", "/api/profile?exam=ege", "/api/cards?exam=ege",
                         "/api/session?track=ege&section=task24&mode=quiz", "/api/session?track=ege&section=task05&mode=quiz", "/api/session?section=mistakes"):
                times.clear()
                for u in range(1, 11): await call(u, path)
                x = sorted(times[path.split("?")[0]]); print(f"  {x[5]:7.1f}  {path}")

            async def pupil(uid, stop):
                await asyncio.sleep(random.random() * 4)
                for p in ("/", "/api/me", "/api/daily?exam=ege", "/api/tracks"): await call(uid, p)
                while time.time() < stop:
                    s = await call(uid, f"/api/session?track=ege&section=task{random.randint(1, 26):02d}&mode=quiz")
                    for q in (s or {"questions": []})["questions"][:6]:
                        await asyncio.sleep(random.uniform(2, 6))
                        if time.time() > stop: return
                        await call(uid, "/api/answer", {"id": q["id"], "choice": 0})
            for n in steps:
                times.clear(); bad.clear(); stop = time.time() + SECONDS
                await asyncio.gather(*(pupil(u, stop) for u in range(1, n + 1)))
                x = sorted(v for l in times.values() for v in l)
                a = sorted(times.get("/api/answer", [0]))
                print(f"{n:4d} учеников: {len(x) / SECONDS:5.0f} запр/с, медиана {x[len(x) // 2]:5.0f} мс, 95% {x[int(len(x) * .95)]:5.0f} мс, "
                      f"худший {x[-1]:5.0f}; ответ 95% {a[int(len(a) * .95)]:5.0f} мс; ошибок {len(bad)} {bad[:2]}")
    finally: srv.terminate()

if __name__ == "__main__":
    serve() if sys.argv[1:] == ["serve"] else asyncio.run(main([int(x) for x in sys.argv[1:]] or [50, 100, 200, 400]))
