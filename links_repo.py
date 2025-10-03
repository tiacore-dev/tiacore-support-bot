# links_repo.py
from typing import Dict, Optional, Tuple

from loguru import logger

from config import settings
from redis_pool import get_redis  # <- импортируем функцию, не клиент

PREFIX = "support_link"


def _key(support_msg_id: int) -> str:
    return f"{PREFIX}:{support_msg_id}"


async def save_link(
    support_msg_id: int,
    user_chat_id: int,
    user_message_id: int,
    header_message_id: Optional[int] = None,
) -> None:
    client = get_redis()
    key = _key(support_msg_id)
    data: Dict[str, str] = {
        "user_chat_id": str(user_chat_id),
        "user_message_id": str(user_message_id),
        "status": "open",
    }
    if header_message_id is not None:
        data["header_message_id"] = str(header_message_id)

    await client.hset(key, mapping=data)  # type:ignore
    await client.expire(key, settings.LINK_TTL_SECONDS)
    logger.debug(f"Saved link {key} -> {user_chat_id}/{user_message_id}")


async def get_link(support_msg_id: int) -> Optional[Tuple[int, int]]:
    client = get_redis()
    key = _key(support_msg_id)
    data = await client.hgetall(key)  # type:ignore
    if not data:
        return None
    try:
        return int(data["user_chat_id"]), int(data["user_message_id"])
    except Exception:
        return None


async def get_link_info(support_msg_id: int) -> Optional[dict]:
    client = get_redis()
    key = _key(support_msg_id)
    data = await client.hgetall(key)  # type:ignore
    return data or None


async def close_link(support_msg_id: int) -> bool:
    client = get_redis()
    key = _key(support_msg_id)
    deleted = await client.delete(key)
    return bool(deleted)
