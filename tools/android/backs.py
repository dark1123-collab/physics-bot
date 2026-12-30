"""«Назад» с корня «Заданий»: разные паузы и способы попасть на вкладку."""
import asyncio
from common import *
ST="[document.querySelector('#title, h1')?.innerText, Telegram.WebApp.BackButton.isVisible]"
async def m():
    w=WV(); await w.connect(); await calibrate(w)
    for pause in (.4,.8,1.2,2.5):
        for tab in ("sections","probnik","premium"):
            r=[]
            for _ in range(3):
                await home(w); await tap(w,f"nav [data-tab={tab}]"); await w.pump(pause); a=await w.js(ST); adb("input","keyevent","KEYCODE_BACK"); await asyncio.sleep(1.2); b=await w.js(ST); r.append((a,b[0]))
            print(pause,tab,r,flush=True)
    await w.s.close()
asyncio.run(m())
