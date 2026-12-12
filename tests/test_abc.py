import pytest

from action_platform_secrets.abc import Cache, Transport


@pytest.mark.parametrize("abstract", [Transport, Cache])
def test_abstract_classes_cannot_be_built(abstract):
    with pytest.raises(TypeError):
        abstract()
