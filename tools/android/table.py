"""Задачи с таблицей данных: ставим их первыми в списке (только в этом окне) и смотрим вёрстку."""
import asyncio
from common import *
async def m():
    w=WV(); await w.connect(); await calibrate(w)
    await w.js("""(()=>{const f=window.fetch;window.fetch=async function(u,o){const r=await f.call(this,u,o);if(!String(u).includes('/api/session'))return r;
      const d=await r.json();const k=q=>/<(code|pre)>[^<]*\\n/.test(JSON.parse('"'+'"').concat(q.text||''))?0:1;d.questions.sort((a,b)=>k(a)-k(b));return new Response(JSON.stringify(d),{status:r.status,headers:{'Content-Type':'application/json'}})};return true})()""")
    for sec in ("task02","task04","task05","task07","task14","task20"):
        await home(w); await w.click(text="Квиз"); await w.pump(.8); await w.click(f"[data-sec={sec}]"); await w.pump(1.3)
        print(sec,await w.js("(()=>{const t=document.querySelector('.q-table');if(!t)return document.querySelector('.q-text')?.innerHTML.slice(0,160);t.scrollIntoView({block:'center'});const b=t.getBoundingClientRect(),p=t.parentNode;return [t.innerText.slice(0,130),Math.round(b.left),Math.round(b.right),innerWidth,p.scrollWidth>p.clientWidth?'листается':'помещается']})()")); await step(w,"97_"+sec,wait=.4)
    await w.js("location.reload();true"); await asyncio.sleep(1); await w.s.close()
asyncio.run(m())
