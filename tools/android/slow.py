"""Медленная сеть средствами WebView: задержка 600 мс, 30 КБ/с."""
import asyncio, time
from common import *
async def until(w,e,t=40):
    s=time.time()
    while time.time()-s<t:
        try:
            if await w.js(e) is True: return round(time.time()-s,1)
        except Exception: pass
        await w.pump(.1)
READY="!document.querySelector('.skel') && document.getElementById('screen').innerText.length>60"
async def m():
    w=WV(); await w.connect(); await calibrate(w); w.events=[]
    await w.cmd("Network.enable"); await w.cmd("Network.emulateNetworkConditions",offline=False,latency=600,downloadThroughput=30000,uploadThroughput=15000)
    t=time.time(); await w.js("fetch('/api/me?x='+Date.now()).then(r=>r.text())"); print("замедление действует, запрос с:",round(time.time()-t,1))
    await w.js("window.__old=1;setTimeout(()=>location.reload(),50);true"); t=time.time()
    print("открытие заново, с:",await until(w,"!window.__old && !!document.querySelector('nav [data-tab=home]') && "+READY,55)); await step(w,"97_slow_home",wait=.3)
    for tab in ("sections","probnik","premium","home"):
        await w.click(f"nav [data-tab={tab}]"); await w.pump(.1); f=await w.js("!!document.querySelector('.skel') || document.getElementById('screen').innerText.length>20"); print(tab,"сразу не пусто:",f,"готово за",await until(w,READY))
    await w.click(text="Квиз"); await until(w,"!!document.querySelector('[data-sec=task04]')"); await w.click("[data-sec=task04]"); print("задача за",await until(w,"!!document.querySelector('.opt')"))
    await w.js("window.__n=0;const f=window.fetch;window.fetch=function(u){if(String(u).includes('/api/answer'))window.__n++;return f.apply(this,arguments)};true"); await w.pump(.5)
    r=await rect(w,".opt",0); import common; x=str(int((r[0]+r[2]/2)*DPR)); y=str(int(common.TOP+(r[1]+r[3]/2)*DPR))
    adb(f"input tap {x} {y}; input tap {x} {y}; input tap {x} {y}"); await w.pump(3); print("3 касания → запросов ответа:",await w.js("window.__n")); await step(w,"97_slow_answer",wait=.2)
    await w.cmd("Network.emulateNetworkConditions",offline=False,latency=0,downloadThroughput=-1,uploadThroughput=-1); await home(w); await w.s.close()
asyncio.run(m())
