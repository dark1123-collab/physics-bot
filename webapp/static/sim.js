/* Симуляции по механике (Premium).
   window.PhysSims.list — список сюжетов, window.PhysSims.mount(key, el) — рисует симуляцию в el,
   возвращает функцию остановки. Всё считается в браузере, g = 10 м/с² как в задачах ЕГЭ. */
(function () {
  "use strict";
  const G = 10;
  const C = { ink: "#1e293b", muted: "#64748b", blue: "#2f5fe8", violet: "#7c3aed", red: "#dc2626", green: "#15803d" };

  // 0.5 → «0,5»; в LaTeX запятая в фигурных скобках, чтобы не было пробела
  function fmt(x, d) {
    if (!isFinite(x)) return "—";
    let s = Number(x).toFixed(d);
    if (s.includes(".")) s = s.replace(/0+$/, "").replace(/\.$/, "");
    return s.replace("-", "−").replace(".", ",");
  }
  const tx = (x, d) => fmt(x, d).replace(",", "{,}").replace("−", "-");
  const deg = (r) => (r * 180) / Math.PI;
  const rad = (a) => (a * Math.PI) / 180;

  const texCache = new Map();   // одни и те же формулы при движении ползунка заново не верстаем
  function tex(s, display) {
    if (window.katex) {
      const key = (display ? "d" : "i") + s;
      let h = texCache.get(key);
      if (h) return h;
      try { h = window.katex.renderToString(s, { displayMode: !!display, throwOnError: false }); if (texCache.size > 600) texCache.clear(); texCache.set(key, h); return h; } catch (e) { /* ниже */ }
    }
    return display ? `$$${s}$$` : `$${s}$`;
  }

  // ---------- общие кусочки рисования ----------
  // Сцена рисуется в условных пикселях 330×250 и масштабируется под экран: на любом телефоне раскладка одинаковая.
  const VW = 330, VH = 250;
  // число для «живого» счётчика: знаков после запятой всегда поровну — текст не дёргается (1,90 → 2,00, а не 1,9 → 2)
  function lv(x, d) {
    if (!isFinite(x)) return "—";
    if (Math.abs(x) < 0.5 * Math.pow(10, -d)) x = 0;
    return Number(x).toFixed(d).replace("-", "−").replace(".", ",");
  }
  // плавный переход масштаба и положения сцены, когда меняются величины
  function ease(ctx, name, val) {
    const cam = ctx._cam;
    if (!cam || !isFinite(val)) return val;
    if (cam[name] === undefined || !isFinite(cam[name])) return (cam[name] = val);
    const d = val - cam[name];
    if (Math.abs(d) <= 1e-3 * Math.max(1, Math.abs(val))) return (cam[name] = val);
    ctx._moving = true;
    return (cam[name] += d * ctx._f);
  }
  // надпись: «F_{тр}» — нижний индекс, цифры одинаковой ширины, белый контур, не вылезает за край сцены
  let widths = new Map();
  function runs(ctx, s) {
    const out = [];
    for (const part of String(s).split(/(_\{[^}]*\})/)) {
      if (!part) continue;
      const sub = part.startsWith("_{"), font = sub ? "700 10px Nunito, system-ui, sans-serif" : "700 13px Nunito, system-ui, sans-serif";
      for (const str of (sub ? part.slice(2, -1) : part).split(/(\d)/)) {
        if (!str) continue;
        const digit = /^\d$/.test(str), key = font + (digit ? "0" : str);
        let w = widths.get(key);
        if (w === undefined) { ctx.font = font; w = ctx.measureText(digit ? "0" : str).width; if (widths.size > 2000) widths.clear(); widths.set(key, w); }
        out.push({ str, font, dy: sub ? 4 : 0, w, digit });
      }
    }
    return out;
  }
  const textWidth = (ctx, s) => runs(ctx, s).reduce((a, r) => a + r.w, 0);
  function label(ctx, s, x, y, color, align, moving) {
    const rs = runs(ctx, s), w = rs.reduce((a, r) => a + r.w, 0);
    let x0 = align === "center" ? x - w / 2 : align === "right" ? x - w : x;
    x0 = Math.max(5, Math.min(VW - 5 - w, x0)); y = Math.max(10, Math.min(VH - 10, y));
    if (ctx._now) (moving ? (ctx._now.mv = ctx._now.mv || []) : ctx._now).push([x0, y, w]);
    if (ctx._labels) ctx._labels.push([s, x0, y, w]);   // автопроверка ищет наложения
    ctx.textBaseline = "middle"; ctx.lineJoin = "round"; ctx.lineWidth = 3.5; ctx.strokeStyle = "rgba(255,255,255,.92)"; ctx.fillStyle = color || C.ink;
    for (const pass of ["strokeText", "fillText"]) {
      let cx = x0;
      for (const r of rs) { ctx.font = r.font; ctx.textAlign = r.digit ? "center" : "left"; ctx[pass](r.str, r.digit ? cx + r.w / 2 : cx, y + r.dy); cx += r.w; }
    }
    ctx.textAlign = "left";
  }
  // показания приборов: строки [имя, значение, знаков, единица, цвет, наибольшее значение]; начало строки не двигается
  function hud(ctx, rows, x, y, right) {
    if (right) x = VW - x - Math.max(...rows.map(([n, v, d, u, , mx]) => textWidth(ctx, `${n} = ${lv(-Math.abs(mx === undefined ? v : mx), d)}${u ? " " + u : ""}`)));
    rows.forEach(([n, v, d, u, c], i) => label(ctx, `${n} = ${lv(v, d)}${u ? " " + u : ""}`, x, y + i * 19, c || C.ink));
  }
  function arrow(ctx, x1, y1, x2, y2, color, w) {
    const L = Math.hypot(x2 - x1, y2 - y1);
    if (!(L > 1)) return;
    const a = Math.atan2(y2 - y1, x2 - x1), hl = Math.min(10, L * 0.55), lw = Math.min(w || 2.5, 0.6 + L * 0.12), c = Math.cos(a), s = Math.sin(a);
    const draw = (grow, col) => {
      ctx.strokeStyle = ctx.fillStyle = col; ctx.lineCap = ctx.lineJoin = "round";
      ctx.lineWidth = lw + grow; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - hl * 0.8 * c, y2 - hl * 0.8 * s); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 - hl * Math.cos(a - 0.42), y2 - hl * Math.sin(a - 0.42));
      ctx.lineTo(x2 - hl * 0.78 * c, y2 - hl * 0.78 * s); ctx.lineTo(x2 - hl * Math.cos(a + 0.42), y2 - hl * Math.sin(a + 0.42)); ctx.closePath();
      ctx.fill(); if (grow) { ctx.lineWidth = grow; ctx.stroke(); }
    };
    draw(2.5, "rgba(255,255,255,.85)"); draw(0, color);
  }
  // вектор с подписью у конца; side: число — подпись сбоку от стрелки (вправо/влево по ходу), "tip" — продолжением стрелки
  function vec(ctx, x, y, dx, dy, color, name, side) {
    const L = Math.hypot(dx, dy), ex = x + dx, ey = y + dy;
    if (!(L > 4)) return;   // короче — не стрелка, а обрывок
    arrow(ctx, x, y, ex, ey, color);
    if (!name || ex < 0 || ex > VW || ey < 0 || ey > VH) return;   // стрелка ушла за сцену — подпись у края не нужна
    let lx = x + dx + (dx / L) * 11 + (Math.abs(dx) < L * 0.3 ? 12 : 0), ly = y + dy + (dy / L) * 9 - (Math.abs(dy) < L * 0.3 ? 11 : 0);
    if (side === "tip") { lx = x + dx + (dx / L) * (6 + textWidth(ctx, name) / 2); ly = y + dy + (dy / L) * 11; }
    else if (side) { lx = x + dx * 0.8 - (dy / L) * side; ly = y + dy * 0.8 + (dx / L) * side; }
    // занято (например, «mg» и «v» смотрят почти в одну сторону) — подпись сбоку от стрелки, справа или слева
    const q = 8 + textWidth(ctx, name) / 2, at = (k, f) => [x + dx * f - (dy / L) * k, y + dy * f + (dx / L) * k];
    const p = [[lx, ly], at(-q, 0.8), at(q, 0.8), at(-q, 0.45), at(q, 0.45)].find(([a, b]) => free(ctx, name, a, b));
    if (p) label(ctx, name, p[0], p[1], color, "center", true);
  }
  // подпись стрелки не ложится поверх постоянных надписей (их места известны с прошлого кадра)
  function free(ctx, s, x, y) {
    const w = textWidth(ctx, s); x = clamp(x - w / 2, 5, VW - 5 - w); y = clamp(y, 10, VH - 10);
    const hit = (list, gap) => (list || []).some(([x2, y2, w2]) => Math.min(x + w, x2 + w2) - Math.max(x, x2) > gap && Math.abs(y - y2) < 11);
    return !hit(ctx._was, 1) && !hit(ctx._now && ctx._now.mv, -5);   // между подписями двух стрелок — просвет, иначе читается «mgv»
  }
  function line(ctx, pts, color, w, dash) {
    ctx.strokeStyle = color; ctx.lineWidth = w || 1.6; ctx.lineCap = ctx.lineJoin = "round"; ctx.setLineDash(dash || []);
    ctx.beginPath(); pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke(); ctx.setLineDash([]);
  }
  const dashed = (ctx, pts, color) => line(ctx, pts, color || C.muted, 1.2, [3, 4]);
  function hatch(ctx, x1, x2, y, dir) {
    ctx.strokeStyle = "rgba(100,116,139,.55)"; ctx.lineWidth = 1.1; ctx.lineCap = "round"; ctx.beginPath();
    for (let x = x1 + 9; x <= x2; x += 9) { ctx.moveTo(x, y); ctx.lineTo(x - 6, y + 6 * dir); }
    ctx.stroke();
  }
  function ground(ctx, y, x1, x2) {
    const g = ctx.createLinearGradient(0, y, 0, y + 12);
    g.addColorStop(0, "rgba(148,163,184,.30)"); g.addColorStop(1, "rgba(148,163,184,0)");
    ctx.fillStyle = g; ctx.fillRect(x1, y, x2 - x1, 12); hatch(ctx, x1, x2, y, 1); line(ctx, [[x1, y], [x2, y]], C.ink, 2);
  }
  function ceiling(ctx, x, y, w) { hatch(ctx, x - w / 2, x + w / 2, y, -1); line(ctx, [[x - w / 2, y], [x + w / 2, y]], C.ink, 2.2); }
  const SKIN = { wood: ["#f6d7a3", "#d29b54", "#8f5f22"], blue: ["#eaf0ff", "#a8c2ff", "#3b6cf6"], violet: ["#f3ecff", "#cbb2ff", "#7c3aed"], steel: ["#f1f5f9", "#a3b1c6", "#475569"] };
  function rr(ctx, x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2)); ctx.beginPath(); ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  // тело: центр, размеры, материал, поворот, подпись
  function body(ctx, cx, cy, w, h, kind, ang, name) {
    const [a, b, edge] = SKIN[kind || "wood"];
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang || 0);
    const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, a); g.addColorStop(1, b);
    ctx.save(); ctx.shadowColor = "rgba(15,23,42,.22)"; ctx.shadowBlur = 7; ctx.shadowOffsetY = 2; ctx.fillStyle = g; rr(ctx, -w / 2, -h / 2, w, h, 4); ctx.fill(); ctx.restore();
    ctx.strokeStyle = edge; ctx.lineWidth = 1.6; rr(ctx, -w / 2, -h / 2, w, h, 4); ctx.stroke();
    ctx.restore();
    if (name) label(ctx, name, cx, cy, edge, "center");
  }
  function ball(ctx, x, y, r, kind) {
    const [a, b] = { red: ["#ff9a8f", "#c81e1e"], blue: ["#a9c3ff", "#2852d8"], violet: ["#d6c0ff", "#6421d6"], ink: ["#94a3b8", "#1e293b"] }[kind || "red"];
    const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r); g.addColorStop(0, a); g.addColorStop(1, b);
    ctx.save(); ctx.shadowColor = "rgba(15,23,42,.25)"; ctx.shadowBlur = 7; ctx.shadowOffsetY = 2; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill(); ctx.restore();
  }
  function surface(ctx, build) {   // опорная поверхность: полусфера, клин, стол
    const g = ctx.createLinearGradient(0, 40, 0, VH); g.addColorStop(0, "#eef3ff"); g.addColorStop(1, "#cfdcff");
    ctx.fillStyle = g; ctx.strokeStyle = C.blue; ctx.lineWidth = 2; ctx.lineJoin = "round"; ctx.beginPath(); build(); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  // след: точка не чаще раза в 12 мс — тысячи точек на кадр не рисуем
  function Trail(x, y) {
    const pts = [[x, y]]; let last = -1;
    return { add(t, x1, y1) { if (t - last >= 0.012) { last = t; pts.push([x1, y1]); } },
      draw(ctx, X, Y, x1, y1) { line(ctx, [...pts, [x1, y1]].map(([a, b]) => [X(a), Y(b)]), "rgba(124,58,237,.75)", 2, [1, 5]); } };
  }
  // полоса энергии: сколько кинетической и сколько потенциальной
  function energy(ctx, x, y, w, ek, ep) {
    const f = ek + ep > 0 ? Math.max(0, Math.min(1, ek / (ek + ep))) : 0;
    ctx.fillStyle = SKIN.violet[1]; rr(ctx, x, y, w, 8, 4); ctx.fill();
    ctx.save(); rr(ctx, x, y, w, 8, 4); ctx.clip(); ctx.fillStyle = C.blue; ctx.fillRect(x, y, w * f, 8); ctx.restore();
    label(ctx, "E_{к}", x - 7, y + 3, C.blue, "right"); label(ctx, "E_{п}", x + w + 7, y + 3, C.violet);
  }
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  // ---------- 1. Брусок на гладкой полусфере ----------
  const hemisphere = {
    key: "hemisphere",
    title: "Шайба на полусфере",
    sub: "Где тело оторвётся от гладкой полусферы и куда упадёт",
    params: [
      { id: "R", label: "Радиус R", unit: "м", min: 0.5, max: 2.5, step: 0.1, value: 1.5 },
      { id: "v0", label: "Начальная скорость v₀", unit: "м/с", min: 0, max: 5, step: 0.1, value: 0 },
    ],
    solve(p) {
      const { R, v0 } = p;
      let cos = (v0 * v0 / (G * R) + 2) / 3, instant = false;
      if (cos >= 1) { cos = 1; instant = true; }
      const th = Math.acos(cos), h = R * cos, v = Math.sqrt(v0 * v0 + 2 * G * R * (1 - cos));
      const x0 = R * Math.sin(th), vx = v * cos, vy = v * Math.sin(th); // vy вниз
      const t = (-vy + Math.sqrt(vy * vy + 2 * G * h)) / G;
      return { cos, th, h, v, t, land: x0 + vx * t, instant };
    },
    results(p) {
      const s = this.solve(p), R = p.R, v0 = p.v0;
      const rows = s.instant ? [["", "При $v_0^2 \\ge gR$ тело сразу отрывается от вершины и летит как брошенное горизонтально"]] : [];
      rows.push(["h", `${fmt(s.h, 2)} м — высота отрыва`], ["\\alpha", `${fmt(deg(s.th), 1)}° от вертикали`],
        ["v", `${fmt(s.v, 2)} м/с в момент отрыва`], ["t", `${fmt(s.t, 2)} с — полёт до земли`], ["s", `${fmt(s.land, 2)} м от центра — место падения`]);
      const task = (v0 ? `Маленькому телу на вершине гладкой полусферы радиусом R = ${fmt(R, 2)} м сообщили горизонтальную скорость v₀ = ${fmt(v0, 2)} м/с.`
        : `С вершины гладкой полусферы радиусом R = ${fmt(R, 2)} м из покоя соскальзывает маленькое тело.`)
        + " На какой высоте от основания оно оторвётся от поверхности, сколько продлится полёт и на каком расстоянии от центра тело упадёт? g = 10 м/с².";
      const steps = s.instant ? [
        ["Чтобы тело двигалось по сфере, нужна сила $\\dfrac{m v_0^2}{R}$ к центру, а больше $mg$ её взять неоткуда. Здесь", [`v_0^2 = ${tx(v0 * v0, 2)} \\ge g R = ${tx(G * R, 1)}`]],
        ["Значит, тело сразу отрывается и летит как брошенное горизонтально с высоты R:", [`t = \\sqrt{\\dfrac{2R}{g}} = ${tx(s.t, 2)}\\ \\text{с}`, `s = v_0 t = ${tx(s.land, 2)}\\ \\text{м}`]],
      ] : [
        ["Второй закон Ньютона в проекции на радиус. В момент отрыва сила реакции N = 0:", ["m g \\cos\\alpha - N = \\dfrac{m v^2}{R}", "v^2 = g R \\cos\\alpha"]],
        ["Закон сохранения энергии от вершины до точки отрыва:", ["\\dfrac{m v_0^2}{2} + m g R =", "= \\dfrac{m v^2}{2} + m g R\\cos\\alpha"]],
        ["Подставляем $v^2$ из первого шага:", ["v_0^2 + 2 g R = 3 g R\\cos\\alpha", `\\cos\\alpha = \\dfrac{v_0^2 + 2 g R}{3 g R} = ${tx(s.cos, 3)}`, `h = R\\cos\\alpha = ${tx(s.h, 2)}\\ \\text{м}`]],
        ["Скорость в момент отрыва направлена по касательной — под углом α к горизонту вниз:", [`v = \\sqrt{g R\\cos\\alpha} = ${tx(s.v, 2)}\\ \\text{м/с}`, `v_x = v\\cos\\alpha = ${tx(s.v * s.cos, 2)}\\ \\text{м/с}`, `v_y = v\\sin\\alpha = ${tx(s.v * Math.sin(s.th), 2)}\\ \\text{м/с}`]],
        ["Время полёта — из уравнения движения по вертикали:", ["h = v_y t + \\dfrac{g t^2}{2}", `t = ${tx(s.t, 2)}\\ \\text{с}`]],
        ["Место падения, считая от центра полусферы:", [`s = R\\sin\\alpha + v_x t = ${tx(s.land, 2)}\\ \\text{м}`]],
      ];
      return { rows, task, steps, note: "Высота отрыва без толчка всегда 2R/3 — от радиуса зависит только масштаб. Чем больше v₀, тем раньше тело отрывается." };
    },
    create(p) {
      const s = this.solve(p), R = p.R;
      const st = { th: s.instant ? 0 : 0.03, w: p.v0 / R, on: !s.instant, x: 0, y: R, vx: p.v0, vy: 0, t: 0, done: false, tOff: s.instant ? 0 : null };
      if (st.on) { st.x = R * Math.sin(st.th); st.y = R * Math.cos(st.th); }
      const tr = Trail(st.x, st.y);
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { x: st.x, y: st.y }; },
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.on) {
            st.w += (G / R) * Math.sin(st.th) * dt; st.th += st.w * dt;   // θ'' = (g/R) sinθ
            st.x = R * Math.sin(st.th); st.y = R * Math.cos(st.th);
            if (st.w * st.w * R >= G * Math.cos(st.th)) {
              st.on = false; st.tOff = st.t; const v = st.w * R;
              st.vx = v * Math.cos(st.th); st.vy = -v * Math.sin(st.th);
            }
          } else {
            const back = st.y + st.vy * dt - (G * dt * dt) / 2;
            st.x += st.vx * dt; st.y = back; st.vy -= G * dt;
            if (st.y <= 0) { st.x -= (st.vx * st.y) / st.vy; st.y = 0; st.done = true; }
          }
          tr.add(st.t, st.x, st.y);
        },
        draw(ctx) {
          const left = R + 0.3, right = Math.max(s.land, R) + 0.35;
          const k = ease(ctx, "k", Math.min((VW - 24) / (left + right), (VH - 74) / R));
          const ox = ease(ctx, "ox", (VW - (left + right) * k) / 2 + left * k), oy = VH - 28;
          const X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ground(ctx, oy, 6, VW - 6);
          surface(ctx, () => ctx.arc(ox, oy, R * k, Math.PI, 2 * Math.PI));
          // место отрыва: бледно с самого начала, ярко — когда тело оторвалось
          ctx.globalAlpha = st.on ? 0.35 : clamp(0.35 + (st.t - st.tOff) * 2.5, 0.35, 1);
          const dx = R * Math.sin(s.th), a = s.th, ra = Math.min(32, R * k * 0.4), hint = !ctx._quiz || !st.on;   // в демо ответ не подсказываем
          if (hint) { dashed(ctx, [[ox, oy], [ox, Y(R)]]); dashed(ctx, [[ox, oy], [X(dx), Y(s.h)]]); dashed(ctx, [[X(dx), Y(s.h)], [X(-R) - 8, Y(s.h)]]);
          arrow(ctx, X(-R) - 6, oy, X(-R) - 6, Y(s.h), C.violet, 1.6);
          label(ctx, `h = ${fmt(s.h, 2)} м`, X(-R) - 4, Y(s.h) - 11, C.violet, "center");
          if (a > 0.05) { ctx.strokeStyle = C.violet; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(ox, oy, ra, -Math.PI / 2, -Math.PI / 2 + a); ctx.stroke(); label(ctx, "α", ox + Math.sin(a / 2) * (ra + 10), oy - Math.cos(a / 2) * (ra + 10), C.violet, "center"); }
          }
          ctx.globalAlpha = 1;
          tr.draw(ctx, X, Y, st.x, st.y);
          const r = 8, off = r, nx = st.on ? Math.sin(st.th) : Math.sin(s.th), ny = st.on ? Math.cos(st.th) : Math.cos(s.th);
          const land = st.on ? 1 : clamp(st.y / Math.max(s.h, 0.01), 0, 1);   // к моменту падения сдвиг от поверхности плавно становится вертикальным
          const px = X(st.x) + nx * off * land, py = Y(st.y) - (ny * land + (1 - land)) * off;
          const v = st.on ? st.w * R : Math.hypot(st.vx, st.vy), cx = st.on ? Math.cos(st.th) * v : st.vx, cy = st.on ? -Math.sin(st.th) * v : st.vy;
          const N = st.on ? Math.max(0, Math.cos(st.th) - (st.w * st.w * R) / G) : 0;
          if (!st.done) { vec(ctx, px, py, 0, 34, C.red, "mg"); vec(ctx, px, py, nx * 34 * N, -ny * 34 * N, C.green, "N"); vec(ctx, px, py, cx * 8, -cy * 8, C.blue, "v"); }
          ball(ctx, px, py, r, "red");
          if (st.done) label(ctx, `s = ${fmt(s.land, 2)} м`, px, oy + 17, C.ink, "center");
          hud(ctx, [["v", v, 2, "м/с", C.blue, 10], ["N/mg", N, 2, "", C.green, 1]], 10, 16, true);
        },
      };
    },
  };

  // ---------- 2. Пуля попадает в брусок на нити ----------
  const ballistic = {
    key: "ballistic",
    title: "Пуля в брусок на нити",
    sub: "Неупругий удар: импульс сохраняется, механическая энергия — нет",
    params: [
      { id: "m", label: "Масса пули m", unit: "г", min: 5, max: 20, step: 1, value: 10 },
      { id: "v", label: "Скорость пули v", unit: "м/с", min: 100, max: 700, step: 10, value: 300 },
      { id: "M", label: "Масса бруска M", unit: "кг", min: 0.1, max: 5, step: 0.05, value: 2 },
      { id: "L", label: "Длина нити l", unit: "м", min: 0.5, max: 2, step: 0.1, value: 1 },
    ],
    solve(p) {
      const m = p.m / 1000, u = (m * p.v) / (m + p.M), h = (u * u) / (2 * G);
      const lost = 1 - m / (m + p.M);
      let mode = "swing";
      if (u * u >= 5 * G * p.L) mode = "loop";
      else if (u * u > 2 * G * p.L) mode = "slack";
      const cosA = 1 - h / p.L;
      return { m, u, h, lost, mode, ang: mode === "swing" ? Math.acos(cosA) : null };
    },
    results(p) {
      const s = this.solve(p), rows = [["u", `${fmt(s.u, 2)} м/с — скорость бруска с пулей сразу после удара`]];
      if (s.mode === "swing") rows.push(["h", `${fmt(s.h * 100, 1)} см — подъём`], ["\\alpha", `${fmt(deg(s.ang), 1)}° — наибольший угол отклонения`]);
      else if (s.mode === "slack") rows.push(["", "Брусок поднимется выше точки подвеса, нить провиснет — дальше он летит как брошенное тело"]);
      else rows.push(["", "Брусок сделает полный оборот: $u^2 \\ge 5gl$"]);
      const E = (s.m * p.v * p.v) / 2, Q = E * s.lost;
      rows.push(["Q", `${fmt(Q, 1)} Дж — ${fmt(s.lost * 100, 1)} % энергии пули ушло в тепло`]);
      const task = `Пуля массой m = ${fmt(p.m, 0)} г, летящая горизонтально со скоростью v = ${fmt(p.v, 0)} м/с, попадает в брусок массой M = ${fmt(p.M, 2)} кг, висящий на нити длиной l = ${fmt(p.L, 2)} м, и застревает в нём. Как будет двигаться брусок и сколько энергии перейдёт в тепло? g = 10 м/с².`;
      const steps = [
        ["Удар очень короткий, брусок не успевает сместиться — сохраняется импульс:", ["m v = (m + M)\\,u", `u = \\dfrac{m v}{m + M} = ${tx(s.u, 2)}\\ \\text{м/с}`]],
      ];
      if (s.mode === "swing") steps.push(
        ["После удара сохраняется механическая энергия:", ["\\dfrac{(m + M)\\,u^2}{2} = (m + M)\\,g h", `h = \\dfrac{u^2}{2g} = ${tx(s.h * 100, 1)}\\ \\text{см}`]],
        ["Угол отклонения нити:", [`\\cos\\alpha = 1 - \\dfrac{h}{l} = ${tx(1 - s.h / p.L, 3)}`, `\\alpha \\approx ${tx(deg(s.ang), 1)}^\\circ`]]);
      else steps.push(
        ["Чтобы пройти верхнюю точку, нить там должна быть натянута — сила тяжести не больше нужной центростремительной силы:", ["\\dfrac{(m + M)\\,u_{\\text{в}}^2}{l} \\ge (m + M)\\,g", "u_{\\text{в}}^2 \\ge g l"]],
        ["Энергия от нижней точки до верхней (подъём на 2l):", ["u^2 = u_{\\text{в}}^2 + 4 g l \\ge 5 g l", `5 g l = ${tx(5 * G * p.L, 1)},\\quad u^2 = ${tx(s.u * s.u, 1)}`]],
        [s.mode === "loop" ? "Условие выполнено — брусок делает полный оборот." : "Условие не выполнено, а подняться выше подвеса энергии хватает — нить провиснет, и брусок полетит как брошенное тело.", []]);
      steps.push(["В тепло ушла разница энергий пули и бруска с пулей:", ["Q = \\dfrac{m v^2}{2} - \\dfrac{(m + M)\\,u^2}{2}", "Q = \\dfrac{M}{m + M}\\cdot\\dfrac{m v^2}{2}", `Q = ${tx(Q, 1)}\\ \\text{Дж}`]]);
      return { rows, task, steps, note: "Почти вся энергия пули уходит в тепло: доля M/(m + M) близка к единице, когда брусок намного тяжелее пули." };
    },
    create(p) {
      const s = this.solve(p), L = p.L, HIT = 0.6;
      const st = { t: 0, phase: "bullet", a: 0, w: 0, x: 0, y: -L, vx: 0, vy: 0, done: false, lo: 0, hi: 0, tr: null };
      const pos = () => { st.x = L * Math.sin(st.a); st.y = -L * Math.cos(st.a); };
      return {
        st, noClock: true, get endless() { return s.mode !== "slack"; }, start: HIT, mode: s.mode,
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { a: st.hi }; },
        carry(o) {   // меняются числа — брусок продолжает качаться, а не начинает заново
          if (o.st.phase !== "rope" || !o.endless || s.mode === "slack") return false;
          st.t = o.t; st.phase = "rope"; let a = o.st.a;
          if (s.mode === "swing") {
            a = Math.atan2(Math.sin(a), Math.cos(a)); if (o.ang) a *= s.ang / o.ang; a = clamp(a, -s.ang, s.ang);
            st.hi = o.mode === "swing" && o.ang ? o.st.hi * s.ang / o.ang : Math.max(a, 0); st.lo = o.mode === "swing" && o.ang ? o.st.lo * s.ang / o.ang : Math.min(a, 0);
          } else { st.lo = Math.min(0, o.st.lo); st.hi = Math.max(a, o.st.hi); }
          const w2 = (s.u * s.u) / (L * L) - ((2 * G) / L) * (1 - Math.cos(a));
          st.a = a; st.w = Math.sqrt(Math.max(0, w2)) * (s.mode === "swing" && o.st.w < 0 ? -1 : 1); pos();
          return true;
        },
        ang: s.ang,
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.phase === "bullet") { if (st.t >= HIT) { st.phase = "rope"; st.w = s.u / L; } return; }
          if (st.phase === "rope") {
            st.w += -(G / L) * Math.sin(st.a) * dt; st.a += st.w * dt; pos();
            st.lo = Math.min(st.lo, st.a); st.hi = Math.max(st.hi, st.a);
            if (s.mode === "slack" && st.w * st.w * L + G * Math.cos(st.a) < 0) { st.phase = "free"; st.vx = st.w * L * Math.cos(st.a); st.vy = st.w * L * Math.sin(st.a); st.tr = Trail(st.x, st.y); }
          } else {
            st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt; st.tr.add(st.t, st.x, st.y);
            if (Math.hypot(st.x, st.y) >= L && st.vy < 0) st.done = true;
          }
        },
        draw(ctx) {
          const swing = s.mode === "swing", bw = 26 + 8 * Math.sqrt(p.M), bh = bw * 0.68;
          const half = swing ? Math.max(L * Math.sin(Math.min(s.ang, Math.PI / 2)), 0.35 * L) : L;
          const k = ease(ctx, "k", swing ? Math.min((VW / 2 - 44) / half, (VH - 78) / L) : (VH - 62) / (2 * L + 0.1));
          const ox = ease(ctx, "ox", VW / 2 + 12), oy = ease(ctx, "oy", swing ? Math.max(24, (VH - L * k - bh) / 2) : 14 + L * k);
          const X = (x) => ox + x * k, Y = (y) => oy - y * k, bx = X(st.x), by = Y(st.y);
          dashed(ctx, [[ox, oy], [ox, Y(-L) + bh]]);
          if (st.phase !== "bullet") {   // дуга, которую брусок уже прошёл
            ctx.strokeStyle = "rgba(124,58,237,.75)"; ctx.lineWidth = 2; ctx.setLineDash([1, 5]); ctx.lineCap = "round"; ctx.beginPath();
            ctx.arc(ox, oy, L * k, Math.PI / 2 - Math.min(st.hi, st.lo + 2 * Math.PI), Math.PI / 2 - st.lo); ctx.stroke(); ctx.setLineDash([]);
          }
          if (swing) {
            ctx.globalAlpha = st.phase === "bullet" ? 0 : clamp((st.t - HIT) * 2, 0, 1);
            const hy = Y(-L + s.h), hx = X(half) + 16;
            dashed(ctx, [[ox, Y(-L)], [hx + 5, Y(-L)]]); dashed(ctx, [[ox, hy], [hx + 5, hy]]);
            arrow(ctx, hx, Y(-L), hx, hy, C.violet, 1.6); const hl = Math.min(hy - 12, Y(-L) - 14); label(ctx, `h = ${fmt(s.h * 100, 1)} см`, ...(s.ang > rad(65) ? [10, 36, C.violet] : [VW - 8, hl, C.violet, "right"]));
            ctx.strokeStyle = C.violet; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(ox, oy, 30, Math.PI / 2 - s.ang, Math.PI / 2); ctx.stroke();
            label(ctx, `α = ${fmt(deg(s.ang), 1)}°`, ox + 46 * Math.sin(Math.max(s.ang, 0.9)), oy + 14, C.violet); ctx.globalAlpha = 1;
          }
          if (st.tr) st.tr.draw(ctx, X, Y, st.x, st.y);
          // нить: натянута или провисла
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(ox, oy);
          if (st.phase === "free") { const slack = Math.sqrt(Math.max(0, L * L - st.x * st.x - st.y * st.y)) * k * 0.6; ctx.quadraticCurveTo((ox + bx) / 2, (oy + by) / 2 + slack, bx, by); } else ctx.lineTo(bx, by);
          ctx.stroke(); ceiling(ctx, ox, oy, 70);
          const turn = st.phase === "rope" ? -st.a : st.phase === "free" ? -st.a : 0;
          const cx = bx - Math.sin(turn) * bh / 2, cy = by + Math.cos(turn) * bh / 2;
          body(ctx, cx, cy, bw, bh, "wood", turn, p.M >= 0.3 ? "M" : "");
          if (st.phase === "bullet") {
            const f = st.t / HIT, sx = 14 + (bx - bw / 2 - 20) * f;
            const g = ctx.createLinearGradient(sx - 40, 0, sx, 0); g.addColorStop(0, "rgba(220,38,38,0)"); g.addColorStop(1, "rgba(220,38,38,.55)");
            ctx.fillStyle = g; ctx.fillRect(sx - 40, cy - 1.5, 38, 3); ctx.fillStyle = C.ink; ctx.beginPath(); ctx.ellipse(sx, cy, 7, 3, 0, 0, 2 * Math.PI); ctx.fill();
          } else {
            const vx = st.phase === "free" ? st.vx : st.w * L * Math.cos(st.a), vy = st.phase === "free" ? st.vy : st.w * L * Math.sin(st.a), q = Math.hypot(vx, vy) || 1;
            vec(ctx, cx + (vx / q) * bw * 0.5, cy - (vy / q) * bw * 0.5, vx * 11, -vy * 11, C.blue, "u", "tip");
          }
          const v = st.phase === "free" ? Math.hypot(st.vx, st.vy) : Math.abs(st.w * L);
          if (st.phase === "bullet") label(ctx, `v = ${fmt(p.v, 0)} м/с`, 10, 16, C.red); else hud(ctx, [["u", v, 2, "м/с", C.blue]], 10, 16);
          if (st.phase === "free") label(ctx, "нить провисла", VW - 10, 16, C.red, "right");
        },
      };
    },
  };

  // ---------- 3. Математический маятник ----------
  const pendulum = {
    key: "pendulum",
    title: "Математический маятник",
    sub: "Период, скорость и натяжение нити; когда формула периода перестаёт работать",
    params: [
      { id: "L", label: "Длина нити l", unit: "м", min: 0.2, max: 2.5, step: 0.1, value: 1 },
      { id: "a0", label: "Угол отклонения α₀", unit: "°", min: 5, max: 85, step: 1, value: 30 },
      { id: "m", label: "Масса груза m", unit: "кг", min: 0.1, max: 2, step: 0.1, value: 0.5 },
    ],
    solve(p) {
      const a = rad(p.a0), T0 = 2 * Math.PI * Math.sqrt(p.L / G);
      // точный период: T = T0 / AGM(1, cos(α0/2)) — среднее арифметико-геометрическое
      let x = 1, y = Math.cos(a / 2);
      for (let i = 0; i < 12; i++) { const nx = (x + y) / 2; y = Math.sqrt(x * y); x = nx; }
      const T = T0 / x;
      const v = Math.sqrt(2 * G * p.L * (1 - Math.cos(a)));
      return { T0, T, v, Tmax: p.m * G * (3 - 2 * Math.cos(a)), Tmin: p.m * G * Math.cos(a) };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["T", `${fmt(s.T0, 2)} с по формуле; на самом деле ${fmt(s.T, 2)} с (${s.T / s.T0 - 1 < 0.005 ? "почти совпадает" : "больше на " + fmt((s.T / s.T0 - 1) * 100, 1) + " %"})`],
        ["v_{\\max}", `${fmt(s.v, 2)} м/с — в нижней точке`],
        ["T_{\\text{н}}", `от ${fmt(s.Tmin, 2)} Н (в крайней точке) до ${fmt(s.Tmax, 2)} Н (внизу)`]];
      const task = `Груз массой m = ${fmt(p.m, 2)} кг на нити длиной l = ${fmt(p.L, 2)} м отклонили на угол α₀ = ${fmt(p.a0, 0)}° и отпустили. Найдите период колебаний, наибольшую скорость груза и наибольшую силу натяжения нити. g = 10 м/с².`;
      const steps = [
        ["Период математического маятника (формула для малых углов):", ["T = 2\\pi\\sqrt{\\dfrac{l}{g}}", `T = ${tx(s.T0, 2)}\\ \\text{с}`]],
        ["Наибольшая скорость — в нижней точке. Закон сохранения энергии, груз опускается на $h = l\\,(1 - \\cos\\alpha_0)$:", ["\\dfrac{m v_{\\max}^2}{2} = m g\\,l\\,(1 - \\cos\\alpha_0)", "v_{\\max} = \\sqrt{2 g l\\,(1 - \\cos\\alpha_0)}", `v_{\\max} = ${tx(s.v, 2)}\\ \\text{м/с}`]],
        ["Наибольшее натяжение — тоже внизу. Второй закон Ньютона в проекции на вертикаль:", ["T_{\\text{н}} - m g = \\dfrac{m v_{\\max}^2}{l}", "T_{\\text{н}} = m g\\,(3 - 2\\cos\\alpha_0)", `T_{\\text{н}} = ${tx(s.Tmax, 2)}\\ \\text{Н}`]],
      ];
      return { rows, task, steps, note: "Формула периода верна для малых углов. Поставь угол побольше — реальный период заметно длиннее. Масса на период не влияет." };
    },
    create(p) {
      const L = p.L, s = this.solve(p), A = rad(p.a0), st = { a: A, w: 0, t: 0 };
      return {
        st, A, endless: true, done: false, get t() { return st.t; },
        carry(o) {
          st.t = o.t; st.a = clamp((o.st.a * A) / o.A, -A, A);
          st.w = (o.st.w < 0 ? -1 : 1) * Math.sqrt(Math.max(0, ((2 * G) / L) * (Math.cos(st.a) - Math.cos(A)))); return true;
        },
        step(dt) { st.t += dt; st.w += -(G / L) * Math.sin(st.a) * dt; st.a += st.w * dt; },
        draw(ctx) {
          const r = 7 + 6 * Math.sqrt(p.m), mx = Math.sin(Math.max(A, rad(20)));
          const px = Math.min(80 + (VH - 172) * Math.sqrt((L - 0.2) / 2.3), (VW / 2 - 40) / mx);   // длина нити на экране
          const k = ease(ctx, "k", px / L);
          const ox = VW / 2, oy = 24, sn = Math.sin(st.a), cs = Math.cos(st.a), x = ox + L * k * sn, y = oy + L * k * cs;
          dashed(ctx, [[ox, oy], [ox, oy + L * k + r]]);
          ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2; ctx.setLineDash([3, 4]); ctx.beginPath(); ctx.arc(ox, oy, L * k, Math.PI / 2 - A, Math.PI / 2 + A); ctx.stroke(); ctx.setLineDash([]);
          line(ctx, [[ox, oy], [x, y]], C.ink, 1.8); ceiling(ctx, ox, oy, 70);
          const v = st.w * L, T = p.m * (G * cs + st.w * st.w * L), F = 34 / (p.m * G);
          vec(ctx, x, y, 0, 34, C.red, "mg"); vec(ctx, x, y, -sn * T * F, -cs * T * F, C.green, "T", 13); if (Math.abs(v) > 0.02) vec(ctx, x + Math.sign(v) * cs * r, y - Math.sign(v) * sn * r, v * cs * 11, -v * sn * 11, C.blue, "v", "tip");
          ball(ctx, x, y, r, "red");
          hud(ctx, [["v", Math.abs(v), 2, "м/с", C.blue]], 10, 16); hud(ctx, [["T", T, 2, "Н", C.green, s.Tmax]], 10, 16, true);
          energy(ctx, 90, VH - 14, 150, v * v / 2, G * L * (1 - cs));
        },
      };
    },
  };

  // ---------- 4. Пружинный маятник ----------
  const spring = {
    key: "spring",
    title: "Груз на пружине",
    sub: "Гармонические колебания: x(t), период, скорость и энергия",
    params: [
      { id: "m", label: "Масса груза m", unit: "кг", min: 0.1, max: 2, step: 0.1, value: 0.4 },
      { id: "k", label: "Жёсткость k", unit: "Н/м", min: 10, max: 200, step: 5, value: 40 },
      { id: "A", label: "Амплитуда A", unit: "см", min: 2, max: 20, step: 1, value: 10 },
    ],
    solve(p) {
      const w = Math.sqrt(p.k / p.m), A = p.A / 100;
      return { w, T: (2 * Math.PI) / w, v: A * w, a: A * w * w, E: (p.k * A * A) / 2 };
    },
    results(p) {
      const s = this.solve(p), A = p.A / 100;
      const rows = [["T", `${fmt(s.T, 3)} с, частота ${fmt(1 / s.T, 2)} Гц`], ["v_{\\max}", `${fmt(s.v, 2)} м/с — при x = 0`],
        ["a_{\\max}", `${fmt(s.a, 2)} м/с² — в крайних точках`], ["F_{\\max}", `${fmt(p.k * A, 2)} Н — наибольшая сила упругости`], ["E", `${fmt(s.E, 3)} Дж — полная энергия`]];
      const task = `Груз массой m = ${fmt(p.m, 2)} кг на пружине жёсткостью k = ${fmt(p.k, 0)} Н/м совершает горизонтальные колебания с амплитудой A = ${fmt(p.A, 0)} см. Найдите период, наибольшие скорость и ускорение груза, наибольшую силу упругости и полную энергию.`;
      const steps = [
        ["Циклическая частота и период:", [`\\omega = \\sqrt{\\dfrac{k}{m}} = ${tx(s.w, 2)}\\ \\text{рад/с}`, `T = \\dfrac{2\\pi}{\\omega} = 2\\pi\\sqrt{\\dfrac{m}{k}} = ${tx(s.T, 3)}\\ \\text{с}`]],
        ["Наибольшая скорость — при прохождении положения равновесия:", [`v_{\\max} = A\\,\\omega = ${tx(s.v, 2)}\\ \\text{м/с}`]],
        ["Наибольшие сила и ускорение — в крайних точках, где растяжение равно A:", [`F_{\\max} = k A = ${tx(p.k * A, 2)}\\ \\text{Н}`, "a_{\\max} = \\dfrac{F_{\\max}}{m} = A\\,\\omega^2", `a_{\\max} = ${tx(s.a, 2)}\\ \\text{м/с}^2`]],
        ["Полная энергия — энергия пружины в крайней точке (или кинетическая при x = 0):", ["E = \\dfrac{k A^2}{2} = \\dfrac{m v_{\\max}^2}{2}", `E = ${tx(s.E, 3)}\\ \\text{Дж}`]],
      ];
      return { rows, task, steps, note: "Период не зависит от амплитуды. Увеличь массу в 4 раза — период вырастет в 2 раза." };
    },
    create(p) {
      const s = this.solve(p), A = p.A / 100, st = { f: 0, t: 0 };   // f — фаза: x = A cos f. Считаем точно, без накопления ошибки
      return {
        st, endless: true, done: false, get t() { return st.t; },
        carry(o) { st.f = o.st.f; st.t = o.t; return true; },
        step(dt) { st.t += dt; st.f += s.w * dt; },
        draw(ctx) {
          const y0 = 112, wall = 16, eq = VW * 0.52, k = (VW * 0.29) / 0.2, x = A * Math.cos(st.f), v = -A * s.w * Math.sin(st.f);
          const bw = 28 + 10 * Math.sqrt(p.m), bh = 34, mx = eq + x * k, by = y0 - bh / 2 - 1, x2 = mx - bw / 2;
          ground(ctx, y0, 14, VW - 8);
          ctx.fillStyle = "#cbd5e1"; ctx.fillRect(wall - 8, y0 - 56, 8, 56); line(ctx, [[wall, y0 - 56], [wall, y0]], C.ink, 2);
          for (const [d, n] of [[-A, "−A"], [0, "0"], [A, "A"]]) { dashed(ctx, [[eq + d * k, y0 - 40], [eq + d * k, y0 + 6]]); label(ctx, n, eq + Math.sign(d) * Math.max(Math.abs(d * k), 20), y0 + 15, C.muted, "center"); }
          // пружина — плавные витки; чем жёстче, тем толще проволока
          const n = 9, a0 = wall + 7, a1 = x2 - 7, pts = [[wall, by]];
          for (let i = 0; i <= n * 14; i++) { const q = i / (n * 14); pts.push([a0 + (a1 - a0) * q + 3 * Math.sin(q * n * 2 * Math.PI + Math.PI / 2) - 3, by - 9 * Math.sin(q * n * 2 * Math.PI)]); }
          pts.push([x2, by]); line(ctx, pts, C.blue, 1.4 + p.k / 130);
          body(ctx, mx, by, bw, bh, "wood", 0, "m");
          vec(ctx, mx, by - 44, clamp(v * 28, -95, 95), 0, C.blue, "v", "tip"); vec(ctx, mx, by - 27, clamp(-p.k * x * 7, -90, 90), 0, C.red, "F", "tip");
          hud(ctx, [["x", x * 100, 1, "см", C.violet]], 26, 14); hud(ctx, [["v", v, 2, "м/с", C.blue, 9.99]], 10, 14, true);
          // график x(t): последние два периода
          const gy = 179, gh = 30, gx = 20, gw = VW - 44, span = 2 * s.T, f1 = st.f, f0 = Math.max(0, f1 - span * s.w), g = [];
          line(ctx, [[gx, gy], [gx + gw + 6, gy]], "#cbd5e1", 1.2); line(ctx, [[gx, gy - gh - 5], [gx, gy + gh + 5]], "#cbd5e1", 1.2);
          for (let i = 0; i <= 120; i++) { const f = f0 + ((f1 - f0) * i) / 120; g.push([gx + ((f - f0) / (span * s.w)) * gw, gy - Math.cos(f) * gh * (0.25 + 0.75 * A / 0.2)]); }
          line(ctx, g, C.violet, 2.2); const e = g[g.length - 1]; ctx.fillStyle = C.violet; ctx.beginPath(); ctx.arc(e[0], e[1], 3.5, 0, 2 * Math.PI); ctx.fill();
          label(ctx, "x", gx + 6, gy - gh - 2, C.muted); label(ctx, "t", VW - 12, gy - 11, C.muted, "center");
          energy(ctx, 90, VH - 14, 150, v * v * p.m / 2, p.k * x * x / 2);
        },
      };
    },
  };

  // ---------- 5. Брусок на наклонной плоскости с трением ----------
  const incline = {
    key: "incline",
    title: "Брусок на наклонной плоскости",
    sub: "Соскользнёт ли брусок и с каким ускорением — сила трения и угол наклона",
    params: [
      { id: "a", label: "Угол наклона α", unit: "°", min: 5, max: 60, step: 1, value: 30 },
      { id: "mu", label: "Коэффициент трения μ", unit: "", min: 0, max: 1, step: 0.05, value: 0.2 },
      { id: "L", label: "Длина плоскости L", unit: "м", min: 0.5, max: 5, step: 0.1, value: 2 },
      { id: "m", label: "Масса бруска m", unit: "кг", min: 0.1, max: 5, step: 0.1, value: 1 },
    ],
    solve(p) {
      const al = rad(p.a), sin = Math.sin(al), cos = Math.cos(al);
      const slides = Math.tan(al) > p.mu + 1e-9;
      const N = p.m * G * cos, Ffr = slides ? p.mu * N : p.m * G * sin;
      const acc = slides ? G * (sin - p.mu * cos) : 0;
      const t = slides ? Math.sqrt((2 * p.L) / acc) : Infinity;
      return { al, sin, cos, slides, N, Ffr, acc, t, v: slides ? acc * t : 0 };
    },
    results(p) {
      const s = this.solve(p);
      const rows = s.slides
        ? [["a", `${fmt(s.acc, 2)} м/с² — ускорение бруска`], ["t", `${fmt(s.t, 2)} с — время спуска`], ["v", `${fmt(s.v, 2)} м/с — скорость внизу`],
          ["N", `${fmt(s.N, 2)} Н — сила реакции опоры`], ["F_{\\text{тр}}", `${fmt(s.Ffr, 2)} Н — сила трения скольжения`]]
        : [["", `Брусок покоится: $\\operatorname{tg}\\alpha = ${tx(Math.tan(s.al), 2)} \\le \\mu = ${tx(p.mu, 2)}$`],
          ["F_{\\text{тр}}", `${fmt(s.Ffr, 2)} Н — сила трения покоя, она равна $mg\\sin\\alpha$`], ["N", `${fmt(s.N, 2)} Н — сила реакции опоры`]];
      const task = `Брусок массой m = ${fmt(p.m, 2)} кг кладут без начальной скорости на вершину наклонной плоскости длиной L = ${fmt(p.L, 2)} м с углом наклона α = ${fmt(p.a, 0)}°. Коэффициент трения μ = ${fmt(p.mu, 2)}. Соскользнёт ли брусок? Если да — найдите ускорение, время спуска и скорость у основания. g = 10 м/с².`;
      const steps = [
        ["Силы: тяжести $mg$, реакции опоры $N$, трения $F_{\\text{тр}}$ вдоль плоскости. Второй закон Ньютона в проекциях на ось, перпендикулярную плоскости:", ["N = m g\\cos\\alpha", `N = ${tx(s.N, 2)}\\ \\text{Н}`]],
        ["Брусок сдвинется, если скатывающая сила больше наибольшей силы трения покоя $\\mu N$:", ["m g\\sin\\alpha > \\mu m g\\cos\\alpha", "\\operatorname{tg}\\alpha > \\mu", `\\operatorname{tg}\\alpha = ${tx(Math.tan(s.al), 3)},\\quad \\mu = ${tx(p.mu, 2)}`]],
      ];
      if (s.slides) steps.push(
        ["Условие выполнено. Проекция на ось вдоль плоскости:", ["m a = m g\\sin\\alpha - \\mu m g\\cos\\alpha", "a = g\\,(\\sin\\alpha - \\mu\\cos\\alpha)", `a = ${tx(s.acc, 2)}\\ \\text{м/с}^2`]],
        ["Равноускоренное движение без начальной скорости:", ["L = \\dfrac{a t^2}{2} \\;\\Rightarrow\\; t = \\sqrt{\\dfrac{2L}{a}}", `t = ${tx(s.t, 2)}\\ \\text{с}`, `v = a t = \\sqrt{2 a L} = ${tx(s.v, 2)}\\ \\text{м/с}`]]);
      else steps.push(["Условие не выполнено — брусок покоится. Сила трения покоя уравновешивает скатывающую силу:", [`F_{\\text{тр}} = m g\\sin\\alpha = ${tx(s.Ffr, 2)}\\ \\text{Н}`, `\\mu N = ${tx(p.mu * s.N, 2)}\\ \\text{Н} \\ge F_{\\text{тр}}`]]);
      return { rows, task, steps, note: "Ускорение не зависит от массы бруска. Брусок трогается, только когда tg α больше μ." };
    },
    create(p) {
      const s = this.solve(p), st = { x: 0, v: 0, t: 0, done: false };
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { v: st.v }; }, still: !s.slides,
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (!s.slides) { st.done = true; return; }
          st.v = s.acc * st.t; st.x = (s.acc * st.t * st.t) / 2;
          if (st.x >= p.L) { st.x = p.L; st.t = s.t; st.v = s.v; st.done = true; }
        },
        draw(ctx) {
          const k = ease(ctx, "k", Math.min((VW - 78) / (p.L * s.cos), (VH - 104) / (p.L * s.sin)) * (0.72 + 0.28 * (p.L - 0.5) / 4.5));
          const wx = p.L * s.cos * k, wy = p.L * s.sin * k, ox = ease(ctx, "ox", (VW - wx) / 2 - 8), oy = VH - 46;
          ground(ctx, oy, 6, VW - 6);
          surface(ctx, () => { ctx.moveTo(ox, oy); ctx.lineTo(ox, oy - wy); ctx.lineTo(ox + wx, oy); });
          ctx.strokeStyle = C.violet; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(ox + wx, oy, 30, Math.PI, Math.PI + s.al); ctx.stroke();
          label(ctx, `α = ${fmt(p.a, 0)}°`, ox + wx + 5, oy - 11, C.violet);
          const bw = 36, bh = 24, len = p.L * k, d = bw / 2 + 2 + (st.x / p.L) * Math.max(10, len - bw - 30);
          const cx = ox + d * s.cos + s.sin * (bh / 2 + 1), cy = oy - wy + d * s.sin - s.cos * (bh / 2 + 1), F = 40 / (p.m * G);
          body(ctx, cx, cy, bw, bh, "wood", s.al);
          vec(ctx, cx, cy, 0, 40, C.red, "mg"); vec(ctx, cx, cy, s.sin * s.N * F, -s.cos * s.N * F, C.blue, "N");
          vec(ctx, cx - s.cos * bw / 2, cy - s.sin * bw / 2, -s.cos * s.Ffr * F, -s.sin * s.Ffr * F, C.green, "F_{тр}");
          if (s.slides) hud(ctx, [["v", st.v, 2, "м/с", C.ink, s.v], ["a", s.acc, 2, "м/с²", C.violet, 9.99]], 10, 16, true); else label(ctx, "брусок покоится", VW - 10, 16, C.muted, "right");
        },
      };
    },
  };

  // ---------- 6. Бросок под углом к горизонту ----------
  const projectile = {
    key: "projectile",
    title: "Бросок под углом",
    sub: "Дальность, высота и время полёта — меняй скорость, угол и высоту броска",
    params: [
      { id: "v0", label: "Начальная скорость v₀", unit: "м/с", min: 2, max: 50, step: 0.5, value: 15 },
      { id: "a", label: "Угол к горизонту α", unit: "°", min: 0, max: 90, step: 1, value: 45 },
      { id: "h0", label: "Высота броска h₀", unit: "м", min: 0, max: 30, step: 0.5, value: 0 },
    ],
    solve(p) {
      const al = rad(p.a), vx = p.v0 * Math.cos(al), vy = p.v0 * Math.sin(al);
      const t = (vy + Math.sqrt(vy * vy + 2 * G * p.h0)) / G;
      return { al, vx, vy, t, L: vx * t, Hmax: p.h0 + (vy * vy) / (2 * G), tUp: vy / G, v: Math.sqrt(p.v0 * p.v0 + 2 * G * p.h0) };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["t", `${fmt(s.t, 2)} с — время полёта`], ["L", `${fmt(s.L, 2)} м — дальность`], ["H", `${fmt(s.Hmax, 2)} м — наибольшая высота над землёй`], ["t_{\\text{п}}", `${fmt(s.tUp, 2)} с — время подъёма до верхней точки`],
        ["v", `${fmt(s.v, 2)} м/с — скорость при падении`]];
      const task = `Камень бросили ${p.h0 > 0 ? `с высоты h₀ = ${fmt(p.h0, 2)} м ` : "с земли "}со скоростью v₀ = ${fmt(p.v0, 2)} м/с ${p.a >= 90 ? "вертикально вверх" : p.a <= 0 ? "горизонтально" : `под углом α = ${fmt(p.a, 0)}° к горизонту`}. Найдите время полёта, дальность, наибольшую высоту подъёма и скорость при падении. Сопротивлением воздуха пренебречь, g = 10 м/с².`;
      const steps = [
        ["Движение раскладываем на два: равномерное по горизонтали и равноускоренное по вертикали.", [`v_x = v_0\\cos\\alpha = ${tx(s.vx, 2)}\\ \\text{м/с}`, `v_{0y} = v_0\\sin\\alpha = ${tx(s.vy, 2)}\\ \\text{м/с}`]],
        ["Наибольшая высота — когда вертикальная скорость обращается в ноль:", [`t_{\\text{п}} = \\dfrac{v_{0y}}{g} = ${tx(s.tUp, 2)}\\ \\text{с}`, `H = h_0 + \\dfrac{v_{0y}^2}{2g} = ${tx(s.Hmax, 2)}\\ \\text{м}`]],
        [p.h0 > 0 ? "Время полёта — из уравнения для высоты, камень падает на землю (y = 0):" : "Время полёта — камень возвращается на землю (y = 0):",
          p.h0 > 0 ? ["0 = h_0 + v_{0y} t - \\dfrac{g t^2}{2}", "t = \\dfrac{v_{0y} + \\sqrt{v_{0y}^2 + 2 g h_0}}{g}", `t = ${tx(s.t, 2)}\\ \\text{с}`]
            : ["t = \\dfrac{2 v_0\\sin\\alpha}{g}", `t = ${tx(s.t, 2)}\\ \\text{с}`]],
        ["Дальность — горизонтальная скорость, умноженная на время полёта:", [`L = v_x t = ${tx(s.L, 2)}\\ \\text{м}`]],
        ["Скорость при падении — из закона сохранения энергии:", ["\\dfrac{m v^2}{2} = \\dfrac{m v_0^2}{2} + m g h_0", `v = \\sqrt{v_0^2 + 2 g h_0} = ${tx(s.v, 2)}\\ \\text{м/с}`]],
      ];
      return { rows, task, steps, note: "С земли дальше всего летит камень, брошенный под 45°. Если бросать с высоты, лучший угол меньше 45°." };
    },
    create(p) {
      const s = this.solve(p), st = { t: 0, done: false };
      const at = (t) => [s.vx * t, Math.max(0, p.h0 + s.vy * t - (G * t * t) / 2)];
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { x: at(st.t)[0], t: st.t }; },
        step(dt) { if (st.done) return; st.t += dt; if (st.t >= s.t) { st.t = s.t; st.done = true; } },
        draw(ctx) {
          const w = Math.max(s.L, 1), h = Math.max(s.Hmax, 0.6);
          const k = ease(ctx, "k", Math.min((VW - 66) / w, (VH - 88) / h)), ox = ease(ctx, "ox", Math.max(32, (VW - w * k) / 2)), oy = VH - 40;
          const X = (x) => ox + x * k, Y = (y) => oy - y * k, [x, y] = at(st.t), vy = s.vy - G * st.t, v = Math.hypot(s.vx, vy);
          ground(ctx, oy, 6, VW - 6);
          if (p.h0 * k > 1) surface(ctx, () => { ctx.moveTo(6, oy); ctx.lineTo(6, Y(p.h0) + 7); ctx.lineTo(X(0) + 6, Y(p.h0) + 7); ctx.lineTo(X(0) + 6, oy); });
          const full = []; for (let i = 0; i <= 60; i++) { const [a, b] = at((s.t * i) / 60); full.push([X(a), Y(b) - 7]); }
          line(ctx, full, "rgba(148,163,184,.55)", 1.4, [2, 5]);
          const pts = []; for (let i = 0; i <= 60; i++) { const [a, b] = at((st.t * i) / 60); pts.push([X(a), Y(b) - 7]); }
          line(ctx, pts, C.violet, 2.4);
          const tx0 = X(s.vx * Math.max(0, s.tUp)); dashed(ctx, [[tx0, Y(s.Hmax) - 7], [tx0, oy]]);
          if (s.Hmax * k > 3) label(ctx, `H = ${fmt(s.Hmax, 2)} м`, (X(s.L) - tx0) * 0.7 > 78 && s.Hmax * k > 34 ? tx0 + 7 : X(s.L) + 14, Math.min(oy - 12, (Y(s.Hmax) + oy) / 2), C.violet);
          if (s.L > 0.01) { arrow(ctx, X(0), oy + 18, X(s.L), oy + 18, C.ink, 1.5); label(ctx, `L = ${fmt(s.L, 2)} м`, X(s.L / 2), oy + 28, C.ink, "center"); }
          const vk = 44 / Math.max(s.v, 8), px = X(x), py = Y(y) - 7;
          if (!st.done) { arrow(ctx, px, py, px + s.vx * vk, py, "#93b4ff", 1.8); arrow(ctx, px, py, px, py - vy * vk, "#93b4ff", 1.8); vec(ctx, px, py, s.vx * vk, -vy * vk, C.blue, "v"); }
          ball(ctx, px, py, 7, "red"); hud(ctx, [["v", v, 1, "м/с", C.blue, 55], ["y", y, 1, "м", C.violet, 150]], 10, 16, true);
        },
      };
    },
  };

  // ---------- 7. «Мёртвая петля» ----------
  const loop = {
    key: "loop",
    title: "Мёртвая петля",
    sub: "С какой высоты нужно скатиться, чтобы пройти петлю и не сорваться",
    params: [
      { id: "H", label: "Высота старта H", unit: "м", min: 0.3, max: 5, step: 0.1, value: 2.5 },
      { id: "R", label: "Радиус петли R", unit: "м", min: 0.3, max: 1.5, step: 0.05, value: 0.8 },
      { id: "m", label: "Масса шарика m", unit: "кг", min: 0.1, max: 2, step: 0.1, value: 0.5 },
    ],
    solve(p) {
      const { H, R, m } = p;
      const vTop2 = 2 * G * (H - 2 * R);
      const pass = H >= 2.5 * R - 1e-9;
      const Ntop = pass ? (m * vTop2) / R - m * G : null;
      const Nbot = m * G + (m * 2 * G * H) / R;
      let mode = pass ? "pass" : H <= R ? "back" : "fall";
      const cosDet = (2 - (2 * H) / R) / 3;  // угол от нижней точки, где N = 0
      return { vTop2, pass, Ntop, Nbot, mode, hDet: mode === "fall" ? R * (1 - cosDet) : null, cosDet, Hmin: 2.5 * R };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["H_{\\min}", `${fmt(s.Hmin, 2)} м — наименьшая высота, чтобы пройти петлю`]];
      if (s.mode === "pass") rows.push(["v_{\\text{в}}", `${fmt(Math.sqrt(s.vTop2), 2)} м/с — скорость в верхней точке`], ["N_{\\text{в}}", `${fmt(s.Ntop, 2)} Н — давит на петлю в верхней точке`]);
      else if (s.mode === "fall") rows.push(["", `Шарик сорвётся с петли на высоте ${fmt(s.hDet, 2)} м и полетит вниз`]);
      else rows.push(["", "Шарик поднимется по петле до высоты H и скатится обратно"]);
      rows.push(["N_{\\text{н}}", `${fmt(s.Nbot, 2)} Н — давит на петлю в нижней точке (вес ${fmt(p.m * G, 1)} Н)`]);
      const task = `Шарик массой m = ${fmt(p.m, 2)} кг скатывается без трения с горки высотой H = ${fmt(p.H, 2)} м и попадает в вертикальную петлю радиусом R = ${fmt(p.R, 2)} м. Пройдёт ли он петлю? С какой силой шарик давит на петлю в нижней и верхней точках? g = 10 м/с².`;
      const steps = [
        ["В верхней точке на шарик действуют сила тяжести и сила реакции петли, обе вниз. Второй закон Ньютона:", ["m g + N = \\dfrac{m v^2}{R}"]],
        ["Шарик не сорвётся, если $N \\ge 0$:", ["v^2 \\ge g R"]],
        ["Закон сохранения энергии от старта до верхней точки (высота 2R):", ["m g H = m g\\cdot 2R + \\dfrac{m v^2}{2}", "v^2 = 2g\\,(H - 2R)"]],
        ["Подставляем в условие:", ["2g\\,(H - 2R) \\ge g R", "H \\ge \\dfrac{5R}{2}", `H_{\\min} = ${tx(s.Hmin, 2)}\\ \\text{м}`]],
      ];
      if (s.mode === "pass") steps.push(["Условие выполнено. Сила, с которой петля давит на шарик сверху (по третьему закону — шарик на петлю):", [`N_{\\text{в}} = \\dfrac{m v^2}{R} - m g = ${tx(s.Ntop, 2)}\\ \\text{Н}`]]);
      else steps.push([s.mode === "fall" ? "Условие не выполнено: шарик оторвётся от петли, не дойдя до верхней точки, — там, где сила реакции станет равной нулю (φ — угол поворота от нижней точки петли):" : "Условие не выполнено, а H ≤ R: шарик не поднимется выше центра петли и скатится обратно.",
        s.mode === "fall" ? ["\\cos\\varphi = \\dfrac{2}{3}\\left(1 - \\dfrac{H}{R}\\right)", `h_{\\text{отр}} = R\\,(1 - \\cos\\varphi) = ${tx(s.hDet, 2)}\\ \\text{м}`] : []]);
      steps.push(["В нижней точке скорость $v_{\\text{н}}^2 = 2gH$, реакция направлена вверх:", ["N_{\\text{н}} - m g = \\dfrac{m v_{\\text{н}}^2}{R}", "N_{\\text{н}} = m g\\left(1 + \\dfrac{2H}{R}\\right)", `N_{\\text{н}} = ${tx(s.Nbot, 2)}\\ \\text{Н}`]]);
      return { rows, task, steps, note: "Высота 2,5R нужна для любой массы шарика. Внизу петли шарик давит на неё во много раз сильнее своего веса." };
    },
    create(p) {
      const { H, R } = p, s = this.solve(p);
      // путь: горка под 45° → площадка → петля (центр (xc, R)) → площадка дальше
      const s1 = H * Math.SQRT2, xc = 0.5 + R, s2 = s1 + xc, s3 = s2 + 2 * Math.PI * R;
      const at = (sp) => {
        if (sp <= s1) { const d = sp / Math.SQRT2; return [-H + d, H - d]; }
        if (sp <= s2) return [sp - s1, 0];
        if (sp <= s3) { const f = (sp - s2) / R; return [xc + R * Math.sin(f), R - R * Math.cos(f)]; }
        return [xc + (sp - s3), 0];
      };
      const st = { sp: 0, dir: 1, free: false, x: -H, y: H, vx: 0, vy: 0, v: 0, N: 0, t: 0, done: false, flip: 0, nx: Math.SQRT1_2, ny: Math.SQRT1_2 };
      const tr = Trail(st.x, st.y);
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { y: st.y, mode: s.mode, top: st.top || 0, off: st.off }; },
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.t > 10) { st.done = true; return; }
          if (!st.free) {
            const y = at(st.sp)[1], v2 = 2 * G * (H - y), v = Math.sqrt(Math.max(v2, 0));
            if (v2 <= 1e-4 && st.t - st.flip > 0.1) { st.dir = -st.dir; st.flip = st.t; }  // остановился — едет обратно
            const inLoop = st.sp > s2 && st.sp < s3, f = inLoop ? (st.sp - s2) / R : 0;
            if (inLoop && (v * v) / R + G * Math.cos(f) < (s.pass ? -0.05 * G : 0)) {      // сила реакции стала бы отрицательной — отрыв
              st.free = true; st.off = st.y; st.vx = v * Math.cos(f) * st.dir; st.vy = v * Math.sin(f) * st.dir; st.N = 0; return;
            }
            st.v = v; st.N = Math.max(0, inLoop ? (v * v) / (R * G) + Math.cos(f) : st.sp < s1 ? Math.SQRT1_2 : 1);
            st.sp = Math.max(0, st.sp + st.dir * Math.max(v, 0.05) * dt);
            if (st.sp === 0) st.dir = 1;
            [st.x, st.y] = at(st.sp); if (inLoop) st.top = Math.max(st.top || 0, st.y);
            // нормаль к трассе; на изгибе у подножия горки поворачивается плавно
            const q = inLoop ? 0 : (Math.PI / 4) * (1 - clamp((st.sp - s1 + 0.15) / 0.3, 0, 1));
            st.nx = inLoop ? -Math.sin(f) : Math.sin(q); st.ny = inLoop ? Math.cos(f) : Math.cos(q);
            if (st.sp > s3 + 1.4) st.done = true;
          } else {
            st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt; st.v = Math.hypot(st.vx, st.vy);
            const q = Math.max(Math.hypot(xc - st.x, R - st.y), R / 2); st.nx = (xc - st.x) / q; st.ny = (R - st.y) / q;   // шарик внутри петли
            if (st.y <= 0 || (Math.hypot(st.x - xc, st.y - R) >= R + 1e-3 && st.y < R)) { st.y = Math.max(st.y, 0); st.done = true; }
          }
          tr.add(st.t, st.x, st.y);
        },
        draw(ctx) {
          const w = H + xc + R + 1.6, k = ease(ctx, "k", Math.min((VW - 36) / w, (VH - 78) / Math.max(H, 2 * R)));
          const ox = ease(ctx, "ox", (VW - w * k) / 2 + H * k), oy = VH - 30, X = (x) => ox + x * k, Y = (y) => oy - y * k;
          surface(ctx, () => { ctx.moveTo(X(-H), oy); ctx.lineTo(X(-H), Y(H)); ctx.lineTo(X(0), oy); });
          ground(ctx, oy, 6, VW - 6);
          line(ctx, [[X(-H), Y(H)], [X(0), oy], [VW - 6, oy]], C.blue, 3);
          ctx.strokeStyle = C.blue; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X(xc), Y(R), R * k, 0, 2 * Math.PI); ctx.stroke();
          dashed(ctx, [[X(-H), Y(H)], [X(xc + R + 0.3), Y(H)]]); label(ctx, `H = ${fmt(H, 2)} м`, X(-H) + 40, Y(H) - 12, C.violet);
          if (s.mode !== "pass" && !(ctx._quiz && !st.done)) { dashed(ctx, [[X(xc - R - 0.15), Y(s.Hmin)], [X(xc + R + 0.15), Y(s.Hmin)]], C.red); if (Y(s.Hmin) > 20) label(ctx, "нужно 2,5R", X(xc), Y(s.Hmin) - 11, C.red, "center"); }
          tr.draw(ctx, X, Y, st.x, st.y);
          const r = clamp(R * k * 0.2, 5, 8), bx = X(st.x) + st.nx * r, by = Y(st.y) - st.ny * r, n = Math.min(st.N * 22, 100);
          if (!st.done || s.mode === "pass") { vec(ctx, bx, by, 0, 22, C.red, "mg", -16); vec(ctx, bx, by, st.nx * n, -st.ny * n, C.green, "N"); }
          ball(ctx, bx, by, r, "red");
          hud(ctx, [["v", st.v, 2, "м/с", C.blue, 10], ["N/mg", st.N, 1, "", C.green, 10]], 10, 16, true);
          if (st.free) label(ctx, "сорвался", X(xc), Y(R), C.red, "center");
        },
      };
    },
  };

  // ---------- 8. Брусок на столе и груз через блок ----------
  const pulley = {
    key: "pulley",
    title: "Бруски через блок",
    sub: "Брусок на столе связан нитью с висящим грузом: ускорение и натяжение нити",
    params: [
      { id: "M", label: "Масса бруска на столе M", unit: "кг", min: 0.1, max: 5, step: 0.1, value: 1 },
      { id: "m", label: "Масса висящего груза m", unit: "кг", min: 0.1, max: 3, step: 0.1, value: 0.5 },
      { id: "mu", label: "Коэффициент трения μ", unit: "", min: 0, max: 0.8, step: 0.05, value: 0.2 },
      { id: "h", label: "Высота груза над полом h", unit: "м", min: 0.2, max: 1.5, step: 0.1, value: 0.8 },
    ],
    solve(p) {
      const moves = p.m > p.mu * p.M + 1e-9;
      const a = moves ? (G * (p.m - p.mu * p.M)) / (p.M + p.m) : 0;
      const T = moves ? p.m * (G - a) : p.m * G;
      const t = moves ? Math.sqrt((2 * p.h) / a) : Infinity;
      return { moves, a, T, t, v: moves ? a * t : 0 };
    },
    results(p) {
      const s = this.solve(p);
      const rows = s.moves
        ? [["a", `${fmt(s.a, 2)} м/с² — ускорение грузов`], ["T", `${fmt(s.T, 2)} Н — сила натяжения нити`], ["t", `${fmt(s.t, 2)} с — груз опустится до пола`], ["v", `${fmt(s.v, 2)} м/с — скорость у пола`]]
        : [["", `Грузы покоятся: $m g = ${tx(p.m * G, 1)}$ Н не больше наибольшей силы трения покоя $\\mu M g = ${tx(p.mu * p.M * G, 1)}$ Н`], ["T", `${fmt(s.T, 2)} Н — натяжение нити равно весу груза`]];
      const task = `Брусок массой M = ${fmt(p.M, 2)} кг лежит на столе (коэффициент трения μ = ${fmt(p.mu, 2)}) и связан нитью, перекинутой через лёгкий блок на краю стола, с грузом массой m = ${fmt(p.m, 2)} кг. Груз висит на высоте h = ${fmt(p.h, 2)} м над полом. Найдите ускорение грузов, силу натяжения нити и время, за которое груз опустится до пола. Нить невесома и нерастяжима, g = 10 м/с².`;
      const steps = [
        ["Нить нерастяжима — ускорения грузов равны по модулю; блок лёгкий — натяжение по всей нити одинаково. Второй закон Ньютона для каждого груза:", ["m a = m g - T", "M a = T - \\mu M g"]],
        ["Складываем уравнения — натяжение сокращается:", ["(M + m)\\,a = m g - \\mu M g"]],
      ];
      if (s.moves) steps.push(
        ["Груз тянет сильнее, чем может удержать трение ($m > \\mu M$), поэтому грузы движутся:", [`a = \\dfrac{(m - \\mu M)\\,g}{M + m} = ${tx(s.a, 2)}\\ \\text{м/с}^2`]],
        ["Натяжение нити — из уравнения для висящего груза:", [`T = m\\,(g - a) = ${tx(s.T, 2)}\\ \\text{Н}`]],
        ["Время спуска груза на высоту h без начальной скорости:", ["h = \\dfrac{a t^2}{2} \\;\\Rightarrow\\; t = \\sqrt{\\dfrac{2h}{a}}", `t = ${tx(s.t, 2)}\\ \\text{с}`, `v = a t = ${tx(s.v, 2)}\\ \\text{м/с}`]]);
      else steps.push(["Здесь $m \\le \\mu M$: сила трения покоя удерживает систему, грузы не движутся. Нить натянута весом груза:", [`T = m g = ${tx(s.T, 2)}\\ \\text{Н}`]]);
      return { rows, task, steps, note: "Натяжение нити меньше веса висящего груза, пока грузы разгоняются: груз падает с ускорением." };
    },
    create(p) {
      const s = this.solve(p), st = { x: 0, v: 0, t: 0, done: false };
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { v: st.v, t: st.t }; }, still: !s.moves,
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (!s.moves) { st.done = true; return; }
          st.v = s.a * st.t; st.x = (s.a * st.t * st.t) / 2;
          if (st.x >= p.h) { st.x = p.h; st.t = s.t; st.v = s.v; st.done = true; }
        },
        draw(ctx) {
          // нить от середины бруска идёт к верху блока строго горизонтально, с другой стороны блока — вертикально к грузу
          const edge = 206, tableY = 66, th = 10, r = 13, floor = VH - 36;
          const bw = 28 + 14 * Math.sqrt(p.M), bh = 20 + 5 * Math.sqrt(p.M), mw = 18 + 8 * Math.sqrt(p.m), mh = 20 + 9 * Math.sqrt(p.m);
          const yS = tableY - bh / 2, cx = edge + r + 5, cy = yS + r, top0 = cy + r + 5;
          const room = floor - top0 - mh, k = ease(ctx, "k", (Math.min(room, edge - 24 - bw - 40) * (0.45 + 0.55 * (p.h - 0.2) / 1.3)) / p.h), q = st.x * k, y0 = floor - p.h * k - mh;
          ground(ctx, floor, 6, VW - 6);
          for (const lx of [24, edge - 16]) { ctx.fillStyle = "#a8c2ff"; ctx.strokeStyle = C.blue; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.rect(lx - 3, tableY + th, 6, floor - tableY - th); ctx.fill(); ctx.stroke(); }
          body(ctx, (12 + edge) / 2, tableY + th / 2, edge - 12, th, "blue");
          line(ctx, [[edge - 2, tableY + th / 2], [cx, cy]], C.ink, 3);
          const bx = edge - 12 - bw / 2 - p.h * k + q, gx = cx + r, gt = y0 + q;
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(bx + bw / 2, yS); ctx.lineTo(cx, yS); ctx.arc(cx, cy, r, -Math.PI / 2, 0); ctx.lineTo(gx, gt); ctx.stroke();
          // блок крутится вместе с нитью
          ctx.fillStyle = "#fff"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx, cy, r - 1.5, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
          for (let i = 0; i < 3; i++) { const f = q / r + (i * Math.PI) / 3, c = Math.cos(f) * (r - 3), z = Math.sin(f) * (r - 3); line(ctx, [[cx - c, cy - z], [cx + c, cy + z]], C.muted, 1.2); }
          ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 2.5, 0, 2 * Math.PI); ctx.fill();
          body(ctx, bx, yS, bw, bh, "wood", 0, "M"); body(ctx, gx, gt + mh / 2, mw, mh, "violet", 0, "m");
          const hx = gx + mw / 2 + 12; dashed(ctx, [[gx + mw / 2 + 2, y0 + mh], [hx + 6, y0 + mh]]); arrow(ctx, hx, y0 + mh, hx, floor, C.violet, 1.6);
          label(ctx, `h = ${fmt(p.h, 2)} м`, hx + 8, (y0 + mh + floor) / 2, C.violet);
          const Ffr = s.moves ? p.mu * p.M * G : p.m * G, F = 40 / Math.max(p.m * G, Ffr);
          vec(ctx, bx - bw / 2, tableY - 3, -Ffr * F, 0, C.green, "F_{тр}"); vec(ctx, gx, gt + mh, 0, p.m * G * F * 0.7, C.red, "mg", 16);
          hud(ctx, [["v", st.v, 2, "м/с", C.blue, 9.99], ["T", s.T, 1, "Н", C.ink, 30], ["a", s.a, 2, "м/с²", C.violet, 9.99]], 42, 112);
          if (!s.moves) label(ctx, "грузы покоятся", 42, 176, C.red);
        },
      };
    },
  };

  // ---------- 9. Тело в жидкости: сила Архимеда ----------
  const buoyancy = {
    key: "buoyancy",
    title: "Сила Архимеда",
    sub: "Тело на динамометре опускают в жидкость: утонет или всплывёт, что покажет динамометр",
    params: [
      { id: "rb", label: "Плотность тела ρ", unit: "кг/м³", min: 100, max: 11300, step: 100, value: 2700 },
      { id: "rl", label: "Плотность жидкости ρж", unit: "кг/м³", min: 700, max: 1800, step: 50, value: 1000 },
      { id: "V", label: "Объём тела V", unit: "см³", min: 1, max: 1000, step: 1, value: 200 },
    ],
    solve(p) {
      const V = p.V * 1e-6, m = p.rb * V, Fg = m * G, FAfull = p.rl * G * V;
      const floats = p.rb < p.rl - 1e-9;
      const frac = floats ? p.rb / p.rl : 1;
      return { V, m, Fg, FAfull, floats, frac, FA: floats ? Fg : FAfull, P: floats ? 0 : Fg - FAfull };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["m", `${fmt(s.m * 1000, 1)} г — масса тела`], ["mg", `${fmt(s.Fg, 3)} Н — показание динамометра в воздухе`]];
      if (s.floats) rows.push(["", `Тело плавает: $\\rho < \\rho_{\\text{ж}}$, погружено ${fmt(s.frac * 100, 1)}% объёма`],
        ["F_{\\text{А}}", `${fmt(s.FA, 3)} Н — равна силе тяжести`]);
      else rows.push(["F_{\\text{А}}", `${fmt(s.FA, 3)} Н — сила Архимеда при полном погружении`],
        ["P", `${fmt(s.P, 3)} Н — показание динамометра в жидкости`]);
      const task = `Тело объёмом V = ${fmt(p.V, 0)} см³ и плотностью ρ = ${fmt(p.rb, 0)} кг/м³ подвесили к динамометру и опускают в жидкость плотностью ρж = ${fmt(p.rl, 0)} кг/м³. Что покажет динамометр в воздухе и при погружении тела? Будет ли тело плавать? g = 10 м/с².`;
      const steps = [
        ["Масса и сила тяжести тела (объём переводим в м³):", [`V = ${tx(p.V, 0)}\\ \\text{см}^3 = ${tx(p.V, 0)}\\cdot 10^{-6}\\ \\text{м}^3`, `m = \\rho V = ${tx(s.m, 4)}\\ \\text{кг}`, `m g = ${tx(s.Fg, 3)}\\ \\text{Н}`]],
        ["Сила Архимеда равна весу вытесненной жидкости. При полном погружении:", ["F_{\\text{А}} = \\rho_{\\text{ж}}\\, g\\, V", `F_{\\text{А}} = ${tx(s.FAfull, 3)}\\ \\text{Н}`]],
      ];
      if (s.floats) steps.push(["Плотность тела меньше плотности жидкости: $F_{\\text{А}} > mg$ при полном погружении — тело всплывает и плавает, погрузившись частично. Тогда сила Архимеда равна силе тяжести:",
        ["\\rho_{\\text{ж}}\\, g\\, V_{\\text{погр}} = \\rho\\, g\\, V", "\\dfrac{V_{\\text{погр}}}{V} = \\dfrac{\\rho}{\\rho_{\\text{ж}}}", `\\dfrac{V_{\\text{погр}}}{V} = ${tx(s.frac, 3)}`]],
        ["Нить провисает — динамометр показывает ноль.", []]);
      else steps.push(["Плотность тела не меньше плотности жидкости — тело тонет. Динамометр показывает разность силы тяжести и силы Архимеда:",
        ["P = m g - F_{\\text{А}} = (\\rho - \\rho_{\\text{ж}})\\, g\\, V", `P = ${tx(s.P, 3)}\\ \\text{Н}`]]);
      return { rows, task, steps, note: "Сила Архимеда зависит от объёма погружённой части и плотности жидкости, но не от плотности самого тела." };
    },
    create(p) {
      const s = this.solve(p), a = Math.min(62, 26 + Math.cbrt(p.V) * 3.6), surf = 146;   // сторона куба и уровень жидкости на экране
      // d — глубина нижней грани под поверхностью в долях стороны куба; z — доля пути, чтобы путь не зависел от размера тела
      const d0 = 1 - (surf - 70) / a, target = s.floats ? s.frac : 1.35, st = { d: d0, t: 0, t2: 0, done: false };
      return {
        st, get t() { return st.t; }, get done() { return st.done; }, get end() { return { d: st.d, sub: clamp(st.d, 0, 1) }; },
        carry(o) { st.d = Math.max(d0, o.st.d); st.t = o.t; return true; },
        step(dt) {
          if (st.done) return;
          st.t += dt; const e = target - st.d, sp = Math.min(0.75, Math.abs(e) * 3 + 0.02) * dt;
          if (Math.abs(e) <= sp) { st.d = target; st.t2 += dt; if (st.t2 > 0.4) st.done = true; } else st.d += Math.sign(e) * sp;
        },
        draw(ctx) {
          const cx = 206, sub = clamp(st.d, 0, 1), FA = p.rl * G * s.V * sub, T = Math.max(0, s.Fg - FA), slack = s.floats && st.d >= s.frac - 1e-6;
          const half = 104, x1 = cx - half, x2 = cx + half, bottom = VH - 12, lvl = surf - sub * a * a / (2 * half) * 0.9;   // вытесненная жидкость поднимает уровень
          const top = surf + (st.d - 1) * a, c0 = top + a / 2;
          // динамометр
          const dy = 14, dh = 46, ext = 5 + (T / Math.max(s.Fg, 1e-9)) * (dh - 17);
          ceiling(ctx, cx, 8, 64); ctx.fillStyle = "#fff"; ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; rr(ctx, cx - 13, 8, 26, dh, 5); ctx.fill(); ctx.stroke();
          const sp = []; for (let i = 0; i <= 60; i++) sp.push([cx + 6 * Math.sin((i / 60) * 12 * Math.PI), dy - 4 + (i * ext) / 60]); line(ctx, sp, C.blue, 1.5);
          ctx.fillStyle = C.red; ctx.fillRect(cx - 9, dy + ext - 4, 18, 3);
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(cx, dy + ext); if (slack) ctx.quadraticCurveTo(cx + 12, (dy + ext + top) / 2, cx, top); else ctx.lineTo(cx, top); ctx.stroke();
          const cube = ease(ctx, "a", a); body(ctx, cx, c0, cube, cube, p.rb < p.rl ? "wood" : "steel");
          // жидкость поверх тела — видно, какая часть погружена; плотнее жидкость — темнее
          const dark = 0.2 + 0.22 * ((p.rl - 700) / 1100), g = ctx.createLinearGradient(0, lvl, 0, bottom);
          g.addColorStop(0, `rgba(59,130,246,${dark})`); g.addColorStop(1, `rgba(37,99,235,${dark + 0.16})`); ctx.fillStyle = g; ctx.fillRect(x1, lvl, x2 - x1, bottom - lvl);
          line(ctx, [[x1, lvl], [x2, lvl]], C.blue, 1.6); line(ctx, [[x1, surf - 44], [x1, bottom], [x2, bottom], [x2, surf - 44]], "#475569", 2.6);
          const F = Math.min(46, bottom - 6 - (surf + (target - 0.5) * a)) / Math.max(s.Fg, s.FAfull);
          vec(ctx, cx + a / 2 + 12, c0, 0, s.Fg * F, C.red, "mg", -17); vec(ctx, cx - a / 2 - 12, c0, 0, -FA * F, C.blue, "F_{А}", -14);
          const dg = s.Fg < 0.1 ? 3 : 2;
          label(ctx, "динамометр", 10, 16, C.ink); hud(ctx, [["P", T, dg, "Н", C.ink], ["F_{А}", FA, dg, "Н", C.blue], ["mg", s.Fg, dg, "Н", C.red]], 10, 35);
          label(ctx, "погружено", 10, 200, C.muted); label(ctx, `${lv(sub * 100, 0)} %`, 10, 218, C.blue);
        },
      };
    },
  };

  // ---------- 10. Тело на вращающемся диске (движение по окружности) ----------
  const circle = {
    key: "circle",
    title: "Движение по окружности",
    sub: "Тело на вращающемся диске: скорость, центростремительное ускорение, когда сорвётся",
    params: [
      { id: "R", label: "Радиус R", unit: "м", min: 0.1, max: 3, step: 0.05, value: 0.5 },
      { id: "n", label: "Частота ν", unit: "об/с", min: 0.05, max: 3, step: 0.05, value: 0.5 },
      { id: "m", label: "Масса тела m", unit: "кг", min: 0.1, max: 5, step: 0.1, value: 1 },
      { id: "mu", label: "Коэффициент трения μ", unit: "", min: 0, max: 1, step: 0.05, value: 0.5 },
    ],
    solve(p) {
      const w = 2 * Math.PI * p.n, v = w * p.R, a = w * w * p.R, F = p.m * a, Fmax = p.mu * p.m * G;
      return { w, v, a, F, Fmax, T: 1 / p.n, slips: F > Fmax + 1e-9, nmax: Math.sqrt((p.mu * G) / p.R) / (2 * Math.PI) };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["T", `${fmt(s.T, 3)} с — период обращения`], ["v", `${fmt(s.v, 3)} м/с — линейная скорость`],
        ["a", `${fmt(s.a, 3)} м/с² — центростремительное ускорение`], ["F", `${fmt(s.F, 3)} Н — нужная сила (её даёт трение покоя)`]];
      rows.push(s.slips ? ["", `Тело сорвётся: трение даёт не больше $\\mu m g = ${tx(s.Fmax, 2)}$ Н`]
        : ["\\nu_{\\max}", `${fmt(s.nmax, 3)} об/с — при большей частоте тело сорвётся`]);
      const task = `Тело массой m = ${fmt(p.m, 2)} кг лежит на горизонтальном диске на расстоянии R = ${fmt(p.R, 2)} м от оси. Диск вращается с частотой ν = ${fmt(p.n, 2)} об/с, коэффициент трения μ = ${fmt(p.mu, 2)}. Найдите скорость и ускорение тела. Удержится ли оно на диске? g = 10 м/с².`;
      const steps = [
        ["Угловая скорость, период и линейная скорость:", ["\\omega = 2\\pi\\nu", `\\omega = ${tx(s.w, 3)}\\ \\text{рад/с}`, `T = \\dfrac{1}{\\nu} = ${tx(s.T, 3)}\\ \\text{с}`, `v = \\omega R = \\dfrac{2\\pi R}{T} = ${tx(s.v, 3)}\\ \\text{м/с}`]],
        ["Центростремительное ускорение направлено к оси:", ["a = \\dfrac{v^2}{R} = \\omega^2 R", `a = ${tx(s.a, 3)}\\ \\text{м/с}^2`]],
        ["Это ускорение сообщает телу сила трения покоя. Второй закон Ньютона:", ["F_{\\text{тр}} = m a", `F_{\\text{тр}} = ${tx(s.F, 3)}\\ \\text{Н}`]],
        ["Сила трения покоя не больше $\\mu N = \\mu m g$. Тело удержится, если", ["m\\omega^2 R \\le \\mu m g", "\\nu \\le \\dfrac{1}{2\\pi}\\sqrt{\\dfrac{\\mu g}{R}}", `\\nu_{\\max} = ${tx(s.nmax, 3)}\\ \\text{об/с}`]],
      ];
      steps.push([s.slips ? "Частота больше предельной — тело соскользнёт с диска." : "Частота меньше предельной — тело вращается вместе с диском.", []]);
      return { rows, task, steps, note: "Предельная частота не зависит от массы тела. Чем дальше от оси, тем раньше тело сорвётся." };
    },
    create(p) {
      const s = this.solve(p), rd = 94, rp = rd * (0.24 + 0.62 * Math.sqrt((p.R - 0.1) / 2.9));   // радиус диска и окружности на экране
      const st = { phi: 0, t: 0, done: false, free: null, off: 0 };
      return {
        st, get endless() { return !s.slips; }, get t() { return st.t; }, get done() { return st.done; }, get end() { return { free: !!st.free }; }, start: 0,
        carry(o) { st.phi = o.st.phi; st.t = s.slips ? (o.endless ? 0 : o.t) : o.t; if (s.slips && o.st.free) { st.free = o.st.free; st.off = o.st.off; st.done = o.done; } return true; },
        step(dt) {
          if (st.done) return;
          st.t += dt; st.phi += s.w * dt;
          if (!st.free) {   // сорвалось: дальше по касательной (вид сверху, трение уже не удерживает)
            if (s.slips && st.t > 0.6) { st.off = st.phi; st.free = { x: Math.cos(st.phi) * rp, y: Math.sin(st.phi) * rp, vx: -Math.sin(st.phi), vy: Math.cos(st.phi), v: clamp(s.w * rp, 60, 420) }; st.free.x0 = st.free.x; st.free.y0 = st.free.y; }
          } else { const f = st.free; f.x += f.vx * f.v * dt; f.y += f.vy * f.v * dt; if (Math.hypot(f.x, f.y) > 215) st.done = true; }
        },
        draw(ctx) {
          const cx = VW / 2, cy = VH / 2 + 8, r = ease(ctx, "r", rp), f = st.free, ang = f ? st.off : st.phi;
          const g = ctx.createRadialGradient(cx - 30, cy - 34, 10, cx, cy, rd); g.addColorStop(0, "#f3f7ff"); g.addColorStop(1, "#c3d3ff");
          ctx.save(); ctx.shadowColor = "rgba(15,23,42,.2)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 3; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, rd, 0, 2 * Math.PI); ctx.fill(); ctx.restore();
          ctx.strokeStyle = C.blue; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx, cy, rd, 0, 2 * Math.PI); ctx.stroke();
          for (let i = 0; i < 8; i++) { const q = st.phi + (i * Math.PI) / 4, c = Math.cos(q), n = Math.sin(q); line(ctx, [[cx + 8 * c, cy - 8 * n], [cx + (rd - 3) * c, cy - (rd - 3) * n]], i ? "rgba(59,108,246,.22)" : "rgba(59,108,246,.75)", i ? 1.2 : 2); }
          ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2; ctx.setLineDash([3, 4]); ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 4, 0, 2 * Math.PI); ctx.fill();
          const x = f ? cx + f.x : cx + r * Math.cos(ang), y = f ? cy - f.y : cy - r * Math.sin(ang), sz = 14 + 4 * Math.sqrt(p.m);
          if (f) dashed(ctx, [[cx + f.x0, cy - f.y0], [x, y]], C.red);
          const vl = 16 + 34 * Math.min(1, Math.sqrt(s.v / 12)), al = 14 + 30 * Math.min(1, Math.sqrt(s.a / 60));
          body(ctx, x, y, sz, sz, "wood", -ang);
          vec(ctx, x, y, -vl * Math.sin(ang), -vl * Math.cos(ang), C.blue, "v"); if (!f) vec(ctx, x, y, -al * Math.cos(ang), al * Math.sin(ang), C.red, "a");
          hud(ctx, [["v", s.v, 2, "м/с", C.blue], ["a", s.a, 2, "м/с²", C.red]], 10, 16);
          if (s.slips) label(ctx, f ? "сорвалось!" : "не удержится", VW - 10, 16, C.red, "right");
        },
      };
    },
  };

  // ---------- 11. Столкновение двух тел ----------
  const collide = {
    key: "collide",
    title: "Столкновение тел",
    sub: "Упругий и неупругий удар: закон сохранения импульса, куда уходит энергия",
    params: [
      { id: "m1", label: "Масса левого тела m₁", unit: "кг", min: 0.1, max: 10, step: 0.1, value: 2 },
      { id: "v1", label: "Скорость левого v₁ (вправо +)", unit: "м/с", min: -10, max: 10, step: 0.5, value: 4 },
      { id: "m2", label: "Масса правого тела m₂", unit: "кг", min: 0.1, max: 10, step: 0.1, value: 1 },
      { id: "v2", label: "Скорость правого v₂ (вправо +)", unit: "м/с", min: -10, max: 10, step: 0.5, value: -2 },
      { id: "e", label: "Удар", unit: "", options: ["Неупругий", "Упругий"], min: 0, max: 1, step: 1, value: 0 },
    ],
    solve(p) {
      const { m1, v1, m2, v2 } = p, M = m1 + m2, P = m1 * v1 + m2 * v2;
      const hit = v1 > v2 + 1e-9, elastic = p.e >= 0.5;
      let u1, u2;
      if (!hit) { u1 = v1; u2 = v2; }
      else if (elastic) { u1 = ((m1 - m2) * v1 + 2 * m2 * v2) / M; u2 = ((m2 - m1) * v2 + 2 * m1 * v1) / M; }
      else { u1 = u2 = P / M; }
      const E0 = (m1 * v1 * v1 + m2 * v2 * v2) / 2, E1 = (m1 * u1 * u1 + m2 * u2 * u2) / 2;
      return { P, hit, elastic, u1, u2, E0, E1, Q: E0 - E1 };
    },
    results(p) {
      const s = this.solve(p);
      if (!s.hit) return { rows: [["", "Тела не догонят друг друга: скорость левого не больше скорости правого"]], task: "Выберите скорости так, чтобы левое тело догоняло правое или тела двигались навстречу.", steps: [], note: "Скорость со знаком: вправо — плюс, влево — минус." };
      const rows = [["p", `${fmt(s.P, 2)} кг·м/с — импульс системы до и после удара`]];
      if (s.elastic) rows.push(["u_1", `${fmt(s.u1, 2)} м/с`], ["u_2", `${fmt(s.u2, 2)} м/с`], ["", `Кинетическая энергия сохраняется: ${fmt(s.E0, 2)} Дж`]);
      else rows.push(["u", `${fmt(s.u1, 2)} м/с — общая скорость после удара`], ["Q", `${fmt(s.Q, 2)} Дж — перешло в тепло (было ${fmt(s.E0, 2)} Дж)`]);
      const task = `Тело массой m₁ = ${fmt(p.m1, 2)} кг движется со скоростью v₁ = ${fmt(p.v1, 2)} м/с, тело массой m₂ = ${fmt(p.m2, 2)} кг — со скоростью v₂ = ${fmt(p.v2, 2)} м/с (скорости — проекции на ось, направленную вправо). Происходит ${s.elastic ? "абсолютно упругий" : "абсолютно неупругий"} центральный удар. Найдите скорости тел после удара${s.elastic ? "" : " и количество теплоты, выделившееся при ударе"}.`;
      const steps = [["Внешние силы по горизонтали не действуют — импульс системы сохраняется (в проекции на ось):", ["m_1 v_1 + m_2 v_2 = \\text{const}", `p = ${tx(s.P, 2)}\\ \\text{кг}\\cdot\\text{м/с}`]]];
      if (s.elastic) steps.push(
        ["При упругом ударе сохраняется и кинетическая энергия:", ["\\dfrac{m_1 v_1^2}{2} + \\dfrac{m_2 v_2^2}{2} = \\dfrac{m_1 u_1^2}{2} + \\dfrac{m_2 u_2^2}{2}"]],
        ["Решая систему двух уравнений, получаем:", ["u_1 = \\dfrac{(m_1 - m_2)\\,v_1 + 2 m_2 v_2}{m_1 + m_2}", `u_1 = ${tx(s.u1, 2)}\\ \\text{м/с}`, "u_2 = \\dfrac{(m_2 - m_1)\\,v_2 + 2 m_1 v_1}{m_1 + m_2}", `u_2 = ${tx(s.u2, 2)}\\ \\text{м/с}`]]);
      else steps.push(
        ["После неупругого удара тела движутся вместе:", ["m_1 v_1 + m_2 v_2 = (m_1 + m_2)\\,u", "u = \\dfrac{m_1 v_1 + m_2 v_2}{m_1 + m_2}", `u = ${tx(s.u1, 2)}\\ \\text{м/с}`]],
        ["Кинетическая энергия не сохраняется — часть её переходит во внутреннюю:", ["Q = \\dfrac{m_1 v_1^2}{2} + \\dfrac{m_2 v_2^2}{2} - \\dfrac{(m_1 + m_2)\\,u^2}{2}", `Q = ${tx(s.E0, 2)} - ${tx(s.E1, 2)} = ${tx(s.Q, 2)}\\ \\text{Дж}`]]);
      return { rows, task, steps, note: "Импульс сохраняется при любом ударе, а кинетическая энергия — только при упругом." };
    },
    create(p) {
      const s = this.solve(p), HIT = 1.4, st = { t: 0, done: false };
      return {
        noClock: true, get t() { return st.t; }, get done() { return st.done; }, end: { u1: s.u1, u2: s.u2 },
        step(dt) { if (st.done) return; st.t += dt; if (st.t >= HIT + 1.3) { st.t = HIT + 1.3; st.done = true; } },
        draw(ctx) {
          const y = 158, cx = VW / 2, w1 = 24 + 8 * Math.cbrt(p.m1 * 3), w2 = 24 + 8 * Math.cbrt(p.m2 * 3), vm = Math.max(Math.abs(p.v1), Math.abs(p.v2), Math.abs(s.u1), Math.abs(s.u2), 1);
          const k = ease(ctx, "k", (cx - 8 - Math.max(w1, w2)) / (vm * HIT)), t = st.t - HIT, before = !s.hit || t < 0, va = before ? [p.v1, p.v2] : [s.u1, s.u2];
          // в момент удара тела соприкасаются в центре; если удара нет — просто едут от своих мест
          let x1 = cx - w1 / 2 + va[0] * t * k, x2 = cx + w2 / 2 + va[1] * t * k;
          if (!s.hit) { x1 = VW * 0.32 - w1 / 2 + p.v1 * st.t * k * 0.7; x2 = VW * 0.68 + w2 / 2 + p.v2 * st.t * k * 0.7; }
          ground(ctx, y, 6, VW - 6);
          if (s.hit && t >= 0 && t < 0.35) { ctx.globalAlpha = 1 - t / 0.35; ctx.strokeStyle = "#f59e0b"; ctx.lineWidth = 3; for (let i = 0; i < 7; i++) { const f = 0.35 + (i * (Math.PI - 0.7)) / 6, a = 14 + t * 90; line(ctx, [[cx + a * Math.cos(f), y - 18 - a * Math.sin(f)], [cx + (a + 9) * Math.cos(f), y - 18 - (a + 9) * Math.sin(f)]], "#f59e0b", 2.6); } ctx.globalAlpha = 1; }
          body(ctx, x1, y - w1 / 2 - 1, w1, w1, "blue", 0, "m_{1}"); body(ctx, x2, y - w2 / 2 - 1, w2, w2, "violet", 0, "m_{2}");
          const sc = 44 / vm, h = Math.max(w1, w2) + 16; arrow(ctx, x1, y - h, x1 + va[0] * sc, y - h, C.blue, 2.5); arrow(ctx, x2, y - h - 12, x2 + va[1] * sc, y - h - 12, C.violet, 2.5);
          label(ctx, !s.hit ? "тела не столкнутся" : before ? "до удара" : "после удара", VW - 10, 16, !s.hit ? C.red : C.ink, "right");
          const n = before ? "v" : "u"; hud(ctx, [[n + "_{1}", va[0], 2, "м/с", C.blue], [n + "_{2}", va[1], 2, "м/с", C.violet]], 10, 16);
          // импульсы: сумма до и после одна и та же
          const P = [p.m1 * va[0], p.m2 * va[1]], pm = Math.max(Math.abs(p.m1 * p.v1) + Math.abs(p.m2 * p.v2), Math.abs(p.m1 * s.u1) + Math.abs(p.m2 * s.u2), 1e-6), ps = 120 / pm, y1 = 196;
          label(ctx, "импульс", 10, y1, C.muted); line(ctx, [[cx, y1 - 9], [cx, VH - 10]], "#cbd5e1", 1.2);
          arrow(ctx, cx, y1 - 3, cx + P[0] * ps, y1 - 3, C.blue, 3); arrow(ctx, cx + P[0] * ps, y1 + 8, cx + (P[0] + P[1]) * ps, y1 + 8, C.violet, 3); arrow(ctx, cx, y1 + 24, cx + s.P * ps, y1 + 24, C.green, 3.4);
          label(ctx, `p = ${fmt(s.P, 2)} кг·м/с`, 10, y1 + 38, C.green);
        },
      };
    },
  };

  // ---------- 12. Разрыв снаряда ----------
  const explode = {
    key: "explode",
    title: "Разрыв снаряда",
    sub: "Снаряд разрывается на два осколка: скорость второго осколка из закона сохранения импульса",
    params: [
      { id: "M", label: "Масса снаряда M", unit: "кг", min: 0.5, max: 50, step: 0.5, value: 4 },
      { id: "v", label: "Скорость снаряда v", unit: "м/с", min: 0, max: 1000, step: 10, value: 400 },
      { id: "k", label: "Доля массы первого осколка", unit: "", min: 0.1, max: 0.9, step: 0.05, value: 0.5 },
      { id: "u1", label: "Скорость первого осколка u₁ (вперёд +)", unit: "м/с", min: -1500, max: 2000, step: 10, value: 900 },
    ],
    solve(p) {
      const m1 = p.M * p.k, m2 = p.M - m1, P = p.M * p.v, u2 = (P - m1 * p.u1) / m2;
      const E0 = (p.M * p.v * p.v) / 2, E1 = (m1 * p.u1 * p.u1 + m2 * u2 * u2) / 2;
      return { m1, m2, P, u2, E0, E1, dE: E1 - E0 };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["p", `${fmt(s.P, 1)} кг·м/с — импульс снаряда`], ["u_2", `${fmt(s.u2, 1)} м/с — ${s.u2 >= 0 ? "второй осколок летит вперёд" : "второй осколок летит назад"}`],
        ["\\Delta E", `${fmt(s.dE / 1000, 2)} кДж — энергия взрыва, перешедшая в кинетическую`]];
      const task = `Снаряд массой M = ${fmt(p.M, 2)} кг, летящий со скоростью v = ${fmt(p.v, 0)} м/с, разрывается на два осколка. Масса первого осколка — ${fmt(p.k * 100, 0)}% массы снаряда, его скорость u₁ = ${fmt(p.u1, 0)} м/с вдоль направления движения снаряда (минус — назад). Найдите скорость второго осколка и увеличение кинетической энергии при разрыве.`;
      const steps = [
        ["Разрыв длится очень короткое время — импульс снаряда сохраняется (силы взрыва внутренние):", ["M v = m_1 u_1 + m_2 u_2", `m_1 = ${tx(s.m1, 2)}\\ \\text{кг},\\quad m_2 = ${tx(s.m2, 2)}\\ \\text{кг}`]],
        ["Скорость второго осколка:", ["u_2 = \\dfrac{M v - m_1 u_1}{m_2}", `u_2 = ${tx(s.u2, 1)}\\ \\text{м/с}`]],
        ["Кинетическая энергия растёт за счёт энергии взрывчатки:", ["\\Delta E = \\dfrac{m_1 u_1^2}{2} + \\dfrac{m_2 u_2^2}{2} - \\dfrac{M v^2}{2}", `\\Delta E = ${tx(s.dE / 1000, 2)}\\ \\text{кДж}`]],
      ];
      return { rows, task, steps, note: "Знак скорости второго осколка показывает, полетит он вперёд или назад." };
    },
    create(p) {
      const s = this.solve(p), B = 1.2, st = { t: 0, done: false };
      return {
        noClock: true, get t() { return st.t; }, get done() { return st.done; }, end: { u2: s.u2 },
        step(dt) { if (st.done) return; st.t += dt; if (st.t >= B + 1.1) { st.t = B + 1.1; st.done = true; } },
        draw(ctx) {
          const y = 122, cx = VW / 2, vm = Math.max(Math.abs(p.v), Math.abs(p.u1), Math.abs(s.u2), 1), k = ease(ctx, "k", (VW * 0.3) / (vm * B)), t = st.t - B;
          const r0 = 9 + 2.6 * Math.cbrt(p.M), r1 = r0 * Math.cbrt(p.k), r2 = r0 * Math.cbrt(1 - p.k), sc = 52 / vm;
          line(ctx, [[8, y], [VW - 8, y]], "#cbd5e1", 1.2, [3, 6]);
          if (t < 0) {
            const x = cx + p.v * t * k, g = ctx.createLinearGradient(x - 60, 0, x, 0); g.addColorStop(0, "rgba(100,116,139,0)"); g.addColorStop(1, "rgba(100,116,139,.35)");
            if (p.v > 0) { ctx.fillStyle = g; ctx.fillRect(x - 60, y - r0 * 0.6, 60, r0 * 1.2); }
            ball(ctx, x, y, r0, "ink"); vec(ctx, x + r0, y, p.v * sc, 0, C.ink, "v");
            label(ctx, "до разрыва", VW - 10, 16, C.ink, "right"); hud(ctx, [["v", p.v, 0, "м/с", C.ink]], 10, 16);
          } else {
            if (t < 0.5) { const q = t / 0.5, g = ctx.createRadialGradient(cx, y, 2, cx, y, 16 + 60 * Math.sqrt(q)); g.addColorStop(0, `rgba(255,237,160,${0.95 * (1 - q)})`); g.addColorStop(0.55, `rgba(249,115,22,${0.7 * (1 - q)})`); g.addColorStop(1, "rgba(220,38,38,0)"); ctx.fillStyle = g; ctx.fillRect(cx - 80, y - 80, 160, 160); }
            const lift = 13 * Math.min(1, t * 5), x1 = cx + p.u1 * t * k, x2 = cx + s.u2 * t * k;
            ball(ctx, x1, y - lift, r1, "blue"); ball(ctx, x2, y + lift, r2, "violet");
            vec(ctx, x1, y - lift - r1 - 7, p.u1 * sc, 0, C.blue, "u_{1}"); vec(ctx, x2, y + lift + r2 + 9, s.u2 * sc, 0, C.violet, "u_{2}");
            label(ctx, "после разрыва", VW - 10, 16, C.ink, "right"); hud(ctx, [["u_{1}", p.u1, 0, "м/с", C.blue], ["u_{2}", s.u2, 0, "м/с", C.violet]], 10, 16);
          }
          const pm = Math.max(Math.abs(s.P), Math.abs(s.m1 * p.u1) + Math.abs(s.m2 * s.u2), 1e-6), ps = 120 / pm, y1 = 200;
          label(ctx, "импульс", 10, y1, C.muted); line(ctx, [[cx, y1 - 9], [cx, VH - 10]], "#cbd5e1", 1.2);
          if (t >= 0) { arrow(ctx, cx, y1 - 3, cx + s.m1 * p.u1 * ps, y1 - 3, C.blue, 3); arrow(ctx, cx + s.m1 * p.u1 * ps, y1 + 8, cx + s.P * ps, y1 + 8, C.violet, 3); }
          arrow(ctx, cx, y1 + 24, cx + s.P * ps, y1 + 24, C.green, 3.4); label(ctx, `p = ${fmt(s.P, 0)} кг·м/с`, 10, y1 + 38, C.green);
        },
      };
    },
  };

  // ---------- 13. Брусок на доске ----------
  const board = {
    key: "board",
    title: "Брусок на доске",
    sub: "Доску (или брусок) тянут силой F по гладкому столу: поедут вместе или брусок проскользнёт",
    params: [
      { id: "M", label: "Масса доски M", unit: "кг", min: 0.2, max: 5, step: 0.1, value: 2 },
      { id: "m", label: "Масса бруска m", unit: "кг", min: 0.1, max: 3, step: 0.1, value: 0.6 },
      { id: "mu", label: "Трение бруска о доску μ", unit: "", min: 0.05, max: 1, step: 0.05, value: 0.3 },
      { id: "F", label: "Сила F", unit: "Н", min: 0, max: 30, step: 0.5, value: 10 },
      { id: "on", label: "Сила приложена", unit: "", options: ["К доске", "К бруску"], min: 0, max: 1, step: 1, value: 0 },
      { id: "L", label: "Брусок от края доски L", unit: "м", min: 0.2, max: 2, step: 0.1, value: 0.8 },
    ],
    solve(p) {
      const { M, m, mu, F } = p, toBlock = p.on >= 0.5, fr = mu * m * G;
      const Fcrit = toBlock ? (fr * (M + m)) / M : fr * (M + m) / m;
      const together = F <= Fcrit + 1e-9;
      let ab, ad;   // ускорения бруска и доски
      if (together) ab = ad = F / (M + m);
      else if (toBlock) { ab = (F - fr) / m; ad = fr / M; }
      else { ab = mu * G; ad = (F - fr) / M; }
      const rel = Math.abs(ad - ab), t = together ? Infinity : Math.sqrt((2 * p.L) / rel);
      return { toBlock, fr, Fcrit, together, ab, ad, t, Ffr: together ? (toBlock ? M * ab : m * ab) : fr };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["F_{\\text{кр}}", `${fmt(s.Fcrit, 2)} Н — при большей силе брусок проскальзывает`]];
      if (s.together) rows.push(["a", `${fmt(s.ab, 3)} м/с² — доска и брусок едут вместе`], ["F_{\\text{тр}}", `${fmt(s.Ffr, 3)} Н — сила трения покоя между ними`]);
      else rows.push(["a_{\\text{б}}", `${fmt(s.ab, 3)} м/с² — ускорение бруска`], ["a_{\\text{д}}", `${fmt(s.ad, 3)} м/с² — ускорение доски`],
        ["t", `${fmt(s.t, 2)} с — брусок съедет с доски`]);
      const task = `На гладком столе лежит доска массой M = ${fmt(p.M, 2)} кг, на ней брусок массой m = ${fmt(p.m, 2)} кг на расстоянии L = ${fmt(p.L, 2)} м от края доски. Коэффициент трения между бруском и доской μ = ${fmt(p.mu, 2)}. К ${s.toBlock ? "бруску" : "доске"} приложили горизонтальную силу F = ${fmt(p.F, 2)} Н. Найдите ускорения доски и бруска. g = 10 м/с².`;
      const steps = [
        ["Брусок и доску связывает только сила трения. Наибольшая сила трения покоя:", ["F_{\\text{тр}\\,\\max} = \\mu m g", `F_{\\text{тр}\\,\\max} = ${tx(s.fr, 3)}\\ \\text{Н}`]],
        ["Пусть тела движутся вместе с ускорением $a = \\dfrac{F}{M + m}$. Трение должно разгонять " + (s.toBlock ? "доску" : "брусок") + ":",
          [s.toBlock ? "F_{\\text{тр}} = M a = \\dfrac{M F}{M + m} \\le \\mu m g" : "F_{\\text{тр}} = m a = \\dfrac{m F}{M + m} \\le \\mu m g",
            s.toBlock ? "F \\le \\dfrac{\\mu m g\\,(M + m)}{M}" : "F \\le \\mu g\\,(M + m)", `F_{\\text{кр}} = ${tx(s.Fcrit, 2)}\\ \\text{Н}`]],
      ];
      if (s.together) steps.push(["$F \\le F_{\\text{кр}}$ — едут вместе:", [`a = \\dfrac{F}{M + m} = ${tx(s.ab, 3)}\\ \\text{м/с}^2`]]);
      else steps.push(
        ["$F > F_{\\text{кр}}$ — брусок проскальзывает, трение становится силой трения скольжения $\\mu m g$:",
          s.toBlock ? ["a_{\\text{б}} = \\dfrac{F - \\mu m g}{m}", `a_{\\text{б}} = ${tx(s.ab, 3)}\\ \\text{м/с}^2`, "a_{\\text{д}} = \\dfrac{\\mu m g}{M}", `a_{\\text{д}} = ${tx(s.ad, 3)}\\ \\text{м/с}^2`]
            : ["a_{\\text{б}} = \\mu g", `a_{\\text{б}} = ${tx(s.ab, 3)}\\ \\text{м/с}^2`, "a_{\\text{д}} = \\dfrac{F - \\mu m g}{M}", `a_{\\text{д}} = ${tx(s.ad, 3)}\\ \\text{м/с}^2`]],
        ["Относительно доски брусок движется равноускоренно из покоя:", ["L = \\dfrac{|a_{\\text{д}} - a_{\\text{б}}|\\, t^2}{2}", `t = ${tx(s.t, 2)}\\ \\text{с}`]]);
      return { rows, task, steps, note: "Пока брусок не проскальзывает, сила трения покоя меньше μmg и подстраивается под нужное ускорение." };
    },
    create(p) {
      const s = this.solve(p), T = s.together ? 2 : Math.min(s.t, 6), st = { t: 0, done: false };
      return {
        get t() { return st.t; }, get done() { return st.done; }, get end() { return { t: st.t }; },
        step(dt) { if (st.done) return; st.t = Math.min(st.t + dt, T); if (st.t >= T) st.done = true; },
        draw(ctx) {
          const y = 128, len = Math.max(p.L * 2.2, 1.2), trip = (Math.max(s.ad, s.ab) * T * T) / 2, xd = (s.ad * st.t * st.t) / 2, xb = (s.ab * st.t * st.t) / 2;
          const k = ease(ctx, "k", Math.min((VW - 96) / (len + trip), 150)), ox = 14, bw = len * k, x0 = ox + xd * k;
          ground(ctx, y + 14, 6, VW - 6);
          for (let m = 0, step = k < 14 ? 5 : k < 50 ? 1 : 0.5; m * k < VW - 30; m += step) { line(ctx, [[ox + m * k, y + 14], [ox + m * k, y + 20]], C.ink, 1.2); }
          body(ctx, x0 + bw / 2, y + 7, bw, 13, "wood");
          const size = Math.max(9, Math.min(24 + 9 * Math.sqrt(p.m), bw * 0.4)), bx = ox + ((s.toBlock ? len - p.L : p.L) + xb) * k;   // L — до края, к которому брусок сползает
          body(ctx, bx, y - size / 2, size, size, "violet", 0, size > 20 ? "m" : ""); if (bw > 60) label(ctx, "M", s.toBlock ? x0 + 14 : x0 + bw - 14, y + 7, SKIN.wood[2], "center");
          const sF = 58 / Math.max(p.F, s.fr, 1e-9), FF = p.F * sF, ff = s.Ffr * sF, cb = clamp(bx, x0 + 5, x0 + bw - 5), dir = s.toBlock ? -1 : 1;
          if (p.F > 0) { vec(ctx, s.toBlock ? bx + size / 2 : x0 + bw, s.toBlock ? y - size / 2 : y + 7, FF, 0, C.red, "F"); vec(ctx, cb, y - 3, dir * ff, 0, C.green, ""); vec(ctx, cb, y + 5, -dir * ff, 0, C.green, ""); }
          label(ctx, s.together ? "едут вместе" : "брусок проскальзывает", 10, 16, s.together ? C.blue : C.red);
          hud(ctx, [["v_{бруска}", s.ab * st.t, 2, "м/с", C.violet], ["v_{доски}", s.ad * st.t, 2, "м/с", SKIN.wood[2]], ["F_{тр}", s.Ffr, 2, "Н", C.green]], 14, 178);
          const gone = Math.abs(xd - xb); if (!s.together) { label(ctx, "сдвиг по доске", VW - 14, 178, C.muted, "right"); label(ctx, `${lv(gone, 2)} из ${fmt(p.L, 2)} м`, VW - 14, 197, C.ink, "right"); }
        },
      };
    },
  };

  // ---------- 14. Рычаг: правило моментов ----------
  const lever = {
    key: "lever",
    title: "Рычаг",
    sub: "Грузы на рычаге или стержне с опорой: моменты сил, равновесие, какую силу приложить",
    params: [
      { id: "a", label: "Длина рычага слева от опоры", unit: "м", min: 0, max: 4, step: 0.01, value: 0.5 },
      { id: "b", label: "Длина рычага справа от опоры", unit: "м", min: 0.05, max: 4, step: 0.01, value: 0.5 },
      { id: "M", label: "Масса рычага M (0 — невесомый)", unit: "кг", min: 0, max: 20, step: 0.1, value: 0 },
      { id: "m1", label: "Груз слева m₁", unit: "кг", min: 0, max: 100, step: 0.1, value: 0.4 },
      { id: "d1", label: "Плечо груза слева d₁", unit: "м", min: 0, max: 4, step: 0.01, value: 0.2 },
      { id: "m2", label: "Груз справа m₂", unit: "кг", min: 0, max: 100, step: 0.1, value: 0.2 },
      { id: "d2", label: "Плечо груза справа d₂", unit: "м", min: 0, max: 4, step: 0.01, value: 0.4 },
    ],
    solve(p) {
      const d1 = Math.min(p.d1, p.a), d2 = Math.min(p.d2, p.b), c = (p.b - p.a) / 2;   // c — центр масс рычага от опоры (вправо +)
      const M1 = p.m1 * G * d1, M2 = p.m2 * G * d2, Mr = p.M * G * c;                    // моменты: M1 — против часовой, M2 и Mr (если c > 0) — по часовой
      const tau = M2 + Mr - M1;                                                         // по часовой стрелке +
      const eq = Math.abs(tau) < 1e-6 * Math.max(1, M1 + M2 + Math.abs(Mr));
      const Fup = tau / p.b;                                                             // вертикальная сила на правом конце для равновесия (вверх +)
      const m2bal = d2 > 0 ? (M1 - Mr) / (G * d2) : NaN;
      const I = p.m1 * d1 * d1 + p.m2 * d2 * d2 + p.M * ((p.a + p.b) ** 2 / 12 + c * c);
      return { d1, d2, c, M1, M2, Mr, tau, eq, Fup, m2bal, I, N: (p.M + p.m1 + p.m2) * G };
    },
    results(p) {
      const s = this.solve(p);
      const rows = [["M_1", `${fmt(s.M1, 3)} Н·м — момент груза слева (против часовой стрелки)`],
        ["M_2", `${fmt(s.M2, 3)} Н·м — момент груза справа (по часовой стрелке)`]];
      if (p.M > 0) rows.push(["M_{\\text{р}}", `${fmt(Math.abs(s.Mr), 3)} Н·м — момент силы тяжести рычага${Math.abs(s.c) < 1e-9 ? " (опора под серединой — ноль)" : s.c > 0 ? " (по часовой)" : " (против часовой)"}`]);
      rows.push(s.eq ? ["", "Рычаг в равновесии: моменты по часовой и против часовой стрелки равны"]
        : ["", `Рычаг повернётся ${s.tau > 0 ? "по часовой стрелке (правый конец вниз)" : "против часовой стрелки (левый конец вниз)"}`]);
      if (!s.eq) {
        rows.push(["F", `${fmt(Math.abs(s.Fup), 3)} Н — такую силу нужно приложить к правому концу ${s.Fup > 0 ? "вверх" : "вниз"}, чтобы уравновесить`]);
        if (s.m2bal >= 0 && isFinite(s.m2bal)) rows.push(["m_2", `${fmt(s.m2bal, 3)} кг — такой груз справа уравновесил бы рычаг`]);
      }
      const task = `Рычаг${p.M > 0 ? ` массой M = ${fmt(p.M, 2)} кг (однородный стержень)` : " (невесомый)"} опирается на опору; длина слева от опоры ${fmt(p.a, 2)} м, справа ${fmt(p.b, 2)} м. Слева на расстоянии d₁ = ${fmt(s.d1, 2)} м от опоры подвешен груз m₁ = ${fmt(p.m1, 2)} кг, справа на расстоянии d₂ = ${fmt(s.d2, 2)} м — груз m₂ = ${fmt(p.m2, 2)} кг. Будет ли рычаг в равновесии? Какую вертикальную силу нужно приложить к правому концу, чтобы он был в равновесии? g = 10 м/с².`;
      const steps = [
        ["Рычаг в равновесии, если сумма моментов сил, вращающих его по часовой стрелке, равна сумме моментов против часовой (правило моментов). Момент силы — сила, умноженная на плечо:", ["M = F\\,d"]],
        ["Момент груза слева (вращает против часовой стрелки):", [`M_1 = m_1 g\\,d_1 = ${tx(p.m1, 2)}\\cdot 10\\cdot ${tx(s.d1, 2)} = ${tx(s.M1, 3)}\\ \\text{Н}\\cdot\\text{м}`]],
        ["Момент груза справа (по часовой стрелке):", [`M_2 = m_2 g\\,d_2 = ${tx(p.m2, 2)}\\cdot 10\\cdot ${tx(s.d2, 2)} = ${tx(s.M2, 3)}\\ \\text{Н}\\cdot\\text{м}`]],
      ];
      if (p.M > 0) steps.push(["Сила тяжести однородного рычага приложена к его середине. Середина находится на расстоянии от опоры", [
        "c = \\dfrac{b - a}{2}", `c = ${tx(s.c, 3)}\\ \\text{м}`, `M_{\\text{р}} = M g\\,|c| = ${tx(Math.abs(s.Mr), 3)}\\ \\text{Н}\\cdot\\text{м}`]]);
      steps.push(s.eq ? ["Моменты по часовой и против часовой стрелки равны — рычаг в равновесии.", []]
        : ["Моменты не равны — рычаг повернётся. Чтобы уравновесить его, к правому концу (плечо b) нужно приложить вертикальную силу F, момент которой компенсирует разность:",
          ["F\\,b = \\left|M_2 + M_{\\text{р}} - M_1\\right|", `F = ${tx(Math.abs(s.Fup), 3)}\\ \\text{Н}`]]);
      return { rows, task, steps, note: "Выигрыш в силе равен отношению плеч: чем длиннее плечо, тем меньшая сила нужна для того же момента." };
    },
    create(p) {
      const s = this.solve(p), st = { th: 0, w: 0, t: 0, done: false }, lim = rad(18);
      // настоящий рычаг падает за доли секунды — показываем замедленно, чтобы движение было видно
      const fall = s.eq || s.I <= 0 ? 1 : Math.sqrt((2 * lim * s.I) / Math.abs(s.tau)), pace = fall / clamp(0.7 + 0.8 * fall, 0.9, 4);
      return {
        st, noClock: true, get t() { return st.t; }, get done() { return st.done; }, get end() { return { th: st.th }; }, get still() { return (s.eq || s.I <= 0) && Math.abs(st.th) < 1e-3; },
        carry(o) { st.th = o.st.th; st.w = o.done ? 0 : o.st.w; st.t = o.done ? 0 : o.t; return true; },   // рычаг продолжает с того же наклона
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (s.eq || s.I <= 0) { st.w = 0; st.th *= Math.exp(-5 * dt); if (Math.abs(st.th) < 1e-3) { st.th = 0; st.done = true; } return; }
          const d = dt * pace; st.w += ((s.tau * Math.cos(st.th)) / s.I) * d; st.th += st.w * d;
          if (Math.abs(st.th) >= lim && st.th * s.tau > 0) { st.th = Math.sign(st.th) * lim; st.done = true; }
          else if (Math.abs(st.th) > lim) { st.th = Math.sign(st.th) * lim; st.w = 0; }
          if (st.t > 12) st.done = true;
        },
        draw(ctx) {
          const k = ease(ctx, "k", (VW - 76) / Math.max(p.a + p.b, 0.05)), px = ease(ctx, "px", (VW - (p.a + p.b) * k) / 2 + p.a * k), py = 112;
          const c = Math.cos(st.th), n = Math.sin(st.th), P = (d) => [px + d * k * c, py + d * k * n];   // точка рычага на расстоянии d от опоры
          const F = 34 / Math.max(p.m1, p.m2, p.M, 0.1);
          surface(ctx, () => { ctx.moveTo(px, py + 3); ctx.lineTo(px - 17, VH - 22); ctx.lineTo(px + 17, VH - 22); }); ground(ctx, VH - 22, 6, VW - 6);
          const th = p.M > 0 ? 10 : 6, [mx, my] = P((p.b - p.a) / 2);
          body(ctx, mx, my, (p.a + p.b) * k, th, p.M > 0 ? "wood" : "steel", st.th);
          const every = (p.a + p.b) * k / 0.1 && k * 0.1 < 7 ? 0.5 : 0.1;
          for (let i = Math.ceil(-p.a / every + 1e-6); i * every < p.b - 1e-6; i++) { const [x, y] = P(i * every); line(ctx, [[x - (th / 2 - 1.5) * n, y + (th / 2 - 1.5) * c], [x + (th / 2 - 1.5) * n, y - (th / 2 - 1.5) * c]], "rgba(71,85,105,.6)", 1); }
          const load = (d, m, kind, name) => {
            if (m <= 0) return;
            const [x, y] = P(d), z = Math.min(36, 16 + Math.cbrt(m) * 8);
            line(ctx, [[x, y], [x, y + 24]], C.ink, 1.5); vec(ctx, x, y + 24 + z, 0, Math.min(m * F, VH - 26 - (y + 24 + z)), C.red, ""); body(ctx, x, y + 24 + z / 2, z, z, kind, 0, name);
          };
          load(-s.d1, p.m1, "blue", "m_{1}"); load(s.d2, p.m2, "violet", p.m1 > 0 && (s.d1 + s.d2) * k < 24 ? "" : "m_{2}");
          if (p.M > 0) { const [x, y] = P(s.c); vec(ctx, x, y, 0, p.M * F, C.red, "Mg"); }
          ctx.fillStyle = "#fff"; ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(px, py, 4, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
          const arm = (d, sg, y, color, name) => {
            if (!(d * k * c > 6)) return;
            const x = px + sg * d * k * c; dashed(ctx, [[x, y], [x, P(sg * d)[1]]]); arrow(ctx, px, y, x, y, color, 1.7);
            const t = `${name} = ${fmt(d, 2)} м`, short = textWidth(ctx, t) > Math.abs(x - px);   // короткое плечо: подпись целиком на своей стороне от опоры
            label(ctx, t, short ? px + sg * 5 : (px + x) / 2, y - 11, color, short ? (sg < 0 ? "right" : "left") : "center");
          };
          dashed(ctx, [[px, 56], [px, py - 5]]);
          if (p.m1 > 0) arm(s.d1, -1, 57, C.blue, "d_{1}"); if (p.m2 > 0) arm(s.d2, 1, 78, C.violet, "d_{2}");
          if (!s.eq && st.done) {   // сила на правом конце, которая вернула бы равновесие
            const [x, y] = P(p.b), up = s.Fup > 0 ? -1 : 1; arrow(ctx, x + 8, y, x + 8, y + up * 40, C.green, 2.8);
            label(ctx, `F = ${fmt(Math.abs(s.Fup), 2)} Н`, x + 4, up < 0 ? (y > 142 ? y - 52 : 31) : (p.b - s.d2) * k < 90 ? VH - 36 : y + 52, C.green, "right");
          }
          label(ctx, s.eq ? "равновесие" : s.tau > 0 ? "поворот по часовой" : "поворот против часовой", 10, 14, s.eq ? C.blue : C.red);
          label(ctx, `↺ ${fmt(s.M1 + Math.max(-s.Mr, 0), 2)}  ↻ ${fmt(s.M2 + Math.max(s.Mr, 0), 2)} Н·м`, VW - 10, 14, C.muted, "right");
        },
      };
    },
  };


  // Иконки сюжетов для списка: маленькие схемы 32×32, чтобы по картинке было понятно, о чём задача
  const ICON = (body) => `<svg viewBox="0 0 32 32" width="30" height="30" fill="none" stroke="#6d28d9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
  const ICONS = {
    hemisphere: ICON('<path d="M3 27h26"/><path d="M5 27a11 11 0 0 1 22 0"/><circle cx="16" cy="13" r="2.5" fill="#6d28d9"/>'),
    ballistic: ICON('<path d="M6 3h20"/><path d="M19 3v13"/><rect x="15" y="16" width="8" height="7" rx="1" fill="#ede4ff"/><path d="M3 19.5h7"/><path d="M8 17.5l3 2-3 2"/>'),
    pendulum: ICON('<path d="M8 4h16"/><path d="M16 4l7 17"/><circle cx="23.5" cy="23" r="3.5" fill="#ede4ff"/><path d="M16 4v19" stroke-dasharray="2 3" stroke-width="1.4"/>'),
    spring: ICON('<path d="M4 6v20"/><path d="M4 16h3l2-4 3 8 3-8 3 8 2-4h1"/><rect x="21" y="11" width="8" height="10" rx="1" fill="#ede4ff"/><path d="M3 27h27"/>'),
    incline: ICON('<path d="M3 27h26L3 9z" fill="#ede4ff"/><rect x="8" y="10" width="7" height="5" transform="rotate(34.7 11.5 12.5)" fill="#fff"/>'),
    projectile: ICON('<path d="M3 27h26"/><path d="M5 26C10 6 20 6 27 26" stroke-dasharray="2.5 3"/><circle cx="16" cy="11" r="2.5" fill="#6d28d9"/>'),
    loop: ICON('<path d="M2 4l9 23h19"/><circle cx="20" cy="18" r="8"/><circle cx="20" cy="10" r="2" fill="#6d28d9"/>'),
    pulley: ICON('<path d="M2 16h16"/><path d="M4 16v12M16 16v12"/><rect x="4" y="9" width="8" height="7" rx="1" fill="#ede4ff"/><path d="M12 12.5h11"/><circle cx="23" cy="16.5" r="4"/><path d="M27 16.5v5"/><rect x="24" y="21.5" width="6" height="6" rx="1" fill="#ede4ff"/>'),
    buoyancy: ICON('<path d="M4 8v19h24V8"/><path d="M4 15h24"/><path d="M4 15h24v12H4z" fill="#ede4ff" stroke="none"/><path d="M4 8v19h24V8M4 15h24"/><path d="M16 3v6"/><rect x="12" y="9" width="8" height="8" rx="1" fill="#fff"/><path d="M9 23v-4M9 19l-1.5 2M9 19l1.5 2" stroke-width="1.6"/>'),
    circle: ICON('<circle cx="16" cy="16" r="11" fill="#ede4ff"/><circle cx="16" cy="16" r="1.5" fill="#6d28d9"/><rect x="23" y="13" width="5" height="5" fill="#fff"/><path d="M25.5 11V4M25.5 4l-2 3M25.5 4l2 3" stroke-width="1.6"/>'),
    collide: ICON('<path d="M2 26h28"/><rect x="4" y="15" width="9" height="11" rx="1" fill="#ede4ff"/><rect x="19" y="18" width="8" height="8" rx="1" fill="#ede4ff"/><path d="M5 10h7M10 8l2 2-2 2M27 10h-7M22 8l-2 2 2 2"/>'),
    explode: ICON('<path d="M16 9l2 4 4-2-1 4 4 1-4 2 2 4-4-1-1 4-2-4-2 4-1-4-4 1 2-4-4-2 4-1-1-4 4 2z" fill="#ede4ff"/><path d="M2 16h3M27 16h3"/>'),
    lever: ICON('<path d="M3 13h26" stroke-width="2.6"/><path d="M16 13l-4 8h8z" fill="#ede4ff"/><path d="M10 25h12"/><path d="M6 13v4M25 13v4" stroke-width="1.4"/><rect x="3" y="17" width="6" height="6" rx="1" fill="#ede4ff"/><rect x="22.5" y="17" width="5" height="5" rx="1" fill="#ede4ff"/>'),
    board: ICON('<path d="M2 27h28"/><rect x="3" y="21" width="22" height="5" rx="1" fill="#ede4ff"/><rect x="7" y="14" width="7" height="7" rx="1" fill="#fff"/><path d="M25 23.5h5M28 21.5l2 2-2 2"/>'),
  };
  const SIMS = [hemisphere, ballistic, pendulum, spring, incline, projectile, loop, pulley, buoyancy, circle, collide, explode, board, lever];

  const PAUSE = '<svg viewBox="0 0 16 16" width="14" height="14" fill="currentColor" aria-hidden="true"><rect x="3" y="2" width="3.6" height="12" rx="1.2"/><rect x="9.4" y="2" width="3.6" height="12" rx="1.2"/></svg>';
  const PLAY = '<svg viewBox="0 0 16 16" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M4 2.6v10.8a.8.8 0 0 0 1.2.7l8.6-5.4a.8.8 0 0 0 0-1.4L5.2 1.9A.8.8 0 0 0 4 2.6z"/></svg>';
  const AGAIN = '<svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.2 8a4.8 4.8 0 1 0 1.6-3.6"/><path d="M3 1.8v3.4h3.4"/></svg>';

  // довести модель до момента t (или до конца опыта)
  function forward(m, t, h) {
    h = h || 0.001;
    for (let i = 0; i < 60000 && !m.done && m.t < t - 1e-9; i++) m.step(Math.min(h, t - m.t));
    return m;
  }

  // opts.params — числа из условия задачи (ползунок встанет на ближайшее деление, а считаем по точным);
  // opts.quiz — демо «Угадай, что будет» (demo.js): стоит на старте без подсказок, пока не вызовут stop.run();
  // opts.embedded — симуляция под решением задачи из банка: свой разбор не показываем, решение уже есть выше.
  function mount(key, el, opts) {
    opts = opts || {};
    const sim = SIMS.find((s) => s.key === key);
    if (!sim) { el.innerHTML = '<div class="empty">Симуляция не найдена</div>'; return () => {}; }
    const p = {};      // выбранные величины
    sim.params.forEach((q) => {
      const v = opts.params && opts.params[q.id];
      p[q.id] = typeof v === "number" && isFinite(v) ? Math.min(q.max, Math.max(q.min, v)) : q.value;
    });
    let shown = { ...p };   // величины на экране: плавно догоняют выбранные
    el.innerHTML = `
      <div class="sim-live">
        <div class="card sim-stage"><canvas class="sim-canvas" role="img" aria-label="${sim.title}"></canvas>
          <div class="sim-time"><input type="range" class="sim-seek" min="0" max="1000" step="1" value="0" aria-label="Перемотка"><span class="sim-clock"></span></div>
          <div class="sim-ctrl"><button class="btn sim-play"></button><button class="btn ghost sim-reset">${AGAIN}Сначала</button><button class="btn ghost sim-slow" aria-pressed="false">Медленно</button></div>
        </div>
        <div class="card sim-params">${sim.params.map((q) => q.options ? `
          <div class="sim-row"><span class="sim-lab">${q.label}</span><div class="seg sim-seg">${q.options.map((o, i) => `<button data-c="${q.id}" data-i="${i}">${o}</button>`).join("")}</div></div>` : `
          <div class="sim-row"><span class="sim-lab">${q.label}</span><b class="sim-val" data-v="${q.id}"></b>
            <div class="sim-slide"><button class="sim-step" data-s="${q.id}" data-d="-1" aria-label="${q.label}: меньше">−</button>
            <input type="range" min="${q.min}" max="${q.max}" step="${q.step}" value="${p[q.id]}" data-p="${q.id}" aria-label="${q.label}">
            <button class="sim-step" data-s="${q.id}" data-d="1" aria-label="${q.label}: больше">+</button></div></div>`).join("")}
        </div>
      </div>
      <div class="card sim-res"></div>
      ${opts.embedded ? "" : '<div class="card sim-task"></div>'}`;
    const $ = (s) => el.querySelector(s);
    const canvas = $("canvas"), ctx = canvas.getContext("2d"), task = $(".sim-task"), res = $(".sim-res");
    const playBtn = $(".sim-play"), slowBtn = $(".sim-slow"), seek = $(".sim-seek"), clock = $(".sim-clock"), timeRow = $(".sim-time");
    const inline = (t) => t.replace(/\$([^$]+)\$/g, (_, x) => tex(x));
    let model = null, dur = 0, running = true, slow = false, rate = 0, last = 0, raf = 0, stopped = false, dirty = true, tween = false, seekTo = null, resDirty = false, stepsTimer = 0, icon = "";
    ctx._cam = {}; ctx._f = 1; ctx._quiz = !!opts.quiz;

    const paint = (inp, f) => inp.style.setProperty("--f", (100 * Math.max(0, Math.min(1, f))).toFixed(2) + "%");
    function showVals() {
      for (const q of sim.params) {
        if (q.options) { el.querySelectorAll(`[data-c="${q.id}"]`).forEach((b) => b.classList.toggle("on", +b.dataset.i === Math.round(p[q.id]))); continue; }
        $(`[data-v="${q.id}"]`).textContent = `${fmt(p[q.id], 2)}${q.unit === "°" ? "" : " "}${q.unit}`;
        paint($(`[data-p="${q.id}"]`), (p[q.id] - q.min) / (q.max - q.min));
        $(`[data-s="${q.id}"][data-d="-1"]`).disabled = p[q.id] <= q.min + 1e-9; $(`[data-s="${q.id}"][data-d="1"]`).disabled = p[q.id] >= q.max - 1e-9;
      }
    }
    function showRows(r) {
      res.innerHTML = `<div class="sim-rows">${r.rows.map(([k, v]) => `<div class="sim-r">${k ? `<span class="sim-k">${tex(k)}</span>` : ""}<span>${inline(v)}</span></div>`).join("")}</div>
        <div class="muted sim-note">${r.note}</div>`;
    }
    function showSteps(r) {
      if (task) task.innerHTML = `<div class="h2">Разбор задачи</div>
        <div class="sim-cond">${inline(r.task)}</div>
        <ol class="sim-steps">${r.steps.map(([t, f]) => `<li><div>${inline(t)}</div>${f.map((x) => tex(x, true)).join("")}</li>`).join("")}</ol>`;
    }
    function buttons() {
      const want = model.still ? "play" : model.done ? "again" : running ? "pause" : "play";
      if (want === icon) return;
      icon = want;
      playBtn.innerHTML = want === "again" ? `${AGAIN}Ещё раз` : want === "pause" ? `${PAUSE}Пауза` : `${PLAY}Дальше`;
    }
    const measure = () => { dur = model.endless ? 0 : forward(sim.create({ ...shown }), 60, 0.004).t; timeRow.classList.toggle("endless", !!model.endless); };
    // «Дальше» и перемотка нужны, только когда есть что смотреть: уравновешенный рычаг стоит на месте
    const setStill = () => { const s = !!model.still; timeRow.classList.toggle("still", s); [playBtn, slowBtn, $(".sim-reset")].forEach((b) => (b.disabled = s)); };
    function showTime() {
      if (!model.endless) { const f = model.done ? 1 : dur ? Math.min(1, model.t / dur) : 0; seek.value = Math.round(f * 1000); paint(seek, f); }
      clock.textContent = model.noClock ? "" : model.endless ? `t = ${lv(model.t, 1)} с` : `${lv(model.t, 2)} с`;
    }
    function reset() { model = sim.create({ ...shown }); running = true; dirty = true; measure(); buttons(); }
    // величина изменилась: опыт не начинается заново — та же минута времени, но уже с новыми числами
    function retune() {
      const old = model, m = sim.create({ ...shown });
      if (old.still && !m.still) running = true;   // тело стояло, а теперь поехало — показываем с начала
      else if (!(m.carry && m.carry(old))) {
        if (old.done) m.endless ? forward(m, m.start || 0) : forward(m, 60);
        else forward(m, old.endless && !m.endless ? m.start || 0 : old.t);
      }
      model = m; measure(); dirty = true;
      if (old.done && !m.done) running = true;
    }
    function change(id, v) { p[id] = v; tween = true; resDirty = true; showVals(); }

    function size() {
      const w = canvas.clientWidth || 320, h = Math.round((w * VH) / VW), dpr = Math.min(3, window.devicePixelRatio || 1);
      // размер меняем только когда он изменился: присваивание width каждый кадр сбрасывает холст и тормозит
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.style.height = h + "px"; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); dirty = true;
      }
      const k = canvas.width / VW; ctx.setTransform(k, 0, 0, k, 0, 0);
    }
    function frame(ts) {
      if (stopped || !canvas.isConnected) { stopped = true; return; }
      const real = last ? Math.min(0.05, Math.max(0, (ts - last) / 1000)) : 0; last = ts;
      ctx._f = 1 - Math.exp(-real / 0.09);
      if (tween) {
        const f = 1 - Math.exp(-real / 0.07); tween = false;
        for (const q of sim.params) {
          const d = p[q.id] - shown[q.id];
          if (q.options || Math.abs(d) < (q.max - q.min) * 5e-4) shown[q.id] = p[q.id]; else { shown[q.id] += d * f; tween = true; }
        }
        retune();
      }
      if (resDirty) {   // цифры ответа — сразу, а длинный разбор с формулами — когда ползунок остановился
        resDirty = false; const r = sim.results(p); showRows(r); clearTimeout(stepsTimer); stepsTimer = setTimeout(() => { if (!stopped) showSteps(sim.results(p)); }, 160);
      }
      if (seekTo !== null) { model = forward(sim.create({ ...shown }), seekTo * dur); if (seekTo >= 1) forward(model, 60); seekTo = null; running = false; rate = 0; dirty = true; measure(); }
      const goal = running && !model.done ? (slow ? 0.25 : 1) : 0;   // пауза и «Медленно» — без рывка
      rate += (goal - rate) * (1 - Math.exp(-real / 0.06)); if (Math.abs(goal - rate) < 0.01) rate = goal;
      if (rate > 0 && !model.done) {
        const dt = real * rate, n = Math.max(1, Math.ceil(dt / 0.001));
        for (let i = 0; i < n && !model.done; i++) model.step(dt / n);
        if (model.done) { running = false; rate = 0; }
        dirty = true;
      }
      size(); buttons(); setStill();
      if (dirty) { dirty = false; ctx._moving = false; ctx._was = ctx._now; ctx._now = []; ctx.clearRect(0, 0, VW + 2, VH + 2); model.draw(ctx); showTime(); if (ctx._moving) dirty = true; }
      raf = requestAnimationFrame(frame);
    }
    el.querySelectorAll("[data-p]").forEach((inp) => inp.addEventListener("input", () => change(inp.dataset.p, parseFloat(inp.value))));
    el.querySelectorAll("[data-s]").forEach((b) => (b.onclick = () => {
      const q = sim.params.find((x) => x.id === b.dataset.s), i = (p[q.id] - q.min) / q.step, up = +b.dataset.d > 0;
      const v = q.min + (up ? Math.floor(i + 1e-6) + 1 : Math.ceil(i - 1e-6) - 1) * q.step;
      const n = +Math.max(q.min, Math.min(q.max, v)).toFixed(6);
      $(`[data-p="${q.id}"]`).value = n; change(q.id, n);
    }));
    el.querySelectorAll("[data-c]").forEach((b) => (b.onclick = () => change(b.dataset.c, +b.dataset.i)));
    seek.addEventListener("input", () => { seekTo = seek.value / 1000; paint(seek, seekTo); });
    playBtn.onclick = () => { if (model.done) reset(); else { running = !running; buttons(); } };
    $(".sim-reset").onclick = reset;
    slowBtn.onclick = () => { slow = !slow; slowBtn.classList.toggle("on", slow); slowBtn.setAttribute("aria-pressed", slow); };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { widths.clear(); dirty = true; });
    const r0 = sim.results(p); showVals(); showRows(r0); showSteps(r0); reset();
    if (opts.quiz) running = false;
    raf = requestAnimationFrame(frame);
    const stop = () => { stopped = true; cancelAnimationFrame(raf); clearTimeout(stepsTimer); };
    stop.model = () => model;   // для автопроверки и демо
    stop.run = reset;
    stop.set = (id, v) => { const inp = $(`[data-p="${id}"]`); inp.value = v; change(id, v); };
    stop.reveal = () => { ctx._quiz = false; dirty = true; };
    return stop;
  }

  window.PhysSims = { list: SIMS.map(({ key, title, sub }) => ({ key, title, sub, icon: ICONS[key] || "" })), mount, _sims: SIMS, _forward: forward, _size: [VW, VH] };
})();
