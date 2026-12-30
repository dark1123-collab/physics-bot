"""Имя и ник ученика для сообщений автору. В базе их нет: спрашиваем у Telegram в момент показа."""
import asyncio
import html
import logging


async def lookup(bot, user_id: int):
    """Chat из Telegram или None: удалил аккаунт, Telegram не ответил за 5 секунд."""
    try:
        return await asyncio.wait_for(bot.get_chat(user_id), 5)
    except Exception as e:  # noqa: BLE001 — без имени сообщение всё равно полезно
        logging.info("имя для id %s не получено: %s", user_id, type(e).__name__)
        return None


def label(user, user_id: int) -> str:
    """«Аня · @anya» / «Аня · без ника, id 5» / «id 5» — готовый HTML."""
    if not user:
        return f"id {user_id}"
    name = html.escape((user.full_name or "без имени")[:40])
    return f"{name} · " + (f"@{html.escape(user.username)}" if user.username else f"без ника, id {user_id}")


async def labels(bot, user_ids) -> dict[int, str]:
    ids = list(dict.fromkeys(user_ids))
    return {uid: label(u, uid) for uid, u in zip(ids, await asyncio.gather(*(lookup(bot, uid) for uid in ids)))}
