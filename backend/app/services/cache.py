import redis

from app.core.config import settings


def get_redis():
    try:
        client = redis.Redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=0.25,
            socket_timeout=0.25,
        )
        client.ping()
        return client
    except redis.RedisError:
        return None


def get_cached_destination(short_code: str) -> str | None:
    client = get_redis()
    if client is None:
        return None
    try:
        return client.get(f"url:{short_code}")
    except redis.RedisError:
        return None


def cache_destination(short_code: str, destination: str) -> None:
    client = get_redis()
    if client is None:
        return
    try:
        client.setex(f"url:{short_code}", settings.cache_ttl_seconds, destination)
    except redis.RedisError:
        return


def invalidate_destination(short_code: str) -> None:
    client = get_redis()
    if client is None:
        return
    try:
        client.delete(f"url:{short_code}")
    except redis.RedisError:
        return
