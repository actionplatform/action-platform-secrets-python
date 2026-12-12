"""Cache ABC"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Cache(ABC):
    """Cache"""

    @abstractmethod
    def get(self, key: str) -> str | None:
        """Return the cached value or None."""

    @abstractmethod
    def post(self, key: str, value: str) -> None:
        """Store value under key."""

    @abstractmethod
    def clear(self) -> None:
        """Drop every entry."""
