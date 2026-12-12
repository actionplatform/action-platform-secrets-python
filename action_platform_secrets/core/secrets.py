"""Secrets module"""

from __future__ import annotations

from action_platform_secrets.core.config import Config


class Secrets:
    """
    Import:
        You can import the **Secrets** class with:

            from action_platform_secrets import Secrets

    Example:
        `class` action_platform_secrets.core.secrets.Secrets

            secrets = Secrets()
            secrets.get("DB_URL")
            secrets.all()
            secrets.clear()

    Args:
        config (Optional[Config]): Transport and cache; defaults read
            AP_RUNTIME_TOKEN and AP_API_URL.
    """

    def __init__(self, config: Config | None = None):
        self.config = config or Config()

    def get(self, name: str) -> str:
        cached = self.config.cache.get(name)

        if cached is not None:
            return cached

        value = self.config.transport.get(name)
        self.config.cache.post(name, value)

        return value

    def all(self) -> dict[str, str]:
        values = self.config.transport.list()

        for name, value in values.items():
            self.config.cache.post(name, value)

        return values

    def clear(self) -> None:
        self.config.cache.clear()
