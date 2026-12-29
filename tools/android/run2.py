import asyncio
from common import *
async def main():
    adb("input", "tap", "500", "2257"); await asyncio.sleep(2.5)   # развернуть свёрнутое мини-приложение
    w = WV(); await w.connect(); await calibrate(w)
    await home(w)
    # как на экзамене: поле ввода, настоящая клавиатура
    await tap(w, text="Как на экзамене"); await w.pump(1.2)
    await tap(w, "[data-sec=task01]"); await step(w, "20_exam_q")
    await tap(w, "#ans"); await asyncio.sleep(1.5)
    kb = await w.js("[innerHeight, window.visualViewport ? Math.round(visualViewport.height) : null, document.activeElement && document.activeElement.id]")
    print("keyboard: innerHeight, visualViewport, focus =", kb)
    await step(w, "21_exam_keyboard")
    adb("input", "text", "1,5"); await asyncio.sleep(0.6)
    print("typed value:", await w.js("document.getElementById('ans') && document.getElementById('ans').value"))
    adb("input", "keyevent", "KEYCODE_ENTER"); await step(w, "22_exam_verdict", wait=2)
    kb2 = await w.js("[innerHeight, document.activeElement && document.activeElement.tagName, window.scrollY]")
    print("after enter:", kb2)
    # работа над ошибками
    await home(w); await tap(w, text="Работа над ошибками"); await step(w, "23_mistakes", wait=1.5)
    if await tap(w, ".opt", 0): await step(w, "24_mistakes_answer", wait=2)
    # мой план
    await home(w); await tap(w, text="Мой план"); await step(w, "25_plan", wait=1.5)
    # задача дня
    await home(w); await tap(w, "#daily"); await step(w, "26_daily", wait=1.5)
    if await tap(w, ".opt", 0): await step(w, "27_daily_answer", wait=2)
    # карточки
    await home(w); await tap(w, text="Карточки формул"); await step(w, "28_cards", wait=1.5)
    await tap(w, "[data-deck]"); await step(w, "29_cards_deck")
    await tap(w, text="Учить"); await w.pump(1); await tap(w, "#flip"); await step(w, "30_cards_flip")
    adb("input", "keyevent", "KEYCODE_BACK"); await w.pump(1.2)
    await tap(w, text="Проверка"); await w.pump(1); await tap(w, ".opt", 0); await step(w, "31_cards_choose")
    # симуляции
    await home(w); await tap(w, text="Симуляции"); await step(w, "32_sims", wait=1.5)
    for s in ("hemisphere", "pulley", "lever"):
        if await tap(w, f"[data-sim={s}]"):
            await w.pump(1.5)
            fps = await w.js("new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(f); else r(Math.round(n / 2)); }; requestAnimationFrame(f); })")
            print(f"sim {s}: ~{fps} кадров/с")
            await step(w, f"33_sim_{s}")
            adb("input", "keyevent", "KEYCODE_BACK"); await w.pump(1.2)
    # достижения, профиль, шкала, админ
    await home(w); await tap(w, text="Достижения"); await step(w, "34_ach", wait=1.5)
    await home(w); await tap(w, "#me"); await step(w, "35_profile", wait=1.5)
    await tap(w, "#pscale"); await step(w, "36_scale")
    adb("input", "keyevent", "KEYCODE_BACK"); await w.pump(1.2)
    await tap(w, "#padmin"); await step(w, "37_admin", wait=2.5)
    adb("input", "keyevent", "KEYCODE_BACK"); await w.pump(1.2)
    # пробник и Premium (без старта варианта и без покупки)
    await tap(w, "nav [data-tab=probnik]"); await step(w, "38_probnik", wait=1.5)
    await tap(w, "[data-exam=oge]") or await tap(w, text="ОГЭ"); await step(w, "39_probnik_oge", wait=1.2)
    await tap(w, "nav [data-tab=premium]"); await step(w, "40_premium", wait=1.5)
    await home(w)
    await w.s.close()
asyncio.run(main())
