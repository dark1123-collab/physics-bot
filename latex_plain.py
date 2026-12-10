"""Формулы LaTeX в текстах задач: в мини-приложении их рисует KaTeX, а бот (Telegram не умеет
формулы) показывает их обычным текстом — этот модуль переводит $…$ в читаемый вид:

    $\\frac{p_1 V_1}{T_1} = \\frac{m}{M}R$   →   (p₁ V₁)/T₁ = m/M·R  (примерно так)

Пишите формулы в текстах вопросов как $…$ (внутри строки) или $$…$$ (отдельной строкой).
"""
import re

_SUP = dict(zip("0123456789+-−=()niax", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱᵃˣ"))
_SUB = dict(zip("0123456789+-−=()aeoxhklmnpstijruv", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ"))
_SYMBOLS = {
    "cdot": "·", "times": "×", "approx": "≈", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠",
    "pm": "±", "mp": "∓", "to": "→", "rightarrow": "→", "Rightarrow": "⇒", "infty": "∞", "circ": "°", "degree": "°",
    "sim": "~", "propto": "∝", "parallel": "∥", "perp": "⊥", "angle": "∠", "sum": "Σ", "int": "∫", "partial": "∂",
    "nabla": "∇", "ldots": "…", "dots": "…", "%": "%", ",": " ", ";": " ", ":": " ", "!": "", "quad": " ", "qquad": "  ",
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "eta": "η",
    "theta": "θ", "lambda": "λ", "mu": "μ", "nu": "ν", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ",
    "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω", "Delta": "Δ", "Phi": "Φ", "Omega": "Ω",
    "Sigma": "Σ", "Lambda": "Λ", "Pi": "Π", "Gamma": "Γ", "Psi": "Ψ", "ell": "ℓ", "hbar": "ħ",
}
_FUNCS = {"sin", "cos", "tg", "ctg", "ln", "lg", "log", "exp"}
_MATH = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)


def _group(s: str, i: int) -> tuple[str, int]:
    """Аргумент команды с позиции i: {…} или один символ/команда. Возвращает (текст, следующая позиция)."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 0, i
        while j < len(s):
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            if depth == 0:
                return s[i + 1:j], j + 1
            j += 1
        return s[i + 1:], len(s)
    if s[i] == "\\":
        m = re.match(r"\\([A-Za-z]+|.)", s[i:])
        return m.group(0), i + len(m.group(0))
    return s[i], i + 1


def _paren(x: str) -> str:
    x = x.strip()
    return x if re.fullmatch(r"[\w.,′·]+|\d{1,3}(?: \d{3})+(?:,\d+)?", x) else f"({x})"


def _script(x: str, table: dict, mark: str) -> str:
    if x and all(c in table for c in x):
        return "".join(table[c] for c in x)
    return x if mark == "_" else f"^{_paren(x)}"


def _convert(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name.isalpha() and _SYMBOLS.get(name, "a").isalpha() and re.match(r" \w", s[i:i + 2]):
                i += 1  # \nu RT → νRT; перед знаками (\rho = …) пробел оставляем
            if name in ("frac", "dfrac", "tfrac"):
                a, i = _group(s, i)
                b, i = _group(s, i)
                out.append(f"{_paren(_convert(a))}/{_paren(_convert(b))}")
                gap = re.match(r"\s*", s[i:]).group(0)
                if re.match(r"[\w(]|\\(?:[a-zA-Z]+\{|[a-zA-Z]*frac|sqrt|left|sin|cos|tg|ctg|ln|alpha|beta|gamma|delta|eta|theta|lambda|mu|nu|pi|rho|sigma|tau|phi|varphi|omega|Delta)(?![a-zA-Z])", s[i + len(gap):]):
                    out.append("·")  # \frac{m}{M}R — дробь, умноженная на R
                    i += len(gap)
            elif name == "sqrt":
                a, i = _group(s, i)
                a = _convert(a)
                out.append("√" + (a if len(a) == 1 else f"({a})"))
            elif name in ("text", "mathrm", "mathit", "mathbf", "operatorname", "vec", "overline", "bar", "hat"):
                a, i = _group(s, i)
                a = _convert(a)
                out.append(a + ("⃗" if name == "vec" and len(a) == 1 else ""))
            elif name in ("left", "right", "big", "Big", "displaystyle"):
                continue
            elif name in _FUNCS:
                if out and re.search(r"[\w)²³⁰-⁹₀-₉]$", out[-1]):
                    out.append("·")  # A\sin\omega t → A·sinωt
                out.append(name)
            else:
                out.append(_SYMBOLS.get(name, name))
        elif c in "^_":
            a, i = _group(s, i + 1)
            a = _convert(a)
            out.append(_script(a, _SUP if c == "^" else _SUB, c))
        elif c in "{}":
            i += 1
        else:
            out.append("−" if c == "-" else c)
            i += 1
    return re.sub(r" {2,}", " ", "".join(out))


def to_plain(text: str) -> str:
    """Текст с $…$ → текст для Telegram (формулы — обычными символами)."""
    if not text or "$" not in text:
        return text
    return _MATH.sub(lambda m: _convert(m.group(1) or m.group(2)).strip(), text)


def plain_questions(tracks: dict) -> None:
    """Для бота: заменяет $…$ во всех текстах вопросов на обычный текст (поле formula не трогает —
    его бот рисует картинкой)."""
    seen = set()
    for track in tracks.values():
        for section in track["sections"].values():
            for q in section["questions"]:
                if id(q) in seen:
                    continue
                seen.add(id(q))
                for key in ("text", "explanation", "solution"):
                    if isinstance(q.get(key), str):
                        q[key] = to_plain(q[key])
                q["options"] = [to_plain(o) for o in q["options"]]
