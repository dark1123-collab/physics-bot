"""Сборка авторских вариантов nicholas_physics (nicholas_2027_01…05.py).

Variant(номер варианта) собирает 26 задач. Место верного ответа среди четырёх расставляется само
и по кругу, поэтому в задаче пишем верный ответ и три неверных (типичные ошибки).
  num — ответ-число или короткий вывод; multi — верные утверждения из пяти; pair — соответствие двух величин.
"""
CHANGE = "Для каждой величины: 1 — увеличится, 2 — уменьшится, 3 — не изменится."
_NAMES = [f"Вариант {i}" for i in range(1, 5)]


class Variant:
    def __init__(self, number: int):
        self.number = number
        self.source = f"nicholas_physics, вариант {number}"
        self.questions = []

    def _place(self, right, wrong):
        assert len(wrong) == 3 and len({right, *wrong}) == 4, (self.number, right, wrong)
        n = len(self.questions)
        k = (n * 3 + n // 4 + self.number) % 4
        return [*wrong[:k], right, *wrong[k:]], k

    def _add(self, n, text, options, correct, expl, sol=None, image=None, simg=None):
        assert n == len(self.questions) + 1, (self.number, n)
        q = {"n": n, "text": text.strip()}
        if image:
            q["image"] = f"images/{image}.png"
        q.update(options=options, correct=correct, explanation=expl.strip())
        if sol:
            q["solution"] = sol.strip()
        if simg:
            q["solution_images"] = [f"images/{simg}.png"]
        q["source"] = self.source
        self.questions.append(q)

    def num(self, n, text, right, wrong, expl, sol=None, image=None, simg=None):
        options, k = self._place(right, wrong)
        self._add(n, text, options, k, expl, sol, image, simg)

    def multi(self, n, text, statements, wrong, image=None):
        """statements — пять (утверждение, верно ли, почему); wrong — три неверных набора: «135»."""
        code = "".join(str(i) for i, s in enumerate(statements, 1) if s[1])
        sets, k = self._place(code, wrong)
        body = "\n".join(f"{i}) {s[0]}" for i, s in enumerate(statements, 1))
        lines = "\n".join(f"Вариант {i}: {', '.join(c)}" for i, c in enumerate(sets, 1))
        why = "\n".join(f"{i}) {s[2]} — {'верно' if s[1] else 'неверно'}." for i, s in enumerate(statements, 1))
        self._add(n, f"{text.strip()}\n\n{body}\n\n{lines}", list(_NAMES), k, f"{why}\nКод: {code}.", image=image)

    def pair(self, n, text, names, right, wrong, expl, legend=CHANGE, image=None):
        sets, k = self._place(right, wrong)
        lines = "\n".join(f"Вариант {i}: {names[0]} — {c[0]}, {names[1]} — {c[1]}" for i, c in enumerate(sets, 1))
        self._add(n, f"{text.strip()}\n\n{legend}\n\n{lines}", list(_NAMES), k, f"{expl.strip()}\nКод: {right}.", image=image)


STATEMENTS = "Выберите все верные утверждения о физических явлениях, величинах и закономерностях."
