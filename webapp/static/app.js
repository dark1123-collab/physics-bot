// Мини-приложение «Физика»: экраны Главная / Задания / Вопрос / Итог / Premium.
// Данные — с сервера (webapp/server.py), авторизация — initData из Telegram.
(function () {
  "use strict";
  const tg = window.Telegram && window.Telegram.WebApp;
  const devUser = new URLSearchParams(location.search).get("dev_user");
  const $screen = document.getElementById("screen");
  const $title = document.getElementById("title");
  const $back = document.getElementById("back");

  const state = { tab: "home", mode: "quiz", track: "ege", tracks: null, me: null, session: null, history: [] };

  if (tg) {
    tg.ready();
    tg.expand();
    try { tg.setHeaderColor("#ffffff"); tg.setBackgroundColor("#f3f5fa"); } catch (e) { /* старый клиент */ }
  }

  // ───── запросы к серверу
  async function api(path, body) {
    const url = devUser ? path + (path.includes("?") ? "&" : "?") + "dev_user=" + devUser : path;
    const opts = { headers: { "X-Init-Data": tg ? tg.initData : "" } };
    if (body) { opts.method = "POST"; opts.body = JSON.stringify(body); opts.headers["Content-Type"] = "application/json"; }
    const r = await fetch(url, opts);
    if (!r.ok) { const err = new Error(await r.text()); err.status = r.status; throw err; }
    return r.json();
  }

  // ───── мелочи
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const rich = (s) => String(s || "").replace(/\n/g, "<br>");  // текст задач — наш HTML (<b>, <i>, <sub>)
  const tone = (pct) => (pct == null ? "" : pct >= 75 ? "g" : pct >= 50 ? "y" : "r");
  const haptic = (kind) => { try { tg && tg.HapticFeedback.notificationOccurred(kind); } catch (e) { /* нет */ } };
  function daysWord(n) {
    if (n % 100 >= 11 && n % 100 <= 14) return "дней";
    if (n % 10 === 1) return "день";
    if (n % 10 >= 2 && n % 10 <= 4) return "дня";
    return "дней";
  }

  function setTitle(t, canBack) {
    $title.textContent = t;
    $back.hidden = !canBack;
    if (tg && tg.BackButton) canBack ? tg.BackButton.show() : tg.BackButton.hide();
  }
  function setTab(tab) {
    state.tab = tab;
    document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
  }
  function render(html) { $screen.innerHTML = html; $screen.scrollTop = 0; }
  function fail(e) { render(`<div class="empty">Не получилось загрузить. ${esc(e.message || e)}</div>`); }

  // ───── Главная
  async function showHome() {
    setTab("home"); setTitle("Физика", false); state.session = null;
    try { state.me = await api("/api/me"); } catch (e) { return fail(e); }
    const me = state.me;
    const pct = me.total ? Math.round((100 * me.correct) / me.total) : 0;
    const streakLine = me.streak
      ? `Серия ${me.streak} ${daysWord(me.streak)} подряд`
      : "Начни серию сегодня";
    const sub = me.today ? `Сегодня решено: ${me.today}. Так держать!` : "Реши хотя бы один вопрос сегодня, чтобы серия росла";
    const weak = me.weak.length ? `<div class="muted">Слабее всего: ${me.weak.map((w) => `${esc(w.title)} — ${w.pct}%`).join(", ")}</div>` : "";
    render(`
      <div class="hero">
        <div style="font-size:15px;font-weight:600">Привет${me.name ? ", " + esc(me.name) : ""}!</div>
        <div class="big">${streakLine}</div>
        <div class="sub">${sub}</div>
      </div>
      <button class="menu-btn" data-go="quiz">
        <span class="ico" style="background:var(--blue-soft)"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3b6cf6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="8" height="7" rx="2"/><rect x="13" y="4" width="8" height="7" rx="2"/><rect x="3" y="13" width="8" height="7" rx="2"/><rect x="13" y="13" width="8" height="7" rx="2"/></svg></span>
        <span><span class="t">Квиз</span><span class="s" style="display:block">4 варианта — быстро потренироваться</span></span>
      </button>
      <button class="menu-btn" data-go="exam">
        <span class="ico" style="background:var(--violet-soft)"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#7c3aed" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13 7l4 4"/></svg></span>
        <span><span class="t">Как на экзамене</span><span class="badge">Premium</span><span class="s" style="display:block">Без вариантов — вписываешь ответ сам${me.exam_left == null ? "" : `<br>Сегодня бесплатно: ${me.exam_left} из ${me.exam_limit}`}</span></span>
      </button>
      <button class="menu-btn" data-go="mistakes">
        <span class="ico" style="background:#ffedd5"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#c2410c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg></span>
        <span><span class="t">Работа над ошибками</span><span class="s" style="display:block">${me.mistakes ? me.mistakes + " вопр. ждут повтора" : "Ошибок нет — отлично!"}</span></span>
      </button>
      <div class="card">
        <div class="h2">Статистика</div>
        <div class="stats">
          <div><b>${me.total}</b><span>решено</span></div>
          <div><b style="color:var(--ok)">${pct}%</b><span>верно</span></div>
          <div><b>${me.longest}</b><span>лучшая серия</span></div>
        </div>
        ${weak}
      </div>`);
    $screen.querySelector('[data-go="quiz"]').onclick = () => { state.mode = "quiz"; showSections(); };
    $screen.querySelector('[data-go="exam"]').onclick = () => { state.mode = "exam"; showSections(); };
    $screen.querySelector('[data-go="mistakes"]').onclick = () => (me.mistakes ? startSession("mistakes") : null);
  }

  // ───── Задания
  async function showSections() {
    setTab("sections"); setTitle("Задания", false); state.session = null;
    if (!state.tracks) {
      render('<div class="loading">Загрузка…</div>');
      try { state.tracks = await api("/api/tracks"); } catch (e) { return fail(e); }
    }
    const track = state.tracks.find((t) => t.key === state.track) || state.tracks[0];
    const exam = state.mode === "exam";
    const numbered = track.sections.filter((s) => s.group);
    let body;
    if (numbered.length) {
      const groups = [["part1", "Часть 1"], ["part2", "Часть 2"]];
      body = groups.map(([g, name]) => {
        const items = numbered.filter((s) => s.group === g);
        if (!items.length) return "";
        return `<div class="group-title">${name}</div><div class="grid">${items.map((s) =>
          `<button class="num ${tone(s.pct)}" data-sec="${esc(s.key)}" aria-label="${esc(s.title)}"><b>${esc(s.button.replace("№", ""))}</b><span>${s.tag ? esc(s.tag) + " " : ""}${s.pct == null ? (s.tag ? "" : "—") : s.pct + "%"}</span></button>`
        ).join("")}</div>`;
      }).join("");
    } else {
      body = track.sections.map((s) =>
        `<button class="row-btn" data-sec="${esc(s.key)}"><span>${esc(s.title)}</span><span class="pill ${tone(s.pct)}">${s.pct == null ? s.count + " вопр." : s.pct + "%"}</span></button>`
      ).join("");
    }
    render(`
      <div class="seg">
        <button data-mode="quiz" class="${exam ? "" : "on"}">Квиз</button>
        <button data-mode="exam" class="${exam ? "on" : ""}">Как на экзамене</button>
      </div>
      <div class="ttabs">${state.tracks.map((t) =>
        `<button data-track="${t.key}" class="${t.key === track.key ? "on" : ""}">${esc(t.title)}</button>`).join("")}</div>
      <div class="muted">${exam
        ? "Вариантов не будет — впишешь число сам, как в бланке. Где ответ не число, останутся варианты." +
          (state.me && state.me.exam_left != null ? ` Бесплатно ${state.me.exam_limit} задач в день, сегодня осталось ${state.me.exam_left}.` : "")
        : "Выбираешь из 4 вариантов."} Цвет — доля верных ответов.</div>
      ${body}`);
    $screen.querySelectorAll("[data-mode]").forEach((b) => (b.onclick = () => { state.mode = b.dataset.mode; showSections(); }));
    $screen.querySelectorAll("[data-track]").forEach((b) => (b.onclick = () => { state.track = b.dataset.track; showSections(); }));
    $screen.querySelectorAll("[data-sec]").forEach((b) => (b.onclick = () => startSession(b.dataset.sec)));
  }

  // ───── Вопросы
  async function startSession(sectionKey) {
    render('<div class="loading">Загрузка…</div>');
    const q = sectionKey === "mistakes"
      ? `/api/session?section=mistakes&mode=${state.mode}`
      : `/api/session?track=${state.track}&section=${encodeURIComponent(sectionKey)}&mode=${state.mode}`;
    let data;
    try { data = await api(q); } catch (e) { return fail(e); }
    if (!data.questions.length) return render('<div class="empty">Здесь пока нет вопросов</div>');
    state.session = { ...data, key: sectionKey, i: 0, right: 0, answered: null };
    state.tracks = null;  // проценты обновятся после захода
    showQuestion();
  }

  function showQuestion() {
    const s = state.session;
    const q = s.questions[s.i];
    const n = s.questions.length;
    setTitle(s.title, true);
    const longOpts = q.options && q.options.some((o) => o.length > 16);
    const limited = !q.options && s.exam_left === 0;
    const answerBlock = limited
      ? `<div class="card" style="gap:12px">
           <div class="h2">Лимит на сегодня исчерпан</div>
           <div class="muted">Бесплатно — ${s.exam_limit} задач в день «как на экзамене». Завтра лимит обновится, а с Premium — без ограничений.</div>
           <div class="btns"><button class="btn ghost" id="toquiz">Решить квизом</button><button class="btn violet" id="toprem">Premium</button></div>
         </div>`
      : q.options
      ? `<div class="opts ${longOpts ? "one" : ""}">${q.options.map((o, k) => `<button class="opt" data-k="${k}">${esc(o)}</button>`).join("")}</div>`
      : `<div class="card">
           <label for="ans" class="muted" style="font-weight:700">Ответ${q.unit ? " (в " + esc(q.unit) + ")" : ""}</label>
           <div class="answer-row">
             <input id="ans" inputmode="decimal" autocomplete="off" placeholder="например, 2,5">
             <button class="btn violet" id="check">Проверить</button>
           </div>
           <div class="muted" style="font-size:13px">Десятичную часть — через запятую, единицы писать не нужно</div>
         </div>`;
    render(`
      <div class="progress"><div class="bar"><i style="width:${(100 * s.i) / n}%"></i></div><span>${s.i + 1} из ${n}</span></div>
      <div class="card">
        ${s.key === "mistakes" ? `<div class="q-origin">${esc(q.origin)}</div>` : ""}
        ${q.image ? `<img class="q-img" src="${esc(q.image)}" alt="Рисунок к задаче">` : ""}
        <div class="q-text">${rich(q.text)}</div>
      </div>
      ${answerBlock}
      <div id="after"></div>`);
    if (limited) {
      document.getElementById("toprem").onclick = showPremium;
      document.getElementById("toquiz").onclick = () => { state.mode = "quiz"; startSession(s.key); };
    } else if (q.options) {
      $screen.querySelectorAll(".opt").forEach((b) => (b.onclick = () => answer(q, { choice: +b.dataset.k })));
    } else {
      const $in = document.getElementById("ans");
      const go = () => { if ($in.value.trim()) answer(q, { typed: $in.value }); };
      document.getElementById("check").onclick = go;
      $in.onkeydown = (e) => { if (e.key === "Enter") go(); };
    }
  }

  async function answer(q, body) {
    const s = state.session;
    if (s.answered === q.id) return;
    s.answered = q.id;
    $screen.querySelectorAll(".opt, #check").forEach((b) => (b.disabled = true));
    let res;
    try { res = await api("/api/answer", { id: q.id, ...body }); } catch (e) {
      s.answered = null;
      if (e.status === 402) { s.exam_left = 0; if (state.me) state.me.exam_left = 0; return showQuestion(); }
      $screen.querySelectorAll(".opt, #check").forEach((b) => (b.disabled = false));
      return alert(e.message || e);
    }
    if (res.correct) s.right += 1;
    if ("typed" in body) { s.exam_left = res.exam_left; if (state.me) state.me.exam_left = res.exam_left; }
    haptic(res.correct ? "success" : "error");
    if (q.options) {
      $screen.querySelectorAll(".opt").forEach((b) => {
        const k = +b.dataset.k;
        if (k === res.correct_index) b.classList.add("ok");
        else if (k === body.choice) b.classList.add("bad");
      });
    } else {
      const $in = document.getElementById("ans");
      $in.classList.add(res.correct ? "ok" : "bad");
      $in.readOnly = true;
    }
    const head = res.correct ? "<b>Верно!</b>" : `<b>Неверно.</b> Правильный ответ: <b>${esc(res.correct_text)}</b>`;
    const hasSol = res.solution || res.solution_images.length;
    const last = s.i + 1 >= s.questions.length;
    document.getElementById("after").outerHTML = `
      <div class="verdict ${res.correct ? "ok" : "bad"}">${head}<br>${rich(res.explanation)}${res.source ? `<span class="src">Источник: ${esc(res.source)}</span>` : ""}</div>
      ${res.extra_images.map((x) => `<div class="card extra"><div class="h2">${esc(x.title)}</div><img src="${esc(x.url)}" alt="${esc(x.title)}"></div>`).join("")}
      <div class="btns">
        ${hasSol ? '<button class="btn ghost" id="sol">Полное решение</button>' : ""}
        <button class="btn" id="next">${last ? "Итог" : "Дальше"}</button>
      </div>
      <div id="solbox"></div>`;
    if (hasSol) {
      document.getElementById("sol").onclick = () => {
        const box = document.getElementById("solbox");
        box.innerHTML = box.innerHTML ? "" : `<div class="card solution">${rich(res.solution)}${res.solution_images.map((u) => `<img src="${esc(u)}" alt="Решение">`).join("")}</div>`;
      };
    }
    document.getElementById("next").onclick = () => {
      if (last) return showResult();
      s.i += 1; s.answered = null; showQuestion();
    };
  }

  function showResult() {
    const s = state.session;
    const n = s.questions.length;
    const pct = Math.round((100 * s.right) / n);
    setTitle("Итог", true);
    render(`
      <div class="card result">
        <div class="big">${s.right} из ${n}</div>
        <div class="muted" style="text-align:center">${pct >= 80 ? "Отлично! Так держать." : pct >= 50 ? "Неплохо — ещё немного практики." : "Есть над чем поработать — ошибки попадут в «Работу над ошибками»."}</div>
      </div>
      <div class="btns">
        <button class="btn ghost" id="again">Ещё раз</button>
        <button class="btn" id="home">На главную</button>
      </div>`);
    document.getElementById("again").onclick = () => startSession(s.key);
    document.getElementById("home").onclick = showHome;
  }

  // ───── Premium (пока витрина, оплата — следующим шагом)
  function showPremium() {
    setTab("premium"); setTitle("Premium", false); state.session = null;
    const rows = [
      ["Квиз с 4 вариантами", "да", "да"],
      ["Серия, напоминания", "да", "да"],
      ["Полные решения", "да", "да"],
      ["Режим «как на экзамене»", "5 в день", "без лимита"],
      ["Работа над ошибками", "последние 10", "все + повтор"],
      ["Вариант на время с баллами", "—", "да"],
      ["Статистика и прогноз балла", "кратко", "подробно"],
    ];
    render(`
      <div class="hero violet">
        <div class="big">Premium</div>
        <div class="sub">Готовься как на настоящем экзамене: вписывай ответы, решай варианты на время, смотри баллы</div>
      </div>
      <div class="card ptable" style="padding:6px 14px">
        <div class="r head"><div>Что входит</div><div>Бесплатно</div><div>Premium</div></div>
        ${rows.map((r) => `<div class="r"><div>${r[0]}</div><div>${r[1]}</div><div>${r[2]}</div></div>`).join("")}
      </div>
      <button class="btn violet" disabled>149 звёзд в месяц — скоро</button>
      <button class="btn ghost" disabled>590 звёзд до экзамена — скоро</button>
      <div class="muted" style="text-align:center;font-size:13px">Оплата звёздами Telegram появится в следующей версии</div>`);
  }

  // ───── навигация
  function goBack() {
    if (state.session) return showSections();
    showHome();
  }
  $back.onclick = goBack;
  if (tg && tg.BackButton) tg.BackButton.onClick(goBack);
  document.querySelectorAll(".tabs button").forEach((b) => (b.onclick = () => {
    if (b.dataset.tab === "home") showHome();
    else if (b.dataset.tab === "sections") showSections();
    else showPremium();
  }));

  // Ссылка сразу на номер: t.me/<бот>?startapp=ege_task23 (или exam_ege_task23 — режим экзамена).
  // В браузере для проверки — ?start=ege_task23.
  const start = (tg && tg.initDataUnsafe && tg.initDataUnsafe.start_param) || new URLSearchParams(location.search).get("start") || "";
  const m = start.match(/^(?:(exam|quiz)_)?(ege|oge|grades_7_9)_([a-z0-9_]+)$/);
  if (m) {
    state.mode = m[1] || "quiz"; state.track = m[2];
    setTab("sections");
    startSession(m[3]);
  } else if (start === "sections") {
    showSections();
  } else if (start === "premium") {
    showPremium();
  } else {
    showHome();
  }
})();
