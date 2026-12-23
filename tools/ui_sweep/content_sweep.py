"""Отрисовка ВСЕХ задач банка в настоящем браузере — так, как их показывает мини-приложение.

Для каждой задачи (квиз и «как на экзамене») на экран кладётся: рисунок, условие, варианты ответа,
пояснение к ответу и полное решение — тем же кодом разметки (rich/preTable/esc из app.js) и тем же KaTeX.
Ищем: ошибки KaTeX, неотрисованные «$», вылезание за край экрана, формулы шире экрана (их приходится
листать вбок), «undefined/NaN» в тексте, пустые варианты, отсутствующие файлы картинок.

1. Стенд: python tools/ui_sweep/serve.py
2. python tools/ui_sweep/content_sweep.py [ширины, по умолчанию 320,390]
Код выхода 1 — есть ошибки (широкие формулы — только предупреждение).
"""
import asyncio, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
from cdp import Browser
from questions import QUESTION_INDEX
from webapp import server

APP_JS = open(os.path.join(ROOT, "webapp", "static", "app.js"), encoding="utf-8").read()
# те же функции разметки, что в приложении (без копий кода: вырезаем из app.js)
HELPERS = APP_JS[APP_JS.index("  function fitMath("):APP_JS.index("  // рисунок задачи")]

def payloads():
    out, missing = [], []
    for qid, (track, sec, q) in QUESTION_INDEX.items():
        for p in [q.get("image"), q.get("solution_image"), *(q.get("solution_images") or [])]:
            if p and not os.path.exists(os.path.join(ROOT, p)): missing.append(f"{qid}: нет файла {p}")
        a = server.answer_payload(q, True)
        modes = ["quiz"] + (["exam"] if server.ans.blank_answer(q) else [])
        for m in modes:
            p = server.question_payload(qid, m)
            out.append({"id": f"{qid}/{m}", "image": p["image"], "size": p["image_size"], "text": p["text"],
                        "options": p["options"], "unit": p.get("unit"), "hint": p.get("hint"),
                        "explanation": a["explanation"], "correct_text": a["correct_text"],
                        "solution": a["solution"] or "", "sol_images": a["solution_images"]})
    return out, missing

RUN = r"""(async (items) => {
%s
  const scr = document.getElementById('screen'), W = innerWidth, res = {};
  const add = (id, s) => { (res[id] = res[id] || []).push(s); };
  for (const q of items) {
    const longOpts = q.options && q.options.some((o) => o.replace(/\\[a-zA-Z]+|[{}$^_]/g, "").length > 16);
    scr.innerHTML = `<div class="card">${q.image ? `<img class="q-img" src="${esc(q.image)}"${q.size ? ` width="${q.size[0]}" height="${q.size[1]}"` : ""}>` : ""}
        <div class="q-text">${rich(q.text)}</div></div>
      ${q.options ? `<div class="opts ${longOpts ? "one" : ""}">${q.options.map((o) => `<button class="opt">${esc(o)}</button>`).join("")}</div>`
                  : `<div class="card"><div class="muted">${esc(q.unit || "")}</div><div class="muted">${esc(q.hint || "")}</div></div>`}
      <div class="verdict ok"><b>Верно!</b> Правильный ответ: <b>${esc(q.correct_text)}</b><br>${rich(q.explanation)}</div>
      ${q.solution ? `<div class="card solution">${rich(q.solution)}</div>` : ""}`;
    renderMathInElement(scr, { delimiters: [{ left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }],
                               throwOnError: false, ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "input"] });
    fitMath(scr);
    for (const e of scr.querySelectorAll('.katex-error')) add(q.id, 'KATEX-ERR ' + (e.getAttribute('title') || '').slice(0, 90));
    const w = document.createTreeWalker(scr, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) if (n.nodeValue.includes('$') && !n.parentElement.closest('.katex')) { add(q.id, 'RAW-$ ' + n.nodeValue.replace(/\s+/g, ' ').slice(0, 70)); break; }
    const txt = scr.innerText, m = txt.match(/.{0,30}(\bundefined\b|\bNaN\b|\[object).{0,30}/);
    if (m) add(q.id, 'BAD-TEXT ' + m[0].replace(/\s+/g, ' '));
    if (q.options) q.options.forEach((o, k) => { if (!String(o).trim()) add(q.id, 'EMPTY-OPT ' + k); });
    for (const el of scr.querySelectorAll('.opt, .q-text, .verdict, .solution, table, .katex')) {
      const r = el.getBoundingClientRect();
      let clip = false; for (let p = el.parentElement; p && p !== scr; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o !== 'visible') { clip = true; break; } }
      if (r.width && r.right > W + 1 && !clip) { add(q.id, 'OVERFLOW ' + el.className.toString().slice(0, 20) + ' right=' + Math.round(r.right) + ' «' + (el.innerText || '').replace(/\s+/g, ' ').slice(0, 40) + '»'); break; }
    }
    for (const el of scr.querySelectorAll('.katex-display, .opt, .tbl-wrap')) if (el.scrollWidth > el.clientWidth + 2) add(q.id, 'WIDE ' + el.className.toString().slice(0, 16) + ' ' + el.scrollWidth + '>' + el.clientWidth + ' «' + (el.innerText || '').replace(/\s+/g, ' ').slice(0, 40) + '»');
  }
  scr.innerHTML = '';
  return res;
})"""

async def main():
    widths = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [320, 390]
    items, missing = payloads()
    print(f"задач: {len(QUESTION_INDEX)}, экранов (квиз + экзамен): {len(items)}")
    for x in missing: print("  ", x)
    errors = len(missing)
    for w in widths:
        b = Browser(); await b.start(w, 800)
        await b.goto("http://127.0.0.1:8099/?uid=6001", 3)
        found = {}
        for i in range(0, len(items), 200):
            r = await b.js(RUN % HELPERS + "(" + json.dumps(items[i:i + 200], ensure_ascii=False) + ")")
            if isinstance(r, str): print("ОШИБКА СКРИПТА", r); errors += 1; break
            found.update(r)
        await b.close()
        bad = {k: v for k, v in found.items() if any(not s.startswith("WIDE") for s in v)}
        wide = {k: v for k, v in found.items() if k not in bad}
        errors += len(bad)
        print(f"===== {w}px: ошибок на {len(bad)} экранах, широких формул/вариантов (листаются вбок) на {len(wide)}")
        for k, v in list(bad.items()) + list(wide.items()):
            print(" ", k); [print("    ", s) for s in v[:4]]
    sys.exit(1 if errors else 0)

asyncio.run(main())
