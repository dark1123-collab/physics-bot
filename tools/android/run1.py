import asyncio
from common import *
async def main():
    w = WV(); await w.connect()
    print("TOP", await calibrate(w))
    await home(w)
    await step(w, "01_home")
    await w.js("window.scrollTo(0, 99999); document.getElementById('screen').scrollTop = 99999; true"); await step(w, "02_home_bottom")
    await tap(w, "nav [data-tab=sections]"); await step(w, "03_sections_ege")
    await tap(w, "[data-track=oge]"); await step(w, "04_sections_oge")
    await tap(w, "[data-track=ege]"); await w.pump(0.8)
    # квиз: открыть №26, нажать вариант пальцем, замерить отклик
    await home(w); await tap(w, text="Квиз"); await w.pump(1.2)
    await tap(w, "[data-sec=task26]"); await step(w, "05_quiz_q")
    await w.js("""window.__t = {}; document.addEventListener('pointerdown', () => { window.__t.down = performance.now(); }, {capture: true, once: true});
      new MutationObserver((m, o) => { if (!window.__t.sel && document.querySelector('.opt.sel, .opt.ok, .opt.bad')) window.__t.sel = performance.now();
        if (!window.__t.verdict && document.querySelector('.opt.ok')) window.__t.verdict = performance.now();
        if (!window.__t.full && document.getElementById('next')) { window.__t.full = performance.now(); o.disconnect(); } }).observe(document.body, {subtree: true, childList: true, attributes: true}); true""")
    await tap(w, ".opt", 0); await w.pump(2.5)
    t = await w.js("(() => { const t = window.__t; return t.down ? {sel: t.sel && Math.round(t.sel - t.down), verdict: t.verdict && Math.round(t.verdict - t.down), full: t.full && Math.round(t.full - t.down)} : t; })()")
    print("TIMING quiz tap→", t)
    await step(w, "06_quiz_verdict")
    await tap(w, "#sol"); await step(w, "07_quiz_solution")
    await w.js("window.scrollTo(0, 99999); document.getElementById('screen').scrollTop = 99999; true"); await w.pump(0.5)
    await tap(w, "#next"); await w.pump(1.2)
    sc = await w.js("[window.scrollY, document.documentElement.scrollTop, document.getElementById('screen').scrollTop]")
    print("SCROLL after Дальше (должно быть 0):", sc)
    await step(w, "08_quiz_next")
    # двойной тап по варианту: засчитывается один ответ, без ошибок
    r = await rect(w, ".opt", 1)
    x = (r[0] + r[2] / 2) * DPR; y = TOP + (r[1] + r[3] / 2) * DPR
    adb("input", "tap", str(int(x)), str(int(y))); adb("input", "tap", str(int(x)), str(int(y)))
    await step(w, "09_quiz_doubletap", wait=2)
    # «Назад» системной кнопкой Android → возврат к списку номеров
    adb("input", "keyevent", "KEYCODE_BACK"); await step(w, "10_back1", wait=1.5)
    print("after back:", (await w.screen_text(80)).replace("\n", " | "))
    adb("input", "keyevent", "KEYCODE_BACK"); await step(w, "11_back2", wait=1.5)
    print("after back2:", (await w.screen_text(80)).replace("\n", " | "))
    await w.s.close()
asyncio.run(main())
