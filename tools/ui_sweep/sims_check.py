"""Проверка симуляций (нужен запущенный стенд serve.py): крайние значения всех величин, NaN, наложения подписей,
конец опыта против формул, а затем живые кнопки, ползунки и перемотка на экране приложения.
Запуск: python tools/ui_sweep/sims_check.py [ключ,ключ]"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Browser
MODEL = r"""(async (keys) => { await document.fonts.ready; const P = window.PhysSims, [W, H] = P._size, out = [], stat = {};
 const bad = (k, p, m) => { const s = k + ' ' + JSON.stringify(p) + ': ' + m; if (out.filter((x) => x.startsWith(k + ' ')).length < 8) out.push(s); };
 for (const s of P._sims) { if (keys && !keys.includes(s.key)) continue;
  const vals = s.params.map((q) => q.options ? [0, 1] : [q.min, q.value, q.max]); let combos = [[]];
  for (const v of vals) combos = combos.flatMap((c) => v.map((x) => [...c, x]));
  let longest = 0; stat[s.key] = combos.length;
  for (const c of combos) { const p = {}; s.params.forEach((q, i) => (p[q.id] = c[i]));
   try {
    const r = s.results(p), text = JSON.stringify(r); const m0 = text.match(/.{0,30}(NaN|undefined|Infinity|∞|null).{0,20}/); if (m0) bad(s.key, p, 'разбор: ' + m0[0]);
    const m = s.create({ ...p }), end = m.endless ? 4 : P._forward(s.create({ ...p }), 60, 0.004).t; longest = Math.max(longest, end);
    if (!m.endless && end > 25) bad(s.key, p, 'опыт идёт ' + end.toFixed(1) + ' с');
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); g._cam = {}; g._f = 1;
    for (const f of ['moveTo', 'lineTo', 'arc', 'fillText', 'rect', 'fillRect', 'translate', 'quadraticCurveTo', 'ellipse']) { const o = g[f].bind(g); g[f] = (...a) => { if (a.some((x) => typeof x === 'number' && !isFinite(x))) throw new Error('не число в ' + f); return o(...a); }; }
    let t0 = -1; const seen = new Set();
    for (const f of [0, .06, .12, .18, .25, .32, .4, .47, .55, .62, .7, .77, .85, .9, .95, 1]) { P._forward(m, f * end, 0.002); if (f === 1 && !m.endless) P._forward(m, 60, 0.002);
     if (!(m.t >= t0)) bad(s.key, p, 'время идёт назад'); t0 = m.t; g._now = []; m.draw(g); g._was = g._now; g._now = []; g._labels = []; m.draw(g);
     const L = g._labels; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const [a, x1, y1, w1] = L[i], [b, x2, y2, w2] = L[j];
      const ox = Math.min(x1 + w1, x2 + w2) - Math.max(x1, x2), oy = 12 - Math.abs(y1 - y2); const id = a.replace(/[\d,−]+/g, '#') + '|' + b.replace(/[\d,−]+/g, '#');
      if (ox > 3 && oy > 3 && !seen.has(id)) { seen.add(id); bad(s.key, p, `подписи «${a}» и «${b}» налезли при t=${m.t.toFixed(2)}`); } } }
    if (!m.endless && !m.done) bad(s.key, p, 'не доехал до конца');
    const sv = s.solve(p), e = m.end || {}, near = (a, b, n) => { if (isFinite(b) && Math.abs(a - b) > 0.02 * Math.max(0.5, Math.abs(b))) bad(s.key, p, `${n}: модель ${a}, формула ${b}`); };
    if (s.key === 'hemisphere') near(e.x, sv.land, 'дальность'); if (s.key === 'projectile') { near(e.x, sv.L, 'дальность'); near(e.t, sv.t, 'время'); }
    if (s.key === 'incline' && sv.slides) near(e.v, sv.v, 'скорость'); if (s.key === 'pulley' && sv.moves) near(e.v, sv.v, 'скорость');
   } catch (e) { bad(s.key, p, 'ОШИБКА ' + e.stack.slice(0, 160)); } }
  stat[s.key] += ' набора, до ' + longest.toFixed(1) + ' с'; await new Promise((r) => setTimeout(r)); }
 return JSON.stringify({ out, stat }); })"""
UI = r"""(async (key) => { const out = [], $ = (s) => document.querySelector(s), all = (s) => [...document.querySelectorAll(s)], wait = (ms) => new Promise((r) => setTimeout(r, ms));
 const say = (m) => out.push(key + ': ' + m), sim = window.PhysSims._sims.find((x) => x.key === key);
 const clock = () => parseFloat(($('.sim-clock').textContent.match(/[\d,]+/) || ['0'])[0].replace(',', '.')), px = () => $('.sim-canvas').toDataURL().length + ':' + $('.sim-canvas').toDataURL().slice(3000, 9000);
 if (!$('.sim-play')) return JSON.stringify([key + ': экран не открылся']);
 await wait(250); const still = $('.sim-play').disabled; let a = px();
 if (still && key === 'lever') { const s = $('[data-p="m2"]'); s.value = 0.8; s.dispatchEvent(new Event('input')); await wait(200); if ($('.sim-play').disabled) say('равновесие нарушено, а кнопки не включились'); a = '';} await wait(200); if (px() === a && !/Ещё раз/.test($('.sim-play').textContent)) say('картинка не движется');
 const play = $('.sim-play');
 if (/Пауза/.test(play.textContent)) { play.click(); await wait(450); a = px(); const c = clock(); await wait(200); if (px() !== a) say('на паузе картинка движется'); if (clock() !== c) say('на паузе идёт время'); if (!/Дальше/.test(play.textContent)) say('нет кнопки «Дальше»');
  play.click(); await wait(250); if (px() === a) say('после паузы не поехало'); }
 $('.sim-slow').click(); if (!$('.sim-slow').classList.contains('on')) say('«Медленно» не включилось'); $('.sim-slow').click();
 // ползунок: значение и ответ меняются, время не прыгает назад
 for (const q of sim.params) { $('.sim-reset').click(); await wait(180);
  if (q.options) { const bs = all(`[data-c="${q.id}"]`); if (bs.length !== q.options.length) say('нет выбора ' + q.id); for (const b of [bs[1], bs[0]]) { b.click(); await wait(120); if (!b.classList.contains('on')) say('выбор не переключился'); } continue; }
  const inp = $(`[data-p="${q.id}"]`), v = $(`[data-v="${q.id}"]`), was = v.textContent, res = $('.sim-res').innerText, seek = $('.sim-seek');
  let prev = clock(), back = 0; for (let i = 1; i <= 8; i++) { inp.value = q.min + (q.max - q.min) * i / 8; inp.dispatchEvent(new Event('input')); await wait(25); const c = clock(); if (c < prev - 0.35) back = [prev, c]; prev = c; }
  await wait(260); if (v.textContent === was && q.value !== q.max) say('число не меняется: ' + q.id); if ($('.sim-res').innerText === res && q.value !== q.max && !['m', 'M', 'mu'].includes(q.id) && !(key === 'lever' && 'ab'.includes(q.id))) say('ответ не меняется от ' + q.id);
  if (back) say(`время отскочило назад при движении «${q.id}»: ${back}`);
  const plus = $(`[data-s="${q.id}"][data-d="1"]`), minus = $(`[data-s="${q.id}"][data-d="-1"]`); if (!plus.disabled) say('«+» активен на максимуме ' + q.id);
  const w = v.textContent; minus.click(); if (v.textContent === w) say('«−» не работает ' + q.id); plus.click(); if (v.textContent !== w) say('«+» не вернул значение ' + q.id);
  inp.value = q.value; inp.dispatchEvent(new Event('input')); }
 await wait(400); if (key === 'lever') { const s = $('[data-p="m2"]'); s.value = 0.8; s.dispatchEvent(new Event('input')); await wait(400); }
 $('.sim-reset').click(); await wait(100);
 if (!$('.sim-time').classList.contains('endless')) { const s = $('.sim-seek'); s.value = 500; s.dispatchEvent(new Event('input')); await wait(150); if (Math.abs(s.value - 500) > 25) say('перемотка не держится: ' + s.value);
  s.value = 1000; s.dispatchEvent(new Event('input')); await wait(150); if (!/Ещё раз/.test(play.textContent)) say('в конце нет «Ещё раз»'); play.click(); await wait(250); if (!/Пауза/.test(play.textContent)) say('«Ещё раз» не запускает'); if (+s.value > 700) say('повтор не с начала'); }
 if (/NaN|undefined/.test($('#screen').innerText)) say('NaN на экране'); if (all('.katex-error').length) say('ошибка формулы');
 return JSON.stringify(out); })"""

async def main():
    keys = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    b = Browser(); await b.start(390, 844); n = 0
    try:
        await b.goto("http://127.0.0.1:8099/?uid=6001&tgback=1", 3)
        await b.js("window.__errs = []; addEventListener('error', (e) => __errs.push(e.message)); addEventListener('unhandledrejection', (e) => __errs.push('promise ' + e.reason)); 1")
        r = await b.js(MODEL + "(" + json.dumps(keys) + ")")
        if r.startswith("JSERR"): print(r); n += 1
        else:
            r = json.loads(r); n += len(r["out"]); print(*r["out"], sep="\n"); print(r["stat"])
        for k in keys or json.loads(await b.js("JSON.stringify(PhysSims.list.map(x => x.key))")):
            await b.js("document.querySelector('nav [data-tab=home]').click()"); await asyncio.sleep(0.5)
            await b.click_text("Симуляции", "button, .menu-btn", 0.2)
            for _ in range(30):   # список и сцена могут открыться не сразу
                if await b.js(f"(() => {{ if (document.querySelector('.sim-play')) return true; const e = document.querySelector('[data-sim={k}]'); if (e) e.click(); return false; }})()"): break
                await asyncio.sleep(0.2)
            r = await b.js(UI + "(" + json.dumps(k) + ")")
            bad = [r] if r.startswith("JSERR") else json.loads(r)
            n += len(bad); print(k, bad or "ок", flush=True)
        e = json.loads(await b.js("JSON.stringify(window.__errs)")); n += len(e); print("ошибки JS:", e)
    finally: await b.close()
    print("ИТОГО замечаний:", n); sys.exit(bool(n))
asyncio.run(main())
