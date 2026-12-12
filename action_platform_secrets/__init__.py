"""Action Platform Secrets SDK."""

__version__ = "0.2.0"
__description__ = "Python SDK for the Action Platform Secrets service"

from .core.config import Config
from .core.secrets import Secrets

__all__ = ["Config", "Secrets"]
