"""Карточки формул: колоды по темам, повтор по Лейтнеру, режим «Выбери формулу». Бесплатно для всех.

GET  /api/cards?exam=ege|oge                          — колоды с прогрессом
GET  /api/cards/session?exam=&deck=<key>|all&mode=learn|choose — карточки на заход
POST /api/cards/mark {"id", "known"}                   — «помню / не помню» (или верный / неверный выбор)
"""
import random
from datetime import datetime

from aiohttp import web

import core
from questions.formula_cards import CARDS, DECKS

SESSION_SIZE = 12


def _uid(request: web.Request) -> int:
    return request.app["auth"](request)["id"]


def _exam(request: web.Request) -> str:
    return "oge" if request.query.get("exam") == "oge" else "ege"


def deck_cards(deck: dict, exam: str) -> list[dict]:
    return [c for c in deck["cards"] if c[exam]]


def _state(card_id: str, progress: dict, now: str) -> str:
    """new — ещё не учил, due — пора повторить, learned — выучена, later — учит, повтор позже."""
    if card_id not in progress:
        return "new"
    box, due = progress[card_id]
    if due <= now:
        return "due"
    return "learned" if box >= core.CARD_LEARNED_BOX else "later"


def card_payload(c: dict, progress: dict, mode: str) -> dict:
    out = {"id": c["id"], "name": c["name"], "tex": c["tex"], "legend": c["legend"],
           "box": progress.get(c["id"], (0, ""))[0]}
    if mode == "choose":
        opts = [c["tex"]] + c["wrong"]
        random.shuffle(opts)
        out["options"], out["correct"] = opts, opts.index(c["tex"])
    return out


async def api_decks(request: web.Request) -> web.Response:
    uid, exam = _uid(request), _exam(request)
    progress = core.card_progress(uid)
    now = datetime.utcnow().isoformat()
    decks = []
    for d in DECKS:
        cards = deck_cards(d, exam)
        if not cards:
            continue
        states = [_state(c["id"], progress, now) for c in cards]
        decks.append({"key": d["key"], "title": d["title"], "total": len(cards),
                      "learned": states.count("learned"), "due": states.count("due"), "new": states.count("new"),
                      "cards": [{"id": c["id"], "name": c["name"], "tex": c["tex"], "state": s}
                                for c, s in zip(cards, states)]})
    return web.json_response({
        "exam": exam, "decks": decks,
        "total": sum(d["total"] for d in decks), "learned": sum(d["learned"] for d in decks),
        "due": sum(d["due"] for d in decks),
    })


async def api_session(request: web.Request) -> web.Response:
    """Сначала карточки, которые пора повторить (с нижних ступеней), потом новые; остальные — если мало."""
    uid, exam = _uid(request), _exam(request)
    mode = "choose" if request.query.get("mode") == "choose" else "learn"
    key = request.query.get("deck", "all")
    decks = DECKS if key == "all" else [d for d in DECKS if d["key"] == key]
    if not decks:
        raise web.HTTPNotFound(text="Нет такой колоды")
    cards = [c for d in decks for c in deck_cards(d, exam)]
    progress = core.card_progress(uid)
    now = datetime.utcnow().isoformat()
    random.shuffle(cards)
    due = sorted((c for c in cards if _state(c["id"], progress, now) == "due"), key=lambda c: progress[c["id"]][0])
    new = [c for c in cards if c["id"] not in progress]
    rest = sorted((c for c in cards if _state(c["id"], progress, now) in ("later", "learned")),
                  key=lambda c: progress[c["id"]][1])
    picked = (due + new + (rest if key != "all" else []))[:SESSION_SIZE]
    title = "Все темы" if key == "all" else decks[0]["title"]
    return web.json_response({"title": title, "mode": mode, "deck": key,
                              "cards": [card_payload(c, progress, mode) for c in picked]})


async def api_mark(request: web.Request) -> web.Response:
    uid = _uid(request)
    body = await request.json()
    if body.get("id") not in CARDS:
        raise web.HTTPNotFound(text="Нет такой карточки")
    box = core.mark_card(uid, body["id"], bool(body.get("known")))
    return web.json_response({"box": box, "learned": box >= core.CARD_LEARNED_BOX})


def add_routes(app: web.Application) -> None:
    app.router.add_get("/api/cards", api_decks)
    app.router.add_get("/api/cards/session", api_session)
    app.router.add_post("/api/cards/mark", api_mark)
