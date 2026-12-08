"""Ответ «как в бланке»: что ученик вписывает сам вместо выбора варианта, и как это проверять.

Виды ответа (из правильного варианта задачи):
  number  «6 кДж», «4,5», «−2 м/с»              → число, единицы подсказываем
  set     «Вариант 2» + строка «Вариант 2: 1, 3, 4», «1 и 5» → цифры в любом порядке («134»)
  seq     «Вариант 3: Энергия — 2, Работа — 3»    → цифры по порядку («23»)
  pm      «(3,4 ± 0,2) В»                         → значение и погрешность
Остальное (текстовые ответы второй части) вписать нельзя — показываем варианты.

Баллы ЕГЭ: за 2-балльное задание одна ошибка даёт 1 балл (для set — одна лишняя или
одна недостающая цифра, для seq — одна неверная позиция), как в критериях ФИПИ.
"""
import re

_NUM = re.compile(r"\s*([-−]?\d+(?:[.,]\d+)?)\s*(\D.*)?")
_PM = re.compile(r"\(?\s*([-−]?\d+(?:[.,]\d+)?)\s*±\s*(\d+(?:[.,]\d+)?)\s*\)?\s*(.*)")
_VARIANT = re.compile(r"^Вариант\s+(\d+)\s*:\s*(.+)$", re.M)
_PAIR = re.compile(r"\d(?:\s*(?:,|и)\s*\d)+")

# Первичные баллы за задания ЕГЭ по физике (2026: часть 1 — 28, часть 2 — 17, всего 45).
EGE_MAX = {**{n: 1 for n in (1, 2, 3, 4, 7, 8, 11, 12, 13, 16, 19, 20)},
           **{n: 2 for n in (5, 6, 9, 10, 14, 15, 17, 18)},
           21: 3, 22: 2, 23: 2, 24: 3, 25: 3, 26: 4}
EGE_PART2 = (21, 22, 23, 24, 25, 26)
# Перевод первичных баллов в тестовые (ЕГЭ физика 2026), индекс — первичный балл.
EGE_SCALE = [0, 5, 9, 14, 18, 23, 27, 32, 36, 39, 41, 43, 44, 46, 48, 49, 51, 53, 54, 56, 58, 59, 61, 62,
             64, 65, 67, 68, 70, 71, 73, 74, 76, 77, 79, 80, 82, 84, 86, 88, 90, 92, 94, 96, 98, 100]
EGE_PASS = 36
EGE_MINUTES = 235


def parse_number(text) -> float | None:
    try:
        return float(str(text).strip().replace("−", "-").replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


def _fmt(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def blank_answer(q: dict) -> dict | None:
    """Ответ для бланка или None, если вписать нельзя."""
    correct = q["options"][q["correct"]].strip()
    v = re.fullmatch(r"Вариант\s+(\d+)", correct)
    if v:
        line = next((m.group(2) for m in _VARIANT.finditer(q["text"]) if m.group(1) == v.group(1)), None)
        if not line:
            return None
        if "—" in line:
            digits = re.findall(r"—\s*(\d)\b", line)
            if len(digits) != line.count("—"):
                return None
            return {"kind": "seq", "value": "".join(digits), "unit": "", "shown": "".join(digits)}
        digits = re.findall(r"\d", line)
        return {"kind": "set", "value": "".join(sorted(digits)), "unit": "", "shown": "".join(digits)} if digits else None
    if _PAIR.fullmatch(correct):
        digits = re.findall(r"\d", correct)
        return {"kind": "set", "value": "".join(sorted(digits)), "unit": "", "shown": "".join(digits)}
    pm = _PM.fullmatch(correct)
    if pm:
        value, err = parse_number(pm.group(1)), parse_number(pm.group(2))
        unit = pm.group(3).strip()
        if value is None or err is None or re.search(r"[0-9]", unit):
            return None
        return {"kind": "pm", "value": [value, err], "unit": unit, "shown": f"({_fmt(value)} ± {_fmt(err)}) {unit}".strip()}
    m = _NUM.fullmatch(correct)
    if not m:
        return None
    unit = (m.group(2) or "").strip()
    if re.search(r"[0-9]", unit):  # «2·10⁻⁶ Кл», «3 и 4» — не просто число
        return None
    value = parse_number(m.group(1))
    if value is None:
        return None
    return {"kind": "number", "value": value, "unit": unit, "shown": correct}


def question_text_for_blank(q: dict, blank: dict | None) -> str:
    """Текст без строк «Вариант N: …» — в бланке варианты не подсказываем."""
    if blank and blank["kind"] in ("set", "seq") and _VARIANT.search(q["text"]):
        return _VARIANT.sub("", q["text"]).rstrip()
    return q["text"]


def hint(blank: dict) -> str:
    return {
        "number": "Число; десятичную часть — через запятую, единицы писать не нужно",
        "set": "Номера верных утверждений цифрами, без пробелов и запятых, например 134",
        "seq": "Цифры по порядку, без пробелов, например 21",
        "pm": "Значение и погрешность — в отдельных полях",
    }[blank["kind"]]


def errors(blank: dict, typed) -> int | None:
    """Сколько ошибок в ответе (0 — верно); None — ответ не распознан (пусто или не те символы)."""
    kind = blank["kind"]
    if kind == "number":
        x = parse_number(typed)
        if x is None:
            return None
        return 0 if abs(x - blank["value"]) <= 1e-9 * max(1.0, abs(blank["value"])) else 99
    if kind == "pm":
        if not isinstance(typed, (list, tuple)) or len(typed) != 2:
            return None
        x, e = parse_number(typed[0]), parse_number(typed[1])
        if x is None or e is None:
            return None
        ok = abs(x - blank["value"][0]) <= 1e-9 * max(1.0, abs(blank["value"][0])) and abs(e - blank["value"][1]) <= 1e-9
        return 0 if ok else 99
    digits = re.sub(r"[\s,;.]", "", str(typed))
    if not digits or not digits.isdigit():
        return None
    if kind == "seq":
        want = blank["value"]
        if len(digits) != len(want):
            return 99
        return sum(a != b for a, b in zip(digits, want))
    got, want = set(digits), set(blank["value"])
    if len(got) != len(digits):  # цифра повторена
        return 99
    return len(got ^ want)


def points(errs: int | None, max_points: int) -> int:
    if errs == 0:
        return max_points
    if errs == 1 and max_points == 2:
        return 1
    return 0


def test_score(primary: int) -> int:
    return EGE_SCALE[max(0, min(primary, len(EGE_SCALE) - 1))]
