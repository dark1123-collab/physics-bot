"""Ответ «как в бланке»: что ученик вписывает сам вместо выбора варианта, и как это проверять.

Виды ответа (из правильного варианта задачи):
  number  «6 кДж», «4,5», «−2 м/с»              → число, единицы подсказываем
  set     «Вариант 2» + строка «Вариант 2: 1, 3, 4», «1 и 5» → цифры в любом порядке («134»)
  seq     «Вариант 3: Энергия — 2, Работа — 3»    → цифры по порядку («23»)
  pm      «(3,4 ± 0,2) В»                         → значение и погрешность
  number  ещё: «В 2 раза», «Уменьшится в 3 раза» → 2/3; «Точка 4», «Стрелка 2» → номер;
          «1·10⁵ Па» → 100000 (вписать можно и «1·10^5»); «156 000 Дж»
  set     «Вариант 3» без строк «Вариант N: …», а в тексте пронумерованы утверждения 1)–4) — номер утверждения (ОГЭ №5)
  choice  ОГЭ №3: варианты показываем пронумерованными, вписывают номер
Остальное (текстовые ответы второй части) вписать нельзя — показываем варианты.

Баллы ЕГЭ: за 2-балльное задание одна ошибка даёт 1 балл (для set — одна лишняя или
одна недостающая цифра, для seq — одна неверная позиция), как в критериях ФИПИ.
"""
import re

_NUM = re.compile(r"\s*([-−]?\d+(?:[.,]\d+)?)\s*(\D.*)?")
_PM = re.compile(r"\(?\s*([-−]?\d+(?:[.,]\d+)?)\s*±\s*(\d+(?:[.,]\d+)?)\s*\)?\s*(.*)")
_VARIANT = re.compile(r"^Вариант\s+(\d+)\s*:\s*(.+)$", re.M)
# «1 и 5», «1, 3» — набор цифр; «0,2» без пробела — десятичная дробь
_PAIR = re.compile(r"\d(?:\s*(?:,\s+|и\s*)\d)+")

# Первичные баллы за задания ЕГЭ по физике (2026: часть 1 — 28, часть 2 — 17, всего 45).
EGE_MAX = {**{n: 1 for n in (1, 2, 3, 4, 7, 8, 11, 12, 13, 16, 19, 20)},
           **{n: 2 for n in (5, 6, 9, 10, 14, 15, 17, 18)},
           21: 3, 22: 2, 23: 2, 24: 3, 25: 3, 26: 4}
EGE_PART2 = (21, 22, 23, 24, 25, 26)
# Перевод первичных баллов в тестовые (ЕГЭ физика 2026), индекс — первичный балл.
EGE_SCALE = [0, 5, 9, 14, 18, 23, 27, 32, 36, 39, 41, 43, 44, 46, 48, 49, 51, 53, 54, 56, 58, 59, 61, 62,
             64, 65, 67, 68, 70, 71, 73, 74, 76, 77, 79, 80, 82, 84, 86, 88, 90, 92, 94, 96, 98, 100]
EGE_PASS = 36
# Первичные баллы за задания ОГЭ по физике (2026, спецификация ФИПИ: 22 задания, всего 39).
# №20–22 в базе — разделы task20e/m/t (расчётные по темам), каждый стоит 3 балла.
OGE_MAX = {**{n: 1 for n in (3, 5, 6, 7, 8, 9, 10, 11, 15)},
           **{n: 2 for n in (1, 2, 4, 12, 13, 14, 16, 18, 19)},
           17: 3, 20: 3, 21: 3, 22: 3}
EGE_MINUTES = 235
# ОГЭ: часть 1 — №1–16 (ответ вписывают), часть 2 — №17–22 (развёрнутый ответ, эксперимент №17), 3 ч.
OGE_PART2 = (17, 18, 19, 20, 21, 22)
OGE_MINUTES = 180
# ОГЭ физика 2026: перевод первичного балла (из 39) в оценку — нижние границы «3», «4», «5»
OGE_GRADES = [(30, 5), (20, 4), (10, 3)]


def oge_grade(primary: int) -> int:
    return next((g for low, g in OGE_GRADES if primary >= low), 2)


