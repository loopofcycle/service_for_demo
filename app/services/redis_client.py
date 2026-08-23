import json

import redis

from app.config import settings

_redis_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


def publish_status_change(
    tender_id: int,
    old_status: str | None,
    new_status: str,
    changed_by: str,
    reason: str,
) -> None:
    payload = {
        "tender_id": tender_id,
        "old_status": old_status,
        "new_status": new_status,
        "changed_by": changed_by,
        "reason": reason,
    }
    client = get_redis()
    client.lpush(settings.status_change_queue, json.dumps(payload, ensure_ascii=False))
