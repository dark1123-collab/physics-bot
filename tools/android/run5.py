"""Сложные условия на Android: python run5.py mem|net|bg|rot|font|dark"""
import asyncio, sys, subprocess
from common import *
import common
BAD=[]
def ok(c,n,i=""):
    print(("  ок   " if c else "  СБОЙ ")+n,i,flush=True)
    if not c: BAD.append(n)
def sh(*a): return subprocess.run([ADB,*a],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout.strip()
SCR="document.getElementById('screen').innerText.replace(/\\s+/g,' ').slice(0,160)"
async def heap(w):
    await w.cmd("HeapProfiler.collectGarbage"); await w.pump(.3)
    m=await w.js("performance.memory.usedJSHeapSize"); d=await w.cmd("Memory.getDOMCounters"); return round(m/1e6,1),d["nodes"],d["jsEventListeners"]
async def mem(w):
    ks=await w.js("PhysSims.list.map(x=>x.key)"); r=[]
    for rnd in range(3):
        for k in ks:
            await w.click("nav [data-tab=home]"); await w.pump(.25); await w.click(text="Симуляции"); await w.pump(.3); await w.click(f"[data-sim={k}]"); await w.pump(.35)
        for t in ("sections","probnik","premium","home"): await w.click(f"nav [data-tab={t}]"); await w.pump(.35)
        r.append(await heap(w)); print("круг",rnd+1,"МБ, узлов, слушателей:",r[-1],flush=True)
    ok(r[2][0]-r[1][0]<1.5 and r[2][1]<r[1][1]*1.25,"память не растёт по кругам",f"{r[1]} → {r[2]}")
async def net(w):
    await home(w); await tap(w,text="Квиз"); await w.pump(1); await tap(w,"[data-sec=task04]"); await w.pump(1.2)
    before=await w.js(SCR); sh("shell","cmd","connectivity","airplane-mode","enable"); await w.pump(2); print("onLine",await w.js("navigator.onLine"))
    await tap(w,".opt",0); await step(w,"80_offline_answer",wait=3); print("без сети ответ:",await w.js(SCR+".slice(0,60)+' … '+(document.querySelector('.verdict,.err,.toast,.error')||{}).innerText"))
    await w.click("nav [data-tab=probnik]"); await step(w,"81_offline_tab",wait=2.5); print("без сети вкладка:",await w.js(SCR))
    await w.click("nav [data-tab=home]"); await step(w,"82_offline_home",wait=1.5); print("без сети главная:",await w.js(SCR))
    w.events=[]; sh("shell","cmd","connectivity","airplane-mode","disable"); await asyncio.sleep(6); print("onLine",await w.js("navigator.onLine"))
    await w.click("nav [data-tab=probnik]"); await w.pump(2.5); t=await w.js(SCR); ok("Вариант" in t,"сеть вернулась — вкладка открылась",t[:60]); await step(w,"83_online"); await home(w)
async def bg(w):
    await home(w); await tap(w,text="Симуляции"); await w.pump(1); await tap(w,"[data-sim=pendulum]"); await w.pump(1)
    a=await w.js("document.querySelector('.sim-clock').textContent"); sh("shell","input","keyevent","KEYCODE_HOME"); await asyncio.sleep(5)
    sh("shell","am","start","-n","org.telegram.messenger.web/org.telegram.messenger.DefaultIcon"); await asyncio.sleep(2.5)
    b=await w.js("document.querySelector('.sim-clock')?.textContent"); ok(b is not None,"после сворачивания симуляция на месте",f"{a} → {b}")
    sh("shell","input","keyevent","KEYCODE_POWER"); await asyncio.sleep(2); sh("shell","input","keyevent","KEYCODE_WAKEUP"); sh("shell","wm","dismiss-keyguard"); await asyncio.sleep(2)
    ok(await w.js("!!document.querySelector('.sim-play')"),"после блокировки экрана на месте"); await step(w,"84_resume")
    await home(w); await tap(w,text="Как на экзамене"); await w.pump(1); await tap(w,"[data-sec=task02]"); await w.pump(1.2); await tap(w,"#ans"); await w.pump(1); adb("input","text","12"); await w.pump(.4)
    adb("input","keyevent","KEYCODE_BACK"); await w.pump(.6); sh("shell","input","keyevent","KEYCODE_HOME"); await asyncio.sleep(3); sh("shell","am","start","-n","org.telegram.messenger.web/org.telegram.messenger.DefaultIcon"); await asyncio.sleep(2)
    ok(await w.js("document.getElementById('ans')?.value")=="12","введённый ответ не пропал"); await home(w)
SCREENS=[("home",None,None),("exam","Как на экзамене","[data-sec=task01]"),("quiz","Квиз","[data-sec=task26]"),("sim","Симуляции","[data-sim=loop]"),("cards","Карточки формул","[data-deck]")]
async def walk(w,pre):
    names=[]
    for n,t,s in SCREENS:
        await w.click("nav [data-tab=home]"); await w.pump(.9)
        if t: await w.click(text=t); await w.pump(.9); await w.click(s); await w.pump(1)
        await step(w,f"{pre}_{n}",wait=.4)
    for t in ("sections","probnik","premium"): await w.click(f"nav [data-tab={t}]"); await step(w,f"{pre}_{t}",wait=1.1)
    await w.click("nav [data-tab=home]")
async def rot(w):
    sh("shell","settings","put","system","accelerometer_rotation","0"); sh("shell","settings","put","system","user_rotation","1"); await asyncio.sleep(2.5)
    print(await w.js("[innerWidth,innerHeight]")); await walk(w,"85rot"); sh("shell","settings","put","system","user_rotation","0"); await asyncio.sleep(2); ok((await w.js("innerWidth"))<500,"вернулся в портрет")
async def font(w): await walk(w,"86font")
async def dark(w):
    sh("shell","cmd","uimode","night","yes"); await asyncio.sleep(2.5); print("тема Telegram:",await w.js("[Telegram.WebApp.colorScheme, matchMedia('(prefers-color-scheme: dark)').matches, getComputedStyle(document.body).backgroundColor]")); await walk(w,"87dark"); sh("shell","cmd","uimode","night","no")
async def main():
    w=WV(); await w.connect(); await calibrate(w); await globals()[sys.argv[1]](w); print("СБОЕВ:",len(BAD),BAD); await w.s.close()
asyncio.run(main())
