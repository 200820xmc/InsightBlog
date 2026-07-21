"""进程内 TTL 缓存，适用于单 Worker 个人博客部署。"""

import os
from collections.abc import Callable
from threading import RLock
from time import monotonic
from typing import Generic, Hashable, TypeVar

Key = TypeVar("Key", bound=Hashable)
Value = TypeVar("Value")


class TTLCache(Generic[Key, Value]):
    """带容量限制和防缓存击穿锁的简单 TTL 缓存。"""

    def __init__(self, ttl_seconds: int, max_size: int) -> None:
        self.ttl_seconds = max(0, ttl_seconds)
        self.max_size = max(1, max_size)
        self._values: dict[Key, tuple[float, Value]] = {}
        self._lock = RLock()

    def _get_unlocked(self, key: Key) -> Value | None:
        cached = self._values.get(key)
        if cached is None:
            return None

        expires_at, value = cached
        if expires_at <= monotonic():
            self._values.pop(key, None)
            return None
        return value

    def get(self, key: Key) -> Value | None:
        with self._lock:
            return self._get_unlocked(key)

    def get_or_create(self, key: Key, factory: Callable[[], Value]) -> Value:
        """缓存未命中时只允许一个线程计算，避免并发击穿数据库。"""

        with self._lock:
            cached = self._get_unlocked(key)
            if cached is not None:
                return cached

            value = factory()
            if self.ttl_seconds > 0:
                if len(self._values) >= self.max_size:
                    oldest_key = min(
                        self._values,
                        key=lambda item: self._values[item][0],
                    )
                    self._values.pop(oldest_key, None)
                self._values[key] = (
                    monotonic() + self.ttl_seconds,
                    value,
                )
            return value

    def clear(self) -> None:
        with self._lock:
            self._values.clear()


article_detail_cache: TTLCache[str, object] = TTLCache(
    ttl_seconds=int(os.getenv("ARTICLE_DETAIL_CACHE_TTL", "60")),
    max_size=512,
)
analytics_cache: TTLCache[int, dict] = TTLCache(
    ttl_seconds=int(os.getenv("ANALYTICS_CACHE_TTL", "30")),
    max_size=16,
)


def invalidate_content_caches() -> None:
    """文章变化会同时影响详情和后台热门文章统计。"""

    article_detail_cache.clear()
    analytics_cache.clear()
