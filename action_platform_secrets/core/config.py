"""Config module"""

from __future__ import annotations

import os

from action_platform_secrets.abc.cache import Cache
from action_platform_secrets.abc.transport import Transport
from action_platform_secrets.core.exception import (
    MESSAGE_MISSING_TOKEN,
    MESSAGE_MISSING_URL,
    Unauthorized,
    Unavailable,
)
from action_platform_secrets.providers.cache_default import CacheDefault
from action_platform_secrets.providers.transport_http import TransportHttp

ENV_TOKEN = "AP_RUNTIME_TOKEN"
ENV_URL = "AP_API_URL"


class Config:
    """
    Import:
        You can import the **Config** class with:

            from action_platform_secrets import Config

            from action_platform_secrets.providers import (
                CacheDefault,
                CacheNone,
                TransportHttp,
            )

    Example:
        `class` action_platform_secrets.core.config.Config

            config = Config(cache=CacheDefault(ttl=30))

    Args:
        transport (Optional[Transport]): Where secrets are read from.
        cache (Optional[Cache]): Where read values are kept.
        token (Optional[str]): Runtime token; default AP_RUNTIME_TOKEN.
        url (Optional[str]): Platform base URL; default AP_API_URL.

    Attributes:
        transport (Transport):
        cache (Cache):
    """

    def __init__(
        self,
        transport: Transport | None = None,
        cache: Cache | None = None,
        token: str | None = None,
        url: str | None = None,
    ):
        self.transport = transport or self._http(token, url)
        self.cache = cache or CacheDefault()

    def __repr__(self) -> str:
        return f"Config(transport={self.transport!r}, cache={self.cache!r})"

    @staticmethod
    def _http(token: str | None, url: str | None) -> Transport:
        token = token or os.environ.get(ENV_TOKEN)
        url = url or os.environ.get(ENV_URL)

        if not token:
            raise Unauthorized(MESSAGE_MISSING_TOKEN)

        if not url:
            raise Unavailable(MESSAGE_MISSING_URL)

        return TransportHttp(url=url, token=token)
