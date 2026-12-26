"""Задачи банка, к которым в Mini App есть симуляция (Premium).

id задачи -> {"key": сюжет из webapp/static/sim.js, "params": числа из условия}.
Без "params" симуляция открывается с обычными значениями — для качественных задач.
Единицы — как у ползунков в sim.js: R — м, v0 — м/с; m пули — г, M — кг, v — м/с, L — м;
маятник: L — м, a0 — градусы, m — кг; пружина: m — кг, k — Н/м, A — см;
наклонная плоскость: a — градусы, mu, L — м, m — кг; бросок: v0 — м/с, a — градусы, h0 — м;
Архимед: rb, rl — кг/м³, V — см³; окружность: R — м, n — об/с; столкновение: m1, m2 — кг, v1, v2 — м/с, e — 0/1;
разрыв: M — кг, v, u1 — м/с, k — доля массы; доска: M, m — кг, F — Н, on — 0/1, L — м;
рычаг: a, b, d1, d2 — м, M, m1, m2 — кг.
"""

SIM_LINKS = {
    # ── шайба на полусфере
    "ege:632a1d48dc": {"key": "hemisphere", "params": {"R": 2.5, "v0": 0}},             # из покоя, R = 2,5 м
    "ege:bc419c7bf8": {"key": "hemisphere", "params": {"R": 1.1, "v0": 0.01 * 140 / 1.5}},  # пуля в брусок на вершине: u = mv/(m+M)

    # ── пуля в брусок (шар) на нити
    "ege:3d8c0b28a6": {"key": "ballistic", "params": {"m": 10, "M": 0.25, "L": 0.5, "v": 130}},  # полный оборот: v = 130 м/с
    "ege:7781b7f335": {"key": "ballistic"},
    "ege:cae79ef6bf": {"key": "ballistic"},

    # ── груз на пружине (горизонтальные колебания)
    "ege:d6729497d2": {"key": "spring", "params": {"m": 2, "k": 200, "A": 10}},  # vmax = 1 м/с -> A = 10 см
    "ege:3836ff1bed": {"key": "spring"},
    "ege:7f28c1194e": {"key": "spring"},
    "ege:8fba26488a": {"key": "spring"},
    "ege:191756b51f": {"key": "spring"},
    "ege:1dce8d140e": {"key": "spring"},
    "ege:d1fa263111": {"key": "spring"},
    "ege:f5b2a9b908": {"key": "spring"},
    "ege:2cf5da48d5": {"key": "spring"},
    "ege:a724b8d989": {"key": "spring"},
    "ege:0356317fa1": {"key": "spring"},
    "ege:09e807a20b": {"key": "spring"},
    "ege:402efb0c87": {"key": "spring"},
    "ege:9fd1db368c": {"key": "spring"},
    "oge:4e08b96583": {"key": "spring"},

    # ── математический маятник
    "ege:e78b2cf54a": {"key": "pendulum"},
    "ege:eb9643f775": {"key": "pendulum"},
    "ege:07e206fd7f": {"key": "pendulum"},
    "ege:1e05051e6e": {"key": "pendulum"},
    "ege:979f86170f": {"key": "pendulum"},
    "ege:7cdd98120e": {"key": "pendulum"},
    "ege:f48672443f": {"key": "pendulum"},
    "oge:d433dbb4cd": {"key": "pendulum"},
    "oge:030d166f00": {"key": "pendulum"},
    "oge:232849b11b": {"key": "pendulum"},
    "oge:1479315bc5": {"key": "pendulum"},
    "oge:10139c9d88": {"key": "pendulum"},

    # ── брусок на наклонной плоскости
    "ege:101e4d3350": {"key": "incline"},
    "ege:4952d02966": {"key": "incline", "params": {"a": 20, "mu": 0.6}},  # брусок покоится — меняй угол
    "ege:ce806a287d": {"key": "incline"},
    "oge:b3fc181eed": {"key": "incline"},
    "oge:4aa6c616a5": {"key": "incline"},

    # ── бросок под углом / горизонтально / вертикально (α = 90°)
    "ege:0a224e629d": {"key": "projectile", "params": {"a": 0, "h0": 10, "v0": 10}},
    "ege:7602668000": {"key": "projectile", "params": {"a": 0, "h0": 10, "v0": 10}},
    "ege:dd49c1559c": {"key": "projectile", "params": {"h0": 10, "a": 45, "v0": 10}},
    "ege:7760ba69e3": {"key": "projectile", "params": {"h0": 10, "a": 45, "v0": 10}},
    "ege:afdebbcf6f": {"key": "projectile", "params": {"a": 60, "h0": 0, "v0": 10 / 0.8660254037844386}},  # H = 5 м -> v0·sin60 = 10
    "ege:9e881341be": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 10}},    # E = 100 Дж, m = 2 кг
    "ege:41e1e655b0": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 160 ** 0.5}},  # H = 8 м
    "ege:fdbd3e8247": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 20}},    # E = 300 Дж, m = 1,5 кг
    "oge:c53bbe30a3": {"key": "projectile"},
    "oge:621e3a122c": {"key": "projectile"},
    "oge:27dd6ccde5": {"key": "projectile"},
    "oge:3be8277705": {"key": "projectile"},
    "oge:1f14046e69": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 15}},
    "oge:35298262e5": {"key": "projectile", "params": {"a": 90, "h0": 15, "v0": 10}},
    "oge:5856401d31": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 40}},
    "oge:d62ede8a7a": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 40}},
    "oge:3aaa78daea": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 20}},
    "oge:35e990df8d": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 25}},
    "oge:3e9e0bb743": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 50}},
    "oge:a848d5fceb": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 12}},    # вернулся через 2,4 с
    "oge:ed0d308fe9": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 6}},
    "oge:cdc926ecfc": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 20}},    # H = 20 м
    "oge:8611095d17": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 20}},

    # ── «мёртвая петля»: в верхней точке v² = gR — невесомость
    "oge:cefb6d701d": {"key": "loop"},

    # ── ещё задачи на старые сюжеты
    "ege:e0ccec8c94": {"key": "incline", "params": {"a": 30, "mu": 0}},                 # гладкая плоскость 30°
    "ege:6c6dee8979": {"key": "pendulum"},
    "ege:5714aa482b": {"key": "hemisphere"},                                            # велосипед на холме-полусфере
    "ege:c33c6e6982": {"key": "loop"},

    # ── сила Архимеда: ρ, ρж — кг/м³, V — см³
    "ege:bc19379483": {"key": "buoyancy", "params": {"rb": 8900, "rl": 1000, "V": 27}},  # медный кубик, ребро 3 см
    "ege:66ad309947": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000, "V": 1}},
    "ege:8ef8ac9c0b": {"key": "buoyancy", "params": {"rl": 900, "V": 3}},
    "ege:ebed345bed": {"key": "buoyancy", "params": {"rl": 800}},
    "ege:2f1684afc1": {"key": "buoyancy", "params": {"rb": 400, "rl": 1000}},
    "ege:b5f113183a": {"key": "buoyancy", "params": {"rb": 900, "rl": 1000}},
    "ege:83f617a01c": {"key": "buoyancy"},
    "oge:c0cee8cdbc": {"key": "buoyancy", "params": {"rb": 900, "rl": 1000}},
    "oge:2725da4449": {"key": "buoyancy", "params": {"rb": 900, "rl": 800}},
    "oge:e5ac56af32": {"key": "buoyancy", "params": {"rb": 900, "rl": 1000}},
    "oge:0ffe176458": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000}},
    "oge:52567e5bb1": {"key": "buoyancy", "params": {"rb": 7800, "rl": 1000}},
    "oge:7083d032e9": {"key": "buoyancy", "params": {"rb": 2700, "rl": 800}},
    "oge:9cce059f1f": {"key": "buoyancy", "params": {"rb": 900, "rl": 1000}},
    "oge:6deec60df8": {"key": "buoyancy", "params": {"rb": 5000, "rl": 1000, "V": 40}},  # 2 Н в воздухе, 1,6 Н в воде
    "oge:a039998fa8": {"key": "buoyancy", "params": {"rb": 1030, "rl": 1030, "V": 1000}},
    "oge:5eceb10daf": {"key": "buoyancy"},
    "oge:c80097a3e1": {"key": "buoyancy", "params": {"rb": 2700, "rl": 800}},
    "oge:e9244194b0": {"key": "buoyancy", "params": {"rb": 7800, "rl": 1000, "V": 1}},
    "oge:0d423681e2": {"key": "buoyancy", "params": {"rb": 500, "rl": 1000}},           # погружён наполовину
    "oge:a203c9effa": {"key": "buoyancy", "params": {"rb": 600, "rl": 1000}},
    "oge:d35abf1a6b": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000, "V": 60}},
    "oge:c66ce290cd": {"key": "buoyancy", "params": {"rb": 8900, "rl": 1000, "V": 40}},
    "oge:6b293a9dcd": {"key": "buoyancy", "params": {"rb": 8000, "rl": 1000, "V": 40}},
    "oge:2bbcab1ea4": {"key": "buoyancy"},
    "oge:1de203b741": {"key": "buoyancy"},
    "oge:36d463b08f": {"key": "buoyancy", "params": {"rb": 7800, "rl": 1000}},
    "oge:11fec82157": {"key": "buoyancy", "params": {"rb": 600, "rl": 1000}},
    "oge:04abcf2e6a": {"key": "buoyancy"},
    "oge:6b8b9bd2bf": {"key": "buoyancy"},
    "oge:3ee6016bb0": {"key": "buoyancy", "params": {"rb": 7800, "rl": 1000, "V": 100}},
    "oge:c95c301474": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000}},
    "oge:3e07804839": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000}},
    "oge:a9428752f7": {"key": "buoyancy", "params": {"rb": 2700, "rl": 1000, "V": 200}},  # 3,4 Н в воде, 3,8 Н в керосине

    # ── движение по окружности: R — м, n — об/с
    "ege:d9da037bbb": {"key": "circle", "params": {"R": 0.25}},
    "ege:22a826634e": {"key": "circle", "params": {"R": 2, "n": 0.25}},                   # R = 2 м, T = 4 с
    "oge:717dc2f520": {"key": "circle", "params": {"R": 0.5, "n": 2}},                    # 120 об/мин
    "oge:38dd7e51e1": {"key": "circle", "params": {"R": 2, "n": 3 / (2 * 3.141592653589793 * 2), "m": 2}},  # v = 3 м/с
    "oge:c4ac8511c6": {"key": "circle", "params": {"R": 0.2, "n": 0.4 / (2 * 3.141592653589793 * 0.2)}},    # v = 0,4 м/с
    "oge:a5392ad71b": {"key": "circle"},
    "oge:9450227429": {"key": "circle"},
    "oge:382f030b06": {"key": "circle"},
    "oge:f828758f4f": {"key": "circle"},
    "oge:2f23fa9861": {"key": "circle"},
    "oge:37cd0b88c4": {"key": "circle"},
    "oge:aa477757ca": {"key": "circle"},
    "oge:9d8d635c35": {"key": "circle"},
    "oge:b123264674": {"key": "circle"},
    "oge:002b527077": {"key": "circle"},

    # ── столкновения: m — кг, v — м/с (вправо +), e: 0 — неупругий, 1 — упругий
    "ege:f1e855cabc": {"key": "collide", "params": {"m1": 0.5, "v1": 4, "m2": 0.3, "v2": 0, "e": 0}},  # v = √(2gh) = 4 м/с
    "ege:59a50710d1": {"key": "collide", "params": {"m1": 0.2, "m2": 1, "e": 0}},
    "oge:098c45f360": {"key": "collide", "params": {"m1": 3, "v1": 10, "m2": 2, "v2": 0, "e": 0}},
    "oge:5bf87cde79": {"key": "collide", "params": {"m1": 2, "v1": 3, "m2": 1, "v2": 0, "e": 0}},     # после удара 2 м/с
    "oge:91329e40d1": {"key": "collide", "params": {"e": 0}},
    "oge:c2e963076a": {"key": "collide", "params": {"e": 0, "v2": 0}},
    "oge:014010b631": {"key": "collide", "params": {"m1": 2, "v1": 2, "m2": 2, "v2": -1, "e": 0}},  # массы равны (20 т)
    "oge:9a72388e71": {"key": "collide", "params": {"m1": 0.1, "v1": 4, "m2": 0.2, "v2": -5, "e": 0}},
    "oge:d55072cb85": {"key": "collide", "params": {"m1": 4, "v1": 4, "m2": 4, "v2": 0, "e": 0}},
    "oge:643ef46fc3": {"key": "collide", "params": {"m1": 5, "v1": 4, "m2": 5, "v2": 0, "e": 0}},

    # ── разрыв снаряда: M — кг, v и u₁ — м/с, k — доля массы первого осколка
    "ege:fc19c8caab": {"key": "explode", "params": {"M": 4, "v": 400, "k": 0.5, "u1": 900}},  # ΔE = 0,5 МДж
    "ege:aa2ee08307": {"key": "explode", "params": {"k": 0.5}},
    "ege:be7450b71a": {"key": "explode", "params": {"v": 100}},                            # в верхней точке v = v₀cos60°
    "oge:a546d44443": {"key": "explode", "params": {"M": 2, "v": 200, "k": 0.5, "u1": 800}},

    # ── брусок на доске
    "ege:b9a1b9c434": {"key": "board", "params": {"M": 2, "m": 0.6, "F": 8, "on": 0, "L": 0.6, "mu": 3.7 / 13}},  # μ из t = 2 с, L = 60 см
    "ege:a703a4b50d": {"key": "board", "params": {"M": 2, "m": 0.2, "F": 7, "on": 0}},

    # ── рычаг: a, b — длина слева и справа от опоры (м), M — масса рычага, m1/d1 и m2/d2 — грузы и их плечи
    "ege:2abdfe205b": {"key": "lever", "params": {"a": 0.06, "b": 0.15, "m1": 0, "d1": 0.06, "m2": 0.2, "d2": 0.15}},  # найти m₁
    "ege:0260b59707": {"key": "lever", "params": {"a": 0.5, "b": 0.36, "m1": 0.8, "d1": 0.2, "m2": 0.2, "d2": 0.36}},  # найти d₁
    "ege:ddcf1528a9": {"key": "lever", "params": {"a": 0.5, "b": 0.5, "m1": 10, "d1": 0.5, "m2": 0, "d2": 0.5}},     # M₁ = 50 Н·м
    "ege:2fd9f6e73f": {"key": "lever", "params": {"a": 0.4, "b": 0.8, "m1": 4, "d1": 0.4, "m2": 0, "d2": 0.8}},      # F₁ = 40 Н
    "ege:7fb5755177": {"key": "lever", "params": {"a": 0.4, "b": 2, "m1": 2, "d1": 0.4, "m2": 0.5, "d2": 1}},        # найти l₂
    "ege:7117f4a8a6": {"key": "lever", "params": {"a": 0.4, "b": 1.2, "m1": 0, "d1": 0.4, "m2": 2, "d2": 1.2}},      # найти F₁
    "ege:c207d26503": {"key": "lever"},
    "ege:9c40081286": {"key": "lever", "params": {"a": 0.8, "b": 0.2, "m1": 4, "d1": 0.8, "m2": 0, "d2": 0.2}},     # F₁ = 40 Н, l₁ = 0,8 м, l₂ = 0,2 м
    "ege:00d63effcf": {"key": "lever", "params": {"a": 0, "b": 4, "M": 10, "m1": 0, "m2": 75, "d2": 1.6}},          # F = 350 Н
    "ege:b72ea7f3c4": {"key": "lever", "params": {"a": 0.675, "b": 0.225, "M": 0.1, "m1": 0, "m2": 0.1, "d2": 0.225}},  # линейка на краю стола
    "ege:715df11b5c": {"key": "lever", "params": {"a": 0.36, "b": 0.12, "M": 0.25, "m1": 0, "m2": 0.25, "d2": 0.12}},
    "ege:5955acf93b": {"key": "lever"},
    "oge:e3a5166481": {"key": "lever"},
    "oge:3b1e6b711b": {"key": "lever"},
    "oge:e3b240169c": {"key": "lever"},
    # декабрь 2026: новые №5 и №6
    "ege:05fbc7350a": {"key": "spring", "params": {"m": 2, "k": 20, "A": 3}},           # T = 2 с, A = 3 см
    "ege:c447847092": {"key": "buoyancy", "params": {"rb": 1000, "rl": 1250, "V": 10}},  # цилиндр в глицерине
    "ege:dcfec866ae": {"key": "buoyancy", "params": {"rb": 1000, "rl": 1250, "V": 10}},
    "ege:019ec6d387": {"key": "projectile", "params": {"a": 90, "h0": 0, "v0": 5}},      # бросок вверх из таблицы
    "ege:6770cc412e": {"key": "buoyancy", "params": {"rb": 500, "rl": 1000, "V": 1000}},  # кубик 10 см, F = 5 Н
    "ege:45b6240f5a": {"key": "buoyancy", "params": {"rb": 400, "rl": 1000, "V": 1000}},  # F = 6 Н
    "ege:28a38ab8d1": {"key": "collide", "params": {"m1": 1, "v1": 0, "m2": 0.2, "v2": -3, "e": 0}},
    "ege:955e0e2462": {"key": "projectile", "params": {"h0": 10, "a": 45, "v0": 10}},
    "ege:a1c4fbfbd7": {"key": "spring"},
    "ege:1eb73ce575": {"key": "projectile", "params": {"a": 0, "h0": 10, "v0": 10}},
    "ege:4ec651623b": {"key": "buoyancy", "params": {"rb": 600, "rl": 900}},             # в масле
    "ege:e511265be0": {"key": "buoyancy", "params": {"rb": 600, "rl": 1000}},            # меняй плотность воды
    "ege:719a70458b": {"key": "projectile"},
    "ege:5b129e31ed": {"key": "projectile"},
    "ege:426d18365d": {"key": "projectile"},
    "ege:d68c68f2be": {"key": "pendulum", "params": {"a0": 10}},
    "ege:6f3c2799c0": {"key": "pendulum", "params": {"a0": 10}},
    "ege:e079edf29f": {"key": "pendulum", "params": {"a0": 10}},                         # меняй массу — период тот же
    "ege:2402f03695": {"key": "spring"},
    "ege:1d9fad54f9": {"key": "spring"},
    "ege:f4c87a927e": {"key": "circle", "params": {"R": 0.25}},
    "ege:0cd0aa3362": {"key": "circle", "params": {"R": 0.25}},
}
