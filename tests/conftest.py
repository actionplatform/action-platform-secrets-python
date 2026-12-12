import pytest

from tests.stub import Stub


@pytest.fixture
def stub():
    server = Stub()
    server.start()

    yield server

    server.stop()
