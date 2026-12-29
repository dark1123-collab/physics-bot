import asyncio, json, subprocess, sys, time
sys.path.insert(0, r"C:/Android/run")
from wv import WV, ADB
TOP = 275  # высота шапки Telegram над WebView в пикселях экрана (уточняется calibrate)
DPR = 2.625
REPORT = []
def adb(*a): subprocess.run([ADB, "shell", *a], capture_output=True)
async def rect(w, sel, nth=0, text=None):
    if text is not None:
        expr = "(t => { const e = [...document.querySelectorAll('button, .opt, .menu-btn, .row-btn, [data-sec], [data-go], nav *, input, .chip')].filter(x => x.offsetParent && (x.innerText||'').includes(t))[%d]; if (!e) return null; e.scrollIntoView({block:'center'}); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })(%s)" % (nth, json.dumps(text))
    else:
        expr = "(() => { const e = document.querySelectorAll(%s)[%d]; if (!e) return null; e.scrollIntoView({block:'center'}); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()" % (json.dumps(sel), nth)
    r = await w.js(expr)
    await asyncio.sleep(0.4)
    if r: r = await w.js(expr.replace("e.scrollIntoView({block:'center'}); ", ""))
    if r and not await visible(w, expr):   # накрыт закреплённой сценой или панелью — подвести к нижнему краю
        await w.js(expr.replace("block:'center'", "block:'end'")); await asyncio.sleep(0.4)
        r = await w.js(expr.replace("e.scrollIntoView({block:'center'}); ", ""))
        if not await visible(w, expr): print("  ! накрыт другим элементом:", sel or text, flush=True)
    return r
async def visible(w, expr):
    """Палец в центре элемента попадёт именно в него?"""
    return await w.js(expr.replace("e.scrollIntoView({block:'center'}); ", "").replace("return [r.left, r.top, r.width, r.height];", "const h = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2); return !!h && (e.contains(h) || h.contains(e) && h.closest('button,label') === h);"))
async def tap(w, sel=None, nth=0, text=None):
    """Настоящее касание пальцем (adb input tap) в центр элемента."""
    r = await rect(w, sel, nth, text)
    if not r: return False
    x = (r[0] + r[2] / 2) * DPR; y = TOP + (r[1] + r[3] / 2) * DPR
    adb("input", "tap", str(int(x)), str(int(y)))
    return True
async def calibrate(w):
    global TOP
    if not await w.js("document.visibilityState === 'visible' && !!document.querySelector('nav [data-tab=home]')"): sys.exit("СТОП: приложение не на экране")
    await w.js("window.__tapY = null; document.addEventListener('pointerdown', e => { window.__tapY = e.clientY; }, {capture: true, once: true}); true")
    adb("input", "tap", "540", "1200")
    await asyncio.sleep(0.6)
    y = await w.js("window.__tapY")
    if y is not None: TOP = round(1200 - y * DPR)
    else: sys.exit("СТОП: касание не дошло до приложения — поверх него что-то открыто")
    return TOP
async def step(w, name, shot=True, wait=1.0):
    await w.pump(wait)
    probs = await w.check()
    probs = list(probs or []) + w.events
    w.events = []
    p = w.shot(name) if shot else None
    REPORT.append((name, probs))
    print(f"[{name}] {'OK' if not probs else probs}")
    return p
async def home(w):
    await w.click("nav [data-tab=home]"); await w.pump(1.2)
