"""Transport ABC"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Transport(ABC):
    """Transport"""

    @abstractmethod
    def get(self, name: str) -> str:
        """Return the value of the secret `name`."""

    @abstractmethod
    def list(self) -> dict[str, str]:
        """Return every secret of the scope, by name."""
