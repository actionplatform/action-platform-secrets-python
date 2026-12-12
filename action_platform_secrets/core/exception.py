"""Exception module"""

MESSAGE_SECRET_NOT_FOUND = "Secret '{name}' is not applied to this scope."
MESSAGE_UNAUTHORIZED = (
    "The runtime token is missing, unknown or revoked. "
    "Set AP_RUNTIME_TOKEN or pass token= to Config."
)
MESSAGE_MISSING_TOKEN = (
    "No runtime token. Set AP_RUNTIME_TOKEN or pass token= to Config."
)
MESSAGE_MISSING_URL = "No platform URL. Set AP_API_URL or pass url= to Config."
MESSAGE_INSECURE_URL = (
    "Refusing to send the runtime token over a non-HTTPS URL: {url}. "
    "Use https://, or a loopback host such as localhost for development."
)
MESSAGE_UNAVAILABLE = "The secrets service is unavailable: {reason}"
MESSAGE_INVALID_RESPONSE = "The secrets service answered an unexpected body."


class SecretsError(Exception):
    """Base of every error the SDK raises."""


class SecretNotFound(SecretsError):
    def __init__(self, name: str):
        self.name = name
        super().__init__(MESSAGE_SECRET_NOT_FOUND.format(name=name))


class Unauthorized(SecretsError):
    def __init__(self, message: str = MESSAGE_UNAUTHORIZED):
        super().__init__(message)


class Unavailable(SecretsError):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(MESSAGE_UNAVAILABLE.format(reason=reason))


class InsecureUrl(SecretsError, ValueError):
    def __init__(self, url: str):
        self.url = url
        super().__init__(MESSAGE_INSECURE_URL.format(url=url))