_SUPD = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
_POW = re.compile(r"([-−]?\d+(?:[.,]\d+)?)\s*[·*×x]\s*10\s*\^?\s*\(?\s*([-−⁻]?[\d⁰¹²³⁴⁵⁶⁷⁸⁹]+)\s*\)?")
_TIMES = re.compile(r"(?:(?:увеличи|уменьши)[а-яё]*\s+)?в\s+(\d+(?:[.,]\d+)?)\s+раз[а]?", re.I)
_PICK = re.compile(r"(?:на\s+|в\s+|через\s+|для\s+)?(?:участ[а-я]*|точк[а-я]*|предмет[а-я]*|стрелк[а-я]*|график[а-я]*|"
                   r"рисун[а-я]*|положени[а-я]*|траектори[а-я]*|сосуд[а-я]*|опыт[а-я]*|вектор[а-я]*|случа[а-я]*|"
                   r"трубк[а-я]*|жидкост[а-я]*|брус[а-я]*|шар[а-я]*)\s+(\d)", re.I)
# разделы, где на экзамене варианты ответа пронумерованы и вписывают номер
CHOICE_SECTIONS = {("oge", "task03")}


_DASHES = str.maketrans({"−": "-", "–": "-", "—": "-", "‐": "-", "‑": "-", "﹣": "-", "－": "-"})


def parse_number(text) -> float | None:
    # минус с телефонной клавиатуры бывает разным: «−», «–» (долгое нажатие на «-» в iOS), «—»
    t = re.sub(r"(?<=\d)[\s\u00a0](?=\d{3}\b)", "", str(text).strip().translate(_DASHES))   # «156 000» → 156000
    m = _POW.fullmatch(t)
    if m:
        base, exp = parse_number(m.group(1)), m.group(2).translate(_SUPD).replace("−", "-")
        try:
            e = int(exp)
        except ValueError:
            return None
        # показатель ограничен: 10**N с огромным N считается долго и блокирует сервер
        return None if base is None or abs(e) > 60 else base * 10.0 ** e
    try:
        return float(t.replace("−", "-").replace(",", ".").replace(" ", ""))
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
            # ОГЭ №5: правильный «Вариант N» — это само утверждение N) из текста
            if re.search(rf"(?m)^{v.group(1)}\)\s", q["text"]) and not _VARIANT.search(q["text"]):
                return {"kind": "set", "value": v.group(1), "unit": "", "shown": v.group(1), "single": True}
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
        return {"kind": "pm", "value": [value, err], "unit": unit, "shown": correct}   # как в варианте: нули на конце (2,50) важны для бланка
    section = _section_of(q)
    if section in CHOICE_SECTIONS and len(q["options"]) <= 9:
        n = str(q["correct"] + 1)
        return {"kind": "set", "value": n, "unit": "", "shown": f"{n}) {correct}", "choices": list(q["options"]), "single": True}
    t = _TIMES.fullmatch(correct.rstrip("."))
    if t:
        value = parse_number(t.group(1))
        # «Увеличится в 3 раза» и «Уменьшится в 3 раза» среди вариантов — одним числом не различить
        same = [o for o in q["options"] if (m2 := _TIMES.fullmatch(o.strip().rstrip("."))) and parse_number(m2.group(1)) == value]
        if len(same) > 1:
            return None
        # «Во сколько раз изменится…», а среди вариантов есть и «увеличится», и «уменьшится» — число без направления не ответ
        opts = " ".join(q["options"]).lower()
        if "увелич" in opts and "уменьш" in opts:
            return None
        return {"kind": "number", "value": value, "unit": "", "shown": correct}
    t = _PICK.fullmatch(correct.rstrip("."))
    if t:
        return {"kind": "number", "value": float(t.group(1)), "unit": "", "shown": correct}
    pw = re.fullmatch(r"(.*?\d[\d⁰¹²³⁴⁵⁶⁷⁸⁹⁻]*\)?)\s*([^\d·*×^]*)", correct)
    if pw and _POW.fullmatch(pw.group(1)):
        value = parse_number(pw.group(1))
        if value is not None:
            return {"kind": "number", "value": value, "unit": pw.group(2).strip(), "shown": correct}
    m = _NUM.fullmatch(re.sub(r"(?<=\d)[\s\u00a0](?=\d{3}\b)", "", correct))
    if not m:
        return None
    unit = (m.group(2) or "").strip()
    if re.search(r"[0-9]", unit):  # «2·10⁻⁶ Кл», «3 и 4» — не просто число
        return None
    value = parse_number(m.group(1))
    if value is None:
        return None
    return {"kind": "number", "value": value, "unit": unit, "shown": correct}


def _section_of(q: dict) -> tuple | None:
    from questions import QUESTION_INDEX
    where = QUESTION_INDEX.get(q.get("id"))
    return (where[0], where[1]) if where else None


