from action_platform_secrets_python import hello


def test_hello_default():
    assert hello() == "hello, world"


def test_hello_name():
    assert hello("ana") == "hello, ana"
