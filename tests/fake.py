from action_platform_secrets.abc.transport import Transport
from action_platform_secrets.core.exception import SecretNotFound


class FakeTransport(Transport):
    def __init__(self, values: dict[str, str]):
        super().__init__()
        self.values = values
        self.calls: list[str] = []

    def get(self, name: str) -> str:
        self.calls.append(name)

        if name not in self.values:
            raise SecretNotFound(name)

        return self.values[name]

    def list(self) -> dict[str, str]:
        self.calls.append("*")

        return dict(self.values)
