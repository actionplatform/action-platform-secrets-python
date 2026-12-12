import pytest

from action_platform_secrets.core.exception import (
    InsecureUrl,
    SecretNotFound,
    Unauthorized,
    Unavailable,
)
from action_platform_secrets.providers import TransportHttp
from tests.stub import TOKEN, VALUES


def build(stub, token=TOKEN, retries=3):
    waits: list[float] = []
    transport = TransportHttp(
        url=stub.url,
        token=token,
        retries=retries,
        backoff=0.1,
        sleep=waits.append,
    )

    return transport, waits


def test_get(stub):
    transport, _ = build(stub)

    assert transport.get("DB_URL") == VALUES["DB_URL"]
    assert stub.requests == [
        ("/api/v1/runtime/secrets/DB_URL", f"Bearer {TOKEN}")
    ]


def test_list(stub):
    transport, _ = build(stub)

    assert transport.list() == VALUES


def test_name_is_quoted(stub):
    transport, _ = build(stub)

    with pytest.raises(SecretNotFound):
        transport.get("a/b c")

    assert stub.requests[0][0] == "/api/v1/runtime/secrets/a%2Fb%20c"


def test_not_found(stub):
    transport, _ = build(stub)

    with pytest.raises(SecretNotFound) as raised:
        transport.get("NOPE")

    assert raised.value.name == "NOPE"


def test_unauthorized(stub):
    transport, _ = build(stub, token="apsr_bad")

    with pytest.raises(Unauthorized):
        transport.list()


def test_retries_then_succeeds(stub):
    stub.script = [502, 503, 504]
    transport, waits = build(stub)

    assert transport.get("DB_URL") == VALUES["DB_URL"]
    assert len(stub.requests) == 4
    assert waits == [0.1, 0.2, 0.4]


def test_gives_up_after_the_retries(stub):
    stub.script = [503, 503, 503, 503, 503]
    transport, _ = build(stub, retries=2)

    with pytest.raises(Unavailable):
        transport.list()

    assert len(stub.requests) == 3


@pytest.mark.parametrize("status", [409, 429, 500])
def test_other_errors_are_not_retried(stub, status):
    stub.script = [status]
    transport, waits = build(stub)

    with pytest.raises(Unavailable):
        transport.list()

    assert len(stub.requests) == 1
    assert waits == []


def test_connection_refused():
    transport = TransportHttp(url="http://127.0.0.1:1", token="x")

    with pytest.raises(Unavailable):
        transport.list()


def test_redirect_is_not_followed(stub):
    stub.redirect = True
    transport, _ = build(stub)

    with pytest.raises(Unavailable):
        transport.list()

    assert [path for path, _ in stub.requests] == ["/api/v1/runtime/secrets"]


@pytest.mark.parametrize(
    "url",
    [
        "https://platform.example.com",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://[::1]:8000",
    ],
)
def test_allowed_urls(url):
    TransportHttp(url=url, token="x")


@pytest.mark.parametrize(
    "url",
    [
        "http://platform.example.com",
        "http://127.0.0.1.example.com",
        "ftp://platform.example.com",
        "platform.example.com",
        "https://",
        "",
    ],
)
def test_refused_urls(url):
    with pytest.raises(InsecureUrl):
        TransportHttp(url=url, token="x")
