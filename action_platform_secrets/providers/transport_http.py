"""Transport HTTP"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from typing import Any
from urllib.parse import quote, urlparse

from action_platform_secrets.abc.transport import Transport
from action_platform_secrets.core.exception import (
    MESSAGE_INVALID_RESPONSE,
    InsecureUrl,
    SecretNotFound,
    Unauthorized,
    Unavailable,
)

RUNTIME_PATH = "/api/v1/runtime/secrets"
RETRY_STATUS = (502, 503, 504)
UNAUTHORIZED_STATUS = (401, 403)
LOOPBACK_HOSTS = ("localhost", "127.0.0.1", "::1")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


class TransportHttp(Transport):
    """
    Import:
        You can import the **TransportHttp** class with:

            from action_platform_secrets.providers import TransportHttp

    Example:
        `class` action_platform_secrets.providers.transport_http.TransportHttp

            transport = TransportHttp(
                url="https://platform.example.com",
                token="apsr_...",
            )

    Args:
        url (str): Platform base URL.
        token (str): Runtime token, sent as a bearer token.
        timeout (float): Seconds before a request gives up.
        retries (int): Extra attempts on 502, 503 and 504.
        backoff (float): Seconds before the first retry, doubled each time.
        sleep (Callable[[float], None]): Waits between retries.
    """

    def __init__(
        self,
        url: str,
        token: str,
        timeout: float = 10.0,
        retries: int = 3,
        backoff: float = 0.5,
        sleep: Callable[[float], None] = time.sleep,
    ):
        super().__init__()
        self._check(url)
        self._base = url.rstrip("/") + RUNTIME_PATH
        self._token = token
        self._timeout = timeout
        self._retries = retries
        self._backoff = backoff
        self._sleep = sleep
        self._opener = urllib.request.build_opener(NoRedirect)

    @staticmethod
    def _check(url: str) -> None:
        parsed = urlparse(url)

        if parsed.scheme == "https" and parsed.hostname:
            return

        if parsed.scheme == "http" and parsed.hostname in LOOPBACK_HOSTS:
            return

        raise InsecureUrl(url)

    def __repr__(self) -> str:
        return f"TransportHttp(url={self._base!r})"

    def get(self, name: str) -> str:
        body = self._request(f"{self._base}/{quote(name, safe='')}", name)

        for item in self._items(body):
            if item.get("name") == name:
                return str(item["value"])

        raise SecretNotFound(name)

    def list(self) -> dict[str, str]:
        body = self._request(self._base)

        return {
            str(item["name"]): str(item["value"]) for item in self._items(body)
        }

    def _items(self, body: Any) -> Sequence[dict[str, Any]]:
        items = body.get("items") if isinstance(body, dict) else None

        if not isinstance(items, list):
            raise Unavailable(MESSAGE_INVALID_RESPONSE)

        return items

    def _request(self, url: str, name: str | None = None) -> Any:
        delay = self._backoff

        for attempt in range(self._retries + 1):
            try:
                return self._send(url)
            except urllib.error.HTTPError as error:
                if error.code in RETRY_STATUS and attempt < self._retries:
                    self._sleep(delay)
                    delay *= 2

                    continue

                raise self._error(error, name) from error
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                raise Unavailable(str(error)) from error

        raise Unavailable("retries exhausted")

    def _send(self, url: str) -> Any:
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self._token}",
                "Accept": "application/json",
            },
        )

        with self._opener.open(request, timeout=self._timeout) as answer:
            try:
                return json.loads(answer.read().decode("utf-8"))
            except ValueError as error:
                raise Unavailable(MESSAGE_INVALID_RESPONSE) from error

    def _error(
        self, error: urllib.error.HTTPError, name: str | None
    ) -> Exception:
        if error.code in UNAUTHORIZED_STATUS:
            return Unauthorized()

        if error.code == 404 and name is not None:
            return SecretNotFound(name)

        return Unavailable(f"HTTP {error.code} {self._reason(error)}".strip())

    @staticmethod
    def _reason(error: urllib.error.HTTPError) -> str:
        try:
            detail = json.loads(error.read().decode("utf-8")).get("detail")
        except (ValueError, AttributeError, OSError):
            return ""

        if isinstance(detail, dict):
            return str(detail.get("detail") or detail.get("code") or "")

        return str(detail or "")
