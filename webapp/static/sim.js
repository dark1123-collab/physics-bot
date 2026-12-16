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
        ["Наибольшая скорость — в нижней точке. Закон сохранения энергии, груз опускается на $h = l\\,(1 - \\cos\\alpha_0)$:", ["\\dfrac{m v_{\\max}^2}{2} = m g\\,l\\,(1 - \\cos\\alpha_0)", "v_{\\max} = \\sqrt{2 g l\\,(1 - \\cos\\alpha_0)}", `v_{\\max} = ${tx(s.v, 2)}\\ \\text{м/с}`]],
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
        ["Наибольшие сила и ускорение — в крайних точках, где растяжение равно A:", [`F_{\\max} = k A = ${tx(p.k * A, 2)}\\ \\text{Н}`, "a_{\\max} = \\dfrac{F_{\\max}}{m} = A\\,\\omega^2", `a_{\\max} = ${tx(s.a, 2)}\\ \\text{м/с}^2`]],
        ["Полная энергия — энергия пружины в крайней точке (или кинетическая при x = 0):", ["E = \\dfrac{k A^2}{2} = \\dfrac{m v_{\\max}^2}{2}", `E = ${tx(s.E, 3)}\\ \\text{Дж}`]],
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
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (!s.slides) { if (st.t > 1) st.done = true; return; }
          st.v += s.acc * dt; st.x += st.v * dt;
          if (st.x >= p.L) { st.x = p.L; st.done = true; }
        },
        get done() { return st.done; },
        get pos() { return st.x; },
        draw(ctx, W, H) {
          const wx = p.L * s.cos, wy = p.L * s.sin;
          const k = Math.min((W - 110) / wx, (H - 80) / Math.max(wy, 0.3));
          const ox = 70 + Math.max(0, (W - 110 - wx * k) / 2), oy = H - 26;
          const X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ground(ctx, oy, 6, W - 6);
          ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.lineTo(X(0), Y(wy)); ctx.lineTo(X(wx), Y(0)); ctx.closePath(); ctx.fill(); ctx.stroke();
          ctx.strokeStyle = C.violet; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(X(wx), Y(0), 30, Math.PI, Math.PI + s.al); ctx.stroke();
          label(ctx, `${fmt(p.a, 0)}°`, X(wx) - 44, Y(0) - 10, C.violet, "center");
          // брусок: точка на поверхности + сдвиг по нормали
          const bw = 36, bh = 24, px = X(st.x * s.cos), py = Y(wy - st.x * s.sin);
          const cx = px + s.sin * bh / 2, cy = py - s.cos * bh / 2;
          block(ctx, cx, cy, bw, bh, s.al);
          const F = 46 / (p.m * G);  // пикселей на ньютон: mg — 46 px
          arrow(ctx, cx, cy, cx, cy + p.m * G * F, C.red, 2.4); label(ctx, "mg", cx + 6, cy + p.m * G * F + 6, C.red);
          arrow(ctx, cx, cy, cx + s.sin * s.N * F, cy - s.cos * s.N * F, C.blue, 2.4); label(ctx, "N", cx + s.sin * s.N * F + 8, cy - s.cos * s.N * F - 4, C.blue);
          if (s.Ffr > 1e-6) { arrow(ctx, cx, cy, cx - s.cos * s.Ffr * F, cy - s.sin * s.Ffr * F, C.green, 2.4); label(ctx, "Fтр", cx - s.cos * s.Ffr * F - 30, cy - s.sin * s.Ffr * F - 4, C.green); }
          label(ctx, s.slides ? `v = ${fmt(st.v, 2)} м/с` : "покоится", W - 12, 16, s.slides ? C.blue : C.muted, "right");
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
      const s = this.solve(p), st = { x: 0, y: p.h0, vx: s.vx, vy: s.vy, t: 0, done: false, path: [[0, p.h0]] };
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt; st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt;
          if (st.y <= 0 && st.t > 1e-6) {
            // точка падения — линейно между шагами, чтобы не уйти под землю
            const back = st.y / (st.vy || -1); st.x -= st.vx * back; st.y = 0; st.done = true;
          }
          st.path.push([st.x, st.y]);
        },
        get done() { return st.done; },
        get pos() { return [st.x, st.y]; },
        draw(ctx, W, H) {
          const wx = Math.max(s.L, 1) * 1.08, wy = Math.max(s.Hmax, 1) * 1.15;
          const k = Math.min((W - 50) / wx, (H - 50) / wy);
          const ox = 28, oy = H - 24, X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ground(ctx, oy, 6, W - 6);
          if (p.h0 > 0) { ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2; ctx.beginPath(); ctx.rect(X(0) - 14, Y(p.h0), 14, p.h0 * k); ctx.fill(); ctx.stroke(); }
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(X(0), Y(s.Hmax)); ctx.lineTo(X(s.vx * s.tUp), Y(s.Hmax)); ctx.stroke(); ctx.setLineDash([]);
          label(ctx, `H = ${fmt(s.Hmax, 2)} м`, X(0) + 4, Y(s.Hmax) - 10, C.violet);
          trail(ctx, st.path.map(([x, y]) => [X(x), Y(y)]));
          const vk = 2.2;
          if (!st.done) arrow(ctx, X(st.x), Y(st.y), X(st.x) + st.vx * vk, Y(st.y) - st.vy * vk, C.blue, 2.2);
          ball(ctx, X(st.x), Y(st.y), 7, C.red);
          if (st.done) label(ctx, `L = ${fmt(s.L, 2)} м`, X(st.x), oy - 18, C.ink, "center");
          label(ctx, `t = ${fmt(st.t, 2)} с`, W - 12, 16, C.muted, "right");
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
      function at(sp) {
        if (sp <= s1) { const d = sp / Math.SQRT2; return [-H + d, H - d]; }
        if (sp <= s2) return [sp - s1, 0];
        if (sp <= s3) { const f = (sp - s2) / R; return [xc + R * Math.sin(f), R - R * Math.cos(f)]; }
        return [xc + (sp - s3), 0];
      }
      const st = { sp: 0, dir: 1, free: false, x: -H, y: H, vx: 0, vy: 0, t: 0, done: false, path: [] };
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.t > 10) { st.done = true; return; }
          if (!st.free) {
            const [, y] = at(st.sp), v2 = 2 * G * (H - y);
            let v = Math.sqrt(Math.max(v2, 0));
            if (v2 <= 1e-4 && st.t - (st.flip || 0) > 0.1) { st.dir = -st.dir; st.flip = st.t; }  // остановился — едет обратно
            if (st.sp > s2 && st.sp < s3) {
              const f = (st.sp - s2) / R;
              if (v * v / R + G * Math.cos(f) < (s.pass ? -0.05 * G : 0)) {  // сила реакции стала бы отрицательной — отрыв
                st.free = true; const [x0, y0] = at(st.sp);
                st.x = x0; st.y = y0; st.vx = v * Math.cos(f) * st.dir; st.vy = v * Math.sin(f) * st.dir;
                return;
              }
            }
            st.sp += st.dir * Math.max(v, 0.05) * dt;
            if (st.sp < 0) { st.sp = 0; st.dir = 1; }
            const [x, y2] = at(st.sp); st.x = x; st.y = y2;
            if (st.sp > s3 + 1.5) st.done = true;
          } else {
            st.vy -= G * dt; st.x += st.vx * dt; st.y += st.vy * dt;
            if (st.y <= 0 || Math.hypot(st.x - xc, st.y - R) >= R + 1e-3 && st.y < R) { st.y = Math.max(st.y, 0); st.done = true; }
          }
          st.path.push([st.x, st.y]);
          if (st.path.length > 3000) st.path.shift();
        },
        get done() { return st.done; },
        get state() { return st; },
        draw(ctx, W, H2) {
          const left = H + 0.2, right = xc + R + 1.7, top = Math.max(H, 2 * R) + 0.3;
          const k = Math.min((W - 20) / (left + right), (H2 - 40) / top);
          const ox = 10 + left * k, oy = H2 - 24, X = (x) => ox + x * k, Y = (y) => oy - y * k;
          ground(ctx, oy + 6, 6, W - 6);
          ctx.strokeStyle = C.blue; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(X(-H), Y(H)); ctx.lineTo(X(0), Y(0)); ctx.lineTo(X(xc + R + 1.6), Y(0)); ctx.stroke();
          ctx.beginPath(); ctx.arc(X(xc), Y(R), R * k, 0, 2 * Math.PI); ctx.stroke();
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(X(-H), Y(H)); ctx.lineTo(X(xc + R + 0.4), Y(H)); ctx.stroke(); ctx.setLineDash([]);
          label(ctx, `H = ${fmt(H, 2)} м`, X(-H) + 6, Y(H) - 10, C.violet);
          if (s.mode !== "pass") { ctx.setLineDash([2, 3]); ctx.strokeStyle = C.red; ctx.beginPath(); ctx.moveTo(X(xc - R - 0.2), Y(s.Hmin)); ctx.lineTo(X(xc + R + 0.2), Y(s.Hmin)); ctx.stroke(); ctx.setLineDash([]); label(ctx, "нужно 2,5R", X(xc + R + 0.25), Y(s.Hmin), C.red); }
          trail(ctx, st.path.map(([x, y]) => [X(x), Y(y)]), C.violet);
          // шарик — внутри петли, по нормали от трассы
          let bx = X(st.x), by = Y(st.y);
          if (!st.free && st.sp > s2 && st.sp < s3) { const f = (st.sp - s2) / R; bx -= Math.sin(f) * 8; by -= Math.cos(f) * 8; }
          else if (!st.free) by -= 8;
          ball(ctx, bx, by, 8, C.red);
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
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (!s.moves) { if (st.t > 1) st.done = true; return; }
          st.v += s.a * dt; st.x += st.v * dt;
          if (st.x >= p.h) { st.x = p.h; st.done = true; }
        },
        get done() { return st.done; },
        get pos() { return st.x; },
        draw(ctx, W, H) {
          // стол с блоком на краю; нить от середины бруска идёт к верху блока строго горизонтально,
          // с другой стороны блока — вертикально к грузу
          const edge = W * 0.62, tableY = 60, th = 10, r = 11;
          const bw = 30 + p.M * 7, bh = 18 + p.M * 3, mw = 18 + p.m * 6, mh = 18 + p.m * 8;
          const yS = tableY - bh / 2;                  // высота нити = середина бруска
          const cx = edge + r + 4, cy = yS + r;        // ось блока: верх блока на уровне нити
          const top0 = cy + 16;                        // верх груза в начале
          const k = Math.max(10, Math.min((H - top0 - mh - 24) / p.h, (edge - 24 - bw - 10) / p.h));
          const floorY = top0 + mh + p.h * k;
          // стол: столешница и две ножки
          ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.rect(12, tableY, edge - 12, th); ctx.fill(); ctx.stroke();
          for (const lx of [22, edge - 10]) { ctx.beginPath(); ctx.moveTo(lx, tableY + th); ctx.lineTo(lx, floorY); ctx.stroke(); }
          ground(ctx, floorY, 6, W - 6);
          // кронштейн и блок
          ctx.strokeStyle = C.ink; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(edge, tableY + th / 2); ctx.lineTo(cx, cy); ctx.stroke();
          ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
          ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 2.2, 0, 2 * Math.PI); ctx.fill();
          // брусок: в конце правый край останавливается перед краем стола
          const bx = edge - 10 - bw / 2 - (p.h - st.x) * k, by = tableY - bh / 2;
          const gx = cx + r, gTop = top0 + st.x * k;
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.4;
          ctx.beginPath(); ctx.moveTo(bx + bw / 2, yS); ctx.lineTo(cx, yS);
          ctx.arc(cx, cy, r, -Math.PI / 2, 0); ctx.lineTo(gx, gTop); ctx.stroke();
          block(ctx, bx, by, bw, bh); label(ctx, "M", bx, by, C.ink, "center");
          ctx.fillStyle = C.violetSoft; ctx.strokeStyle = C.violet; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.rect(gx - mw / 2, gTop, mw, mh); ctx.fill(); ctx.stroke();
          label(ctx, "m", gx, gTop + mh / 2, C.violet, "center");
          // высота h: от низа груза в начале до пола
          const hx = gx + mw / 2 + 16, y0 = top0 + mh;
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(gx + mw / 2 + 4, y0); ctx.lineTo(hx + 10, y0); ctx.stroke(); ctx.setLineDash([]);
          arrow(ctx, hx, y0, hx, floorY, C.violet, 1.6);
          label(ctx, `h = ${fmt(p.h, 2)} м`, hx + 6, (y0 + floorY) / 2, C.violet);
          label(ctx, s.moves ? `v = ${fmt(st.v, 2)} м/с` : "покоятся", 12, 20, s.moves ? C.blue : C.muted);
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
      const s = this.solve(p), st = { d: null, t: 0, done: false, slack: false };
      // d — глубина нижней грани под поверхностью в долях стороны куба
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (st.d === null) return;                                    // первый кадр ещё не нарисован
          const target = s.floats ? s.frac : 1.3;
          st.d = Math.min(target, st.d + 0.45 * dt);
          if (s.floats && st.d >= s.frac) st.slack = true;
          if (st.d >= target && st.t > 0.5) { st.t2 = (st.t2 || 0) + dt; if (st.t2 > 0.8) st.done = true; }
        },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const a = Math.min(64, 28 + Math.cbrt(p.V) * 3.6);            // сторона куба в пикселях
          const surf = H * 0.56, cx = W * 0.5;
          st.d0 = Math.min(-0.15, 1 - (surf - 68) / a);                 // старт: верх куба под динамометром
          if (st.d === null) st.d = st.d0;
          const d = st.d, sub = Math.max(0, Math.min(1, d));
          const FA = p.rl * G * s.V * sub, T = st.slack ? 0 : Math.max(0, s.Fg - FA);
          // сосуд и жидкость
          const vx1 = cx - 1.4 * a - 20, vx2 = cx + 1.4 * a + 20, bottom = H - 14;
          ctx.fillStyle = "rgba(59,108,246,.16)"; ctx.fillRect(vx1, surf, vx2 - vx1, bottom - surf);
          ctx.strokeStyle = C.blue; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(vx1, surf - 40); ctx.lineTo(vx1, bottom); ctx.lineTo(vx2, bottom); ctx.lineTo(vx2, surf - 40); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(vx1, surf); ctx.lineTo(vx2, surf); ctx.stroke();
          // куб
          const top = surf + (d - 1) * a;
          // динамометр: короткий, под потолком, чтобы тело над водой его не закрывало
          const dy = 14, dh = 44, dx = cx;
          ceiling(ctx, dx, dy - 6, 60);
          ctx.fillStyle = "#f8fafc"; ctx.strokeStyle = C.ink; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.rect(dx - 13, dy - 6, 26, dh); ctx.fill(); ctx.stroke();
          const ext = Math.min(dh - 10, 4 + (T / Math.max(s.Fg, 1e-9)) * (dh - 14));
          ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2; ctx.beginPath();
          for (let i = 0; i <= 8; i++) ctx.lineTo(dx + (i % 2 ? 6 : -6), dy + (i * ext) / 8);
          ctx.stroke();
          ctx.fillStyle = C.red; ctx.fillRect(dx - 9, dy + ext, 18, 3);
          // нить
          ctx.strokeStyle = C.ink; ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(dx, dy + ext + 3);
          if (st.slack) { ctx.quadraticCurveTo(dx + 14, (dy + ext + top) / 2, dx, top); } else ctx.lineTo(dx, top);
          ctx.stroke();
          ctx.fillStyle = p.rb < p.rl ? C.wood : "#94a3b8"; ctx.strokeStyle = C.ink; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.rect(cx - a / 2, top, a, a); ctx.fill(); ctx.stroke();
          // силы
          const F = 50 / Math.max(s.Fg, s.FAfull);
          const c0 = top + a / 2;
          arrow(ctx, cx + a / 2 + 14, c0, cx + a / 2 + 14, c0 + s.Fg * F, C.red, 2.4); label(ctx, "mg", cx + a / 2 + 20, c0 + s.Fg * F, C.red);
          if (FA > 1e-6) { arrow(ctx, cx - a / 2 - 14, c0, cx - a / 2 - 14, c0 - FA * F, C.blue, 2.4); label(ctx, "Fа", cx - a / 2 - 20, c0 - FA * F, C.blue, "right"); }
          label(ctx, `динамометр: ${fmt(T, 2)} Н`, W - 10, 16, C.ink, "right");
          label(ctx, `Fа = ${fmt(FA, 2)} Н`, W - 10, 36, C.blue, "right");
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
      const s = this.solve(p), st = { phi: 0, t: 0, done: false, free: null, path: [] };
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (!st.free) {
            st.phi += s.w * dt;
            if (s.slips && st.t > 0.6) {  // сорвалось: дальше по касательной (вид сверху, трение не учитываем)
              st.free = { x: p.R * Math.cos(st.phi), y: p.R * Math.sin(st.phi), vx: -s.v * Math.sin(st.phi), vy: s.v * Math.cos(st.phi) };
            }
            if (!s.slips && st.t > Math.max(2 * s.T, 3)) st.done = true;
          } else {
            st.free.x += st.free.vx * dt; st.free.y += st.free.vy * dt;
            if (Math.hypot(st.free.x, st.free.y) > p.R * 3 || st.t > 6) st.done = true;
          }
        },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const cx = W / 2, cy = H / 2 + 6, rd = Math.min(W, H) * 0.36, k = rd / (p.R * 1.25);
          ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(cx, cy, rd, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
          const ang = st.free ? Math.atan2(st.free.y, st.free.x) : st.phi;
          // радиальные метки — видно, что диск вращается
          ctx.strokeStyle = "rgba(59,108,246,.35)"; ctx.lineWidth = 1.2;
          for (let i = 0; i < 6; i++) { const f = st.phi + (i * Math.PI) / 3; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + rd * Math.cos(f), cy - rd * Math.sin(f)); ctx.stroke(); }
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.beginPath(); ctx.arc(cx, cy, p.R * k, 0, 2 * Math.PI); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 3, 0, 2 * Math.PI); ctx.fill();
          let bx, by;
          if (st.free) { bx = cx + st.free.x * k; by = cy - st.free.y * k; }
          else { bx = cx + p.R * k * Math.cos(ang); by = cy - p.R * k * Math.sin(ang); }
          if (!st.free) {
            const vl = Math.min(60, 18 + s.v * 8), al = Math.min(50, 14 + s.a * 2);
            arrow(ctx, bx, by, bx - vl * Math.sin(ang), by - vl * Math.cos(ang), C.violet, 2.4); label(ctx, "v", bx - vl * Math.sin(ang) + 6, by - vl * Math.cos(ang), C.violet);
            arrow(ctx, bx, by, bx - al * Math.cos(ang), by + al * Math.sin(ang), C.red, 2.4); label(ctx, "a", bx - al * Math.cos(ang) + 6, by + al * Math.sin(ang) - 8, C.red);
          }
          block(ctx, bx, by, 18, 18, -ang);
          label(ctx, `v = ${fmt(s.v, 2)} м/с`, 12, 16, C.violet);
          label(ctx, `a = ${fmt(s.a, 2)} м/с²`, 12, 36, C.red);
          if (st.free) label(ctx, "сорвалось!", W - 12, 16, C.red, "right");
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
      { id: "e", label: "Удар: 0 — неупругий, 1 — упругий", unit: "", min: 0, max: 1, step: 1, value: 0 },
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
      const s = this.solve(p), st = { t: 0, done: false, hit: false };
      const w1 = 22 + p.m1 * 3, w2 = 22 + p.m2 * 3, tHit = 1.4;
      return {
        step(dt) { if (st.done) return; st.t += dt; if (st.t > tHit + 1.8) st.done = true; },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const y = H * 0.55, cx = W / 2, vmax = Math.max(Math.abs(p.v1), Math.abs(p.v2), Math.abs(s.u1), Math.abs(s.u2), 1);
          const k = (W * 0.38) / (vmax * tHit);     // пикселей на метр
          ground(ctx, y + 22, 6, W - 6);
          const t = st.t, before = !s.hit || t < tHit;
          const dt1 = t - tHit;
          // в момент удара тела соприкасаются в центре
          let x1 = cx - w1 / 2 + (before ? p.v1 * dt1 : s.u1 * dt1) * k;
          let x2 = cx + w2 / 2 + (before ? p.v2 * dt1 : s.u2 * dt1) * k;
          if (!s.hit) { x1 = W * 0.3 + p.v1 * t * k; x2 = W * 0.7 + p.v2 * t * k; }
          const sq = (x, w, col, soft) => { ctx.fillStyle = soft; ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.rect(x - w / 2, y + 20 - w, w, w); ctx.fill(); ctx.stroke(); };
          sq(x1, w1, C.blue, C.blueSoft); sq(x2, w2, C.violet, C.violetSoft);
          label(ctx, "m₁", x1, y + 20 - w1 / 2, C.blue, "center"); label(ctx, "m₂", x2, y + 20 - w2 / 2, C.violet, "center");
          const va = before ? [p.v1, p.v2] : [s.u1, s.u2], sc = 40 / vmax;
          if (Math.abs(va[0]) > 1e-6) arrow(ctx, x1, y - w1 - 2, x1 + va[0] * sc, y - w1 - 2, C.blue, 2.2);
          if (Math.abs(va[1]) > 1e-6) arrow(ctx, x2, y - w2 - 2, x2 + va[1] * sc, y - w2 - 2, C.violet, 2.2);
          label(ctx, before ? "до удара" : "после удара", 12, 16, C.ink);
          label(ctx, `v₁ = ${fmt(va[0], 2)} м/с,  v₂ = ${fmt(va[1], 2)} м/с`, 12, 36, C.muted);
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
      const s = this.solve(p), st = { t: 0, done: false };
      const tB = 1.2;
      return {
        step(dt) { if (st.done) return; st.t += dt; if (st.t > tB + 1.6) st.done = true; },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const y = H * 0.5, vmax = Math.max(Math.abs(p.v), Math.abs(p.u1), Math.abs(s.u2), 1), k = (W * 0.35) / (vmax * tB), cx = W * 0.5;
          ctx.setLineDash([3, 5]); ctx.strokeStyle = C.line; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(6, y); ctx.lineTo(W - 6, y); ctx.stroke(); ctx.setLineDash([]);
          const t = st.t - tB;
          if (t < 0) {
            const x = cx + p.v * t * k;
            ball(ctx, x, y, 11, C.ink); if (p.v > 0) arrow(ctx, x + 14, y, x + 14 + 40 * p.v / vmax, y, C.ink, 2.2);
            label(ctx, "до разрыва", 12, 16, C.ink);
          } else {
            if (t < 0.25) { ctx.fillStyle = "rgba(245,158,11,.5)"; ctx.beginPath(); ctx.arc(cx, y, 14 + t * 120, 0, 2 * Math.PI); ctx.fill(); }
            const x1 = cx + p.u1 * t * k, x2 = cx + s.u2 * t * k, r1 = 6 + 8 * p.k, r2 = 6 + 8 * (1 - p.k);
            ball(ctx, x1, y - 10, r1, C.blue); ball(ctx, x2, y + 10, r2, C.violet);
            if (Math.abs(p.u1) > 1e-6) arrow(ctx, x1, y - 10 - r1 - 6, x1 + 40 * p.u1 / vmax, y - 10 - r1 - 6, C.blue, 2.2);
            if (Math.abs(s.u2) > 1e-6) arrow(ctx, x2, y + 10 + r2 + 6, x2 + 40 * s.u2 / vmax, y + 10 + r2 + 6, C.violet, 2.2);
            label(ctx, "после разрыва", 12, 16, C.ink);
            label(ctx, `u₁ = ${fmt(p.u1, 0)} м/с,  u₂ = ${fmt(s.u2, 0)} м/с`, 12, 36, C.muted);
          }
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
      { id: "on", label: "Сила приложена: 0 — к доске, 1 — к бруску", unit: "", min: 0, max: 1, step: 1, value: 0 },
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
      const s = this.solve(p), st = { t: 0, done: false, xb: 0, xd: 0 };
      const T = s.together ? 2 : Math.min(s.t, 4);
      return {
        step(dt) {
          if (st.done) return;
          st.t = Math.min(st.t + dt, T);
          st.xd = (s.ad * st.t * st.t) / 2; st.xb = (s.ab * st.t * st.t) / 2;
          if (st.t >= T) st.done = true;
        },
        get done() { return st.done; },
        draw(ctx, W, H) {
          const y = H * 0.62, boardLen = Math.max(p.L * 2.2, 1.2), maxX = Math.max(st.xd, 0.01) + (s.ad * T * T) / 2;
          const k = Math.min((W - 40) / (boardLen + (s.ad * T * T) / 2), 220), ox = 16 - 0 * maxX;
          ground(ctx, y + 14, 6, W - 6);
          const d0 = ox + st.xd * k, bw = boardLen * k;
          ctx.fillStyle = C.wood; ctx.strokeStyle = C.woodDark; ctx.lineWidth = 2; ctx.beginPath(); ctx.rect(d0, y, bw, 12); ctx.fill(); ctx.stroke();
          // брусок: изначально на расстоянии L от правого края (при силе на доску) или от левого (сила на брусок тянет его вперёд)
          const startRel = s.toBlock ? boardLen - p.L : p.L;
          const bsz = 26 + p.m * 6, bx = ox + (startRel + st.xb) * k;
          ctx.fillStyle = C.violetSoft; ctx.strokeStyle = C.violet; ctx.beginPath(); ctx.rect(bx - bsz / 2, y - bsz, bsz, bsz); ctx.fill(); ctx.stroke();
          label(ctx, "m", bx, y - bsz / 2, C.violet, "center"); label(ctx, "M", d0 + 14, y + 6, C.ink);
          const fx = s.toBlock ? bx + bsz / 2 : d0 + bw, fy = s.toBlock ? y - bsz / 2 : y + 6;
          if (p.F > 0) { arrow(ctx, fx, fy, fx + 20 + p.F * 1.5, fy, C.red, 2.4); label(ctx, "F", fx + 24 + p.F * 1.5, fy - 8, C.red); }
          label(ctx, s.together ? "едут вместе" : "брусок проскальзывает", 12, 16, s.together ? C.blue : C.red);
          label(ctx, `t = ${fmt(st.t, 2)} с`, W - 12, 16, C.muted, "right");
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
      const s = this.solve(p), st = { th: 0, w: 0, t: 0, done: false };
      const lim = rad(18);
      return {
        step(dt) {
          if (st.done) return;
          st.t += dt;
          if (s.eq || s.I <= 0) { if (st.t > 1.2) st.done = true; return; }
          st.w += ((s.tau * Math.cos(st.th)) / s.I) * dt; st.th += st.w * dt;
          if (Math.abs(st.th) >= lim) { st.th = Math.sign(st.th) * lim; st.done = true; }
          if (st.t > 6) st.done = true;
        },
        get done() { return st.done; },
        draw(ctx, W, H) {
          // весь рычаг [−a, b] по ширине холста; опора — там, где она на рычаге
          const k = Math.min((W - 70) / Math.max(p.a + p.b, 0.05), 400);
          const px = (W - (p.a + p.b) * k) / 2 + p.a * k, py = H * 0.42;
          const cos = Math.cos(st.th), sin = Math.sin(st.th);
          const P = (d) => [px + d * k * cos, py + d * k * sin];   // точка рычага на расстоянии d от опоры (вправо +)
          // опора
          ctx.fillStyle = C.blueSoft; ctx.strokeStyle = C.blue; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - 16, py + 28); ctx.lineTo(px + 16, py + 28); ctx.closePath(); ctx.fill(); ctx.stroke();
          ground(ctx, py + 28, px - 24, px + 24);
          // рычаг
          const [lx, ly] = P(-p.a), [rx, ry] = P(p.b);
          ctx.strokeStyle = p.M > 0 ? C.woodDark : C.ink; ctx.lineWidth = p.M > 0 ? 8 : 4; ctx.lineCap = "round";
          ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(rx, ry); ctx.stroke();
          ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(px, py, 4, 0, 2 * Math.PI); ctx.fill();
          // деления через 0,1 м
          ctx.strokeStyle = "rgba(255,255,255,.8)"; ctx.lineWidth = 1;
          for (let d = -Math.floor(p.a * 10) / 10; d <= p.b + 1e-9; d += 0.1) { const [x, y] = P(d); ctx.beginPath(); ctx.moveTo(x - 3 * sin, y + 3 * cos); ctx.lineTo(x + 3 * sin, y - 3 * cos); ctx.stroke(); }
          // грузы
          const F = 60 / Math.max(p.m1, p.m2, p.M, 0.1) / G;
          const load = (d, m, col, soft, name) => {
            if (m <= 0) return;
            const [x, y] = P(d), h = 30, sz = Math.min(34, 14 + Math.cbrt(m) * 8);
            ctx.strokeStyle = C.ink; ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + h); ctx.stroke();
            ctx.fillStyle = soft; ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.rect(x - sz / 2, y + h, sz, sz); ctx.fill(); ctx.stroke();
            label(ctx, name, x, y + h + sz / 2, col, "center");
            arrow(ctx, x, y + h + sz, x, y + h + sz + m * G * F, C.red, 2.2);
          };
          load(-s.d1, p.m1, C.blue, C.blueSoft, "m₁"); load(s.d2, p.m2, C.violet, C.violetSoft, "m₂");
          if (p.M > 0) { const [x, y] = P(s.c); arrow(ctx, x, y, x, y + p.M * G * F, C.red, 2); label(ctx, "Mg", x + 5, y + p.M * G * F - 4, C.red); }
          // плечи
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.muted; ctx.lineWidth = 1.2;
          const yl = py - 22;
          ctx.beginPath(); ctx.moveTo(px - (p.m1 > 0 ? s.d1 : 0) * k * cos, yl); ctx.lineTo(px + (p.m2 > 0 ? s.d2 : 0) * k * cos, yl); ctx.stroke(); ctx.setLineDash([]);
          const show1 = p.m1 > 0 && s.d1 > 0, show2 = p.m2 > 0 && s.d2 > 0;
          if (show1) label(ctx, `d₁ = ${fmt(s.d1, 2)} м`, px - (s.d1 * k * cos) / 2, yl - (show2 ? 24 : 10), C.blue, "center");
          if (show2) label(ctx, `d₂ = ${fmt(s.d2, 2)} м`, px + (s.d2 * k * cos) / 2, yl - 10, C.violet, "center");
          // нужная сила на правом конце
          if (!s.eq && st.done) {
            const L = Math.min(60, 20 + Math.abs(s.Fup) * F * G / 2), dir = s.Fup > 0 ? -1 : 1;
            ctx.setLineDash([4, 3]); arrow(ctx, rx + 10, ry, rx + 10, ry + dir * L, C.green, 2.2); ctx.setLineDash([]);
            label(ctx, `F = ${fmt(Math.abs(s.Fup), 2)} Н`, rx + 4, ry + dir * (L + 10), C.green, "right");
          }
          label(ctx, s.eq ? "равновесие" : s.tau > 0 ? "поворот по часовой" : "поворот против часовой", 12, 16, s.eq ? C.blue : C.red);
          label(ctx, `↺ ${fmt(s.M1 + Math.max(-s.Mr, 0), 2)}   ↻ ${fmt(s.M2 + Math.max(s.Mr, 0), 2)} Н·м`, W - 12, 16, C.muted, "right");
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

  window.PhysSims = { list: SIMS.map(({ key, title, sub }) => ({ key, title, sub, icon: ICONS[key] || "" })), mount, _sims: SIMS };
})();
