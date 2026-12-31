"""Проход демо «Угадай, что будет» (нужен стенд serve.py): ставки, исход опыта, ползунок после ответа, финал, ширина.
Запуск: python tools/ui_sweep/demo_check.py [ширина] [верно|неверно]. Снимки — в %TEMP%/ui_sweep_shots/demo_*.png"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser

W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
GOOD = (sys.argv[2] if len(sys.argv) > 2 else "верно") == "верно"
RIGHT = [1, 2, 2]
PLAY = [("H", 2.5, "Есть"), ("R", 2.4, "1,6 м"), ("rb", 1600, "тонет")]
WIDE = """(() => { const w = document.documentElement.clientWidth, bad = [...document.querySelectorAll('#app *')].filter((e) => e.offsetParent && (e.getBoundingClientRect().right > w + 1 || (e.matches('button,a.btn') && e.scrollWidth > e.clientWidth + 1) || (e.matches('.sim-ctrl button') && e.getBoundingClientRect().right > e.closest('.sim-ctrl').parentElement.getBoundingClientRect().right - 4)));
 return bad.slice(0, 3).map((e) => e.className + ':' + e.innerText.slice(0, 30)).join('; '); })()"""


async def main():
    out, b = [], Browser()
    await b.start(W, 780)
    tag = f"demo_{W}_{'ok' if GOOD else 'no'}"
    async def look(name):
        w = await b.js(WIDE)
        if w: out.append(f"{name}: вылезло за край — {w}")
        await b.shot(f"{tag}_{name}")
    try:
        await b.js("window.__e = []")
        await b.goto("http://127.0.0.1:8099/demo", 1.5)
        await b.js("window.__e = []; window.onerror = (m) => __e.push(m)")
        for n, right in enumerate(RIGHT):
            await asyncio.sleep(1.2)
            await look(f"{n + 1}a")
            if await b.js("[...document.querySelectorAll('.sim-time,.sim-ctrl,.sim-params')].some((e) => e.offsetParent)"):
                out.append(f"{n + 1}: до ставки видно управление")
            await b.js(f"document.querySelector('.opt[data-i=\"{right if GOOD else (right + 1) % 3}\"]').click()")
            await asyncio.sleep(0.9)
            await look(f"{n + 1}b")
            for _ in range(80):
                if await b.js("!!document.querySelector('.d-next')"): break
                await asyncio.sleep(0.1)
            else: out.append(f"{n + 1}: ответа не дождались")
            await asyncio.sleep(0.4)
            await look(f"{n + 1}c")
            if (await b.js("document.querySelector('.d-ver').classList.contains('ok')")) != GOOD: out.append(f"{n + 1}: ставка оценена неверно")
            pid, val, word = PLAY[n]
            await b.js(f"(() => {{ const i = document.querySelector('[data-p=\"{pid}\"]'); i.scrollIntoView({{block:'center'}}); i.value = {val}; i.dispatchEvent(new Event('input')); i.dispatchEvent(new Event('change')); }})()")
            await asyncio.sleep(1.5)
            st = await b.js("document.querySelector('.d-state').textContent")
            if word not in st: out.append(f"{n + 1}: после ползунка написано «{st}»")
            rows = await b.js("[...document.querySelectorAll('.sim-row')].filter((e) => e.offsetParent).length")
            if rows != 1: out.append(f"{n + 1}: ползунков видно {rows}")
            await look(f"{n + 1}d")
            await b.js("document.querySelector('.d-next').click()")
        await asyncio.sleep(0.5)
        await look("4")
        big = await b.js("document.querySelector('.big').textContent")
        if big != ("3 из 3" if GOOD else "0 из 3"): out.append("итог: " + str(big))
        if not str(await b.js("document.getElementById('join').href")).endswith("?start=demo"): out.append("кнопка записи ведёт не туда")
        await b.js("document.getElementById('ans').click(); document.getElementById('screen').scrollTop = 1e5")
        await asyncio.sleep(0.3)
        await look("5")
        await b.js("document.getElementById('again').click()")
        await asyncio.sleep(0.3)
        if not await b.js("!!document.querySelector('.asking')"): out.append("«Ещё раз» не начинает сначала")
        err = await b.js("__e.join('; ')")
        if err: out.append("ошибки JS: " + err)
    finally:
        await b.close()
    print(W, "верно" if GOOD else "неверно", "—", "OK" if not out else "\n  " + "\n  ".join(out))


asyncio.run(main())