def question_text_for_blank(q: dict, blank: dict | None) -> str:
    """Текст без строк «Вариант N: …» — в бланке варианты не подсказываем; для choice — варианты с номерами."""
    if blank and blank.get("choices"):
        return q["text"].rstrip() + "\n\n" + "\n".join(f"{i}) {o}" for i, o in enumerate(blank["choices"], 1))
    if blank and blank["kind"] in ("set", "seq") and _VARIANT.search(q["text"]):
        return _VARIANT.sub("", q["text"]).rstrip()
    return q["text"]


def _big(blank: dict) -> bool:
    """Ответ со степенью десяти: вписывать удобнее «2·10^5» (на телефоне — обычная клавиатура)."""
    v = abs(blank["value"]) if blank["kind"] == "number" else 0
    return v >= 1e5 or 0 < v < 1e-3


def hint(blank: dict) -> str:
    return {
        "number": "Число; десятичную часть — через запятую, единицы писать не нужно"
                  + ("; степень можно так: 2·10^5" if _big(blank) else ""),
        "set": "Номер верного ответа — одна цифра" if blank.get("single") else
               "Номера верных утверждений цифрами, без пробелов и запятых, например 134",
        "seq": "Цифры по порядку, без пробелов, например 21",
        "pm": "Значение и погрешность — в отдельных полях",
    }[blank["kind"]]


def _sig(digits: str) -> int:
    """Значащие цифры в записи числа: «0,63» → 2, «6,28» → 3, «120» → 3."""
    return len(re.sub(r"\D", "", digits).lstrip("0"))


def _rounded_ok(typed: str, x: float, v: float) -> bool:
    """Ответ округлён по правилам: 0,628 → «0,63», 6,28 → «6,3» (как на экзамене, если в задаче не сказано иначе).
    Не меньше двух значащих цифр, точно посередине (12,5 → 13) не засчитываем, целые без степени — только точно."""
    t = re.sub(r"(?<=\d)[\s ](?=\d{3})", "", str(typed).strip())
    m = _POW.fullmatch(t)
    mant, exp = (m.group(1), int(m.group(2).translate(_SUPD).replace("−", "-"))) if m else (t, 0)
    frac = re.search(r"[.,](\d+)$", mant)
    if not m and not frac:
        return False          # целое без степени — только точно («10» при ответе 10,3 — неверно)
    if abs(exp) > 60:
        return False
    ulp = 10.0 ** (exp - (len(frac.group(1)) if frac else 0))
    if _sig(mant) < 2 or _sig(f"{abs(v):.12e}".split("e")[0].rstrip("0")) < 3:
        return False
    return abs(x - v) < ulp / 2 * (1 - 1e-9)


_UNIT_TAIL = re.compile(r"(?<=[\d)])\s*[A-Za-zА-Яа-яЁёΩμ°%][A-Za-zА-Яа-яЁёΩμ°%/·*.²³⁻¹\s^\d()-]*$")


def _same(x: float, v: float) -> bool:
    """Равны с точностью до округления float — допуск относительный (для 1·10⁻¹⁹ «0» не подходит)."""
    return abs(x - v) <= 1e-9 * abs(v) if v else x == 0


def part2_section(track_key: str, section_key: str) -> bool:
    """Расчётные задачи второй части: ЕГЭ №21–26, ОГЭ №20–22 (task20e/m/t и т.п.)."""
    m = re.match(r"task(\d+)", section_key or "")
    if not m:
        return False
    n = int(m.group(1))
    return n in EGE_PART2 if track_key == "ege" else track_key == "oge" and n >= 20


def errors(blank: dict, typed, rounded: bool = False) -> int | None:
    """Сколько ошибок в ответе (0 — верно); None — ответ не распознан (пусто или не те символы)."""
    kind = blank["kind"]
    if kind == "number":
        x = parse_number(typed)
        if x is None:
            # «2,5 м/с» — единицы писать не нужно, но и ошибкой распознавания это не считаем
            typed = _UNIT_TAIL.sub("", str(typed))
            x = parse_number(typed)
        if x is None:
            return None
        # округлённый ответ («0,63» вместо 0,628) — только во второй части; в первой нужен точный
        return 0 if _same(x, blank["value"]) or (rounded and _rounded_ok(typed, x, blank["value"])) else 99
    if kind == "pm":
        if not isinstance(typed, (list, tuple)) or len(typed) != 2:
            return None
        x, e = parse_number(typed[0]), parse_number(typed[1])
        if x is None or e is None:
            return None
        ok = _same(x, blank["value"][0]) and _same(e, blank["value"][1])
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
