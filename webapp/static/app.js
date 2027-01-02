// Мини-приложение «Физика»: экраны Главная / Задания / Вопрос / Итог / Карточки формул / Premium.
// Данные — с сервера (webapp/server.py), авторизация — initData из Telegram.
(function () {
  "use strict";
  const tg = window.Telegram && window.Telegram.WebApp;
  const devUser = new URLSearchParams(location.search).get("dev_user");
  const $screen = document.getElementById("screen");
  const $title = document.getElementById("title");
  const $back = document.getElementById("back");

  // Формулы $…$ и $$…$$ в текстах задач — через KaTeX, как только что-то появилось на экране.
  function renderMath(el) {
    if (!window.renderMathInElement) return;
    window.renderMathInElement(el, {
      delimiters: [{ left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }],
      throwOnError: false,
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "input"],
    });
    fitMath(el);
  }
  // Рендерим только то, что добавили, и один раз на пачку изменений: раньше каждая правка
  // (ползунок симуляции, таймер, подгрузка карточки) заставляла KaTeX заново обходить весь экран.
  const mathObs = new MutationObserver((recs) => {
    const roots = new Set();
    for (const r of recs) for (const n of r.addedNodes) {
      const el = n.nodeType === 1 ? n : n.parentElement;
      if (el && el.isConnected && (el.textContent || "").includes("$")) roots.add(el);
    }
    if (!roots.size) return;
    mathObs.disconnect();  // собственные вставки KaTeX не должны запускать обход снова
    for (const el of roots) if (el.isConnected && ![...roots].some((o) => o !== el && o.contains(el))) renderMath(el);
    mathObs.observe($screen, { childList: true, subtree: true });
  });
  mathObs.observe($screen, { childList: true, subtree: true });
  // KaTeX грузится с defer: всё, что нарисовали до него, дорендериваем, когда он готов
  window.addEventListener("load", () => renderMath($screen));

  // без слушателя касаний iOS не включает :active — кнопки не «проседают» под пальцем
  document.addEventListener("touchstart", () => {}, { passive: true });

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
    // Нет сети, обрыв или молчание дольше 30 с — понятная фраза вместо «Failed to fetch»
    const ac = window.AbortController ? new AbortController() : null, timer = ac && setTimeout(() => ac.abort(), 30000);
    if (ac) opts.signal = ac.signal;
    let r, text;
    try { r = await fetch(url, opts); text = await r.text(); }
    catch (e) { const err = new Error("Нет связи с сервером. Проверь интернет и попробуй ещё раз."); err.offline = true; throw err; }
    finally { clearTimeout(timer); }
    if (!r.ok) {   // 5xx и страница nginx (HTML) ученику ни о чём не говорят
      const own = text && r.status < 500 && !/^\s*</.test(text);
      const err = new Error(own ? text : r.status === 429 ? "Слишком много запросов подряд — подожди пару секунд." : "Сервер сейчас не отвечает. Попробуй через минуту.");
      err.status = r.status; throw err;
    }
    return JSON.parse(text);
  }

  // ───── ошибки JavaScript на устройстве ученика → сервер (видно в «Админ»); не больше 5 за запуск
  let logged = 0;
  function logError(msg, src, line) {
    if (!msg || logged++ >= 5) return;
    api("/api/log", { msg: String(msg).slice(0, 300), src: String(src || "").slice(-120), line: String(line || ""), screen: $title.textContent }).catch(() => {});
  }
  window.addEventListener("error", (e) => logError(e.message, e.filename, `${e.lineno}:${e.colno}`));
  window.addEventListener("unhandledrejection", (e) => { const r = e.reason; if (!(r && (r.status || r.offline))) logError("promise: " + (r && (r.message || r))); });

  // Форма «Сообщить об ошибке» прямо на экране (prompt() в Telegram на iPhone ненадёжен)
  function openReport(box, qid) {
    if (box.innerHTML) { box.innerHTML = ""; return; }
    box.innerHTML = `<div class="card rep-form">
        <div class="h2">${qid ? "Что не так с задачей?" : "Что пошло не так?"}</div>
        <textarea id="reptext" rows="3" maxlength="1000" placeholder="${qid ? "Например: в ответе должно быть 2,5, а не 25" : "Например: на экране профиля не нажимается кнопка"}"></textarea>
        <div class="btns"><button class="btn ghost" id="repno">Отмена</button><button class="btn" id="repgo">Отправить</button></div>
      </div>`;
    const ta = document.getElementById("reptext");
    ta.focus();
    document.getElementById("repno").onclick = () => (box.innerHTML = "");
    document.getElementById("repgo").onclick = async () => {
      const text = ta.value.trim();
      if (!text) return ta.focus();
      const go = document.getElementById("repgo");
      go.disabled = true; go.textContent = "Отправляю…";
      try { await api("/api/report", { qid: qid || null, text, screen: $title.textContent }); }
      catch (e) { go.disabled = false; go.textContent = "Отправить"; return alert(e.message || e); }
      haptic("success");
      box.innerHTML = '<div class="muted" style="text-align:center">Спасибо! Сообщение отправлено — посмотрим и поправим.</div>';
    };
  }

  // ───── мелочи
  // Формула шире экрана телефона: сначала ужимаем шрифт (не мельче 70%), и только если всё равно не влезла — листается вбок
  function fitMath(el) {
    for (const d of el.querySelectorAll(".katex-display")) {
      if (d.dataset.fit || !d.clientWidth || d.scrollWidth <= d.clientWidth + 1) continue;
      const fs = parseFloat(getComputedStyle(d).fontSize);
      d.style.fontSize = Math.max(0.7, (d.clientWidth - 2) / d.scrollWidth) * fs + "px";
      d.dataset.fit = 1;
    }
  }
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // Таблица из <pre>: столбцы разделены двумя и более пробелами. После «t, с:» хватает одного. Если в первой строке
  // нечисловые подписи — это шапка столбцов, иначе подписи стоят в первом столбце.
  function preTable(body) {
    const rows = body.replace(/^\n+|\n+$/g, "").split("\n").map((l) => l.trim().replace(/^([^:]+:)\s+/, "$1  ").split(/\s{2,}/));
    const n = Math.max(...rows.map((r) => r.length));
    if (rows.length < 2 || n < 2 || rows.some((r) => r.length !== n)) return null;
    const isNum = (c) => /^[-−+]?\d/.test(c);
    const headRow = rows[0].slice(1).filter(isNum).length === 0;
    const headCol = !headRow && rows.every((r) => !isNum(r[0]));
    const html = rows.map((r, i) => "<tr>" + r.map((c, j) => {
      const th = (headRow && i === 0) || (headCol && j === 0);
      return th ? `<th>${c}</th>` : `<td>${c}</td>`;
    }).join("") + "</tr>").join("");
    return `<div class="tbl-wrap"><table class="q-table">${html}</table></div>`;
  }
  // Число не отрывается от единицы, «№» от номера, «м/с²» не рвётся на дроби. Формулы ($…$) не трогаем.
  const UNIT = "(?:(?:[кмнпМГдс]|мк)?(?:м|с|г|Н|Дж|Вт|В|А|Ом|К|Па|Гц|Тл|Кл|Ф|Гн|эВ|л|моль)|мин|ч|сут|°C|°С|%|Вб|дптр|атм|звёзд|баллов|балла|балл)";
  const RE_UNIT = new RegExp(`(\\d) (?=${UNIT}(?![а-яёА-ЯЁa-zA-Z]))`, "g");
  const glue = (s) => String(s).split(/(\$\$[\s\S]*?\$\$|\$[^$]*\$)/).map((t, i) => (i % 2 ? t : t
    .replace(/№ (?=\d)/g, "№\u00a0").replace(RE_UNIT, "$1\u00a0").replace(/([а-яА-Я²³])\/(?=[а-яА-Я])/g, "$1/\u2060"))).join("");
  const rich = (s) => glue(s || "")
    .replace(/\n*<(pre|code)>([\s\S]*?)<\/\1>\n*/g, (m, tag, body) => preTable(body) || m)
    .replace(/(\$\$[^$]+\$\$)\n/g, "$1").replace(/\n/g, "<br>");  // текст задач — наш HTML (<b>, <i>, <sub>)
  // рисунок задачи: размеры известны заранее — место на экране занято сразу, текст не прыгает
  const qImg = (q) => !q.image ? "" : `<img class="q-img" src="${esc(q.image)}" alt="Рисунок к задаче" onload="this.style.background='none'"${q.image_size ? ` width="${q.image_size[0]}" height="${q.image_size[1]}"` : ""}>`;
  // картинку следующей задачи грузим заранее, пока решается текущая
  const preloaded = new Set();
  function preload(url) { if (url && !preloaded.has(url)) { preloaded.add(url); new Image().src = url; } }
  const tone = (pct) => (pct == null ? "" : pct >= 75 ? "g" : pct >= 50 ? "y" : "r");
  const haptic = (kind) => { try { tg && tg.HapticFeedback.notificationOccurred(kind); } catch (e) { /* нет */ } };
  function daysWord(n) {
    if (n % 100 >= 11 && n % 100 <= 14) return "дней";
    if (n % 10 === 1) return "день";
    if (n % 10 >= 2 && n % 10 <= 4) return "дня";
    return "дней";
  }

  const TEXT_IN = 'inputmode="text" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="done"';
  // Поле(я) ответа «как в бланке»: число, цифры утверждений или значение ± погрешность.
  function blankFields(q, val) {
    const v = val == null ? "" : val;
    if (q.kind === "pm") {
      const [a, b] = Array.isArray(v) ? v : ["", ""];
      return `<div class="answer-row pm">
          <input id="ans" ${TEXT_IN} placeholder="значение" value="${esc(a)}" aria-label="Значение">
          <span class="pm-sign">±</span>
          <input id="ans2" ${TEXT_IN} placeholder="погрешность" value="${esc(b)}" aria-label="Погрешность">
        </div>`;
    }
    const ph = q.kind === "number" ? "например, 2,5" : q.kind === "seq" ? "например, 21" : "например, 134";
    // число — обычная клавиатура: на цифровой в iPhone нет минуса и «^»; цифры утверждений — цифровая
    const attrs = q.kind === "number" ? TEXT_IN : 'inputmode="numeric" autocomplete="off" enterkeyhint="done"';
    return `<div class="answer-row"><input id="ans" ${attrs} placeholder="${ph}" value="${esc(v)}" aria-label="Ответ"></div>`;
  }
  function readBlank(q) {
    const a = document.getElementById("ans").value.trim();
    if (q.kind === "pm") {
      const b = document.getElementById("ans2").value.trim();
      return a || b ? [a, b] : null;
    }
    return a || null;
  }
  const unitLabel = (q) => "Ответ" + (q.unit ? " (в " + esc(q.unit) + ")" : "");

  // Внутри Telegram «Назад» — его родная кнопка в шапке (на месте крестика «Закрыть»); своя стрелка
  // в шапке приложения — только в обычном браузере, иначе две кнопки мигали вместе при каждом переходе.
  const tgBack = !!(tg && tg.BackButton && tg.platform && tg.platform !== "unknown" && tg.isVersionAtLeast && tg.isVersionAtLeast("6.1"));
  let backShown = null;
  // Корневая вкладка (Задания, Пробник, Premium): в Telegram «Назад» ведёт на Главную, а не сворачивает приложение
  let rootTab = null;
  function setTitle(t, canBack) {
    rootTab = null;
    $title.textContent = t;
    $back.hidden = tgBack || !canBack;
    if (tgBack && backShown !== !!canBack) {  // переключаем только при изменении — без лишних анимаций кнопки
      backShown = !!canBack;
      canBack ? tg.BackButton.show() : tg.BackButton.hide();
    }
  }
  function setTab(tab) {
    state.tab = tab;
    document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
  }
  // Каждый показ экрана меняет navId: ответ сервера, пришедший после ухода с экрана, не рисуется поверх нового.
  let navId = 0, renderedAt = 0;
  // Заглушка, пока грузятся данные: серые «карточки» вместо надписи — экран сразу похож на будущий
  const LOADING = '<div class="skel-wrap" role="status" aria-label="Загрузка"><div class="skel hero-s"></div><div class="skel"></div><div class="skel"></div><div class="skel short"></div></div>';
  // Анимация смены экрана: вглубь — въезжает справа, «Назад» — слева, вкладки — мягкое появление,
  // обновление того же экрана (фоновые данные, отметки) — без анимации
  let navAnim = "fwd", lastWasLoading = false;
  function quietly(fn) { const y = $screen.scrollTop; navAnim = "none"; fn(); $screen.scrollTop = y; }
  function animateScreen() {
    const kind = lastWasLoading && navAnim !== "none" ? "fade" : navAnim;
    navAnim = "fwd";
    $screen.classList.remove("anim-fwd", "anim-back", "anim-fade");
    if (kind === "none") return;
    void $screen.offsetWidth;  // перезапуск анимации
    $screen.classList.add("anim-" + kind);
  }
  function render(html) {
    navId++; renderedAt = Date.now();
    animateScreen();
    lastWasLoading = html === LOADING;
    if (lastWasLoading) navAnim = "fade";
    // поле ответа в фокусе на телефоне прокручивает всю страницу (под клавиатуру) — сбрасываем и её
    if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
    $screen.innerHTML = html; $screen.scrollTop = 0;
    if (window.scrollY || document.documentElement.scrollTop) window.scrollTo(0, 0);
    centerChips();
  }
  // ленты номеров (пробник и т. п.): текущий номер — в середину видимой части
  function centerChips(smooth) {
    $screen.querySelectorAll(".chips").forEach((box) => {
      const cur = box.querySelector(".cur");
      if (!cur) return;
      const x = cur.offsetLeft - box.offsetLeft - (box.clientWidth - cur.offsetWidth) / 2;
      box.scrollTo({ left: Math.max(0, x), behavior: smooth ? "smooth" : "auto" });
    });
  }
  // второй тап двойного клика попадает уже в новый экран — не считаем его выбором ответа
  const tooSoon = () => Date.now() - renderedAt < 350;
  function fail(e) { render(`<div class="empty">Не получилось загрузить. ${esc(e.message || e)}</div>`); }

  // ЕГЭ или ОГЭ — для карточек формул и задачи дня (запоминаем последний выбор)
  const prefExam = () => localStorage.getItem("exam") || (state.track === "oge" ? "oge" : "ege");

  // Подпись «Работы над ошибками»: свежие ошибки и (в Premium) исправленные, которые пора повторить
  function mistakesLine(me) {
    const parts = [];
    if (me.mistakes) parts.push(`${me.mistakes} вопр. ждут разбора`);
    if (me.reviews) parts.push(`повторить сегодня:\u00a0${me.reviews}`);
    if (parts.length) return parts.join(" · ");
    return me.premium ? "Ошибок нет, повторять сегодня нечего" : "Ошибок нет — отлично!";
  }

  // ───── Главная
  async function showHome() {
    stopTimer(); state.prob = null;
    setTab("home"); setTitle("Физика", false); state.session = null; state.cardsScreen = null; state.fromProfile = false;
    // Главная рисуется сразу из прошлых данных, а свежие подтягиваются фоном —
    // иначе при переходе с другой вкладки старый экран висел до ответа сервера.
    if (state.me) drawHome(state.me); else render(LOADING);
    const t = navId;
    let me;
    try { me = await api("/api/me"); } catch (e) { return t === navId && !state.me && fail(e); }
    if (t !== navId) return;
    const same = state.me && JSON.stringify(me) === JSON.stringify(state.me);
    state.me = me;
    if (same) return;
    quietly(() => drawHome(me));
  }

  function drawHome(me) {
    const meBtn = document.getElementById("me");
    if (meBtn && !(tgUser() && tgUser().photo_url)) meBtn.innerHTML = avatarHtml(me.name, 34);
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
      <div id="daily"></div>
      <button class="menu-btn" data-go="plan">
        <span class="ico" style="background:#ffe4e6">${PLAN_ICON}</span>
        <span><span class="t">Мой план</span>${me.premium ? "" : '<span class="badge">Premium</span>'}<span class="s" style="display:block">Три слабых номера на сегодня — по 5 задач</span></span>
      </button>
      <button class="menu-btn" data-go="quiz">
        <span class="ico" style="background:var(--blue-soft)"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#3b6cf6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="8" height="7" rx="2"/><rect x="13" y="4" width="8" height="7" rx="2"/><rect x="3" y="13" width="8" height="7" rx="2"/><rect x="13" y="13" width="8" height="7" rx="2"/></svg></span>
        <span><span class="t">Квиз</span><span class="s" style="display:block">4 варианта — быстро потренироваться</span></span>
      </button>
      <button class="menu-btn" data-go="exam">
        <span class="ico" style="background:var(--violet-soft)"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#7c3aed" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13 7l4 4"/></svg></span>
        <span><span class="t">Как на экзамене</span>${me.exam_left == null ? "" : `<span class="badge">Premium</span>`}<span class="s" style="display:block">Без вариантов — вписываешь ответ сам${me.exam_left == null ? "" : `<br>Сегодня бесплатно: ${me.exam_left} из ${me.exam_limit}`}</span></span>
      </button>
      <button class="menu-btn" data-go="mistakes">
        <span class="ico" style="background:#ffedd5"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#c2410c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg></span>
        <span><span class="t">Работа над ошибками</span><span class="s" style="display:block">${mistakesLine(me)}</span></span>
      </button>
      <button class="menu-btn" data-go="cards">
        <span class="ico" style="background:#ccfbf1">${CARD_ICON}</span>
        <span><span class="t">Карточки формул</span><span class="s" style="display:block">Учи формулы по темам и проверяй себя</span></span>
      </button>
      <button class="menu-btn" data-go="sims">
        <span class="ico" style="background:var(--violet-soft)">${SIM_ICON}</span>
        <span><span class="t">Симуляции</span>${me.premium ? "" : '<span class="badge">Premium</span>'}<span class="s" style="display:block">Маятник, рычаг, сила Архимеда, удары — 14 сюжетов: меняй числа и смотри движение</span></span>
      </button>
      <button class="menu-btn" data-go="ach">
        <span class="ico" style="background:#fef3c7">${achIcon("star", "#b45309")}</span>
        <span><span class="t">Достижения</span>${me.premium ? "" : '<span class="badge">Premium</span>'}<span class="s" style="display:block">Награды за серию, точность, пробники и формулы</span></span>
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
    $screen.querySelector('[data-go="cards"]').onclick = showCards;
    $screen.querySelector('[data-go="ach"]').onclick = showAchievements;
    $screen.querySelector('[data-go="sims"]').onclick = showSims;
    $screen.querySelector('[data-go="plan"]').onclick = showPlan;
    showDailyCard();
    $screen.querySelector('[data-go="mistakes"]').onclick = () => {
      if (me.mistakes || me.reviews) return startSession("mistakes");
      haptic("warning");
      alert("Ошибок пока нет. Сюда попадут задачи, в которых ты ошибёшься.");
    };
  }

  // ───── Задача дня: одна на всех, своя для ЕГЭ и ОГЭ, новая в полночь по Москве
  async function showDailyCard() {
    const exam = prefExam();
    if (state.daily && state.dailyExam === exam) drawDaily(state.daily, exam);
    const t = navId;
    let d;
    try { d = await api("/api/daily?exam=" + exam); } catch (e) { return; }
    if (t !== navId) return;
    if (state.daily && state.dailyExam === exam && JSON.stringify(d) === JSON.stringify(state.daily)) return;
    state.daily = d; state.dailyExam = exam;
    drawDaily(d, exam);
  }

  function drawDaily(d, exam) {
    const box = document.getElementById("daily");
    if (!box || state.tab !== "home" || state.session) return;
    const others = d.solvers ? `Сегодня решали: ${d.solvers}${d.correct_pct != null ? `, верно — ${d.correct_pct}%` : ""}` : "Реши первым!";
    const status = d.done
      ? `<span class="pill ${d.done.correct ? "g" : "r"}">${d.done.correct ? "решена" : "ошибка"}</span>`
      : '<span class="pill y">новая</span>';
    box.outerHTML = `<button class="card daily" id="daily">
        <div class="daily-head"><span class="daily-t">Задача дня · ${exam === "oge" ? "ОГЭ" : "ЕГЭ"}</span>${status}</div>
        <div class="daily-o">${esc(d.origin)}</div>
        <div class="muted" style="font-size:13px">${d.done ? `${others}. Завтра — новая задача` : others}</div>
      </button>`;
    document.getElementById("daily").onclick = startDaily;
  }

  function startDaily() {
    const d = state.daily;
    if (!d) return;
    state.session = { title: "Задача дня", mode: "quiz", key: "daily", back: "home", questions: [d.question], i: 0, right: 0, count: 0,
                      newDone: 0, fresh: new Set(), answered: null, total: 0, done: 0 };
    showQuestion();
  }

  // ───── Задания
  async function showSections() {
    stopTimer(); state.prob = null;
    setTab("sections"); setTitle("Задания", tgBack); rootTab = "sections"; state.session = null;
    if (!state.tracks) {
      render(LOADING);
      const t = navId;
      let tracks;
      try { tracks = await api("/api/tracks"); } catch (e) { return t === navId && fail(e); }
      if (t !== navId) return;
      state.tracks = tracks;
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
    $screen.querySelectorAll("[data-track]").forEach((b) => (b.onclick = () => { state.track = b.dataset.track; if (state.track !== "grades_7_9") localStorage.setItem("exam", state.track); showSections(); }));
    $screen.querySelectorAll("[data-sec]").forEach((b) => (b.onclick = () => startSession(b.dataset.sec)));
  }

  // ───── Вопросы
  // back — куда ведёт «Назад» из вопросов и итога: туда, откуда пришли (главная, задания, план, профиль)
  async function startSession(sectionKey, back) {
    back = back || (sectionKey === "mistakes" ? "home"
      : state.cardsScreen === "list-plan" ? "plan" : state.cardsScreen === "list-profile" ? "profile" : "sections");
    render(LOADING);
    const t = navId;
    const q = sectionKey === "mistakes"
      ? `/api/session?section=mistakes&mode=${state.mode}`
      : `/api/session?track=${state.track}&section=${encodeURIComponent(sectionKey)}&mode=${state.mode}`;
    let data;
    try { data = await api(q); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    state.cardsScreen = null;
    if (!data.questions.length) {
      state.session = { key: sectionKey, back, count: 0 };
      setTitle(data.title || "Задания", true);
      if (sectionKey !== "mistakes") return render('<div class="empty">Здесь пока нет вопросов</div>');
      // все ошибки исправлены — итог, а не пустой экран
      render(`<div class="card result"><div class="big">Ошибок нет</div>
          <div class="muted" style="text-align:center">Все ошибки исправлены${state.me && state.me.premium ? ". Исправленные вернутся на повтор через 1, 3 и 7 дней" : ""} — так держать!</div></div>
        <div class="btns"><button class="btn ghost" id="tosec">К заданиям</button><button class="btn" id="home">На главную</button></div>`);
      document.getElementById("tosec").onclick = showSections;
      document.getElementById("home").onclick = showHome;
      return;
    }
    state.session = { ...data, key: sectionKey, back, i: 0, right: 0, count: 0, newDone: 0, fresh: new Set(data.fresh || []), answered: null };
    state.tracks = null;  // проценты обновятся после захода
    showQuestion();
  }

  function showQuestion() {
    const s = state.session;
    const q = s.questions[s.i];
    const n = s.questions.length;
    setTitle(s.title, true);
    const nq = s.questions[s.i + 1];
    if (nq && nq.image) preload(nq.image);
    const longOpts = q.options && q.options.some((o) => o.replace(/\\[a-zA-Z]+|[{}$^_]/g, "").length > 16);  // длина без разметки формул
    const limited = !q.options && s.exam_left === 0;
    const answerBlock = limited
      ? `<div class="card" style="gap:12px">
           <div class="h2">Лимит на сегодня исчерпан</div>
           <div class="muted">Бесплатно — ${s.exam_limit} задач в день «как на экзамене». Завтра лимит обновится, а с Premium — без ограничений.</div>
           <div class="btns"><button class="btn ghost" id="toquiz">Решить квизом</button><button class="btn violet" id="toprem">Premium</button></div>
           ${s.i + 1 < n || s.count ? `<div class="btns">${s.i + 1 < n ? `<button class="btn ghost" id="skip">Пропустить</button>` : ""}${s.count ? `<button class="btn ghost" id="stop">Закончить</button>` : ""}</div>` : ""}
         </div>`
      : q.options
      ? `<div class="opts ${longOpts ? "one" : ""}">${q.options.map((o, k) => `<button class="opt" data-k="${k}">${esc(o)}</button>`).join("")}</div>`
      : `<div class="card">
           <label for="ans" class="muted" style="font-weight:700">${unitLabel(q)}</label>
           ${blankFields(q)}
           <button class="btn violet" id="check">Проверить</button>
           <div class="muted" style="font-size:13px">${esc(q.hint || "")}</div>
         </div>`;
    render(`
      ${s.key === "daily" ? "" : `<div class="progress"><div class="bar"><i style="width:${(100 * s.i) / n}%"></i></div><span>${s.i + 1} из ${n}</span></div>`}
      <div class="card">
        ${s.key === "mistakes" ? `<div class="q-origin">${q.review ? '<span class="pill y">повтор</span> ' : ""}${esc(q.origin)}</div>` : ""}
        ${qImg(q)}
        <div class="q-text">${rich(q.text)}</div>
      </div>
      ${answerBlock}
      <div id="after"></div>`);
    if (limited) {
      document.getElementById("toprem").onclick = showPremium;
      document.getElementById("toquiz").onclick = () => { state.mode = "quiz"; startSession(s.key, s.back); };
      const skip = document.getElementById("skip");
      if (skip) skip.onclick = () => { s.i++; showQuestion(); };
      const stop = document.getElementById("stop");
      if (stop) stop.onclick = showResult;
    } else if (q.options) {
      $screen.querySelectorAll(".opt").forEach((b) => (b.onclick = () => { if (!tooSoon()) answer(q, { choice: +b.dataset.k }); }));
    } else {
      const go = () => {
        const v = readBlank(q);
        if (v) return answer(q, { typed: v });
        const box = $screen.querySelector(".answer-row");   // пустой ответ: показываем, куда писать, а не молчим
        box.classList.remove("shake"); void box.offsetWidth; box.classList.add("shake");
        document.getElementById("ans").focus();
      };
      document.getElementById("check").onclick = go;
      $screen.querySelectorAll(".answer-row input").forEach((i) => (i.onkeydown = (e) => { if (e.key === "Enter") go(); }));
    }
  }

  // номер верного варианта по отпечатку из задачи (SHA-256 «id:номер»); нет отпечатка или crypto — null
  async function localCorrect(q) {
    if (!q.ck || !q.options || !(window.crypto && crypto.subtle)) return null;
    try {
      for (let k = 0; k < q.options.length; k++) {
        const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${q.id}:${k}`));
        const hex = Array.from(new Uint8Array(buf).slice(0, 6), (x) => x.toString(16).padStart(2, "0")).join("");
        if (hex === q.ck) return k;
      }
    } catch (e) { /* нет */ }
    return null;
  }

  // вердикт на вариантах: верный — зелёным, нажатый неверный — красным
  function markOptions(correctIndex, choice) {
    $screen.querySelectorAll(".opt").forEach((b) => {
      const k = +b.dataset.k;
      b.classList.remove("sel");
      if (k === correctIndex) b.classList.add("ok");
      else if (k === choice) b.classList.add("bad");
    });
  }

  async function answer(q, body) {
    const s = state.session;
    if (s.answered === q.id) return;
    s.answered = q.id;
    // отклик сразу, не дожидаясь сервера: нажатый вариант подсвечен, кнопка «Проверить» — «Проверяю…»
    if ("choice" in body) { const b = $screen.querySelector(`.opt[data-k="${body.choice}"]`); if (b) b.classList.add("sel"); }
    const chk = document.getElementById("check"), chkText = chk && chk.textContent;
    if (chk) chk.textContent = "Проверяю…";
    const unpress = () => { $screen.querySelectorAll(".opt.sel").forEach((b) => b.classList.remove("sel")); if (chk) chk.textContent = chkText; };
    try { tg && tg.HapticFeedback.impactOccurred("light"); } catch (e) { /* нет */ }
    $screen.querySelectorAll(".opt, #check").forEach((b) => (b.disabled = true));
    const t = navId;
    const req = api("/api/answer", { id: q.id, ...body });
    // вердикт сразу, пока сервер записывает ответ и присылает пояснение
    let early = null;
    if ("choice" in body) {
      const k = await localCorrect(q);
      if (k !== null && t === navId && state.session === s) {
        early = k === body.choice;
        markOptions(k, body.choice);
        haptic(early ? "success" : "error");
        const after = document.getElementById("after");
        if (after) after.innerHTML = `<div class="verdict ${early ? "ok" : "bad"}">${early ? "<b>Верно!</b>" : `<b>Неверно.</b> Правильный ответ: <b>${esc(q.options[k])}</b>`}</div>`;
      }
    }
    let res;
    try { res = await req; } catch (e) {
      s.answered = null;
      if (e.status === 402) { s.exam_left = 0; if (state.me) state.me.exam_left = 0; return t === navId && showQuestion(); }
      if (t !== navId) return;
      if (early !== null) {  // ответ не записан — снимаем досрочный вердикт
        $screen.querySelectorAll(".opt").forEach((b) => b.classList.remove("ok", "bad"));
        const after = document.getElementById("after");
        if (after) after.innerHTML = "";
      }
      unpress();
      $screen.querySelectorAll(".opt, #check").forEach((b) => (b.disabled = false));
      const note = document.getElementById("after");
      if (!note) return alert(e.message || e);
      note.innerHTML = `<div class="verdict bad"><b>Ответ не отправлен.</b> ${esc(e.message || e)}</div>`;
      return;
    }
    if (t === navId) unpress();
    if (res.correct) s.right += 1;
    s.count += 1;
    if (s.fresh.has(q.id)) s.newDone += 1;
    if ("typed" in body) { s.exam_left = res.exam_left; if (state.me) state.me.exam_left = res.exam_left; }
    if (res.referral_bonus) {  // друг по приглашению решил нужное число задач — дни Premium начислены
      state.me = null;
      setTimeout(() => alert(`Подарок за приглашение: тебе и другу, который позвал тебя в приложение, по +${res.referral_bonus} ${daysWord(res.referral_bonus)} Premium! Пробник, свой вариант и симуляции уже открыты.`), 300);
    }
    if (t !== navId || state.session !== s) return;  // пока ждали ответ, ушли с экрана — ответ засчитан, рисовать некуда
    if (early !== res.correct) haptic(res.correct ? "success" : "error");  // уже вибрировали с тем же вердиктом — не повторяем
    if (q.options) {
      $screen.querySelectorAll(".opt").forEach((b) => b.classList.remove("ok", "bad"));
      markOptions(res.correct_index, body.choice);
    } else {
      $screen.querySelectorAll(".answer-row input").forEach(($in) => {
        $in.classList.add(res.correct ? "ok" : "bad");
        $in.readOnly = true;
      });
    }
    const head = res.correct ? "<b>Верно!</b>" : `<b>Неверно.</b> Правильный ответ: <b>${esc(res.correct_text)}</b>`;
    const hasSol = res.solution || res.solution_images.length;
    const last = s.i + 1 >= s.questions.length;
    document.getElementById("after").outerHTML = `
      <div class="verdict ${res.correct ? "ok" : "bad"}">${head}<br>${rich(res.explanation)}${res.source ? `<span class="src">Источник: ${esc(res.source)}</span>` : ""}</div>
      ${res.extra_images.map((x) => `<div class="card extra"><div class="h2">${esc(x.title)}</div><img src="${esc(x.url)}" alt="${esc(x.title)}"></div>`).join("")}
      ${hasSol ? '<button class="btn ghost" id="sol" aria-expanded="false">Полное решение</button><div id="solbox"></div>' : ""}
      ${res.sim ? simButton(res.sim) + '<div class="sim-box"></div>' : ""}
      <button class="linkbtn rep-link" id="rep">Нашёл ошибку в задаче? Сообщи</button><div id="repbox"></div>
      <div class="btns">
        ${last ? "" : '<button class="btn ghost" id="stop">Закончить</button>'}
        <button class="btn" id="next">${last ? (s.key === "daily" ? "На главную" : "Итог") : "Дальше"}</button>
      </div>`;
    bindSim($screen, res.sim);
    if (hasSol) {
      document.getElementById("sol").onclick = () => {
        const box = document.getElementById("solbox"), b = document.getElementById("sol"), open = !box.innerHTML;
        b.textContent = open ? "Скрыть решение" : "Полное решение"; b.setAttribute("aria-expanded", open);
        box.innerHTML = !open ? "" : `<div class="card solution">${rich(res.solution)}${res.solution_images.map((u) => `<img src="${esc(u)}" alt="Решение">`).join("")}</div>`;
        if (open) b.scrollIntoView({ behavior: "smooth", block: "start" });
      };
    }
    document.getElementById("rep").onclick = () => openReport(document.getElementById("repbox"), q.id);
    if (!last) document.getElementById("stop").onclick = showResult;
    document.getElementById("next").onclick = () => {
      if (last) return showResult();
      s.i += 1; s.answered = null; showQuestion();
    };
  }

  // «из 21 задачи», «из 5 задач» (после «из» — родительный падеж)
  const tasksWord = (k) => (k % 10 === 1 && k % 100 !== 11 ? "задачи" : "задач");

  function showResult() {
    const s = state.session;
    const n = s.count;
    if (s.key === "daily") return showHome();
    if (!n) return goTo(s.back);
    const pct = Math.round((100 * s.right) / n);
    setTitle("Итог", true);
    // сколько задач номера пройдено всего (с учётом этого захода); при следующем заходе нерешённые идут первыми
    const isSection = s.key !== "mistakes" && s.total;
    const done = isSection ? Math.min(s.total, s.done + s.newDone) : 0;
    const left = isSection ? s.total - done : 0;
    const progress = isSection
      ? `<div class="muted" style="text-align:center">В номере пройдено ${done} из ${s.total} ${tasksWord(s.total)}${left ? ` — осталось ${left}` : " — все!"}</div>`
      : "";
    const againText = s.key === "mistakes" ? "Ещё раз" : left ? "Продолжить" : "Пройти ещё раз";
    render(`
      <div class="card result">
        <div class="big">${s.right} из ${n}</div>
        <div class="muted" style="text-align:center">${pct >= 80 ? "Отлично! Так держать." : pct >= 50 ? "Неплохо — ещё немного практики." : "Есть над чем поработать — ошибки попадут в «Работу над ошибками»."}</div>
        ${progress}
        ${s.key === "mistakes" ? `<div class="muted" style="text-align:center;font-size:13px">${state.me && state.me.premium
          ? "Исправленные ошибки напомним повторить через 1, 3 и 7 дней — так они запомнятся надолго."
          : "С Premium исправленные ошибки напоминаем повторить через 1, 3 и 7 дней — так они запомнятся надолго."}</div>` : ""}
      </div>
      <div class="btns">
        <button class="btn ghost" id="again">${againText}</button>
        <button class="btn" id="home">На главную</button>
      </div>`);
    // все ошибки исправлены — «Ещё раз» открыл бы пустой круг: предлагаем задания
    const allFixed = s.key === "mistakes" && s.right === n;
    const again = document.getElementById("again");
    if (allFixed) { again.textContent = "К заданиям"; again.onclick = showSections; }
    else again.onclick = () => startSession(s.key, s.back);
    document.getElementById("home").onclick = showHome;
  }

  // ───── Карточки формул: колоды по темам, «помню / не помню», «выбери формулу»
  const CARD_ICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0f766e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="14" height="14" rx="2.5"/><path d="M7 3h11.5A2.5 2.5 0 0 1 21 5.5V17"/><path d="M7 13h6M10 10v6"/></svg>';
  const cardExam = prefExam;

  async function showCards() {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "list";
    setTab("home"); setTitle("Карточки формул", true);
    const exam = cardExam();
    const t = ++navId;
    let d;
    try { d = await api("/api/cards?exam=" + exam); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return false;
    state.cards = d;
    render(`
      <div class="ttabs">${[["ege", "ЕГЭ"], ["oge", "ОГЭ"]].map(([k, t]) => `<button data-exam="${k}" class="${k === exam ? "on" : ""}">${t}</button>`).join("")}</div>
      <div class="card">
        <div class="h2">Выучено ${d.learned} из ${d.total}</div>
        <div class="progress"><div class="bar"><i style="width:${d.total ? (100 * d.learned) / d.total : 0}%"></i></div></div>
        <div class="muted">${d.due ? `Пора повторить: ${d.due}. ` : ""}Карточку, которую помнишь, покажем снова через 1, 3, 7 и 21 день. Если забыл — она вернётся сразу.</div>
        <button class="btn violet" id="all">${d.due ? "Повторить и учить новые" : "Учить новые"}</button>
      </div>
      ${d.decks.map((k) => `<button class="row-btn" data-deck="${k.key}"><span>${esc(k.title)}${k.due ? `<span class="muted" style="display:block;font-weight:600;font-size:13px">повторить: ${k.due}</span>` : ""}</span><span class="pill ${k.learned === k.total ? "g" : k.learned ? "y" : ""}">${k.learned} / ${k.total}</span></button>`).join("")}`);
    $screen.querySelectorAll("[data-exam]").forEach((b) => (b.onclick = () => { localStorage.setItem("exam", b.dataset.exam); showCards(); }));
    document.getElementById("all").onclick = () => startCards("all", "learn");
    $screen.querySelectorAll("[data-deck]").forEach((b) => (b.onclick = () => showDeck(b.dataset.deck)));
    return true;
  }

  function showDeck(key) {
    const k = state.cards && state.cards.decks.find((x) => x.key === key);
    if (!k) return showCards();
    state.cardsScreen = "deck"; state.deck = key;
    setTitle(k.title, true);
    const mark = { learned: '<span class="pill g">выучена</span>', due: '<span class="pill y">повторить</span>', later: '<span class="pill">учу</span>', new: "" };
    render(`
      <div class="card">
        <div class="h2">${esc(k.title)} — выучено ${k.learned} из ${k.total}</div>
        <div class="btns"><button class="btn violet" id="learn">Учить</button><button class="btn ghost" id="choose">Проверка</button></div>
      </div>
      <div class="card cardlist">
        ${k.cards.map((c) => `<div class="cl-row"><div class="cl-name">${esc(c.name)} ${mark[c.state]}</div><div class="cl-tex">$$${c.tex}$$</div></div>`).join("")}
      </div>`);
    document.getElementById("learn").onclick = () => startCards(key, "learn");
    document.getElementById("choose").onclick = () => startCards(key, "choose");
  }

  async function startCards(deck, mode) {
    render(LOADING);
    const t = navId;
    let d;
    try { d = await api(`/api/cards/session?exam=${cardExam()}&deck=${deck}&mode=${mode}`); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    if (!d.cards.length) {
      render(`<div class="card result"><div class="big">Всё повторено</div><div class="muted" style="text-align:center">Новых карточек нет, а повторять пока рано. Загляни завтра — или выбери тему и пройди её ещё раз.</div></div>
        <button class="btn" id="back2">К темам</button>`);
      document.getElementById("back2").onclick = showCards;
      return;
    }
    runCards(d, d.cards);
  }
  function runCards(d, cards) {
    state.cardsScreen = "run";
    state.run = { ...d, cards, queue: cards.slice(), i: 0, known: 0, again: 0, retried: new Set(), forgot: [], n: cards.length };
    showCard();
  }

  function showCard() {
    const r = state.run;
    const c = r.queue[r.i];
    setTitle(r.title, true);
    // забытые карточки возвращаются в очередь — считаем по всей очереди, иначе счётчик застревал на «10 из 10»
    const total = r.queue.length;
    const repeat = r.queue.indexOf(c) < r.i;
    const firstNo = new Set(r.queue.slice(0, r.i + 1).map((x) => x.id)).size;  // номер среди новых карточек
    const head = `<div class="progress"><div class="bar"><i style="width:${(100 * r.i) / total}%"></i></div><span>${repeat ? "повтор забытой" : `${firstNo} из ${r.n}`}</span></div>`;
    if (r.mode === "choose") {
      render(`${head}
        <div class="card"><div class="muted" style="font-weight:700">Выбери верную формулу</div><div class="fc-name">${esc(c.name)}</div></div>
        <div class="opts one">${c.options.map((o, k) => `<button class="opt fc-opt" data-k="${k}">$\\displaystyle ${o}$</button>`).join("")}</div>
        <div id="after"></div>`);
      $screen.querySelectorAll(".opt").forEach((b) => (b.onclick = () => {
        if (b.disabled || tooSoon()) return;
        const ok = +b.dataset.k === c.correct;
        $screen.querySelectorAll(".opt").forEach((x) => { x.disabled = true; if (+x.dataset.k === c.correct) x.classList.add("ok"); });
        if (!ok) b.classList.add("bad");
        haptic(ok ? "success" : "error");
        markCard(c, ok);
        document.getElementById("after").outerHTML = `<div class="verdict ${ok ? "ok" : "bad"}">${ok ? "Верно!" : "Неверно."} <span class="src" style="font-style:normal">${c.legend}</span></div>
          <button class="btn" id="next">${r.i + 1 < r.queue.length ? "Дальше" : "Итог"}</button>`;
        document.getElementById("next").onclick = nextCard;
      }));
      return;
    }
    render(`${head}
      <button class="card fc" id="flip">
        <div class="fc-name">${esc(c.name)}</div>
        <div class="muted" id="hint">Вспомни формулу и нажми, чтобы проверить</div>
        <div id="back-side" hidden><div class="fc-tex">$$${c.tex}$$</div><div class="fc-legend">${c.legend}</div></div>
      </button>
      <div class="btns" id="rate" hidden><button class="btn ghost" id="no">Не помню</button><button class="btn" id="yes">Помню</button></div>`);
    document.getElementById("flip").onclick = (e) => {
      e.currentTarget.disabled = true;   // уже открыта — второй раз нажимать незачем
      document.getElementById("back-side").hidden = false;
      document.getElementById("hint").hidden = true;
      document.getElementById("rate").hidden = false;
    };
    document.getElementById("yes").onclick = () => { markCard(c, true); nextCard(); };
    document.getElementById("no").onclick = () => { markCard(c, false); nextCard(); };
  }

  function markCard(c, known) {
    const r = state.run;
    if (!r.retried.has(c.id)) { known ? r.known++ : (r.again++, r.forgot.push(c)); }
    // забытую карточку показываем ещё раз в этом же заходе — через пару карточек
    if (!known && !r.retried.has(c.id)) { r.retried.add(c.id); r.queue.splice(Math.min(r.i + 3, r.queue.length), 0, c); }
    api("/api/cards/mark", { id: c.id, known }).catch(() => {});
  }

  function nextCard() {
    const r = state.run;
    r.i++;
    if (r.i < r.queue.length) return showCard();
    setTitle("Итог", true);
    render(`
      <div class="card result">
        <div class="big">${r.known} из ${r.n}</div>
        <div class="muted" style="text-align:center">${r.again ? `${r.mode === "choose" ? "Ошибся" : "Не вспомнил"} в ${r.again} — эти карточки будут первыми в следующий раз.` : "Всё помнишь — отлично! Повторим через несколько дней."}</div>
      </div>
      ${r.forgot.length ? `<button class="btn violet" id="forgot">Только забытые (${r.forgot.length})</button>` : ""}
      <div class="btns"><button class="btn ghost" id="again">Пройти ещё раз</button><button class="btn" id="tolist">К темам</button></div>`);
    document.getElementById("again").onclick = () => startCards(r.deck, r.mode);
    if (r.forgot.length) document.getElementById("forgot").onclick = () => runCards(r, r.forgot);
    document.getElementById("tolist").onclick = showCards;
  }

  // ───── Достижения (Premium): три ступени — бронза, серебро, золото
  const ACH_SVG = {
    fire: '<path d="M12 3c1 3 4 5 4 9a4 4 0 0 1-8 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 0-8z"/>',
    check: '<circle cx="12" cy="12" r="8"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>',
    target: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="0.8"/>',
    pen: '<path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13 7l4 4"/>',
    grid: '<rect x="4" y="4" width="6" height="6" rx="1.5"/><rect x="14" y="4" width="6" height="6" rx="1.5"/><rect x="4" y="14" width="6" height="6" rx="1.5"/><rect x="14" y="14" width="6" height="6" rx="1.5"/>',
    cards: '<rect x="3" y="6" width="14" height="14" rx="2.5"/><path d="M7 3h11.5A2.5 2.5 0 0 1 21 5.5V17"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    clock: '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5"/><path d="M9 2h6"/>',
    star: '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
  };
  const MEDAL = ["#cd7f32", "#9aa5b4", "#e5a50a"];
  const achIcon = (name, color) => `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ACH_SVG[name] || ACH_SVG.star}</svg>`;
  const medals = (n, level) => Array.from({ length: n }, (_, k) => `<i class="medal" style="background:${k < level ? MEDAL[n === 1 ? 2 : k] : "var(--line)"}"></i>`).join("");

  async function showAchievements() {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "list-ach";
    setTab("home"); setTitle("Достижения", true);
    render(LOADING);
    const t = navId;
    let d;
    try { d = await api("/api/achievements"); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    const head = `<div class="hero violet"><div class="big">${d.earned} из ${d.total}</div><div class="sub">${d.premium ? "наград за занятия: серия, точность, пробники, формулы" : d.earned ? "наград ты уже заработал — открой их в Premium" : "Получай награды за серию, точность, пробники и формулы. Всё, что заработаешь, сохранится"}</div></div>`;
    if (!d.premium) {
      render(`${head}
        <div class="card ach-list locked">${d.items.map((i) => `<div class="ach"><span class="ach-ico">${achIcon(i.icon, "#94a3b8")}</span><span class="ach-body"><b>${esc(i.title)}</b></span><span class="medals">${medals(i.tiers, 0)}</span></div>`).join("")}</div>
        <button class="btn violet" id="toprem">Открыть в Premium</button>`);
      document.getElementById("toprem").onclick = showPremium;
      return;
    }
    render(`${head}
      <div class="card ach-list">${d.items.map((i) => {
        const max = i.level === i.tiers.length;
        const from = i.level ? i.tiers[i.level - 1] : 0;
        const pct = max ? 100 : Math.max(0, Math.min(100, (100 * (i.value - from)) / (i.next - from)));
        const color = i.level ? MEDAL[i.tiers.length === 1 ? 2 : i.level - 1] : "#94a3b8";
        return `<div class="ach"><span class="ach-ico">${achIcon(i.icon, color)}</span>
          <span class="ach-body"><b>${esc(i.title)}</b><span class="muted">${max ? `Все ступени пройдены · ${esc(i.label)}: ${i.value}` : `${esc(i.label)}: ${i.value} из ${i.next}`}</span>
          ${max ? "" : `<span class="bar"><i style="width:${pct}%"></i></span>`}</span>
          <span class="medals">${medals(i.tiers.length, i.level)}</span></div>`;
      }).join("")}</div>`);
  }

  // ───── Симуляции по механике (только Premium). Сами модели — в sim.js
  const SIM_ICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#7c3aed" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h14"/><path d="M12 3l5 12"/><circle cx="17.5" cy="17" r="3"/><path d="M12 3v9" stroke-dasharray="2 2.5"/></svg>';

  // Кнопка «Смотреть симуляцию» под решением задачи из банка; симуляция открывается тут же, с числами из условия
  function simButton(sim) {
    if (!sim || !window.PhysSims) return "";
    const prem = state.me && state.me.premium;
    return `<button class="btn ghost sim-open">▶ Смотреть симуляцию${prem ? "" : '<span class="badge">Premium</span>'}</button>`;
  }
  function bindSim(root, sim) {
    const b = root.querySelector(".sim-open"), box = root.querySelector(".sim-box");
    if (!b || !box || !sim) return;
    b.onclick = async () => {
      if (box.innerHTML) { box.innerHTML = ""; b.firstChild.textContent = "▶ Смотреть симуляцию"; return; }
      if (!state.me) { try { state.me = await api("/api/me"); } catch (e) { return alert(e.message || e); } }
      if (!state.me.premium) {
        box.innerHTML = `<div class="card"><div class="h2">Симуляция к задаче — в Premium</div>
          <div class="muted">Посмотри движение и поменяй числа из условия — ответ пересчитается сразу.</div>
          <button class="btn violet">Открыть Premium</button></div>`;
        box.querySelector("button").onclick = showPremium;
        return;
      }
      b.firstChild.textContent = "Скрыть симуляцию";
      box.innerHTML = '<div class="sim-embed"></div>';
      window.PhysSims.mount(sim.key, box.firstChild, { params: sim.params, embedded: true });
      api("/api/event", { name: "sim", key: sim.key, from: "task" }).catch(() => {});
      box.scrollIntoView({ behavior: "smooth", block: "start" });
    };
  }

  async function showSims() {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "list-sims";
    setTab("home"); setTitle("Симуляции", true);
    if (!state.me) {
      render(LOADING);
      const t = navId;
      let me;
      try { me = await api("/api/me"); } catch (e) { return t === navId && fail(e); }
      if (t !== navId) return;
      state.me = me;
    }
    const prem = state.me.premium;
    const sims = (window.PhysSims && window.PhysSims.list) || [];
    render(`
      <div class="hero violet"><div class="big">Симуляции</div><div class="sub">Задачи по механике в движении: меняй массу, скорость, длину — и смотри, как меняется ответ</div></div>
      ${sims.map((x) => {
        return `<button class="menu-btn" data-sim="${x.key}">
          <span class="ico" style="background:var(--violet-soft)">${x.icon || SIM_ICON}</span>
          <span><span class="t">${esc(x.title)}</span>${prem ? "" : '<span class="badge">Premium</span>'}<span class="s" style="display:block">${esc(x.sub)}</span></span>
        </button>`;
      }).join("")}
      ${prem ? "" : '<button class="btn violet" id="toprem">Открыть в Premium</button>'}`);
    $screen.querySelectorAll("[data-sim]").forEach((b) => (b.onclick = () =>
      (prem ? showSim(b.dataset.sim) : showPremium())));
    if (!prem) document.getElementById("toprem").onclick = showPremium;
  }

  function showSim(key) {
    const x = ((window.PhysSims && window.PhysSims.list) || []).find((s) => s.key === key);
    if (!x) return showSims();
    state.cardsScreen = "sim";
    setTitle(x.title, true);
    render('<div class="sim-wrap"></div>');
    api("/api/event", { name: "sim", key, from: "list" }).catch(() => {});
    window.PhysSims.mount(key, $screen.querySelector(".sim-wrap"));  // анимация сама остановится, когда экран сменится
  }

  // ───── Мой план (Premium): три самых «дорогих» слабых номера на сегодня, по 5 задач
  const PLAN_ICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#be123c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19V5"/><path d="M4 19h16"/><path d="M8 15l4-4 3 3 5-6"/></svg>';
  const PLAN_STATUS = { weak: ["слабый", "r"], mid: ["средний", "y"], strong: ["сильный", "g"], new: ["не проверен", ""] };
  const planPill = (s) => `<span class="pill ${PLAN_STATUS[s.status][1]}">${s.pct == null ? PLAN_STATUS[s.status][0] : s.pct + "%"}</span>`;

  async function showPlan() {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "list-plan";
    setTab("home"); setTitle("Мой план", true);
    render(LOADING);
    const exam = prefExam();
    const t = navId;
    let d;
    try { d = await api("/api/plan?exam=" + exam); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    const tabs = `<div class="ttabs">${[["ege", "ЕГЭ"], ["oge", "ОГЭ"]].map(([k, t]) => `<button data-exam="${k}" class="${k === exam ? "on" : ""}">${t}</button>`).join("")}</div>`;
    if (!d.premium) {
      render(`${tabs}
        <div class="hero violet"><div class="big">Мой план</div><div class="sub">Каждый день — три номера, где ты теряешь больше всего баллов, по 5 задач в каждом</div></div>
        <div class="card">
          <div class="h2">${d.weak ? `Слабых номеров сейчас: ${d.weak}` : "Найдём твои слабые номера"}</div>
          <div class="muted">План смотрит на последние ответы в каждом номере и учитывает, сколько баллов номер стоит на экзамене. Решил — номер становится сильным и уходит из плана.</div>
          <button class="btn violet" id="toprem">Открыть в Premium</button>
        </div>`);
      document.getElementById("toprem").onclick = showPremium;
    } else {
      const sub = d.lost != null && d.unchecked < d.numbers.length
        ? `Сейчас по проверенным номерам теряешь около ${d.lost} перв. баллов из ${d.total}`
        : "Номера, где ты теряешь больше всего баллов";
      render(`${tabs}
        <div class="hero violet"><div class="big">Сегодня: ${d.completed} из ${d.today.length}</div><div class="sub">${sub}</div></div>
        ${d.today.length ? d.today.map((t) => `<div class="card plan-item">
            <div class="plan-head"><b>${esc(t.title)}</b>${planPill(t)}</div>
            <div class="muted" style="font-size:13px">${t.answered >= 3 ? `Верно ${t.pct}% в последних ${t.answered} ответах` : "Ещё не проверен — реши несколько задач"} · ${t.max} ${t.max === 1 ? "балл" : t.max < 5 ? "балла" : "баллов"} на экзамене</div>
            <div class="progress"><div class="bar"><i style="width:${(100 * t.done) / t.goal}%"></i></div><span>${t.done} / ${t.goal}</span></div>
            <button class="btn ${t.done >= t.goal ? "ghost" : ""}" data-sec="${t.key}">${t.done >= t.goal ? "Готово — ещё задачи" : "Решать"}</button>
          </div>`).join("") : '<div class="card"><div class="h2">Все номера сильные</div><div class="muted">Слабых номеров нет — реши пробник, чтобы проверить себя на время.</div></div>'}
        <div class="group-title">Все номера</div>
        <div class="card plan-all">${d.numbers.map((s) => `<button class="plan-row" data-sec="${s.key}"><span>${esc(s.title)}</span>${planPill(s)}</button>`).join("")}</div>`);
      $screen.querySelectorAll("[data-sec]").forEach((b) => (b.onclick = () => { state.track = exam; state.mode = "quiz"; startSession(b.dataset.sec); }));
    }
    $screen.querySelectorAll("[data-exam]").forEach((b) => (b.onclick = () => { localStorage.setItem("exam", b.dataset.exam); showPlan(); }));
  }

  // ───── Профиль: шапка, цель и дата экзамена, карта номеров, итоги; прогноз и пробники — Premium
  const tgUser = () => (tg && tg.initDataUnsafe && tg.initDataUnsafe.user) || null;
  function avatarHtml(name, size) {
    const u = tgUser();
    const letter = esc(((name || (u && u.first_name) || "?").trim()[0] || "?").toUpperCase());
    const img = u && u.photo_url ? `<img src="${esc(u.photo_url)}" alt="" onerror="this.remove()">` : "";
    return `<span class="avatar" style="width:${size}px;height:${size}px;font-size:${Math.round(size * 0.45)}px">${letter}${img}</span>`;
  }
  const NCELL_TAG = { task20m: "мех", task20t: "тепл", task20e: "эл" };
  const LOCK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
  const pointsWord = (n) => (n % 100 >= 11 && n % 100 <= 14 ? "баллов" : n % 10 === 1 ? "балл" : n % 10 >= 2 && n % 10 <= 4 ? "балла" : "баллов");

  function scoreChart(hist, goal) {
    const W = 320, H = 150, L = 28, R = 10, T = 10, B = 22;
    const P = 22, x = (i) => (hist.length === 1 ? (L + W - R) / 2 : L + P + ((W - L - R - 2 * P) * i) / (hist.length - 1));
    const y = (v) => T + ((H - T - B) * (100 - v)) / 100;
    const grid = [0, 50, 100].map((v) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#e5e9f2"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="#556070">${v}</text>`).join("");
    const goalLine = goal ? `<line x1="${L}" x2="${W - R}" y1="${y(goal)}" y2="${y(goal)}" stroke="#7c3aed" stroke-dasharray="5 4"/><text x="${L + 4}" y="${y(goal) - 5}" font-size="11" fill="#7c3aed">цель ${goal}</text>` : "";
    const pts = hist.map((h, i) => `${x(i)},${y(h.test)}`).join(" ");
    const dots = hist.map((h, i) => `<circle cx="${x(i)}" cy="${y(h.test)}" r="4" fill="#3b6cf6"/><text x="${x(i)}" y="${y(h.test) - 9}" text-anchor="middle" font-size="11" font-weight="700" fill="#1e293b">${h.test}</text>`).join("");
    return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Тестовые баллы за пробники">${grid}${goalLine}<polyline points="${pts}" fill="none" stroke="#3b6cf6" stroke-width="2.5" stroke-linejoin="round"/>${dots}</svg>`;
  }

  async function showProfile(editing) {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "list-profile"; state.fromProfile = false;
    setTab("home"); setTitle("Профиль", true);
    const exam = prefExam();
    const t = ++navId;
    let d;
    try { d = await api("/api/profile?exam=" + exam); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    const meBtn = document.getElementById("me");
    if (meBtn && !(tgUser() && tgUser().photo_url)) meBtn.innerHTML = avatarHtml(d.name, 34);
    const examName = exam === "ege" ? "ЕГЭ" : "ОГЭ";
    const tabs = `<div class="ttabs">${[["ege", "ЕГЭ"], ["oge", "ОГЭ"]].map(([k, t]) => `<button data-exam="${k}" class="${k === exam ? "on" : ""}">${t}</button>`).join("")}</div>`;
    const status = d.premium
      ? `<span class="pill g">Premium${d.premium_until ? " до " + esc(d.premium_until) : ""}</span>${d.subscribed ? '<div class="muted" style="font-size:13px">Подписка продлевается каждый месяц</div>' : ""}`
      : '<span class="pill">Бесплатный доступ</span>';
    const goalText = d.goal == null ? "" : exam === "ege" ? `${d.goal} ${pointsWord(d.goal)}` : `оценка «${d.goal}»`;
    const countdown = d.days_left == null
      ? "Укажи дату экзамена — будем считать дни"
      : d.days_left > 0 ? `До ${examName} ${d.days_left} ${daysWord(d.days_left)}` : d.days_left === 0 ? `${examName} сегодня — удачи!` : `${examName} уже прошёл`;
    let fc;
    const f = d.forecast;
    if (!d.premium) {
      fc = `<button class="locked" id="fclock">${LOCK}<span>Прогноз балла по твоим номерам — в Premium</span></button>`;
    } else if (!f.checked) {
      fc = '<div class="muted">Прогноз появится, когда решишь по 3 задачи хотя бы в нескольких номерах.</div>';
    } else {
      const now = exam === "ege" ? f.test : f.grade;
      const nowText = exam === "ege" ? `≈ ${f.test} ${pointsWord(f.test)}` : `≈ «${f.grade}» (${f.primary} из ${f.max} перв.)`;
      const gap = d.goal != null && now < d.goal ? (exam === "ege" ? `, до цели не хватает ${d.goal - now}` : "") : d.goal != null ? " — цель достигнута!" : "";
      const bar = exam === "ege" && d.goal ? `<div class="progress"><div class="bar"><i style="width:${Math.min(100, (100 * f.test) / d.goal)}%"></i></div><span>${f.test} / ${d.goal}</span></div>` : "";
      fc = `<div><b>Прогноз сейчас: ${nowText}</b>${gap}</div>${bar}
        <div class="muted" style="font-size:13px">Посчитано по ${f.checked} проверенным номерам из ${f.numbers}. Непроверенные пока дают ноль — реши в них по 3 задачи, и прогноз станет точнее.</div>`;
    }
    const lo = d.goal_range[0], hi = d.goal_range[1];
    const goalInput = exam === "ege"
      ? `<input id="pgoal" type="number" inputmode="numeric" min="${lo}" max="${hi}" placeholder="например, 80" value="${d.goal == null ? "" : d.goal}">`
      : `<div class="btns" id="pgrades">${[3, 4, 5].map((g) => `<button class="btn ${d.goal === g ? "" : "ghost"}" data-g="${g}">«${g}»</button>`).join("")}</div>`;
    const goalCard = editing
      ? `<div class="card">
          <div class="h2">Цель и дата экзамена</div>
          <label class="pf-label">Дата ${examName}<input id="pdate" type="date" value="${d.date || ""}"></label>
          <label class="pf-label">${exam === "ege" ? `Цель, тестовые баллы (${lo}–${hi})` : "Цель — оценка"}${goalInput}</label>
          <div class="btns"><button class="btn ghost" id="pcancel">Отмена</button><button class="btn" id="psave">Сохранить</button></div>
        </div>`
      : `<div class="card">
          <div class="plan-head"><b>${countdown}</b><button class="linkbtn" id="pedit">${d.goal == null && !d.date ? "Указать" : "Изменить"}</button></div>
          <div>${d.goal == null ? '<span class="muted">Цель не задана</span>' : `Цель: <b>${goalText}</b>`}</div>
          ${fc}
          <button class="linkbtn" id="pscale" style="align-self:flex-start">${exam === "ege" ? "Перевод первичных баллов в тестовые" : "Перевод баллов в оценку"} →</button>
        </div>`;
    const cells = d.numbers.map((s) => `<button class="ncell ${PLAN_STATUS[s.status][1] || "n"}" data-sec="${s.key}" title="${esc(s.title)}"><b>${s.n}</b><span>${NCELL_TAG[s.key] || (s.pct == null ? "" : s.pct + "%")}</span></button>`).join("");
    let hist;
    if (exam === "oge") hist = "";
    else if (!d.premium) hist = `<div class="group-title">Пробники</div><button class="locked" id="hlock">${LOCK}<span>${d.history_count ? `График баллов за ${d.history_count} пробн. — в Premium` : "График баллов за пробники — в Premium"}</span></button>`;
    else if (!d.history.length) hist = '<div class="group-title">Пробники</div><div class="card"><div class="muted">Реши полный вариант в Пробнике — здесь появится график тестовых баллов.</div><button class="btn ghost" id="toprob">Открыть Пробник</button></div>';
    else hist = `<div class="group-title">Пробники</div><div class="card">${scoreChart(d.history, d.goal)}
        ${d.history.slice().reverse().slice(0, 5).map((h) => `<div class="plan-head" style="font-size:14px"><span>${esc(h.title)} <span class="muted">· ${h.date.split("-").reverse().join(".")}</span></span><span class="pill ${h.test >= 70 ? "g" : h.test >= 36 ? "y" : "r"}">${h.test}</span></div>`).join("")}</div>`;
    render(`${tabs}
      <div class="card pf-head">
        ${avatarHtml(d.name, 56)}
        <div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0"><div class="h2">${esc(d.name || "Ученик")}</div>${status}</div>
      </div>
      ${goalCard}
      <div class="group-title">Номера ${examName}</div>
      <div class="card">
        <div class="nmap">${cells}</div>
        <div class="nlegend"><span><i class="r"></i>слабый</span><span><i class="y"></i>средний</span><span><i class="g"></i>сильный</span><span><i class="n"></i>не решал</span></div>
      </div>
      <div class="card">
        <div class="stats">
          <div><b>${d.total}</b><span>решено</span></div>
          <div><b style="color:var(--ok)">${d.pct == null ? "—" : d.pct + "%"}</b><span>верно</span></div>
          <div><b>${d.streak}</b><span>${daysWord(d.streak)} подряд</span></div>
        </div>
      </div>
      ${hist}
      <button class="menu-btn" id="pach">
        <span class="ico" style="background:#fef3c7">${achIcon("star", "#b45309")}</span>
        <span><span class="t">Достижения</span><span class="s" style="display:block">Получено ${d.achievements.earned} из ${d.achievements.total}</span></span>
      </button>
      ${d.admin ? `<button class="menu-btn" id="padmin">
        <span class="ico" style="background:#e0e7ff">${ADMIN_ICON}</span>
        <span><span class="t">Админ</span><span class="s" style="display:block">Пользователи, деньги, задачи, поиск ученика</span></span>
      </button>` : ""}
      <button class="menu-btn" id="preport">
        <span class="ico" style="background:#fee2e2"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#b91c1c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V4h12l-1.5 4L16 12H4"/></svg></span>
        <span><span class="t">Сообщить об ошибке</span><span class="s" style="display:block">Что-то не работает или неудобно — напиши, поправим</span></span>
      </button><div id="prepbox"></div>
      <button class="menu-btn" id="pcards">
        <span class="ico" style="background:#ccfbf1">${CARD_ICON}</span>
        <span><span class="t">Карточки формул</span><span class="s" style="display:block">Выучено ${d.cards.learned} из ${d.cards.total}</span></span>
      </button>
      ${d.premium ? "" : '<button class="btn violet" id="toprem">Открыть Premium</button>'}`);
    $screen.querySelectorAll("[data-exam]").forEach((b) => (b.onclick = () => { localStorage.setItem("exam", b.dataset.exam); showProfile(); }));
    $screen.querySelectorAll("[data-sec]").forEach((b) => (b.onclick = () => { state.track = exam; state.mode = "quiz"; startSession(b.dataset.sec); }));
    // открытые из профиля достижения и карточки по «Назад» возвращают в профиль
    document.getElementById("pach").onclick = () => { showAchievements(); state.fromProfile = true; };
    document.getElementById("pcards").onclick = () => { showCards(); state.fromProfile = true; };
    ["fclock", "hlock", "toprem"].forEach((id) => { const b = document.getElementById(id); if (b) b.onclick = showPremium; });
    const tp = document.getElementById("toprob"); if (tp) tp.onclick = showProbnik;
    const ps = document.getElementById("pscale"); if (ps) ps.onclick = () => showScale("profile", exam);
    const pa = document.getElementById("padmin"); if (pa) pa.onclick = showAdmin;
    const pr = document.getElementById("preport"); if (pr) pr.onclick = () => openReport(document.getElementById("prepbox"), null);
    const pe = document.getElementById("pedit"); if (pe) pe.onclick = () => showProfile(true);
    if (editing) {
      let grade = d.goal;
      document.querySelectorAll("#pgrades [data-g]").forEach((b) => (b.onclick = () => {
        grade = +b.dataset.g;
        document.querySelectorAll("#pgrades [data-g]").forEach((x) => x.classList.toggle("ghost", x !== b));
      }));
      document.getElementById("pcancel").onclick = () => showProfile();
      document.getElementById("psave").onclick = async () => {
        const date = document.getElementById("pdate").value || null;
        let goal = grade;
        if (exam === "ege") {
          const v = document.getElementById("pgoal").value.trim();
          goal = v ? +v : null;
          if (goal != null && (!Number.isInteger(goal) || goal < lo || goal > hi)) { alert(`Цель — от ${lo} до ${hi} баллов`); return; }
        }
        state.scale = null;  // цель в калькуляторе баллов — свежая
        const ps = document.getElementById("psave");
        ps.disabled = true;
        const t2 = navId;
        try { await api("/api/profile", { exam, goal, date }); } catch (e) { ps.disabled = false; alert(e.message || e); return; }
        if (t2 === navId) showProfile();
      };
    }
  }

  // ───── Premium: что входит, статус, оплата звёздами
  function showPremium() {
    stopTimer(); state.prob = null;
    setTab("premium"); setTitle("Premium", tgBack); rootTab = "premium"; state.session = null;
    const rows = [
      ["Квиз с 4 вариантами", "да", "да"],
      ["Серия, напоминания", "да", "да"],
      ["Полные решения", "да", "да"],
      ["Режим «как на экзамене»", "20 задач в день", "без лимита"],
      ["Работа над ошибками", "да", "+ повтор по графику"],
      ["Пробник: варианты ФИПИ на время", "1 вариант", "все"],
      ["Свой вариант из любых номеров", "—", "да"],
      ["Статистика и прогноз балла", "кратко", "подробно"],
      ["Достижения", "—", "да"],
      ["Мой план по слабым номерам", "—", "да"],
      ["Симуляции по механике", "—", "да"],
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
      <div id="buy"></div>
      <div class="muted legal"><a href="/terms" data-doc>Условия</a> · <a href="/privacy" data-doc>Конфиденциальность</a></div>
      <div id="ref"></div>
      <div id="tester"></div>`);
    showBuy().then(showReferral);
    showTesterSwitch();
  }

  // Приглашение друзей: ссылка startapp=ref_<id>; друг решил N задач — обоим дни Premium.
  function showReferral() {
    const box = document.getElementById("ref");
    const r = state.me && state.me.referral;
    if (!box || !r) return;
    const stats = r.invited
      ? `<div class="muted">По твоей ссылке пришли: <b>${r.invited}</b> · засчитано: <b>${r.rewarded}</b>${r.bonus_days ? ` · получено: <b>${r.bonus_days} ${daysWord(r.bonus_days)}</b>` : ""}</div>`
      : "";
    box.outerHTML = `<div class="card" id="ref">
        <div class="h2">Пригласи друга — получи Premium</div>
        <div class="muted">Отправь другу ссылку на приложение. Когда друг решит ${r.need} задач, вы оба получите по ${r.days} ${daysWord(r.days)} Premium. Дни начисляются за ${r.max} друзей — это до ${r.days * r.max} ${daysWord(r.days * r.max)}.</div>
        ${stats}
        <div class="btns"><button class="btn violet" id="refshare">Поделиться</button><button class="btn ghost" id="refcopy">Скопировать ссылку</button></div>
      </div>`;
    const text = "Готовлюсь к экзамену по физике в этом приложении: задачи ФИПИ с решениями, пробники, карточки формул. Заходи!";
    document.getElementById("refshare").onclick = () => {
      const url = `https://t.me/share/url?url=${encodeURIComponent(r.link)}&text=${encodeURIComponent(text)}`;
      if (tg && tg.openTelegramLink) tg.openTelegramLink(url); else window.open(url, "_blank");
    };
    const copy = document.getElementById("refcopy");
    copy.onclick = async () => {
      let ok = false;
      try { await navigator.clipboard.writeText(r.link); ok = true; } catch (e) { /* Telegram может не дать буфер обмена */ }
      // запасной путь: поле со ссылкой прямо в карточке — выделяем и копируем (prompt() в Telegram ненадёжен)
      let f = document.getElementById("reflink");
      if (!ok) {
        if (!f) {
          copy.parentElement.insertAdjacentHTML("afterend", '<div class="answer-row"><input id="reflink" readonly aria-label="Ссылка для друга"></div>');
          f = document.getElementById("reflink"); f.value = r.link;
        }
        f.focus(); f.select();
        try { ok = document.execCommand("copy"); } catch (e) { /* останется выделенной */ }
      }
      if (ok) { copy.textContent = "Скопировано"; haptic("success"); setTimeout(() => (copy.textContent = "Скопировать ссылку"), 2000); }
    };
  }

  // Документы открываем поверх приложения (в браузере Telegram), а не вместо него
  document.addEventListener("click", (e) => {
    const link = e.target.closest && e.target.closest("[data-doc]");
    if (!link) return;
    e.preventDefault();
    if (tg && tg.openLink) tg.openLink(link.href); else window.open(link.href, "_blank");
  });

  // Статус Premium или кнопки оплаты звёздами (счёт создаёт сервер, оплату подтверждает бот).
  const PRICE_NOTE = `<div class="muted price-note"><b>Стартовая цена.</b> Позже она может вырасти, но твоя подписка останется по прежней, пока ты её не отменишь.</div>
        <div class="muted price-note">Оплата звёздами Telegram. Подписку можно отменить в любой момент</div>`;
  async function showBuy() {
    if (!state.me) { try { state.me = await api("/api/me"); } catch (e) { return; } }
    const box = document.getElementById("buy");
    if (!box) return;
    const me = state.me;
    if (me.premium && me.paid === false) {
      // пробные или бонусные дни: показываем, до какого числа, и даём оформить Premium заранее
      box.outerHTML = `<div id="buy">
          <div class="card"><div class="h2">Бесплатный Premium до ${esc(me.premium_until)}</div>
          <div class="muted">Пробные или бонусные дни. Чтобы Premium не прервался, оформите его заранее.</div></div>
          <button class="btn violet" data-plan="month">${me.prices.month} звёзд в месяц</button>
          <button class="btn ghost" data-plan="season">${me.prices.season} звёзд — до ${esc(me.season_until)}</button>
          ${PRICE_NOTE}
        </div>`;
      $screen.querySelectorAll("[data-plan]").forEach((b) => (b.onclick = () => buy(b.dataset.plan, b)));
      return;
    }
    if (me.premium) {
      box.outerHTML = me.premium_until
        ? `<div class="card"><div class="h2">Premium активен до ${esc(me.premium_until)}</div>
            <div class="muted">${me.subscribed ? "Подписка продлевается сама каждые 30 дней. Отменить можно в любой момент: Настройки Telegram → Мои звёзды." : "Все возможности Premium открыты."}</div></div>`
        : "";
      return;
    }
    box.outerHTML = `<div id="buy">
        ${me.trial_available ? `<button class="btn violet" id="trial">Попробовать ${me.trial_days} ${daysWord(me.trial_days)} бесплатно</button>` : ""}
        <button class="btn ${me.trial_available ? "ghost" : "violet"}" data-plan="month">${me.prices.month} звёзд в месяц</button>
        <button class="btn ghost" data-plan="season">${me.prices.season} звёзд — до ${esc(me.season_until)}</button>
        ${PRICE_NOTE}
      </div>`;
    const t = document.getElementById("trial");
    if (t) t.onclick = async () => {
      t.disabled = true;
      try { await api("/api/premium/trial", {}); } catch (e) { t.disabled = false; return alert(e.message); }
      haptic("success");
      state.me = null;
      showPremium();
    };
    $screen.querySelectorAll("[data-plan]").forEach((b) => (b.onclick = () => buy(b.dataset.plan, b)));
  }

  async function buy(plan, btn) {
    if (!tg || !tg.openInvoice) return alert("Оплата работает только внутри Telegram");
    btn.disabled = true;
    let url;
    try { url = (await api("/api/premium/invoice", { plan })).url; } catch (e) { btn.disabled = false; return alert(e.message); }
    tg.openInvoice(url, async (status) => {
      btn.disabled = false;
      if (status === "failed") return alert("Оплата не прошла, попробуй ещё раз");
      if (status !== "paid") return;
      haptic("success");
      // оплату записывает бот — ждём, пока сервер увидит Premium (обычно секунда-две)
      for (let i = 0; i < 15; i++) {
        try { state.me = await api("/api/me"); } catch (e) { /* сеть */ }
        if (state.me && state.me.premium) break;
        await new Promise((r) => setTimeout(r, 1000));
      }
      showPremium();
    });
  }

  // Тестировщикам — переключатель «я Premium / я бесплатный» (без оплаты).
  async function showTesterSwitch() {
    if (!state.me) { try { state.me = await api("/api/me"); } catch (e) { return; } }
    const box = document.getElementById("tester");
    if (!box || !state.me.tester) return;
    const on = state.me.premium;
    box.outerHTML = `<div class="card">
        <div class="h2">Для тестирования</div>
        <div class="muted">Сейчас ты видишь приложение как ${on ? "Premium" : "бесплатный"} пользователь.</div>
        <button class="btn ${on ? "ghost" : "violet"}" id="tgl">${on ? "Выключить Premium" : "Включить Premium"}</button>
      </div>`;
    document.getElementById("tgl").onclick = async () => {
      try { const r = await api("/api/tester/premium", { on: !on }); state.me.premium = r.premium; } catch (e) { return alert(e.message); }
      state.me = null;
      showPremium();
    };
  }

  // ───── Админ: сводка (только ADMIN_IDS — сервер отвечает 403 остальным)
  const ADMIN_ICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#4338ca" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>';
  const nf = (x) => (x == null ? "—" : String(x).replace(/\B(?=(\d{3})+(?!\d))/g, " "));
  const pcs = (x) => (x == null ? "—" : x + "%");
  const tiles = (arr) => `<div class="ad-tiles">${arr.map(([v, k]) => `<div><b>${v}</b><span>${k}</span></div>`).join("")}</div>`;
  // столбики по дням: одна величина — один цвет; нажатие на столбик — дата и значение в подписи
  function bars(id, rows, key, unit) {
    const max = Math.max(1, ...rows.map((r) => r[key]));
    const sum = rows.reduce((a, r) => a + r[key], 0);
    return `<div class="ad-chart" id="${id}">
        <div class="ad-bars">${rows.map((r) => `<button class="ad-bar" data-v="${r[key]}" data-d="${r.day}" aria-label="${r.day}: ${r[key]} ${unit}"><i style="height:${r[key] ? Math.max(4, (100 * r[key]) / max) : 0}%"></i></button>`).join("")}</div>
        <div class="ad-axis"><span>${rows[0].day.slice(8, 10)}.${rows[0].day.slice(5, 7)}</span><span class="ad-cap">за 30 дней: ${nf(sum)} ${unit} · максимум ${nf(max)}</span><span>сегодня</span></div>
      </div>`;
  }
  function bindBars() {
    $screen.querySelectorAll(".ad-chart").forEach((ch) => {
      const cap = ch.querySelector(".ad-cap"), base = cap.textContent;
      ch.querySelectorAll(".ad-bar").forEach((b) => (b.onclick = () => {
        const on = !b.classList.contains("on");
        ch.querySelectorAll(".ad-bar.on").forEach((x) => x.classList.remove("on"));
        b.classList.toggle("on", on);
        cap.textContent = on ? `${b.dataset.d.slice(8, 10)}.${b.dataset.d.slice(5, 7)}: ${nf(+b.dataset.v)}` : base;
      }));
    });
  }

  async function showAdmin() {
    stopTimer(); state.prob = null; state.session = null; state.cardsScreen = "admin";
    setTitle("Админ", true);
    render(LOADING);
    const t = navId;
    let s;
    try { s = await api("/api/admin/stats"); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    const u = s.users, m = s.money, l = s.learning, te = s.tech;
    const ret = (r) => `${pcs(r.pct)}<small> из ${r.cohort}</small>`;
    const plans = { month: "месяц 149 ⭐", season: "сезон 590 ⭐", trial: "пробные 3 дня", referral: "за приглашения", gift: "подарок" };
    const exams = ["ege", "oge"].map((ex) => {
      const rows = l.by_number.filter((x) => x.key.startsWith(ex + ":"));
      if (!rows.length) return "";
      return `<div class="h2" style="margin-top:6px">${ex === "ege" ? "ЕГЭ" : "ОГЭ"}</div>
        <div class="ad-nums">${rows.map((x) => `<div class="${x.pct == null ? "" : x.pct >= 75 ? "g" : x.pct >= 50 ? "y" : "r"}"><span>${esc(x.title.replace(/^(ЕГЭ|ОГЭ) · /, ""))}</span><b>${pcs(x.pct)}</b><small>${nf(x.n)}</small></div>`).join("")}</div>`;
    }).join("");
    render(`
      <div class="muted" style="text-align:center;font-size:13px">Данные на ${esc(s.at)} МСК · сутки московские</div>
      <div class="group-title">Пользователи</div>
      <div class="card">
        ${tiles([[nf(u.total), "всего"], [nf(u.new.today), "новых сегодня"], [nf(u.new.d7), "новых за 7 дн."], [nf(u.new.d30), "за 30 дн."]])}
        ${tiles([[nf(u.active.today), "активных сегодня"], [nf(u.active.d7), "за 7 дней"], [nf(u.active.d30), "за 30 дней"]])}
        <div class="h2">Новые по дням</div>${bars("ch-new", u.by_day, "new", "новых")}
        <div class="h2">Решали задачи по дням</div>${bars("ch-act", u.by_day, "active", "чел.-дней")}
        <div class="h2">Возвращаются</div>
        ${tiles([[ret(u.retention.d1), "на 2-й день"], [ret(u.retention.d7), "через неделю"], [ret(u.retention.d30), "через месяц"]])}
        <div class="ad-rows">
          <div><span>Пришли по приглашению</span><b>${nf(u.sources.referral)}</b></div>
          <div><span>Пришли из роликов (кодовое слово)</span><b>${nf(u.sources.video)}</b></div>
          <div><span>Остальные</span><b>${nf(u.sources.other)}</b></div>
          <div><span>Решают ЕГЭ / ОГЭ / оба</span><b>${nf(u.exams.ege)} / ${nf(u.exams.oge)} / ${nf(u.exams.both)}</b></div>
          <div><span>Ещё ничего не решали</span><b>${nf(u.exams.none)}</b></div>
        </div>
      </div>
      <div class="group-title">Деньги</div>
      <div class="card">
        ${tiles([[nf(m.active.paid), "оплачен Premium"], [nf(m.active.trial), "пробный сейчас"], [nf(m.active.bonus), "бонусные дни"]])}
        ${tiles([[nf(m.stars_d30) + " ⭐", "за 30 дней"], [nf(m.stars_total) + " ⭐", "всего"], [pcs(m.trial_conv_pct), "пробный → покупка"]])}
        <div class="h2">Звёзды по дням</div>${bars("ch-stars", m.stars_by_day, "stars", "⭐")}
        <div class="ad-rows">
          ${Object.entries(m.plans).map(([k, v]) => `<div><span>${plans[k] || esc(k)}</span><b>${nf(v.count)}${v.stars ? ` · ${nf(v.stars)} ⭐` : ""}</b></div>`).join("") || '<div><span>Оплат ещё не было</span><b></b></div>'}
          <div><span>Пробных начато / из них купили</span><b>${nf(m.trials)} / ${nf(m.trial_converted)}</b></div>
          <div><span>Платили хоть раз / не продлили</span><b>${nf(m.payers)} / ${nf(m.lapsed)}</b></div>
          <div><span>Приглашено / дошли до 10 задач</span><b>${nf(m.referrals.invited)} / ${nf(m.referrals.rewarded)}</b></div>
          <div><span>Донаты</span><b>${nf(m.donations.count)} · ${nf(m.donations.stars)} ⭐</b></div>
        </div>
      </div>
      <div class="group-title">Обучение</div>
      <div class="card">
        ${tiles([[nf(l.answers.today), "ответов сегодня"], [nf(l.answers.d7), "за 7 дней"], [pcs(l.answers.pct), "верных всего"]])}
        <div class="h2">Ответы по дням</div>${bars("ch-ans", l.answers_by_day, "n", "ответов")}
        <div class="ad-rows">
          <div><span>Всего ответов</span><b>${nf(l.answers.total)}</b></div>
          <div><span>«Как на экзамене» за 7 дней</span><b>${nf(l.answers.exam_mode_d7)}</b></div>
          <div><span>Пробники: начато / закончено / учеников</span><b>${nf(l.probnik.started)} / ${nf(l.probnik.finished)} / ${nf(l.probnik.users)}</b></div>
          <div><span>Средний первичный за полный вариант</span><b>${l.probnik.avg_full == null ? "—" : l.probnik.avg_full + " из 45"}</b></div>
          <div><span>Симуляции за 30 дней: открытий / из разбора задачи</span><b>${nf(l.sims.reduce((a, x) => a + x.n, 0))} / ${nf(l.sims.reduce((a, x) => a + x.from_task, 0))}</b></div>
          ${l.sims.map((x) => `<div><span>· ${esc(((window.PhysSims && window.PhysSims.list.find((y) => y.key === x.key)) || { title: x.key }).title)}</span><b>${nf(x.n)} <small class="muted">(${nf(x.users)} чел.)</small></b></div>`).join("")}
          <div><span>Карточки: учеников / выучено / отметок за 7 дн.</span><b>${nf(l.cards.users)} / ${nf(l.cards.learned)} / ${nf(l.cards.d7)}</b></div>
        </div>
      </div>
      <div class="card">
        <div class="h2">% верных по номерам</div>
        <div class="muted" style="font-size:13px">Справа — сколько ответов. Красные — где ученикам труднее всего.</div>
        ${exams || '<div class="muted">Ответов пока нет</div>'}
      </div>
      <div class="card">
        <div class="h2">Самые трудные задачи</div>
        <div class="muted" style="font-size:13px">Не меньше 10 ответов, меньше всего верных — стоит проверить условие и ответ.</div>
        ${l.hardest.length ? l.hardest.map((h) => `<div class="ad-hard"><div><b>${pcs(h.pct)}</b> верно · ${nf(h.n)} отв. · <span class="muted">${esc(h.section)} · ${esc(h.id)}</span></div><div class="ad-q">${esc(h.text.replace(/<[^>]+>/g, "").replace(/\$/g, ""))}…</div></div>`).join("") : '<div class="muted">Пока мало ответов</div>'}
      </div>
      <div class="group-title">Сообщения об ошибках</div>
      <div class="card">
        <div class="muted" style="font-size:13px">От учеников за 7 дней: ${nf(s.feedback.reports_d7)}. Новые сразу приходят в бот.</div>
        ${s.feedback.reports.length ? s.feedback.reports.map((r) => `<div class="ad-hard"><div class="muted" style="font-size:13px">${esc(r.at)} · id ${r.uid}${r.qid ? " · задача " + esc(r.qid) : ""}${r.ctx ? " · " + esc(r.ctx) : ""}</div><div>${esc(r.text)}</div></div>`).join("") : '<div class="muted">Пока никто не писал</div>'}
        <div class="h2" style="margin-top:6px">Ошибки JavaScript у учеников</div>
        <div class="muted" style="font-size:13px">За сегодня: ${nf(s.feedback.js_d1)}. Ниже — самые частые за 7 дней.</div>
        ${s.feedback.js_errors.length ? s.feedback.js_errors.map((r) => `<div class="ad-hard"><div><b>${nf(r.n)}×</b> ${esc(r.text)}</div><div class="ad-q">${esc(r.ctx || "")} · последний раз ${esc(r.at)}</div></div>`).join("") : '<div class="muted">Ошибок нет</div>'}
      </div>
      <div class="group-title">Ученик</div>
      <div class="card">
        <div class="answer-row"><input id="adq" ${TEXT_IN} placeholder="id ученика"></div>
        <button class="btn" id="adfind">Найти</button>
        <div id="adres"></div>
      </div>
      <div class="group-title">Техническое</div>
      <div class="card ad-rows">
        <div><span>База данных</span><b>${te.db_mb == null ? "—" : te.db_mb + " МБ"}</b></div>
        <div><span>Сервер работает</span><b>${te.uptime_h} ч</b></div>
        <div><span>Запросов с запуска / среднее время</span><b>${nf(te.requests)} / ${te.avg_ms == null ? "—" : te.avg_ms + " мс"}</b></div>
        <div><span>Медленных (&gt;1 с)</span><b>${nf(te.slow)}</b></div>
        <div><span>Ошибок 4xx / 5xx</span><b>${nf(te.errors_4xx)} / ${nf(te.errors_5xx)}</b></div>
      </div>
      <div class="muted" style="text-align:center;font-size:13px">Таблица всех пользователей для Excel — команда /admin_csv в боте. Сводка приходит в бот каждый день в 9:00.</div>`);
    bindBars();
    const find = async () => {
      const box = document.getElementById("adres"), q = document.getElementById("adq").value.trim();
      if (!q) return document.getElementById("adq").focus();
      box.innerHTML = '<div class="muted">Ищу…</div>';
      let r;
      try { r = await api("/api/admin/user?q=" + encodeURIComponent(q)); } catch (e) { box.innerHTML = `<div class="muted">${esc(e.message)}</div>`; return; }
      box.innerHTML = r.users.length ? r.users.map((x) => `<div class="ad-user">
          <div class="h2">${esc(x.name || "без имени")} <span class="muted" style="font-size:13px">id ${x.id}</span></div>
          <div class="ad-rows">
            <div><span>Пришёл / заходил</span><b>${esc(x.first_seen.slice(0, 10))} / ${esc(x.last_seen.slice(0, 10))}</b></div>
            <div><span>Ответов / верно / серия</span><b>${nf(x.answers)} / ${pcs(x.pct)} / ${x.streak}</b></div>
            <div><span>Premium</span><b>${x.premium_until ? "до " + esc(x.premium_until) : "нет"}</b></div>
            ${x.weak.length ? `<div><span>Слабые номера</span><b>${x.weak.map((w) => `${esc(w.title.replace(/^(ЕГЭ|ОГЭ) · /, ""))} ${pcs(w.pct)}`).join(", ")}</b></div>` : ""}
            ${x.payments.map((p) => `<div><span>${plans[p.plan] || esc(p.plan)} · ${esc(p.at.slice(0, 10))}</span><b>${p.stars ? p.stars + " ⭐" : ""} до ${esc(p.until.slice(0, 10))}</b></div>`).join("")}
            ${x.probnik.map((p) => `<div><span>${esc(p.title)}</span><b>${esc(p.score)}</b></div>`).join("")}
          </div>
          ${x.last.length ? `<div class="muted" style="font-size:13px">Последние ответы: ${x.last.map((a) => `${a.correct ? "✓" : "✗"} ${esc(a.title.replace(/^(ЕГЭ|ОГЭ) · /, ""))}`).join(" · ")}</div>` : ""}
          <div class="btns"><button class="btn ghost" data-gift="${x.id}" data-days="7">+7 дней Premium</button><button class="btn violet" data-gift="${x.id}" data-days="30">+30 дней</button></div>
        </div>`).join("") : '<div class="muted">Никого не нашёл</div>';
      box.querySelectorAll("[data-gift]").forEach((b) => (b.onclick = async () => {
        if (!confirm(`Подарить ${b.dataset.days} дней Premium пользователю ${b.dataset.gift}?`)) return;
        try { const res = await api("/api/admin/premium", { uid: +b.dataset.gift, days: +b.dataset.days }); alert(`Готово: Premium до ${res.until}`); find(); }
        catch (e) { alert(e.message || e); }
      }));
    };
    document.getElementById("adfind").onclick = find;
    document.getElementById("adq").onkeydown = (e) => { if (e.key === "Enter") find(); };
  }

  // ───── Перевод баллов: ЕГЭ — первичные → тестовые, ОГЭ — первичные → оценка (шкалы ФИПИ 2026)
  async function showScale(back, exam) {
    stopTimer(); state.prob = null; state.session = null;
    state.cardsScreen = "scale"; state.scaleBack = back;
    setTitle("Перевод баллов", true);
    if (!state.scale) {
      render(LOADING);
      const t = navId;
      try { state.scale = await api("/api/scale"); } catch (e) { return t === navId && fail(e); }
      if (t !== navId) return;
    }
    drawScale(exam || prefExam());
  }

  function drawScale(exam) {
    const d = state.scale, ege = exam === "ege", x = d[exam];
    const grade = (p) => (x.grades.find(([low]) => p >= low) || [0, 2])[1];
    const value = (p) => (ege ? x.scale[p] : grade(p));
    // с какого первичного балла достигается цель (или порог, если цели нет)
    const need = (target) => { for (let p = 0; p <= x.total; p++) if (value(p) >= target) return p; return null; };
    const goalP = x.goal != null ? need(x.goal) : null;
    const start = goalP != null ? goalP : ege ? need(x.pass) : x.grades[x.grades.length - 1][0];
    const table = ege
      ? `<div class="scale-grid">${x.scale.map((t, p) => `<div class="${t < x.pass ? "low" : ""} ${p === goalP ? "goal" : ""}"><b>${p}</b><span>${t}</span></div>`).join("")}</div>`
      : `<div class="scale-rows">${[[0, 2], ...x.grades.slice().reverse()].map(([low, g], i, arr) => {
          const hi = i + 1 < arr.length ? arr[i + 1][0] - 1 : x.total;
          return `<div class="${g === x.goal ? "goal" : ""}"><span>${low}–${hi} первичных</span><b>«${g}»</b></div>`;
        }).join("")}</div>`;
    render(`
      <div class="ttabs">${[["ege", "ЕГЭ"], ["oge", "ОГЭ"]].map(([k, t]) => `<button data-exam="${k}" class="${k === exam ? "on" : ""}">${t}</button>`).join("")}</div>
      <div class="card scale-calc">
        <div class="scale-big"><span><b id="scP">${start}</b><small>первичных</small></span><span class="arrow">→</span><span><b id="scT"></b><small>${ege ? "тестовых" : "оценка"}</small></span></div>
        <input type="range" id="scR" min="0" max="${x.total}" step="1" value="${start}" aria-label="Первичные баллы">
        <div class="muted" id="scNote" style="text-align:center"></div>
      </div>
      <div class="card">
        <div class="h2">${ege ? "Шкала ЕГЭ по физике 2026" : "Оценка за ОГЭ по физике 2026"}</div>
        <div class="muted" style="font-size:13px">${ege ? `Первичный балл (из ${x.total}) → тестовый (из 100). В клетке сверху — первичный балл, снизу — тестовый. Минимум для аттестата и поступления — ${x.pass} тестовых.` : `Всего ${x.total} первичных баллов.`}${x.goal != null ? " Твоя цель отмечена." : ""}</div>
        ${table}
      </div>`);
    const upd = () => {
      const p = +document.getElementById("scR").value, v = value(p);
      document.getElementById("scP").textContent = p;
      document.getElementById("scT").textContent = ege ? v : `«${v}»`;
      let note = ege ? (v < x.pass ? `Ниже порога — нужно хотя бы ${need(x.pass)} первичных` : "Порог пройден") : "";
      if (x.goal != null) note += (note ? " · " : "") + (v >= x.goal ? "цель достигнута" : `до цели ${ege ? x.goal : "«" + x.goal + "»"} ещё ${goalP - p} перв. б.`);
      else note += (note ? " · " : "") + "цель можно задать в профиле";
      document.getElementById("scNote").textContent = note;
    };
    document.getElementById("scR").oninput = upd;
    upd();
    $screen.querySelectorAll("[data-exam]").forEach((b) => (b.onclick = () => drawScale(b.dataset.exam)));
  }

  // ───── Пробник
  const CLOCK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5"/><path d="M9 2h6"/></svg>';
  let timerId = null;
  function stopTimer() { if (timerId) { clearInterval(timerId); timerId = null; } }
  function hms(sec) {
    sec = Math.max(0, Math.floor(sec));
    const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), x = sec % 60;
    return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(x).padStart(2, "0");
  }

  async function showProbnik() {
    stopTimer();
    setTab("probnik"); setTitle("Пробник", tgBack); rootTab = "probnik"; state.session = null; state.prob = null; state.cardsScreen = null;
    render(LOADING);
    const t = navId;
    let d;
    try { d = await api("/api/probnik?exam=" + prefExam()); } catch (e) { return t === navId && fail(e); }
    if (t !== navId) return;
    state.probHome = d;
    drawProbnik(d);
  }

  // Экран пробника по уже загруженным данным; отметка номеров перерисовывает его без запроса и без прыжка наверх.
  function drawProbnik(d) {
    // без Premium: один вариант ФИПИ бесплатно, дальше — Premium
    const free = !d.premium;
    const open = !free || d.free_left > 0;
    const ege = d.exam !== "oge", name = ege ? "ЕГЭ" : "ОГЭ";
    const tabs = `<div class="ttabs">${[["ege", "ЕГЭ"], ["oge", "ОГЭ"]].map(([k, t]) => `<button data-exam="${k}" class="${k === d.exam ? "on" : ""}">${t}</button>`).join("")}</div>`;
    const fullTime = `${Math.floor(d.full_minutes / 60)} ч${d.full_minutes % 60 ? " " + (d.full_minutes % 60) + " мин" : ""}`;
    const intro = free ? `
      <div class="hero violet">
        <div class="big">Пробник ${name}</div>
        <div class="sub">Вариант ФИПИ на время, как на экзамене: таймер, бланк ответов, первичные баллы и ${ege ? "тестовые баллы" : "оценка"}, вторая часть — по критериям ФИПИ</div>
      </div>
      <div class="card">
        <div class="muted">${d.free_left > 0
          ? "Один вариант — бесплатно: реши его на время и узнай прогноз балла и свои слабые номера."
          : d.active ? "Бесплатный вариант уже идёт — продолжай его ниже. Ещё варианты ФИПИ, свой вариант из любых номеров и повтор слабых номеров — в Premium."
          : "Бесплатный вариант решён. Ещё варианты ФИПИ, свой вариант из любых номеров и повтор слабых номеров — в Premium."}</div>
        ${d.free_left > 0 ? "" : '<button class="btn violet" id="toprem">Подробнее о Premium</button>'}
      </div>` : "";
    // без Premium номеров нет — не запоминаем пустой выбор (после Premium отмечены будут все)
    if (state.probSelExam !== d.exam) state.probSel = null;
    const sel = state.probSel || new Set(d.numbers.map((x) => x.n));
    if (d.numbers.length) { state.probSel = sel; state.probSelExam = d.exam; }
    const maxOf = Object.fromEntries(d.numbers.map((x) => [x.n, x.max]));
    const pts = [...sel].reduce((a, n) => a + (maxOf[n] || 0), 0);
    const mins = sel.size ? Math.max(10, Math.round((d.full_minutes * pts) / d.total)) : 0;
    const active = d.active ? `
      <button class="menu-btn" id="cont" style="border:2px solid var(--violet)">
        <span class="ico" style="background:var(--violet-soft);color:#7c3aed">${CLOCK}</span>
        <span><span class="t">Продолжить: ${esc(d.active.title)}</span><span class="s" style="display:block">Таймер идёт — осталось ${hms((Date.parse(d.active.deadline) - Date.now()) / 1000)}</span></span>
      </button>` : "";
    const variants = d.variants.length
      ? d.variants.map((v) => `<button class="row-btn" data-var="${esc(v.key)}"><span>${glue(esc(v.title))}<span class="muted" style="display:block;font-weight:600;font-size:13px">${glue(esc(v.source))} · ${v.minutes}\u00a0мин</span></span><span class="pill ${v.best == null ? "" : "g"}">${v.best != null ? "лучший " + v.best : !open ? "Premium" : free ? "бесплатно" : "не решал"}</span></button>`).join("")
      : '<div class="muted">Варианты ФИПИ скоро появятся здесь. А пока — собери свой вариант ниже.</div>';
    const history = d.history.length ? `
      <div class="group-title">Последние результаты</div>
      ${d.history.map((h) => `<button class="row-btn" data-att="${h.id}"><span>${esc(h.title)}<span class="muted" style="display:block;font-weight:600;font-size:13px">${esc(h.date)}</span></span><span class="pill">${h.primary} из ${h.max}${h.test != null ? " · " + h.test + " б." : h.grade != null ? " · «" + h.grade + "»" : ""}</span></button>`).join("")}` : "";
    const builder = free ? `
      <div class="group-title">Собрать свой вариант</div>
      <div class="card">
        <div class="muted">Свой вариант из любых номеров — например, только слабые — в Premium.</div>
        <button class="btn ghost" id="toprem2">Подробнее о Premium</button>
      </div>` : `
      <div class="group-title">Собрать свой вариант</div>
      <div class="card">
        <div class="muted">${ege ? "Прогноз ЕГЭ-2027: на каждом номере — самая вероятная тема по демоверсии, сборнику и ЕГКР этого года и по вариантам 2026 года. Отметь номера." : "Отметь номера — из каждого возьмём случайную задачу."} Время — пропорционально баллам, полный вариант — ${fullTime}.</div>
        <div class="btns">
          <button class="btn ghost" data-q="all">Все</button><button class="btn ghost" data-q="p1">Часть 1</button><button class="btn ghost" data-q="p2">Часть 2</button>
        </div>
        <div class="grid">${d.numbers.map((x) => `<button class="num ${sel.has(x.n) ? "pick" : ""}" data-n="${x.n}" aria-pressed="${sel.has(x.n)}"><b>${x.n}</b><span>${x.max} б.</span></button>`).join("")}</div>
        <div class="muted">Выбрано: ${sel.size} · ${pts} перв. б. · ${mins} мин</div>
        <button class="btn violet" id="go" ${sel.size ? "" : "disabled"}>Начать</button>
      </div>`;
    render(`
      ${tabs}
      ${intro}
      ${active}
      <div class="group-title">Варианты ФИПИ ${name}</div>
      ${variants}
      <button class="row-btn" id="scale"><span>Перевод баллов<span class="muted" style="display:block;font-weight:600;font-size:13px">${ege ? "Первичные → тестовые по шкале ФИПИ 2026" : "Первичные → оценка по шкале ФИПИ 2026"}</span></span><span class="pill">${ege ? "45 → 100" : "39 → «5»"}</span></button>
      ${builder}
      ${history}`);
    ["toprem", "toprem2"].forEach((id) => { const b = document.getElementById(id); if (b) b.onclick = showPremium; });
    document.getElementById("scale").onclick = () => showScale("probnik", d.exam);
    $screen.querySelectorAll("[data-exam]").forEach((b) => (b.onclick = () => {
      if (b.dataset.exam === d.exam) return;
      localStorage.setItem("exam", b.dataset.exam);
      showProbnik();
    }));
    if (d.active) document.getElementById("cont").onclick = () => openAttempt(d.active.id);
    $screen.querySelectorAll("[data-var]").forEach((b) => (b.onclick = () => (open ? startProbnik({ variant: b.dataset.var }) : showPremium())));
    $screen.querySelectorAll("[data-att]").forEach((b) => (b.onclick = () => openAttempt(+b.dataset.att)));
    const redraw = () => quietly(() => drawProbnik(d));
    $screen.querySelectorAll("[data-n]").forEach((b) => (b.onclick = () => { const n = +b.dataset.n; sel.has(n) ? sel.delete(n) : sel.add(n); redraw(); }));
    $screen.querySelectorAll("[data-q]").forEach((b) => (b.onclick = () => {
      sel.clear();
      d.numbers.forEach((x) => { if (b.dataset.q === "all" || (b.dataset.q === "p2") === x.part2) sel.add(x.n); });
      redraw();
    }));
    if (!free) document.getElementById("go").onclick = () => startProbnik({ exam: d.exam, numbers: [...sel] });
  }

  async function startProbnik(body) {
    const title = body.variant ? "вариант" : `свой вариант (${body.numbers.length} зад.)`;
    if (!confirm(`Начать ${title}? Таймер пойдёт сразу.`)) return;
    const t = navId;
    try {
      const r = await api("/api/probnik/start", body);
      if (t === navId) openAttempt(r.id);
    } catch (e) {
      if (e.status === 409) {  // уже идёт другой пробник — предлагаем вернуться в него, а не просто отказываем
        let id = null;
        try { id = JSON.parse(e.message).active; } catch (x) { /* старый ответ сервера */ }
        if (id && confirm("Сейчас уже идёт другой пробник — одновременно можно решать только один. Открыть его?")) return openAttempt(id);
        return showProbnik();
      }
      if (e.status === 402) return showPremium();
      alert(e.message || e);
    }
  }

  async function openAttempt(id) {
    stopTimer();
    render(LOADING);
    const t = navId;
    let a;
    try { a = await api(`/api/probnik/${id}`); } catch (e) { return t === navId && fail(e); }
    if (!state.me) { try { state.me = await api("/api/me"); } catch (e) { /* без него итог покажет предложение Premium */ } }
    if (t !== navId) return;
    state.prob = { a, i: 0, offset: Date.parse(a.now) - Date.now() };
    a.finished ? showProbResults() : showProbTask();
  }

  function probLeft() {
    const p = state.prob;
    return (Date.parse(p.a.deadline) - (Date.now() + p.offset)) / 1000;
  }

  async function saveProbAnswer() {
    if (probPending.size) flushProbSaves();  // досылаем то, что не ушло без связи
    const p = state.prob;
    if (!p || p.a.finished) return;
    const it = p.a.items[p.i];
    if (it.part2 || it.options) return;  // варианты сохраняются по нажатию
    if (!document.getElementById("ans")) return;  // открыт не экран задания (бланк, результат) — читать нечего
    const v = readBlank(it);
    const key = String(p.i);
    if (JSON.stringify(v) === JSON.stringify(p.a.answers[key] ?? null)) return;
    if (v == null) delete p.a.answers[key]; else p.a.answers[key] = v;
    return queueProbSave(p.a.id, p.i, v);
  }

  // Ответы пробника уходят на сервер фоном, по очереди: экран не ждёт сети. Не дошло (нет связи) —
  // ответ остаётся в очереди и досылается при следующем сохранении и обязательно перед завершением.
  const probPending = new Map();
  let probFlushing = null;
  // связь вернулась — досылаем сразу; пока в очереди что-то есть — пробуем раз в 10 секунд
  window.addEventListener("online", () => probPending.size && flushProbSaves());
  setInterval(() => probPending.size && !probFlushing && flushProbSaves(), 10000);
  function queueProbSave(id, i, value) {
    probPending.set(`${id}:${i}`, { id, i, value });
    return flushProbSaves();
  }
  function flushProbSaves() {
    if (probFlushing) return probFlushing.then(() => (probPending.size ? flushProbSaves() : undefined));
    probFlushing = (async () => {
      for (const [k, x] of [...probPending]) {
        try {
          await api(`/api/probnik/${x.id}/answer`, { i: x.i, value: x.value });
          if (probPending.get(k) === x) probPending.delete(k);
        } catch (e) {
          if (e.status === 409) {  // время вышло — сервер ответы уже не принимает
            for (const kk of [...probPending.keys()]) if (kk.startsWith(x.id + ":")) probPending.delete(kk);
            if (state.prob && state.prob.a.id === x.id && !state.prob.finishing) finishProbnik(true);
            return;
          }
          return;  // нет связи — попробуем при следующем сохранении
        }
      }
    })().finally(() => { probFlushing = null; });
    return probFlushing;
  }

  function showProbTask() {
    const p = state.prob;
    const a = p.a;
    const it = a.items[p.i];
    const saved = a.answers[String(p.i)];
    setTitle(a.title, true); setTab("probnik");
    const nav = a.items.map((x, k) => {
      const done = x.part2 ? "" : a.answers[String(k)] != null ? "done" : "";
      return `<button class="chip ${done} ${k === p.i ? "cur" : ""}" data-go="${k}">${x.n}</button>`;
    }).join("");
    let field;
    if (it.part2) {
      field = `<div class="card"><div class="muted">Развёрнутое решение пиши на листке, как на экзамене. После завершения откроешь эталонное решение с критериями и поставишь себе баллы (максимум ${it.max}).</div></div>`;
    } else if (it.options) {
      const ch = saved && saved.choice;
      field = `<div class="opts one">${it.options.map((o, k) => `<button class="opt ${ch === k ? "sel" : ""}" data-k="${k}">${esc(o)}</button>`).join("")}</div>`;
    } else {
      field = `<div class="card"><label for="ans" class="muted" style="font-weight:700">${unitLabel(it)}</label>${blankFields(it, saved)}<div class="muted" style="font-size:13px">${esc(it.hint || "")}</div></div>`;
    }
    const last = p.i + 1 >= a.items.length;
    const oldChips = $screen.querySelector(".chips");
    const chipsX = oldChips ? oldChips.scrollLeft : null;
    render(`
      <div class="timer" id="timer">${CLOCK}<span id="tleft">${hms(probLeft())}</span></div>
      <div class="chips">${nav}</div>
      <div class="card">
        <div class="q-origin">Задание ${it.n} · ${it.max} ${it.max === 1 ? "балл" : it.max < 5 ? "балла" : "баллов"}</div>
        ${qImg(it)}
        <div class="q-text">${rich(it.text)}</div>
      </div>
      ${field}
      <div class="btns">
        <button class="btn ghost" id="prev" ${p.i ? "" : "disabled"}>Назад</button>
        <button class="btn" id="next">${last ? "К бланку" : "Дальше"}</button>
      </div>
      <button class="btn violet" id="fin">Завершить пробник</button>`);
    // лента номеров плавно доезжает от прошлой позиции до текущего номера
    if (chipsX != null) { $screen.querySelector(".chips").scrollLeft = chipsX; centerChips(true); }
    const nextIt = a.items[p.i + 1];
    if (nextIt && nextIt.image) preload(nextIt.image);
    const t = navId;
    const go = (k) => { saveProbAnswer(); if (t === navId && state.prob === p) { p.i = k; showProbTask(); } };  // не ждём сеть
    $screen.querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => go(+b.dataset.go)));
    document.getElementById("prev").onclick = () => go(p.i - 1);
    document.getElementById("next").onclick = () => { if (!last) return go(p.i + 1); saveProbAnswer(); if (t === navId && state.prob === p) showProbSheet(); };
    document.getElementById("fin").onclick = () => finishProbnik(false);
    $screen.querySelectorAll(".opt").forEach((b) => (b.onclick = async () => {
      const k = +b.dataset.k;
      a.answers[String(p.i)] = { choice: k };
      $screen.querySelectorAll(".opt").forEach((o) => o.classList.toggle("sel", +o.dataset.k === k));
      queueProbSave(a.id, p.i, { choice: k });
    }));
    $screen.querySelectorAll(".answer-row input").forEach((i) => (i.onchange = saveProbAnswer));
    startTimer();
  }

  // Бланк: все ответы первой части одним списком перед сдачей.
  function showProbSheet() {
    const p = state.prob;
    const a = p.a;
    setTitle("Бланк ответов", true);
    render(`
      <div class="timer" id="timer">${CLOCK}<span id="tleft">${hms(probLeft())}</span></div>
      <div class="card" style="padding:6px 14px">
        ${a.items.map((it, k) => {
          const v = a.answers[String(k)];
          const shown = it.part2 ? "на листке" : v == null ? "—" : v.choice != null ? it.options[v.choice] : Array.isArray(v) ? v[0] + " ± " + v[1] : v;
          return `<button class="sheet-row" data-go="${k}"><span>№${it.n}</span><span class="${v == null && !it.part2 ? "muted" : ""}">${esc(shown)}</span></button>`;
        }).join("")}
      </div>
      <button class="btn violet" id="fin">Завершить пробник</button>`);
    $screen.querySelectorAll("[data-go]").forEach((b) => (b.onclick = () => { p.i = +b.dataset.go; showProbTask(); }));
    document.getElementById("fin").onclick = () => finishProbnik(false);
    startTimer();
  }

  function startTimer() {
    stopTimer();
    const tick = () => {
      const el = document.getElementById("tleft");
      if (!el || !state.prob) return stopTimer();
      const left = probLeft();
      el.textContent = hms(left);
      document.getElementById("timer").classList.toggle("low", left < 600);
      if (left <= 0) finishProbnik(true);
    };
    tick();
    timerId = setInterval(tick, 1000);
  }

  async function finishProbnik(timeUp) {
    const p = state.prob;
    if (!p || p.finishing) return;
    if (!timeUp) {
      const empty = p.a.items.filter((it, k) => !it.part2 && p.a.answers[String(k)] == null).length;
      if (!confirm(empty ? `Без ответа: ${empty}. Всё равно завершить?` : "Завершить пробник и посмотреть результат?")) return;
    }
    p.finishing = true;
    stopTimer();
    try { await saveProbAnswer(); await flushProbSaves(); } catch (e) { /* время вышло — сервер уже не примет */ }
    if (!timeUp && [...probPending.keys()].some((k) => k.startsWith(p.a.id + ":"))) {
      p.finishing = false;
      if (state.prob === p) startTimer();
      return alert("Нет связи с сервером — часть ответов ещё не сохранена. Проверь интернет и нажми «Завершить» ещё раз.");
    }
    try { p.a = await api(`/api/probnik/${p.a.id}/finish`, {}); } catch (e) {
      p.finishing = false;
      if (state.prob === p && !timeUp) startTimer();  // таймер снова идёт — можно нажать «Завершить» ещё раз
      return alert(e.message || e);
    }
    if (state.prob !== p) return;  // пока завершали, ушли с экрана пробника — результат откроется из истории
    if (timeUp) alert("Время вышло — пробник завершён.");
    showProbResults();
  }

  function showProbResults() {
    stopTimer();
    const p = state.prob;
    const r = p.a.results;
    setTitle("Результат", true); setTab("probnik");
    const cls = (row) => (row.points == null ? "" : row.points === row.max ? "g" : row.points > 0 ? "y" : "r");
    const part1 = r.rows.filter((x) => !x.part2);
    const part2 = r.rows.filter((x) => x.part2);
    const weak = [...new Set(r.rows.filter((x) => x.points != null && x.points < x.max).map((x) => x.n))].sort((a, b) => a - b);
    const prem = state.me && state.me.premium;
    render(`
      <div class="card result">
        <div class="big">${r.primary} из ${r.max}</div>
        <div class="muted" style="text-align:center">${r.test != null
          ? `первичных баллов → <b>${r.test}</b> тестовых (порог ${r.pass})`
          : r.grade != null ? `первичных баллов → оценка <b>«${r.grade}»</b>`
          : `первичных баллов (${r.exam === "oge" ? "оценка" : "тестовые"} — только для полного варианта)`}</div>
        ${r.self_pending ? `<div class="muted" style="text-align:center">Оцени вторую часть ниже — ещё ${r.self_pending} зад.</div>` : ""}
      </div>
      ${weak.length ? `<div class="card">
        <div class="h2">Слабые номера</div>
        <div class="muted">Потеряны баллы в №${weak.join(", №")}.${prem ? "" : " С Premium — свой вариант только из этих номеров, ещё варианты ФИПИ и повтор ошибок по графику."}</div>
        <button class="btn violet" id="weak">${prem ? "Вариант из слабых номеров" : "Подробнее о Premium"}</button>
      </div>` : ""}
      ${part1.length ? `<div class="group-title">Часть 1</div>
      <div class="card" style="padding:6px 14px">${part1.map((x) => `
        <button class="sheet-row" data-open="${x.i}"><span>№${x.n}</span><span class="res">${esc(x.your)}${x.points === x.max ? "" : ` → <b>${esc(x.correct)}</b>`}</span><span class="pill ${cls(x)}">${x.points}/${x.max}</span></button>
        <div class="sol" id="s${x.i}" hidden></div>`).join("")}</div>` : ""}
      ${part2.length ? `<div class="group-title">Часть 2 — оцени себя по критериям</div>
      ${part2.map((x) => `<div class="card">
        <div class="row-head"><b>Задание ${x.n}</b><span class="pill ${cls(x)}">${x.points == null ? "не оценено" : x.points + "/" + x.max}</span></div>
        <button class="btn ghost" data-open="${x.i}">Решение и критерии</button>
        <div class="sol" id="s${x.i}" hidden></div>
        <div class="score">${Array.from({ length: x.max + 1 }, (_, k) => `<button class="sc ${x.points === k ? "on" : ""}" data-self="${x.i}" data-p="${k}">${k}</button>`).join("")}</div>
      </div>`).join("")}` : ""}
      <button class="btn" id="back2">К пробникам</button>`);
    $screen.querySelectorAll("[data-open]").forEach((b) => (b.onclick = () => {
      const x = r.rows.find((y) => y.i === +b.dataset.open);
      const box = document.getElementById("s" + x.i);
      if (!box.hidden) { box.hidden = true; return; }
      box.innerHTML = `<div class="solution">
          ${x.part2 ? "" : `<div><b>Ответ:</b> ${esc(x.correct)}</div>`}
          <div>${rich(x.solution || x.explanation)}</div>
          ${x.solution_images.map((u) => `<img src="${esc(u)}" alt="Решение">`).join("")}
          ${x.criteria ? `<div class="crit">${x.criteria.map((c) => `<div>${esc(c)}</div>`).join("")}</div>` : ""}
          ${simButton(x.sim)}<div class="sim-box"></div>
        </div>`;
      bindSim(box, x.sim);
      box.hidden = false;
    }));
    $screen.querySelectorAll("[data-self]").forEach((b) => (b.onclick = async () => {
      const t = navId;
      try { p.a = await api(`/api/probnik/${p.a.id}/self`, { i: +b.dataset.self, points: +b.dataset.p }); } catch (e) { return alert(e.message || e); }
      if (t !== navId) return;
      quietly(showProbResults);
    }));
    document.getElementById("back2").onclick = showProbnik;
    const wb = document.getElementById("weak");
    if (wb) wb.onclick = () => {
      if (!prem) return showPremium();
      const exam = r.exam || "ege";
      localStorage.setItem("exam", exam);
      state.probSel = new Set(weak); state.probSelExam = exam;
      showProbnik();
    };
  }

  // ───── навигация
  function goTo(where) {
    if (where === "home") return showHome();
    if (where === "plan") return showPlan();
    if (where === "profile") return showProfile();
    return showSections();
  }
  function goBack() {
    navAnim = "back";
    if (rootTab) return showHome();
    if (state.cardsScreen === "run") {
      const deck = state.run.deck;
      return deck === "all" ? showCards() : showCards().then((ok) => ok && showDeck(deck));
    }
    if (state.cardsScreen === "deck") return showCards();
    if (state.cardsScreen === "sim") return showSims();
    if (state.cardsScreen === "admin") return showProfile();
    if (state.cardsScreen === "scale") return state.scaleBack === "profile" ? showProfile() : showProbnik();
    if (["list", "list-ach"].includes(state.cardsScreen) && state.fromProfile) return showProfile();
    if (["list", "list-ach", "list-plan", "list-profile", "list-sims"].includes(state.cardsScreen)) return showHome();
    if (state.prob) {
      if (!state.prob.a.finished) saveProbAnswer();
      return showProbnik();
    }
    if (state.session) return goTo(state.session.back);
    showHome();
  }
  $back.onclick = goBack;
  // Пока на телефоне открыта клавиатура, панель вкладок не нужна — она съедает место над клавиатурой и задача уезжает
  if ((tg && /^(android|ios)$/.test(tg.platform || "")) || navigator.maxTouchPoints > 0 && window.matchMedia && matchMedia("(hover: none)").matches) {
    const typing = (el) => el && el.matches && el.matches("input:not([type=range]):not([type=date]):not([type=checkbox]), textarea");
    let kbTimer = 0;
    document.addEventListener("focusin", (e) => { if (typing(e.target)) { clearTimeout(kbTimer); document.body.classList.add("kb"); } });
    document.addEventListener("focusout", (e) => {
      if (typing(e.target)) kbTimer = setTimeout(() => { if (!typing(document.activeElement)) document.body.classList.remove("kb"); }, 150);
    });
  }
  const $me = document.getElementById("me");
  if ($me) {
    $me.innerHTML = avatarHtml("", 34);
    $me.onclick = () => {
      if (state.prob && !state.prob.a.finished) saveProbAnswer();
      showProfile();
    };
  }
  let backAt = 0;  // двойной тап не уводит на два экрана; считаем от прошлого «Назад», а не от показа экрана — иначе нажатие сразу после загрузки терялось
  if (tgBack) tg.BackButton.onClick(() => { if (Date.now() - backAt > 350) { backAt = Date.now(); goBack(); } });
  document.querySelectorAll(".tabs button").forEach((b) => (b.onclick = () => {
    if (state.prob && !state.prob.a.finished) saveProbAnswer();
    stopTimer(); state.prob = null; state.cardsScreen = null; state.fromProfile = false;
    navAnim = "fade";
    if (b.dataset.tab === "home") showHome();
    else if (b.dataset.tab === "sections") showSections();
    else if (b.dataset.tab === "probnik") showProbnik();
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
  } else if (start === "probnik") {
    showProbnik();
  } else if (/^probnik_\d+$/.test(start)) {
    setTab("probnik");
    openAttempt(+start.slice(8));
  } else if (start === "premium") {
    showPremium();
  } else if (start === "cards") {
    showCards();
  } else if (start === "achievements") {
    showAchievements();
  } else if (start === "sims") {
    showSims();
  } else if (start === "plan") {
    showPlan();
  } else if (start === "profile") {
    showProfile();
  } else {
    showHome();
  }
})();
