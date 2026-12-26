"""Прокликать КАЖДУЮ задачу банка через настоящий интерфейс приложения (стенд serve.py, временная база).

Квиз: вариант → мгновенный вердикт → пояснение; «как на экзамене»: ввод ответа → «Проверить».
Потом «Полное решение» (открылось с текстом и формулами → закрылось), «Смотреть симуляцию» (сцена рисуется
числами из условия), «Сообщить об ошибке» (форма открылась и закрылась, без отправки), «Дальше».
Ответы чередуются: верный и неверный — вердикт сервера сверяется с банком.
Запуск: python tools/ui_sweep/tasks_check.py   (сам делит задачи на 4 окна, ~1–2 минуты)"""
import asyncio, json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
RUN = r"""(async (items) => {
 const $ = (s) => document.querySelector(s), out = [], errs = [], wait = (ms) => new Promise((r) => setTimeout(r, ms));
 addEventListener('error', (e) => errs.push(e.message)); addEventListener('unhandledrejection', (e) => errs.push('promise ' + (e.reason && e.reason.message || e.reason)));
 const until = async (f, ms = 6000) => { const t = performance.now(); while (performance.now() - t < ms) { const v = f(); if (v) return v; await new Promise((r) => setTimeout(r, 4)); } return null; };
 let bump = 0; const now = Date.now; Date.now = () => now() + bump;    // защита от случайного касания (350 мс) — не ждём её по-настоящему
 const real = window.fetch; window.fetch = async (u, o) => { const r = await real(u, o); if (!String(u).includes('/api/session')) return r;
   const d = await r.json(); d.questions = items.map((x) => x.q); d.fresh = []; d.total = items.length; d.done = 0; return new Response(JSON.stringify(d), { status: 200, headers: { 'Content-Type': 'application/json' } }); };
 let sols = 0, sims = 0;
 $('nav [data-tab=sections]').click(); (await until(() => $('[data-sec]'))).click();
 for (let i = 0; i < items.length; i++) { const { q, right, typed, sol, sim } = items[i]; const say = (m) => out.push(q.id + (q.options ? '' : ' [экзамен]') + ': ' + m);
  if (!(await until(() => $('.progress span') && $('.progress span').textContent.startsWith(i + 1 + ' из')))) { say('задача не открылась'); break; }
  bump += 1000; const good = i % 2 === 0;
  if (q.options) { const os = document.querySelectorAll('.opt'); if (os.length !== q.options.length) say('вариантов ' + os.length); os[good ? right : (right + 1) % q.options.length].click(); }
  else { const v = good ? typed : (q.kind === 'pm' ? ['987', '9'] : q.kind === 'number' ? '98765,4' : '6'); $('#ans').value = q.kind === 'pm' ? v[0] : v; if (q.kind === 'pm') $('#ans2').value = v[1]; $('#check').click(); }
  if (!(await until(() => $('#next')))) { say('нет вердикта: ' + JSON.stringify(window.__alerts)); break; }
  const v = $('.verdict'); if (v.classList.contains('ok') !== good) say(`вердикт «${v.innerText.slice(0, 60)}», а ждали ${good ? 'верно' : 'неверно'}`);
  if (v.innerText.replace(/\s/g, '').length < 20) say('пустое пояснение');
  if (q.options && good && !document.querySelectorAll('.opt')[right].classList.contains('ok')) say('верный вариант не зелёный');
  if (sol) { const b = $('#sol'); if (!b) say('нет кнопки решения'); else { sols++; b.click(); await 0; await new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); const box = $('#solbox'); if (!box.querySelector('.solution') || (box.innerText.trim().length < 40 && !box.querySelector('img'))) say('решение пустое');
     if (box.querySelector('.katex-error')) say('ошибка формулы в решении'); const raw = box.innerText.match(/.{0,20}\$.{0,20}/); if (raw) say('сырой $: ' + raw[0]);
     if (/undefined|NaN/.test(box.innerText)) say('undefined в решении'); if (b.textContent !== 'Скрыть решение') say('подпись кнопки решения'); b.click(); if (box.innerHTML) say('решение не закрылось'); } }
  if (sim) { const b = $('.sim-open'); if (!b) say('нет кнопки симуляции'); else { sims++; b.click(); const c = await until(() => $('.sim-box canvas'), 2000); if (!c) say('симуляция не открылась'); else {
     await wait(120); const g = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let k = 3; k < g.length; k += 40) if (g[k]) n++; if (n < 100) say('сцена пустая'); if (/NaN|undefined/.test($('.sim-box').innerText)) say('NaN в симуляции');
     b.click(); if ($('.sim-box').innerHTML) say('симуляция не закрылась'); } } }
  else if ($('.sim-open')) say('лишняя кнопка симуляции');
  $('#rep').click(); if (!$('#reptext')) say('форма сообщения не открылась'); else { $('#repno').click(); if ($('#reptext')) say('«Отмена» не закрыла форму'); }
  $('#next').click(); }
 const end = await until(() => $('.result .big'), 3000), want = Math.ceil(items.length / 2) + ' из ' + items.length; if (!end || end.textContent !== want) out.push('итог: ' + (end && end.textContent) + ', ждали ' + want);
 return JSON.stringify({ out, errs, sols, sims, alerts: window.__alerts }); })"""

