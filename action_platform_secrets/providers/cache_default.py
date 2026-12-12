"""Cache Default"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable

from action_platform_secrets.abc.cache import Cache

DEFAULT_TTL = 60.0


class CacheDefault(Cache):
    """
    Import:
        You can import the **CacheDefault** class with:

            from action_platform_secrets.providers import CacheDefault

    Example:
        `class` action_platform_secrets.providers.cache_default.CacheDefault

            config = Config(cache=CacheDefault(ttl=30))

    Args:
        ttl (float): Seconds a value stays cached.
        clock (Callable[[], float]): Monotonic clock, replaceable in tests.
    """

    def __init__(
        self,
        ttl: float = DEFAULT_TTL,
        clock: Callable[[], float] = time.monotonic,
    ):
        super().__init__()
        self._ttl = ttl
        self._clock = clock
        self._store: dict[str, tuple[float, str]] = {}
        self._lock = threading.RLock()

    def get(self, key: str) -> str | None:
        with self._lock:
            entry = self._store.get(key)

            if entry is None:
                return None

            expires, value = entry

            if self._clock() >= expires:
                del self._store[key]

                return None

            return value

    def post(self, key: str, value: str) -> None:
        with self._lock:
            self._store[key] = (self._clock() + self._ttl, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
