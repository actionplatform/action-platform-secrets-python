# action-platform-secrets

Python SDK for the Action Platform Secrets service. An application reads the secrets applied to its scope at runtime, through the platform, with a runtime token.

Standard library only. Python 3.11+.

## Install

```bash
pip install action-platform-secrets
```

## Configure

Issue a runtime token for the app and scope (`action-platform secrets issue prod --name web`; the token starts with `apsr_` and is shown once) and give the application two environment variables:

| Variable | Meaning |
|----------|---------|
| `AP_RUNTIME_TOKEN` | the runtime token |
| `AP_API_URL` | the platform base URL, for example `https://platform.example.com` |

## Use

```python
from action_platform_secrets import Secrets

secrets = Secrets()

secrets.get("DB_URL")
secrets.all()
```

`get` returns one value; `all` returns every secret applied to the token's scope as a dict. Both read through the platform (`GET /api/v1/runtime/secrets[/{name}]`, `Authorization: Bearer <token>`), never from the backend that stores the value.

`AP_API_URL` must be `https://`. A plain `http://` URL is refused with `InsecureUrl` so the runtime token never travels in clear text; loopback hosts (`localhost`, `127.0.0.1`, `::1`) are exempt for development.

## Cache

Read values are kept in the memory of the process, never on disk, for 60 seconds by default: `get` and `all` both fill it, and a secret that was not found is never stored. The cache is thread-safe and dies with the process. `Secrets.clear()` drops it on demand, for example after a rotation. To keep nothing in memory, use `CacheNone`.

Change the TTL or turn the cache off with `Config`:

```python
from action_platform_secrets import Config, Secrets
from action_platform_secrets.providers import CacheDefault, CacheNone

Secrets(Config(cache=CacheDefault(ttl=30)))
Secrets(Config(cache=CacheNone()))

secrets = Secrets()
secrets.get("DB_URL")
secrets.clear()
```

## Errors

Every error derives from `SecretsError`.

| Error | When |
|-------|------|
| `InsecureUrl` | the platform URL is not HTTPS and not a loopback host |
| `SecretNotFound` | the secret is not applied to the token's scope (404) |
| `Unauthorized` | the token is missing, unknown or revoked (401), or not set |
| `Unavailable` | the platform cannot answer: backend failure (502), service disabled (409), rate limit (429), network error, or `AP_API_URL` not set |

502, 503 and 504 are retried up to three times with a doubling wait before `Unavailable` is raised. The platform allows 120 reads a minute per token; the cache keeps a busy application under it.

```python
from action_platform_secrets.core.exception import SecretNotFound

try:
    Secrets().get("DB_URL")
except SecretNotFound:
    ...
```

## Extend

`Secrets` does no I/O itself: it delegates to the `Transport` and `Cache` of its `Config`. Implement the ABCs in `action_platform_secrets.abc` to replace either.

```python
from action_platform_secrets import Config, Secrets
from action_platform_secrets.abc import Transport


class TransportMemory(Transport):
    def __init__(self, values):
        self.values = values

    def get(self, name):
        return self.values[name]

    def list(self):
        return dict(self.values)


Secrets(Config(transport=TransportMemory({"DB_URL": "sqlite://"})))
```

`repr` of `Config` and `TransportHttp` never prints the token.

## Layout

```
action_platform_secrets/
├── abc/         Transport, Cache
├── providers/   TransportHttp, CacheDefault, CacheNone
└── core/        Config, Secrets, exceptions
```

## Develop

```bash
poetry install --with dev,code-quality
poetry run pytest
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy --config-file .code_quality/mypy.ini .
```

## Publish

Releasing does not publish. The platform deploys a release to a scope by dispatching `.github/workflows/publish.yml` on the tag; the workflow uploads to PyPI with trusted publishing.
