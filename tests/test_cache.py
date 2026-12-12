import threading

from action_platform_secrets.providers import CacheDefault, CacheNone


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_default_returns_a_posted_value():
    cache = CacheDefault()

    cache.post("a", "1")

    assert cache.get("a") == "1"
    assert cache.get("b") is None


def test_default_expires_after_the_ttl():
    clock = Clock()
    cache = CacheDefault(ttl=10, clock=clock)

    cache.post("a", "1")
    clock.now = 9.9

    assert cache.get("a") == "1"

    clock.now = 10

    assert cache.get("a") is None


def test_default_clear():
    cache = CacheDefault()

    cache.post("a", "1")
    cache.clear()

    assert cache.get("a") is None


def test_default_is_thread_safe():
    cache = CacheDefault()

    def work(n):
        for i in range(200):
            cache.post(f"{n}-{i}", "v")
            cache.get(f"{n}-{i}")

    threads = [threading.Thread(target=work, args=(n,)) for n in range(8)]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    assert cache.get("7-199") == "v"


def test_none_never_keeps():
    cache = CacheNone()

    cache.post("a", "1")
    cache.clear()

    assert cache.get("a") is None
