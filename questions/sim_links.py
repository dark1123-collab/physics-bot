"""Задачи банка, к которым в Mini App есть симуляция (Premium).

id задачи -> {"key": сюжет из webapp/static/sim.js, "params": числа из условия}.
Без "params" симуляция открывается с обычными значениями — для качественных задач.
Единицы — как у ползунков в sim.js: R — м, v0 — м/с; m пули — г, M — кг, v — м/с, L — м;
маятник: L — м, a0 — градусы, m — кг; пружина: m — кг, k — Н/м, A — см;
наклонная плоскость: a — градусы, mu, L — м, m — кг; бросок: v0 — м/с, a — градусы, h0 — м.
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
}
