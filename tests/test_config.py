import pytest

from action_platform_secrets import Config
from action_platform_secrets.core.exception import (
    InsecureUrl,
    Unauthorized,
    Unavailable,
)
from action_platform_secrets.providers import CacheDefault, TransportHttp
from tests.fake import FakeTransport


def test_defaults_read_the_environment(monkeypatch):
    monkeypatch.setenv("AP_RUNTIME_TOKEN", "apsr_env")
    monkeypatch.setenv("AP_API_URL", "https://host.example.com")

    config = Config()

    assert isinstance(config.transport, TransportHttp)
    assert isinstance(config.cache, CacheDefault)


def test_arguments_win_over_the_environment(monkeypatch):
    monkeypatch.setenv("AP_RUNTIME_TOKEN", "apsr_env")
    monkeypatch.setenv("AP_API_URL", "https://env")

    config = Config(token="apsr_arg", url="https://arg")

    assert "https://arg" in repr(config)


def test_missing_token(monkeypatch):
    monkeypatch.delenv("AP_RUNTIME_TOKEN", raising=False)

    with pytest.raises(Unauthorized):
        Config(url="https://host.example.com")


def test_missing_url(monkeypatch):
    monkeypatch.delenv("AP_API_URL", raising=False)

    with pytest.raises(Unavailable):
        Config(token="apsr_x")


def test_given_transport_needs_no_environment(monkeypatch):
    monkeypatch.delenv("AP_RUNTIME_TOKEN", raising=False)
    monkeypatch.delenv("AP_API_URL", raising=False)

    transport = FakeTransport({})

    assert Config(transport=transport).transport is transport


def test_repr_never_prints_the_token():
    config = Config(token="apsr_secret_value", url="https://host.example.com")

    assert "apsr_secret_value" not in repr(config)
    assert "apsr_secret_value" not in repr(config.transport)


def test_config_refuses_a_plain_http_url():
    with pytest.raises(InsecureUrl):
        Config(token="apsr_x", url="http://platform.example.com")
