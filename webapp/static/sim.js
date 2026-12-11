/* Симуляции по механике (Premium).
   window.PhysSims.list — список сюжетов, window.PhysSims.mount(key, el) — рисует симуляцию в el,
   возвращает функцию остановки. Всё считается в браузере, g = 10 м/с² как в задачах ЕГЭ. */
(function () {
  "use strict";
  const G = 10;
  const C = { ink: "#1e293b", muted: "#8a94a6", line: "#e5e9f2", blue: "#3b6cf6", blueSoft: "#e0e9ff",
    violet: "#7c3aed", violetSoft: "#ede4ff", red: "#dc2626", green: "#16a34a", wood: "#d6a35c", woodDark: "#9a6a2c" };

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

  function tex(s, display) {
    if (window.katex) {
      try { return window.katex.renderToString(s, { displayMode: !!display, throwOnError: false }); } catch (e) { /* ниже */ }
    }
    return display ? `$$${s}$$` : `$${s}$`;
  }

  // ---------- общие кусочки рисования ----------
  function arrow(ctx, x1, y1, x2, y2, color, w) {
    const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1);
    if (L < 2) return;
    const hl = Math.min(10, L * 0.45);
    ctx.strokeStyle = ctx.fillStyle = color; ctx.lineWidth = w || 2.5; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - hl * 0.6 * Math.cos(a), y2 - hl * 0.6 * Math.sin(a)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - hl * Math.cos(a - 0.4), y2 - hl * Math.sin(a - 0.4));
    ctx.lineTo(x2 - hl * Math.cos(a + 0.4), y2 - hl * Math.sin(a + 0.4)); ctx.closePath(); ctx.fill();
  }
  function label(ctx, text, x, y, color, align) {
    ctx.fillStyle = color || C.ink; ctx.font = "700 13px Nunito, system-ui, sans-serif";
    ctx.textAlign = align || "left"; ctx.textBaseline = "middle"; ctx.fillText(text, x, y);
  }
  function ground(ctx, y, x1, x2) {
    ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2, y); ctx.stroke();
    ctx.lineWidth = 1.2; ctx.strokeStyle = C.muted;
    for (let x = x1 + 4; x < x2; x += 10) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 7, y + 7); ctx.stroke(); }
  }
  function ceiling(ctx, x, y, w) {
    ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.lineTo(x + w / 2, y); ctx.stroke();
    ctx.lineWidth = 1.2; ctx.strokeStyle = C.muted;
    for (let xx = x - w / 2 + 6; xx <= x + w / 2; xx += 10) { ctx.beginPath(); ctx.moveTo(xx, y); ctx.lineTo(xx - 7, y - 7); ctx.stroke(); }
  }
  function block(ctx, cx, cy, w, h, ang) {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang || 0);
    ctx.fillStyle = C.wood; ctx.strokeStyle = C.woodDark; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.rect(-w / 2, -h / 2, w, h); ctx.fill(); ctx.stroke(); ctx.restore();
  }
  function ball(ctx, x, y, r, color) {
    ctx.fillStyle = color || C.blue; ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,.45)"; ctx.beginPath(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.3, 0, 2 * Math.PI); ctx.fill();
  }
  function trail(ctx, pts, color) {
    if (pts.length < 2) return;
    ctx.strokeStyle = color || C.violet; ctx.lineWidth = 2; ctx.setLineDash([4, 5]);
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const p of pts) ctx.lineTo(p[0], p[1]); ctx.stroke(); ctx.setLineDash([]);
  }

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
        ["Закон сохранения энергии от вершины до точки отрыва:", ["\\dfrac{m v_0^2}{2} + m g R = \\dfrac{m v^2}{2} + m g R\\cos\\alpha"]],
        ["Подставляем $v^2$ из первого шага:", ["v_0^2 + 2 g R = 3 g R\\cos\\alpha", `\\cos\\alpha = \\dfrac{v_0^2 + 2 g R}{3 g R} = ${tx(s.cos, 3)}`, `h = R\\cos\\alpha = ${tx(s.h, 2)}\\ \\text{м}`]],
        ["Скорость в момент отрыва направлена по касательной — под углом α к горизонту вниз:", [`v = \\sqrt{g R\\cos\\alpha} = ${tx(s.v, 2)}\\ \\text{м/с}`, `v_x = v\\cos\\alpha = ${tx(s.v * s.cos, 2)}\\ \\text{м/с}`, `v_y = v\\sin\\alpha = ${tx(s.v * Math.sin(s.th), 2)}\\ \\text{м/с}`]],
        ["Время полёта — из уравнения движения по вертикали:", ["h = v_y t + \\dfrac{g t^2}{2}", `t = ${tx(s.t, 2)}\\ \\text{с}`]],
        ["Место падения, считая от центра полусферы:", [`s = R\\sin\\alpha + v_x t = ${tx(s.land, 2)}\\ \\text{м}`]],
      ];
      return { rows, task, steps, note: "Высота отрыва без толчка всегда 2R/3 — от радиуса зависит только масштаб. Чем больше v₀, тем раньше тело отрывается." };
    },
    create(p) {
      const s = this.solve(p), R = p.R;
      const st = { th: s.instant ? 0 : 0.03, w: p.v0 / R, onSurf: !s.instant, x: 0, y: R, vx: p.v0, vy: 0, done: false, path: [], detach: null, t: 0 };
      if (!st.onSurf) st.detach = [0, R];
      return {
        duration: 0,
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.onSurf) {
            // по поверхности: θ'' = (g/R) sinθ
            st.w += (G / R) * Math.sin(st.th) * dt; st.th += st.w * dt;
            if (st.w * st.w * R >= G * Math.cos(st.th)) {
              st.onSurf = false; const v = st.w * R;
              st.x = R * Math.sin(st.th); st.y = R * Math.cos(st.th);
              st.vx = v * Math.cos(st.th); st.vy = -v * Math.sin(st.th); st.detach = [st.x, st.y];
            } else { st.x = R * Math.sin(st.th); st.y = R * Math.cos(st.th); }
          } else {
            st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt;
            if (st.y <= 0) { st.y = 0; st.done = true; }
          }
          st.path.push([st.x, st.y]);
        },
        get done() { return st.done; },
        get pos() { return [st.x, st.y]; },
        draw(ctx, W, H) {
          const right = Math.max(s.land, R) + 0.4, left = R + 0.3, top = R + 0.5;
          const k = Math.min((W - 30) / (left + right), (H - 40) / top);
          const ox = 15 + left * k, oy = H - 22;
          const X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ground(ctx, oy, 6, W - 6);
          ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(ox, oy, R * k, Math.PI, 2 * Math.PI); ctx.closePath(); ctx.fill(); ctx.stroke();
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ox, Y(R + 0.3)); ctx.stroke();
          if (st.detach) {
            const [dx, dy] = st.detach;
            ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(X(dx), Y(dy)); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(X(dx), Y(dy)); ctx.lineTo(X(-R - 0.2), Y(dy)); ctx.stroke();
            ctx.setLineDash([]);
            label(ctx, `h = ${fmt(s.h, 2)} м`, X(-R - 0.15), Y(dy) - 10, C.violet);
            if (dx > 0.01) {
              const a = Math.atan2(dx, dy);
              ctx.strokeStyle = C.violet; ctx.lineWidth = 1.5; ctx.beginPath();
              ctx.arc(ox, oy, Math.min(34, R * k * 0.35), -Math.PI / 2, -Math.PI / 2 + a); ctx.stroke();
              label(ctx, "α", ox + 8, oy - Math.min(34, R * k * 0.35) - 10, C.violet);
            }
          }
          ctx.setLineDash([]);
          trail(ctx, st.path.map(([x, y]) => [X(x), Y(y)]));
          const px = X(st.x), py = Y(st.y), n = st.onSurf ? [Math.sin(st.th), -Math.cos(st.th)] : [0, 0];
          ball(ctx, px + n[0] * 8, py + n[1] * 8, 8, C.red);
          if (st.done) label(ctx, `s = ${fmt(s.land, 2)} м`, px, oy - 30, C.ink, "center");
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
      const s = this.solve(p), L = p.L;
      // пуля летит в замедленном виде 0,6 с, потом удар
      const st = { t: 0, phase: "bullet", a: 0, w: 0, x: 0, y: -L, vx: 0, vy: 0, done: false, path: [], maxA: 0 };
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.phase === "bullet") {
            if (st.t >= 0.6) { st.phase = "rope"; st.w = s.u / L; }
            return;
          }
          if (st.phase === "rope") {
            st.w += -(G / L) * Math.sin(st.a) * dt; st.a += st.w * dt;
            st.maxA = Math.max(st.maxA, Math.abs(st.a));
            st.x = L * Math.sin(st.a); st.y = -L * Math.cos(st.a);
            const tens = st.w * st.w * L + G * Math.cos(st.a);
            if (tens < (s.mode === "loop" ? -0.05 * G : 0)) { st.phase = "free"; st.vx = st.w * L * Math.cos(st.a); st.vy = st.w * L * Math.sin(st.a); }
            if (st.t > 0.6 + 12) st.done = true;
          } else if (st.phase === "free") {
            st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt;
            if (Math.hypot(st.x, st.y) >= L && st.vy < 0 && st.y < 0) { st.done = true; }
            if (st.y < -L * 1.05) st.done = true;
          }
          if (st.phase !== "bullet") st.path.push([st.x, st.y]);
        },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const reach = L + 0.25;
          const swing = s.mode === "swing";
          const k = swing ? Math.min((W - 40) / (2 * L + 0.6), (H - 70) / L) : Math.min((W - 40) / (2 * reach + 0.6), (H - 30) / (2 * reach));
          const ox = W / 2 + 0.3 * k, py0 = swing ? 22 : 18 + reach * k;
          const X = (x) => ox + x * k, Y = (y) => py0 - y * k;
          ceiling(ctx, ox, py0, 70);
          // пунктир — исходное положение нити и уровень подъёма
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.lineTo(X(0), Y(-L - 0.15)); ctx.stroke();
          if (s.mode === "swing" && st.phase !== "bullet") {
            const hy = Y(-L + s.h);
            ctx.beginPath(); ctx.moveTo(X(-0.25), Y(-L)); ctx.lineTo(X(L * 0.9), Y(-L)); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(X(-0.25), hy); ctx.lineTo(X(L * 0.9), hy); ctx.stroke();
            ctx.setLineDash([]);
            arrow(ctx, X(-0.2), Y(-L), X(-0.2), hy, C.violet, 1.6); label(ctx, "h", X(-0.2) - 12, (Y(-L) + hy) / 2, C.violet, "center");
          }
          ctx.setLineDash([]);
          trail(ctx, st.path.map(([x, y]) => [X(x), Y(y)]));
          const bw = Math.max(30, Math.min(56, 22 + p.M * 7)), bh = bw * 0.7;
          const bx = X(st.x), by = Y(st.y) + bh / 2;
          if (st.phase !== "free") { ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.lineTo(X(st.x), Y(st.y)); ctx.stroke(); }
          else { ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2; ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.quadraticCurveTo((X(0) + bx) / 2, (Y(0) + by) / 2 + 20, bx, by - bh / 2); ctx.stroke(); ctx.setLineDash([]); }
          block(ctx, bx, by, bw, bh, st.phase === "rope" ? st.a : 0);
          if (st.phase === "bullet") {
            const frac = st.t / 0.6, sx = 14 + (bx - bw / 2 - 14) * frac;
            ctx.fillStyle = C.ink; ctx.beginPath(); ctx.ellipse(sx, by, 7, 3, 0, 0, 2 * Math.PI); ctx.fill();
            arrow(ctx, sx + 10, by - 14, sx + 40, by - 14, C.red, 2); label(ctx, `v = ${fmt(p.v, 0)} м/с`, sx + 4, by - 28, C.red);
          } else if (st.t < 1.4) {
            arrow(ctx, bx + bw / 2 + 4, by, bx + bw / 2 + 40, by, C.blue, 2.4); label(ctx, `u = ${fmt(s.u, 2)} м/с`, bx + bw / 2 + 4, by - 16, C.blue);
          }
          if (s.mode === "swing" && st.maxA > 0.02) label(ctx, `α = ${fmt(deg(s.ang), 1)}°`, X(0) + 10, Y(0) + 22, C.violet);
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
        ["Наибольшая скорость — в нижней точке. Закон сохранения энергии, груз опускается на $h = l\\,(1 - \\cos\\alpha_0)$:", ["\\dfrac{m v_{\\max}^2}{2} = m g\\,l\\,(1 - \\cos\\alpha_0)", `v_{\\max} = \\sqrt{2 g l\\,(1 - \\cos\\alpha_0)} = ${tx(s.v, 2)}\\ \\text{м/с}`]],
        ["Наибольшее натяжение — тоже внизу. Второй закон Ньютона в проекции на вертикаль:", ["T_{\\text{н}} - m g = \\dfrac{m v_{\\max}^2}{l}", "T_{\\text{н}} = m g\\,(3 - 2\\cos\\alpha_0)", `T_{\\text{н}} = ${tx(s.Tmax, 2)}\\ \\text{Н}`]],
      ];
      return { rows, task, steps, note: "Формула периода верна для малых углов. Поставь угол побольше — реальный период заметно длиннее. Масса на период не влияет." };
    },
    create(p) {
      const L = p.L, st = { a: rad(p.a0), w: 0, t: 0, path: [] };
      return {
        step(dt) { st.t += dt; st.w += -(G / L) * Math.sin(st.a) * dt; st.a += st.w * dt; },
        get done() { return false; },
        draw(ctx, W, H) {
          const k = Math.min((H - 50) / L, (W / 2 - 30) / (L * Math.sin(rad(Math.max(p.a0, 20))) + 0.1));
          const ox = W / 2, oy = 20, X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ceiling(ctx, ox, oy, 70);
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ox, Y(-L - 0.1)); ctx.stroke();
          ctx.beginPath(); ctx.arc(ox, oy, L * k, Math.PI / 2 - rad(p.a0), Math.PI / 2 + rad(p.a0)); ctx.stroke(); ctx.setLineDash([]);
          const x = L * Math.sin(st.a), y = -L * Math.cos(st.a);
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(X(x), Y(y)); ctx.stroke();
          const r = 8 + p.m * 5;
          // скорость — по касательной
          const v = st.w * L, sc = 14;
          arrow(ctx, X(x), Y(y), X(x) + v * sc * Math.cos(st.a), Y(y) + v * sc * Math.sin(st.a), C.blue, 2.4);
          ball(ctx, X(x), Y(y), r, C.red);
          label(ctx, `t = ${fmt(st.t, 1)} с`, 12, H - 14, C.muted);
          label(ctx, `v = ${fmt(Math.abs(v), 2)} м/с`, W - 12, H - 14, C.blue, "right");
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
        ["Наибольшие сила и ускорение — в крайних точках, где растяжение равно A:", [`F_{\\max} = k A = ${tx(p.k * A, 2)}\\ \\text{Н}`, `a_{\\max} = \\dfrac{F_{\\max}}{m} = A\\,\\omega^2 = ${tx(s.a, 2)}\\ \\text{м/с}^2`]],
        ["Полная энергия — энергия пружины в крайней точке (или кинетическая при x = 0):", [`E = \\dfrac{k A^2}{2} = \\dfrac{m v_{\\max}^2}{2} = ${tx(s.E, 3)}\\ \\text{Дж}`]],
      ];
      return { rows, task, steps, note: "Период не зависит от амплитуды. Увеличь массу в 4 раза — период вырастет в 2 раза." };
    },
    create(p) {
      const A = p.A / 100, s = this.solve(p), st = { x: A, v: 0, t: 0, hist: [] };
      return {
        step(dt) { st.t += dt; st.v += -(p.k / p.m) * st.x * dt; st.x += st.v * dt; st.hist.push([st.t, st.x]); if (st.hist.length > 4000) st.hist.shift(); },
        get done() { return false; },
        draw(ctx, W, H) {
          const top = H * 0.45, wallX = 16, eqX = W * 0.5, k = (W * 0.3) / 0.2;
          const mx = eqX + st.x * k, bw = 30 + p.m * 8, by = top - 4;
          ground(ctx, top + 14, 6, W - 6);
          ctx.strokeStyle = C.ink; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(wallX, top + 14); ctx.lineTo(wallX, top - 44); ctx.stroke();
          // пружина зигзагом
          const n = 14, x1 = wallX, x2 = mx - bw / 2, amp = 8;
          ctx.strokeStyle = C.blue; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x1, by);
          for (let i = 1; i < n; i++) ctx.lineTo(x1 + ((x2 - x1) * i) / n, by + (i % 2 ? -amp : amp));
          ctx.lineTo(x2, by); ctx.stroke();
          block(ctx, mx, by, bw, 34);
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          for (const xx of [eqX - A * k, eqX, eqX + A * k]) { ctx.beginPath(); ctx.moveTo(xx, top - 40); ctx.lineTo(xx, top + 14); ctx.stroke(); }
          ctx.setLineDash([]);
          label(ctx, "0", eqX, top - 48, C.muted, "center"); label(ctx, "−A", eqX - A * k, top - 48, C.muted, "center"); label(ctx, "A", eqX + A * k, top - 48, C.muted, "center");
          arrow(ctx, mx, by - 26, mx + st.v * 60, by - 26, C.red, 2.2);
          // график x(t) за последние 2 периода
          const gy = H * 0.78, gh = H * 0.17, span = 2 * s.T, t0 = Math.max(0, st.t - span);
          ctx.strokeStyle = C.line; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(14, gy); ctx.lineTo(W - 10, gy); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(14, gy - gh); ctx.lineTo(14, gy + gh); ctx.stroke();
          label(ctx, "x", 22, gy - gh + 2, C.muted); label(ctx, "t", W - 16, gy - 10, C.muted);
          ctx.strokeStyle = C.violet; ctx.lineWidth = 2; ctx.beginPath();
          let first = true;
          for (const [t, x] of st.hist) {
            if (t < t0) continue;
            const px = 14 + ((t - t0) / span) * (W - 30), py = gy - (x / A) * gh;
            if (first) { ctx.moveTo(px, py); first = false; } else ctx.lineTo(px, py);
          }
          ctx.stroke();
        },
      };
    },
  };

  const SIMS = [hemisphere, ballistic, pendulum, spring];

  // opts.params — числа из условия задачи (ползунок встанет на ближайшее деление, а считаем по точным);
  // opts.embedded — симуляция под решением задачи из банка: свой разбор не показываем, решение уже есть выше.
  function mount(key, el, opts) {
    opts = opts || {};
    const sim = SIMS.find((s) => s.key === key);
    if (!sim) { el.innerHTML = '<div class="empty">Симуляция не найдена</div>'; return () => {}; }
    const p = {};
    sim.params.forEach((q) => {
      const v = opts.params && opts.params[q.id];
      p[q.id] = typeof v === "number" && isFinite(v) ? Math.min(q.max, Math.max(q.min, v)) : q.value;
    });
    el.innerHTML = `
      <div class="card sim-stage"><canvas class="sim-canvas"></canvas>
        <div class="sim-ctrl"><button class="btn sim-play">⏸ Пауза</button><button class="btn ghost sim-reset">↺ Сначала</button><button class="btn ghost sim-slow">Медленно</button></div>
      </div>
      <div class="card sim-params">${sim.params.map((q) => `
        <label class="sim-row"><span class="sim-lab">${q.label}</span><b class="sim-val" data-v="${q.id}"></b>
        <input type="range" min="${q.min}" max="${q.max}" step="${q.step}" value="${p[q.id]}" data-p="${q.id}"></label>`).join("")}
      </div>
      <div class="card sim-res"></div>
      ${opts.embedded ? "" : '<div class="card sim-task"></div>'}`;
    const canvas = el.querySelector("canvas"), ctx = canvas.getContext("2d");
    const task = el.querySelector(".sim-task");
    const inline = (t) => t.replace(/\$([^$]+)\$/g, (_, x) => tex(x));
    const res = el.querySelector(".sim-res"), playBtn = el.querySelector(".sim-play"), slowBtn = el.querySelector(".sim-slow");
    let model = null, running = true, slow = false, last = 0, raf = 0, stopped = false;

    function showVals() {
      for (const q of sim.params) el.querySelector(`[data-v="${q.id}"]`).textContent = `${fmt(p[q.id], 2)}${q.unit === "°" ? "" : " "}${q.unit}`;
    }
    function showResults() {
      const r = sim.results(p);
      res.innerHTML = `<div class="sim-rows">${r.rows.map(([k, v]) => `<div class="sim-r">${k ? `<span class="sim-k">${tex(k)}</span>` : ""}<span>${inline(v)}</span></div>`).join("")}</div>
        <div class="muted sim-note">${r.note}</div>`;
      if (task) task.innerHTML = `<div class="h2">Разбор задачи</div>
        <div class="sim-cond">${inline(r.task)}</div>
        <ol class="sim-steps">${r.steps.map(([t, f]) => `<li><div>${inline(t)}</div>${f.map((x) => tex(x, true)).join("")}</li>`).join("")}</ol>`;
    }
    function reset() { model = sim.create({ ...p }); running = true; playBtn.textContent = "⏸ Пауза"; }
    function size() {
      const w = canvas.clientWidth || 320, h = Math.round(w * 0.72), dpr = window.devicePixelRatio || 1;
      // размер меняем только когда он изменился: присваивание width каждый кадр сбрасывает холст и тормозит
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.style.height = h + "px"; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      return [w, h];
    }
    function frame(ts) {
      if (stopped || !canvas.isConnected) { stopped = true; return; }
      const dtReal = last ? Math.min(0.05, (ts - last) / 1000) : 0; last = ts;
      if (running && model) {
        const dt = dtReal * (slow ? 0.25 : 1), n = Math.max(1, Math.ceil(dt / 0.001));
        for (let i = 0; i < n && !model.done; i++) model.step(dt / n);
        if (model.done) { running = false; playBtn.textContent = "▶ Ещё раз"; }
      }
      const [w, h] = size();
      ctx.clearRect(0, 0, w, h);
      model.draw(ctx, w, h);
      raf = requestAnimationFrame(frame);
    }
    el.querySelectorAll("input[type=range]").forEach((inp) => {
      inp.addEventListener("input", () => { p[inp.dataset.p] = parseFloat(inp.value); showVals(); showResults(); reset(); });
    });
    playBtn.onclick = () => {
      if (model.done) { reset(); return; }
      running = !running; playBtn.textContent = running ? "⏸ Пауза" : "▶ Дальше";
    };
    el.querySelector(".sim-reset").onclick = reset;
    slowBtn.onclick = () => { slow = !slow; slowBtn.classList.toggle("on", slow); };
    showVals(); showResults(); reset();
    raf = requestAnimationFrame(frame);
    return () => { stopped = true; cancelAnimationFrame(raf); };
  }

  window.PhysSims = { list: SIMS.map(({ key, title, sub }) => ({ key, title, sub })), mount, _sims: SIMS };
})();
