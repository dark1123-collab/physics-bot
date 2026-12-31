/* Демо «Угадай, что будет»: три опыта из приложения. Без входа, результат нигде не сохраняется. */
(function () {
  "use strict";
  const BOT = "https://t.me/physics112_bot?start=demo";
  const $screen = document.getElementById("screen"), $dots = document.getElementById("dots");
  const num = (x, d) => String(+x.toFixed(d === undefined ? 2 : d)).replace(".", ",");

  const ROUNDS = [
    {
      sim: "loop", params: { H: 2, R: 1, m: 0.5 }, play: "H",
      lead: "Горка такой же высоты, как петля: 2 м. Трения нет, шарик отпускают без толчка.",
      q: "Что сделает шарик?",
      opts: ["Пройдёт петлю до конца", "Сорвётся, не дойдя до верха", "Остановится и скатится обратно"], right: 1,
      why: "С горки высотой с петлю шарику не хватит скорости: чтобы не сорваться наверху, он должен ещё и быстро двигаться. Поэтому нужен запас высоты.",
      task: "Попробуй", todo: "Найди самую маленькую высоту, с которой шарик пройдёт петлю.",
      state: (v) => (v < 2.5 - 1e-6 ? `${num(v)} м: не проходит` : v < 2.5 + 1e-6 ? "Есть! 2,5 м, то есть 2,5 радиуса петли" : `${num(v)} м: проходит, но можно ниже`),
    },
    {
      sim: "hemisphere", params: { R: 1.5, v0: 0 }, play: "R",
      lead: "Шайба соскальзывает с вершины гладкого купола. Трения нет.",
      q: "Где она оторвётся от купола?",
      opts: ["Нигде: доедет до самой земли", "Ровно на половине высоты", "Выше половины, на 2/3 высоты"], right: 2,
      why: "Шайба разгоняется, и на высоте 2/3 радиуса купол перестаёт её удерживать на круге: дальше она летит по воздуху.",
      task: "Проверь", todo: "Поменяй радиус купола. Изменится ли доля высоты?",
      state: (v) => `Купол ${num(v)} м, отрыв на ${num((v * 2) / 3)} м. Это снова 2/3`,
    },
    {
      sim: "buoyancy", params: { rb: 800, rl: 1000, V: 200 }, play: "rb", then: ["rl", 1500],
      lead: "Деревянный брусок плавает в воде. Воду заменят на более плотную жидкость, и он всплывёт повыше.",
      q: "Что станет с силой Архимеда?",
      opts: ["Увеличится: жидкость плотнее", "Уменьшится: погружено меньше", "Не изменится"], right: 2,
      why: "Брусок по-прежнему плавает, значит, сила Архимеда по-прежнему равна силе тяжести. А она та же: 1,6 Н до и после.",
      task: "Попробуй", todo: "Меняй плотность тела, чтобы оно утонуло. Плотность жидкости 1500&nbsp;кг/м³.",
      state: (v) => (v < 1500 ? `${num(v)} кг/м³: плавает` : v < 1501 ? "1500 кг/м³: плотности равны, тело висит в жидкости" : `${num(v)} кг/м³: тонет`),
    },
  ];

  let n = 0, stop = null, timer = 0;
  const marks = [];

  function dots() {
    $dots.innerHTML = ROUNDS.map((_, i) => `<i class="${marks[i] === undefined ? (i === n ? "cur" : "") : marks[i] ? "ok" : "no"}"></i>`).join("");
    $dots.setAttribute("aria-label", n < ROUNDS.length ? `Опыт ${n + 1} из ${ROUNDS.length}` : "Опыты пройдены");
  }
  function clear() { clearInterval(timer); if (stop) stop(); stop = null; }

  function round() {
    clear(); dots();
    const r = ROUNDS[n];
    $screen.innerHTML = `<div class="d-ask"><p class="d-lead">${r.lead}</p><h2 class="d-q">${r.q}</h2></div><div class="d-sim asking"></div>`;
    $screen.scrollTop = 0;
    const box = $screen.querySelector(".d-sim");
    stop = window.PhysSims.mount(r.sim, box, { params: r.params, embedded: true, quiz: true });
    const params = box.querySelector(".sim-params"), below = document.createElement("div");
    below.className = "d-below";
    params.before(below);
    params.querySelectorAll(".sim-row").forEach((row) => { row.hidden = !row.querySelector(`[data-p="${r.play}"]`); });
    if (r.then) stop.run();   // брусок сначала спокойно ложится на воду
    below.innerHTML = `<div class="opts one">${r.opts.map((o, i) => `<button class="opt" data-i="${i}">${o}</button>`).join("")}</div>`;
    below.querySelectorAll(".opt").forEach((b) => (b.onclick = () => bet(r, +b.dataset.i, box, below, params)));
  }

  function bet(r, i, box, below, params) {
    below.querySelectorAll(".opt").forEach((b, k) => { b.disabled = true; b.classList.toggle("sel", k === i); });
    below.insertAdjacentHTML("beforeend", '<div class="d-hint" role="status">Смотрим…</div>');
    if (r.then) stop.set(...r.then); else stop.run();
    const t0 = Date.now(), min = r.then ? 1800 : 600;
    // вкладка могла уснуть — дольше 8 секунд ответа не ждём
    timer = setInterval(() => { if (Date.now() - t0 > min && (stop.model().done || Date.now() - t0 > 8000)) { clearInterval(timer); verdict(r, i, box, below, params); } }, 100);
  }

  function verdict(r, i, box, below, params) {
    const ok = i === r.right, last = n === ROUNDS.length - 1;
    marks[n] = ok; dots(); stop.reveal(); box.classList.remove("asking");
    below.innerHTML = `<div class="card d-ver ${ok ? "ok" : "no"}" role="status"><b>${ok ? "Верно!" : "Мимо"}</b>
      <div>${ok ? "" : `Правильно: «${r.opts[r.right]}». `}${r.why}</div></div>
      <button class="btn d-next">${last ? "Узнать результат" : "Следующий опыт"}</button>`;
    below.querySelector(".d-next").onclick = () => { n++; n < ROUNDS.length ? round() : finish(); };
    params.insertAdjacentHTML("afterbegin", `<div class="d-try"><b>${r.task}</b>${r.todo}</div>`);
    params.insertAdjacentHTML("beforeend", '<div class="d-state" role="status"></div>');
    const inp = params.querySelector(`[data-p="${r.play}"]`), st = params.querySelector(".d-state");
    const again = () => { st.textContent = r.state(parseFloat(inp.value)); if (!r.then) setTimeout(() => stop && stop.run(), 350); };
    inp.addEventListener("change", again);      // отпустил ползунок — опыт заново с новым числом
    params.querySelectorAll(".sim-step").forEach((b) => b.addEventListener("click", again));
  }

  function finish() {
    clear(); dots();
    const good = marks.filter(Boolean).length;
    const line = good === 3 ? "Интуиция не подвела ни разу." : good === 2 ? "Почти всё. Одна ловушка всё-таки сработала." : "Интуиция обманывает. На ЕГЭ эти же ловушки стоят баллов.";
    $screen.innerHTML = `
      <div class="hero violet"><div class="big">${good} из 3</div><div class="sub">${line}</div></div>
      <div class="card">
        <div class="h2">Так это выглядит на ЕГЭ</div>
        <div style="font-size:15px;line-height:1.5">На поверхности пресной воды плотностью <span class="nb">1000 кг/м³</span> плавает деревянный брусок. Как изменятся глубина погружения бруска и действующая на него сила Архимеда, если он будет плавать в морской воде плотностью <span class="nb">1080 кг/м³?</span></div>
        <button class="btn ghost" id="ans">Показать ответ</button>
        <div id="anst" hidden><div class="d-pair"><span>Глубина погружения</span><b>уменьшится</b><span>Сила Архимеда</span><b>не изменится</b></div>
          <div class="muted" style="margin-top:8px">Это задание №6. Та же ситуация, что и в третьем опыте.</div></div>
      </div>
      <div class="card">
        <div class="h2">Скоро всё это в приложении</div>
        <ul class="d-list"><li>14 таких опытов по механике</li><li>задачи ЕГЭ и ОГЭ с подробными решениями</li><li>пробник на время и работа над ошибками</li></ul>
        <a class="btn violet" id="join" href="${BOT}">Хочу в первую группу</a>
        <div class="muted" style="text-align:center;font-size:13px">Откроется бот в Telegram: нажми «Старт», и я напишу, когда приложение заработает</div>
      </div>
      <div class="btns"><button class="btn ghost" id="share">Позвать друга</button><button class="btn ghost" id="again">Ещё раз</button></div>`;
    $screen.scrollTop = 0;
    document.getElementById("ans").onclick = (e) => { e.target.hidden = true; document.getElementById("anst").hidden = false; };
    document.getElementById("again").onclick = () => { marks.length = 0; n = 0; round(); };
    const sh = document.getElementById("share"), url = location.origin + "/demo";
    sh.onclick = async () => {
      const text = `Угадай, чем закончится опыт по физике. У меня ${good} из 3, а у тебя?`;
      if (navigator.share) { try { await navigator.share({ text, url }); } catch (e) { /* передумал */ } return; }
      let ok = false;
      try { await navigator.clipboard.writeText(`${text} ${url}`); ok = true; } catch (e) { /* нет доступа к буферу */ }
      if (ok) { sh.textContent = "Скопировано"; setTimeout(() => (sh.textContent = "Позвать друга"), 2000); }
      else window.open(`https://t.me/share/url?url=${encodeURIComponent(url)}&text=${encodeURIComponent(text)}`, "_blank");
    };
    fetch("/api/demo/done", { method: "POST" }).catch(() => {});
  }

  round();
})();
