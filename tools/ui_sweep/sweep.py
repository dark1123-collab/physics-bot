"""Обход всех экранов на разных ширинах: вылезание за край, битые картинки, сырые $, undefined/NaN, мелкие кнопки, ошибки JS."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
CHECK = r"""(() => {
 const W = innerWidth, out = [], scr = document.getElementById('screen');
 const scrollX = (el) => { for (let p = el.parentElement; p && p !== scr; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return true; } return false; };
 if (document.documentElement.scrollWidth > W + 1) out.push('PAGE-SCROLLX ' + document.documentElement.scrollWidth);
 for (const el of scr.querySelectorAll('*')) { const r = el.getBoundingClientRect();
   if (r.width && r.height && (r.right > W + 1 || r.left < -1) && !scrollX(el)) { out.push('OVERFLOW ' + el.tagName + '.' + String(el.className).slice(0, 30) + ' right=' + Math.round(r.right) + ' «' + (el.innerText || '').replace(/\s+/g, ' ').slice(0, 40) + '»'); } }
 for (const im of scr.querySelectorAll('img')) if (im.complete && !im.naturalWidth) out.push('BROKEN-IMG ' + im.getAttribute('src'));
 const txt = scr.innerText; const m = txt.match(/.{0,30}(\bundefined\b|\bNaN\b|\bnull\b|\[object).{0,30}/); if (m) out.push('BAD-TEXT ' + m[0].replace(/\s+/g, ' '));
 const w = document.createTreeWalker(scr, NodeFilter.SHOW_TEXT); let n;
 while ((n = w.nextNode())) { if (n.nodeValue.includes('$') && !n.parentElement.closest('.katex, input, textarea, script')) { out.push('RAW-$ ' + n.nodeValue.replace(/\s+/g, ' ').slice(0, 70)); break; } }
 for (const e of scr.querySelectorAll('.katex-error')) out.push('KATEX-ERR ' + (e.getAttribute('title') || '').slice(0, 70));
 for (const b of scr.querySelectorAll('button')) { const r = b.getBoundingClientRect(); if (r.width && r.height < 32 && !b.matches('.linkbtn, .ad-bar')) out.push('SMALL-BTN h=' + Math.round(r.height) + ' «' + (b.innerText || b.className).replace(/\s+/g, ' ').slice(0, 24) + '»'); }
 return [...new Set(out)].slice(0, 12);
})()"""
CLICK = "(t => { const e = [...document.querySelectorAll('button, .menu-btn, .row-btn, [data-sec], [data-sim], [data-go]')].find(x => x.offsetParent && x.innerText.includes(t)); if (e) { e.click(); return true; } return false; })(%s)"
def ck(t): return CLICK % json.dumps(t)
def q(sel): return f"(() => {{ const e = document.querySelector({json.dumps(sel)}); if (e) {{ e.click(); return true; }} return false; }})()"
HOME = "http://127.0.0.1:8099/?uid={uid}&tgback=1"
FLOWS = [
  ("home", 6001, []),
  ("sections-ege", 6001, [q("nav [data-tab=sections]")]),
  ("sections-oge", 6001, [q("nav [data-tab=sections]"), q("[data-track=oge]")]),
  ("sections-7-9", 6001, [q("nav [data-tab=sections]"), q("[data-track=grades_7_9]")]),
  ("quiz-q", 6001, [ck("Квиз"), q("[data-sec=task26]")]),
  ("quiz-verdict", 6001, [ck("Квиз"), q("[data-sec=task26]"), q(".opt")]),
  ("quiz-solution", 6001, [ck("Квиз"), q("[data-sec=task26]"), q(".opt"), q("#sol")]),
  ("exam-q", 6001, [ck("Как на экзамене"), q("[data-sec=task05]")]),
  ("exam-verdict", 6001, [ck("Как на экзамене"), q("[data-sec=task01]"), "(()=>{const i=document.getElementById('ans'); if(i){i.value='-1,5'; document.getElementById('check').click();} return !!i})()"]),
  ("exam-pm", 6001, [ck("Как на экзамене"), q("[data-sec=task19]")]),
  ("oge-q", 6001, [q("nav [data-tab=sections]"), q("[data-track=oge]"), q("[data-sec]"), q(".opt")]),
  ("daily", 6001, [q("#daily")]),
  ("daily-answer", 6001, [q("#daily"), q(".opt")]),
  ("plan", 6001, [ck("Мой план")]),
  ("cards", 6001, [ck("Карточки формул")]),
  ("cards-deck", 6001, [ck("Карточки формул"), q("[data-deck]")]),
  ("cards-run", 6001, [ck("Карточки формул"), q("[data-deck]"), ck("Учить"), q("#flip")]),
  ("cards-choose", 6001, [ck("Карточки формул"), q("[data-deck]"), ck("Проверка"), q(".opt")]),
  ("sims", 6001, [ck("Симуляции")]),
  ("ach", 6001, [ck("Достижения")]),
  ("profile", 6001, [q("#me")]),
  ("profile-edit", 6001, [q("#me"), q("#pedit")]),
  ("profile-oge", 6001, [q("#me"), q("[data-exam=oge]")]),
  ("scale", 6001, [q("#me"), q("#pscale")]),
  ("probnik", 6001, [q("nav [data-tab=probnik]")]),
  ("probnik-task", 6001, [q("nav [data-tab=probnik]"), q("[data-var]")]),
  ("probnik-busy", 6001, [q("nav [data-tab=probnik]"), "(()=>{const v=document.querySelectorAll('[data-var]'); v[v.length-1].click(); return true})()"]),
  ("probnik-sheet", 6001, [q("nav [data-tab=probnik]"), q("#cont"), "(()=>{const c=[...document.querySelectorAll('.chip')]; c[c.length-1].click(); return true})()", q("#next")]),
  ("premium", 6001, [q("nav [data-tab=premium]")]),
  ("premium-free", 7801, [q("nav [data-tab=premium]")]),
  ("home-free", 7802, []),
  ("sims-free", 7803, [ck("Симуляции")]),
  ("probnik-free", 7804, [q("nav [data-tab=probnik]")]),
  ("admin", 881618387, [q("#me"), q("#padmin")]),
]
SIMS = ["hemisphere", "ballistic", "pendulum", "spring", "incline", "projectile", "loop", "pulley", "buoyancy", "circle", "collide", "explode", "board", "lever"]
for s in SIMS: FLOWS.append((f"sim-{s}", 6001, [ck("Симуляции"), q(f"[data-sim={s}]")]))
async def run(w, h, only=None):
    b = Browser(); await b.start(w, h)
    found = {}
    for name, uid, steps in FLOWS:
        if only and name not in only: continue
        await b.goto(HOME.format(uid=uid), 2.2)
        ok = True
        for st in steps:
            for _ in range(20):   # кнопка может появиться позже (сеть, загруженная машина)
                r = await b.js(st)
                if r is not False: break
                await asyncio.sleep(0.4)
            if r is False or (isinstance(r, str) and r.startswith("JSERR")): ok = False; break
            await asyncio.sleep(0.9)
        await asyncio.sleep(0.5)
        probs = await b.js(CHECK) if ok else [f"STEP-FAILED {r} на шаге {st[:90]} | экран: " + str(await b.text())[:120]]
        ev = json.loads(await b.js("JSON.stringify(window.__events||[])"))
        probs += [e for e in ev if e.startswith("ERR")]
        if probs: found[name] = probs
        if name in ("home", "quiz-solution", "probnik-task", "admin", "sim-lever") or probs:
            await b.shot(f"sw_{w}_{name}")
    await b.close()
    return found
async def main():
    widths = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [320, 390, 430]
    only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    for w in widths:
        found = await run(w, 760 if w == 320 else 860, only)
        print(f"===== {w}px: проблем на {len(found)} экранах", flush=True)
        for k, v in found.items():
            print(" ", k); [print("    ", x) for x in v]
if __name__ == "__main__": asyncio.run(main())
