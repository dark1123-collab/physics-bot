"""Нажать КАЖДУЮ видимую кнопку на каждом экране приложения (стенд serve.py, временная база).

На каждый экран из sweep.FLOWS заходим заново, жмём одну кнопку и смотрим: что-то изменилось (мёртвых кнопок нет),
нет ошибок JS, экран не пустой и проходит CHECK из sweep.py; потом «Назад» Telegram — тоже без ошибок и пустых экранов.
Задачи и симуляции досконально проверяют tasks_check.py и sims_check.py.
Запуск: python tools/ui_sweep/crawl.py [имена экранов через запятую]   (6 окон параллельно)"""
import asyncio, json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
from sweep import FLOWS, CHECK, q
RUN = r"""(async (name, steps) => {
 const out = [], errs = [], scr = document.getElementById('screen'), CHECK = () => %s;
 if (!window.__c) { window.__c = { pend: 0, bump: 0 }; const n = Date.now; Date.now = () => n() + __c.bump; const f = window.fetch; window.fetch = (...a) => { __c.pend++; return f(...a).then(async (r) => new Response(r.status === 204 ? null : await r.arrayBuffer(), { status: r.status, headers: r.headers })).finally(() => setTimeout(() => __c.pend--, 15)); }; }  // ждём ответ целиком, а не только заголовки
 addEventListener('error', (e) => errs.push(e.message)); addEventListener('unhandledrejection', (e) => errs.push('promise ' + (e.reason && e.reason.message || e.reason)));
 const wait = (ms) => new Promise((r) => setTimeout(r, ms));
 const idle = async () => { await wait(25); for (let i = 0; i < 1000 && __c.pend; i++) await wait(10); await wait(10); document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) { a.cancel(); } }); __c.bump += 1000; };
 const enter = async () => { localStorage.clear(); localStorage.setItem('exam', 'ege'); document.querySelector('nav [data-tab=home]').click(); await idle(); for (const s of steps) { if ((0, eval)(s) === false) throw new Error('шаг не выполнился: ' + s.slice(0, 120)); await idle(); } };
 const vis = (e) => e.offsetParent && !e.disabled && e.getBoundingClientRect().width > 0;
 const list = () => [...document.querySelectorAll('#screen button, #screen a, #screen [data-go], header button, nav button, #screen select, #screen summary')].filter((e) => vis(e) && !e.closest('.sim-live'));
 const sig = (e) => (e.innerText || e.getAttribute('aria-label') || e.id || e.className).replace(/\s+/g, ' ').trim().slice(0, 40);
 const snap = () => document.body.innerHTML.replace(/\d+:\d\d(:\d\d)?/g, '').replace(/<script[\s\S]*?<\/script>/g, '') + '|' + window.__events.length + '|' + window.__alerts.length + '|' + scr.scrollTop + '|' + (document.activeElement && document.activeElement.id);
 await enter(); const cls = list().map((e) => e.className), names = list().map(sig); const late = (s) => /Сдать|Заверш|сброс|удал|заново/i.test(s);
 const order = names.map((s, i) => i).sort((a, b) => late(names[a]) - late(names[b])); let n = 0, gone = 0;
 for (const i of order) { await enter(); const l = list(), b = l[i] && (sig(l[i]) === names[i] || (l[i].className === cls[i] && l.length === names.length)) ? l[i] : l.find((e) => sig(e) === names[i]);
  if (!b) { gone++; continue; }
  const say = (m) => out.push(`${name} → «${names[i]}»: ${m}`), on = b.classList.contains('on') || b.classList.contains('cur') || (names[i].length < 3 && name.startsWith('profile')) || b.getAttribute('aria-pressed') === 'true', before = snap(), e0 = errs.length, a0 = window.__alerts.length;
  b.click(); n++; await idle(); if (snap() === before && !on) { await wait(400); if (snap() === before) say('ничего не произошло'); }
  if (errs.length > e0) say('ошибка: ' + errs.slice(e0).join('; '));
  const al = window.__alerts.slice(a0).filter((x) => !x.startsWith('confirm:')); if (al.length && !al[0].startsWith('Ошибок пока нет')) say('сообщение: ' + al.join('; ').slice(0, 120));
  if (scr.innerText.trim().length < 15) say('пустой экран'); if (/Не получилось загрузить/.test(scr.innerText)) say('не загрузилось');
  const bad = CHECK(); if (bad.length) say(bad.slice(0, 3).join(' · '));
  const bk = window.Telegram.WebApp.BackButton, shown = window.__events.filter((x) => x.startsWith('back:')).pop() === 'back:show';
  if (shown && bk.cb) { const e1 = errs.length, h = scr.innerHTML; bk.cb(); await idle(); if (errs.length > e1) say('«Назад»: ' + errs.slice(e1).join('; ')); if (scr.innerText.trim().length < 15) say('«Назад» → пустой экран'); if (scr.innerHTML === h) say('«Назад» не сработал'); } }
 return JSON.stringify({ out, n, gone, all: names.length }); })""" % CHECK

async def main():
    want = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    todo, uid = [], 6100
    for name, u, steps in FLOWS:
        if want and name not in want or not want and name.startswith("sim-") and name != "sim-loop": continue
        if u == 6001: u, uid = uid, uid + 1
        if name == "sections-ege": steps = steps + [q("[data-track=ege]")]
        if name.startswith("probnik"): steps = [x.replace("document.querySelector(\"#cont\")", "(document.querySelector('#cont') || document.querySelector('[data-var]'))") for x in steps]
        todo.append((name, u, steps))
    todo.sort(key=lambda f: not f[0].startswith(("probnik", "profile", "admin", "plan", "sections")))   # длинные — первыми
    n = bad = 0
    async def worker(port):
        nonlocal n, bad
        b = Browser(); await b.start(390, 844, port)
        try:
            while todo:
                name, u, steps = todo.pop(0)
                await b.goto(f"http://127.0.0.1:8099/?uid={u}&tgback=1", 2)
                r = await b.js(RUN + "(" + json.dumps(name) + "," + json.dumps(steps) + ")")
                if not r or r.startswith("JSERR"): print("СБОЙ", name, str(r)[:500], flush=True); bad += 1; continue
                r = json.loads(r); n += r["n"]; bad += len(r["out"])
                print(f"{name}: кнопок {r['all']}, нажато {r['n']}" + (f", не нашлись при повторном входе {r['gone']}" if r["gone"] else ""), *r["out"], sep="\n     ", flush=True)
        finally: await b.close()
    await asyncio.gather(*(worker(9360 + i) for i in range(6)))
    print(f"нажато кнопок: {n}; замечаний: {bad}"); sys.exit(bool(bad))
if __name__ == "__main__": asyncio.run(main())