def items():
    from questions import QUESTION_INDEX
    from webapp import server
    def num(v):
        if v and abs(v) < 1e-6: m, e = f"{v:.6e}".split("e"); return m.rstrip("0").rstrip(".").replace(".", ",") + f"·10^{int(e)}"   # иначе округлится до нуля
        return (f"{v:.12f}".rstrip("0").rstrip(".") or "0").replace(".", ",").replace("-0,", "-0,")
    out = []
    for qid, (_, _, q) in QUESTION_INDEX.items():
        if q.get("probnik_only"): continue
        a, b = server.answer_payload(q, True), server.ans.blank_answer(q)
        base = {"right": q["correct"], "sol": bool(a["solution"] or a["solution_images"]), "sim": bool(a["sim"])}
        out.append({**base, "q": server.question_payload(qid, "quiz")})
        if b:
            v = b["value"]
            out.append({**base, "q": server.question_payload(qid, "exam"), "typed": [num(x) for x in v] if b["kind"] == "pm" else num(v) if b["kind"] == "number" else str(v)})
    return out

async def shard(k, n):
    from cdp import Browser
    part, res, i = items()[k::n], {"out": [], "errs": [], "sols": 0, "sims": 0, "alerts": []}, 0
    b = Browser(); await b.start(390, 844)
    try:
        for i in range(0, len(part), 130):
            await b.goto("http://127.0.0.1:8099/?uid=6001&tgback=1", 2)
            r = await b.js(RUN + "(" + json.dumps(part[i:i + 130], ensure_ascii=False) + ")")
            if not r or r.startswith("JSERR"): res["out"].append(str(r)); continue
            r = json.loads(r)
            for key in res: res[key] += r[key]
    finally: await b.close()
    res["n"] = len(part); print(json.dumps(res, ensure_ascii=False))

async def main():
    n = 4
    ps = [await asyncio.create_subprocess_exec(sys.executable, __file__, str(k), str(n), stdout=asyncio.subprocess.PIPE, env={**os.environ, "CDP_PORT": str(9350 + k)}) for k in range(n)]
    tot, bad = {"n": 0, "sols": 0, "sims": 0}, 0
    for p in ps:
        o = (await p.communicate())[0].decode("utf-8").strip().splitlines()
        if p.returncode or not o: print("окно упало"); bad += 1; continue
        r = json.loads(o[-1]); bad += len(r["out"]) + len(r["errs"]) + len(r["alerts"])
        for x in r["out"] + r["errs"] + r["alerts"]: print("  ", x)
        for key in tot: tot[key] += r[key]
    print(f"экранов задач {tot['n']}, открыто решений {tot['sols']}, симуляций {tot['sims']}; замечаний: {bad}"); sys.exit(bool(bad))
asyncio.run(shard(int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else main())
