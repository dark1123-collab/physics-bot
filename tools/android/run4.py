"""Новое в приложении настоящими касаниями: все 14 симуляций, «Полное решение», пустой ответ, ссылка для друга."""
import asyncio, sys
from common import *
BAD = []
def ok(c, name, info=""):
    print(("  ок   " if c else "  СБОЙ ") + name, info, flush=True)
    if not c: BAD.append(name)
def px(x, y): import common; return str(int(x * DPR)), str(int(common.TOP + y * DPR))
async def drag(w, sel, f0, f1, ms=500):
    """Провести пальцем по ползунку от доли f0 до f1."""
    r = await rect(w, sel); a = px(r[0] + r[2] * f0, r[1] + r[3] / 2); b = px(r[0] + r[2] * f1, r[1] + r[3] / 2)
    adb("input", "swipe", *a, *b, str(ms)); await w.pump(0.5)
FPS = "new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else r(n); }; requestAnimationFrame(f); })"
async def back(w): adb("input", "keyevent", "KEYCODE_BACK"); await w.pump(0.9)
async def sims(w, keys):
    for k in keys:
        await home(w); await tap(w, text="Симуляции"); await w.pump(1); await tap(w, f"[data-sim={k}]"); await w.pump(1)
        if not await w.js("!!document.querySelector('.sim-play')"): ok(False, k + ": открылась"); continue
        fps = await w.js(FPS); ok(fps >= 45, k + ": кадры/с", fps)
        still = await w.js("document.querySelector('.sim-play').disabled")
        p = await w.js("(document.querySelector('[data-p]')||{}).dataset?.p")
        v0 = await w.js(f"document.querySelector('[data-v={p}]').textContent")
        mx = await w.js(f"+document.querySelector('[data-p={p}]').value / 1 > (+document.querySelector('[data-p={p}]').max + +document.querySelector('[data-p={p}]').min) / 2")
        await drag(w, f"[data-p={p}]", .8 if mx else .2, .25 if mx else .8)
        v1 = await w.js(f"document.querySelector('[data-v={p}]').textContent"); ok(v1 != v0, k + ": ползунок пальцем", f"{v0} → {v1}")
        await tap(w, f"[data-s={p}][data-d=\"-1\"]"); await w.pump(.4)
        v2 = await w.js(f"document.querySelector('[data-v={p}]').textContent"); ok(v2 != v1, k + ": кнопка «−»", v2)
        if not still and not await w.js("document.querySelector('.sim-play').disabled"):  # после ползунка тела могли остановиться — перематывать нечего
            await tap(w, ".sim-reset"); await w.pump(.2)
            if not await w.js("document.querySelector('.sim-time').classList.contains('endless')"):
                await drag(w, ".sim-seek", .1, .5, 300); s = await w.js("+document.querySelector('.sim-seek').value"); await w.pump(.4); s2 = await w.js("+document.querySelector('.sim-seek').value")
                ok(s == s2 and 200 < s < 800, k + ": перемотка держится", s)
                await tap(w, ".sim-play"); await w.pump(.3)
            else:
                await tap(w, ".sim-play"); await w.pump(.5); t = await w.js("document.querySelector('.sim-play').textContent"); ok("Дальше" in t, k + ": пауза", t); await tap(w, ".sim-play")
        await w.js("document.getElementById('screen').scrollTop = 0; true"); await step(w, f"60_{k}", wait=.6)
async def scroll(w):
    # палец на сцене не мешает листать страницу
    await home(w); await tap(w, text="Симуляции"); await w.pump(1); await tap(w, "[data-sim=projectile]"); await w.pump(1)
    await w.js("document.getElementById('screen').scrollTop = 0; true")
    adb("input", "swipe", "540", "900", "540", "400", "400"); await w.pump(.8)
    ok(await w.js("document.getElementById('screen').scrollTop") > 50, "страница листается пальцем по сцене"); await step(w, "61_sticky")
async def rest(w):
    await home(w); await tap(w, text="Квиз"); await w.pump(1); await tap(w, "[data-sec=task26]"); await w.pump(1.2)
    await tap(w, ".opt", 0); await w.pump(2)
    if await tap(w, "#sol"):
        await w.pump(1); t = await w.js("[document.querySelector('#sol').textContent, document.querySelector('#solbox').innerText.length, document.querySelector('.solution').getBoundingClientRect().top < innerHeight]")
        ok(t[0] == "Скрыть решение" and t[1] > 40 and t[2], "решение раскрылось под кнопкой и видно", t); await step(w, "62_solution")
        await tap(w, "#sol"); await w.pump(.6); ok(not await w.js("document.querySelector('#solbox').innerHTML"), "решение закрылось")
    if await tap(w, ".sim-open"):
        await w.pump(1.5); ok(await w.js("!!document.querySelector('.sim-box canvas')"), "симуляция под задачей"); await step(w, "63_task_sim")
    await tap(w, "#rep"); await w.pump(1); ok(await w.js("!!document.querySelector('#reptext')"), "форма ошибки открылась"); await tap(w, "#repno"); await w.pump(.8)
    ok(not await w.js("!!document.querySelector('#reptext')"), "«Отмена» закрыла форму")
    await home(w); await tap(w, text="Как на экзамене"); await w.pump(1); await tap(w, "[data-sec=task01]"); await w.pump(1.2)
    await tap(w, "#check"); await w.pump(1.2); ok(await w.js("document.activeElement && document.activeElement.id === 'ans'"), "пустой ответ: курсор в поле"); await step(w, "64_empty")
    await back(w)
    await w.js("document.activeElement.blur(); true"); await home(w); await tap(w, "nav [data-tab=premium]"); await w.pump(1.5)
    if await tap(w, "#refcopy"): await w.pump(.5); ok(await w.js("document.querySelector('#refcopy').textContent") == "Скопировано", "ссылка для друга скопирована"); await step(w, "65_copy")
    await home(w)
async def main():
    w = WV(); await w.connect(); await calibrate(w)
    ks = ["hemisphere", "ballistic", "pendulum", "spring", "incline", "projectile", "loop", "pulley", "buoyancy", "circle", "collide", "explode", "board", "lever"]
    a = sys.argv[1] if len(sys.argv) > 1 else "sims1"
    if a == "sims1": await sims(w, ks[:5])
    elif a == "sims2": await sims(w, ks[5:10])
    elif a == "sims3": await sims(w, ks[10:]); await scroll(w)
    elif a in ks: await sims(w, [a])
    else: await rest(w)
    print("СБОЕВ:", len(BAD), BAD); await w.s.close()
asyncio.run(main())
