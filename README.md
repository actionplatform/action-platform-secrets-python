# action-platform-secrets-python

Poetry package

## Install

```bash
pip install action-platform-secrets-python
```

## Usage

```python
from action_platform_secrets_python import hello

hello("ana")  # "hello, ana"
```

## Develop

```bash
poetry install --with dev,code-quality
poetry run pytest
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy --config-file .code_quality/mypy.ini .
```

## Layout

```
action_platform_secrets_python/
├── __init__.py      # version + public API
└── hello.py         # hello() — dummy
tests/
```

## Publish

Releasing does not publish. The platform deploys a release to a scope by dispatching `.github/workflows/publish.yml` on the tag; a scope of criticality `test` publishes to TestPyPI, any other to PyPI. The workflow uploads with trusted publishing — register the repository as a trusted publisher on PyPI and TestPyPI once. `platform.toml` declares the target.
