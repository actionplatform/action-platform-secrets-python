"""Cache None"""

from __future__ import annotations

from action_platform_secrets.abc.cache import Cache


class CacheNone(Cache):
    """
    Import:
        You can import the **CacheNone** class with:

            from action_platform_secrets.providers import CacheNone

    Example:
        `class` action_platform_secrets.providers.cache_none.CacheNone

            config = Config(cache=CacheNone())
    """

    def get(self, key: str) -> str | None:
        return None

    def post(self, key: str, value: str) -> None:
        return None

    def clear(self) -> None:
        return None
