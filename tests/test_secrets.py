import pytest

from action_platform_secrets import Config, Secrets
from action_platform_secrets.core.exception import SecretNotFound
from action_platform_secrets.providers import CacheDefault, CacheNone
from tests.fake import FakeTransport


def build(cache=None):
    transport = FakeTransport({"A": "1", "B": "2"})

    return transport, Secrets(Config(transport=transport, cache=cache))


def test_get_reads_the_transport():
    transport, secrets = build(CacheNone())

    assert secrets.get("A") == "1"
    assert transport.calls == ["A"]


def test_get_uses_the_cache():
    transport, secrets = build(CacheDefault())

    secrets.get("A")
    secrets.get("A")

    assert transport.calls == ["A"]


def test_without_cache_every_get_reads():
    transport, secrets = build(CacheNone())

    secrets.get("A")
    secrets.get("A")

    assert transport.calls == ["A", "A"]


def test_all_fills_the_cache():
    transport, secrets = build(CacheDefault())

    assert secrets.all() == {"A": "1", "B": "2"}
    assert secrets.get("B") == "2"
    assert transport.calls == ["*"]


def test_missing_secret_raises():
    _, secrets = build()

    with pytest.raises(SecretNotFound):
        secrets.get("Z")


def test_default_config_needs_the_environment(monkeypatch):
    monkeypatch.delenv("AP_RUNTIME_TOKEN", raising=False)
    monkeypatch.delenv("AP_API_URL", raising=False)

    from action_platform_secrets.core.exception import Unauthorized

    with pytest.raises(Unauthorized):
        Secrets()


def test_clear_drops_the_cache():
    transport, secrets = build(CacheDefault())

    secrets.get("A")
    secrets.clear()
    secrets.get("A")

    assert transport.calls == ["A", "A"]


def test_not_found_is_never_cached():
    transport, secrets = build(CacheDefault())

    for _ in range(2):
        with pytest.raises(SecretNotFound):
            secrets.get("Z")

    assert transport.calls == ["Z", "Z"]
