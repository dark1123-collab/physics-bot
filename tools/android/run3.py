import asyncio
from common import *
async def main():
    # заново открыть мини-приложение (новая версия после деплоя)
    adb("am", "start", "-a", "android.intent.action.VIEW", "-d", "tg://resolve?domain=physics112_bot\\&startapp", "org.telegram.messenger.web")
    await asyncio.sleep(6)
    w = WV(); await w.connect()
    await w.js("location.reload(); true"); await asyncio.sleep(5)
    await w.s.close(); w = WV(); await w.connect(); await calibrate(w)
    await step(w, "50_home", wait=1.5)
    print("font:", await w.js("document.fonts.ready.then(()=>[document.fonts.check('700 16px Nunito','Ж'), [...document.fonts].filter(f=>f.status=='loaded').length, getComputedStyle(document.body).fontFamily])"))
    print("google requests:", await w.js("performance.getEntriesByType('resource').filter(e=>/googleapis|gstatic/.test(e.name)).length"))
    for tab in ("sections", "probnik", "premium"):
        await tap(w, f"nav [data-tab={tab}]"); await w.pump(1.2)
        adb("input", "keyevent", "KEYCODE_BACK"); await asyncio.sleep(1.5)
        try:
            st = await w.js("[document.querySelector('nav .active, nav [aria-current]')?.dataset.tab, document.querySelector('#title, h1')?.innerText]")
        except Exception as e:
            st = "WEBVIEW GONE " + str(e)[:60]
        print(f"BACK from {tab} root ->", st)
        await step(w, f"51_back_{tab}")
    await home(w)
    await tap(w, text="Как на экзамене"); await w.pump(1.2)
    await tap(w, "[data-sec=task01]"); await w.pump(1.2)
    await tap(w, "#ans"); await asyncio.sleep(1.8)
    print("keyboard: kb class, tabs visible, innerHeight =", await w.js("[document.body.classList.contains('kb'), !!document.querySelector('.tabs')?.offsetParent, innerHeight]"))
    await step(w, "52_exam_keyboard")
    adb("input", "keyevent", "KEYCODE_BACK"); await asyncio.sleep(1.5)   # спрятать клавиатуру
    await w.js("document.activeElement && document.activeElement.blur(); true"); await asyncio.sleep(0.5)
    print("after hide: kb class, tabs visible =", await w.js("[document.body.classList.contains('kb'), !!document.querySelector('.tabs')?.offsetParent]"))
    await step(w, "53_exam_after_kb")
    await home(w)
    await w.s.close()
asyncio.run(main())
