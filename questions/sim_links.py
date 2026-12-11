"""Задачи банка, к которым в Mini App есть симуляция (Premium).

id задачи -> {"key": сюжет из webapp/static/sim.js, "params": числа из условия}.
Без "params" симуляция открывается с обычными значениями — для качественных задач.
Единицы — как у ползунков в sim.js: R — м, v0 — м/с; m пули — г, M — кг, v — м/с, L — м;
маятник: L — м, a0 — градусы, m — кг; пружина: m — кг, k — Н/м, A — см.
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
}
