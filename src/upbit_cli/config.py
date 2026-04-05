"""Configuration loading for upbit-cli."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigurationError(ValueError):
    """Raised when the local Upbit configuration is incomplete."""


@dataclass
class UpbitConfig:
    """Runtime configuration for Upbit REST clients."""

    access_key: str | None = None
    secret_key: str | None = None
    base_url: str = "https://api.upbit.com"
    timeout_seconds: float = 10.0

    def __post_init__(self) -> None:
        load_dotenv()
        if self.access_key is None:
            self.access_key = os.environ.get("UPBIT_ACCESS_KEY") or None
        if self.secret_key is None:
            self.secret_key = os.environ.get("UPBIT_SECRET_KEY") or None

        base_url = os.environ.get("UPBIT_BASE_URL")
        if base_url:
            self.base_url = base_url.strip().rstrip("/")

        timeout_value = os.environ.get("UPBIT_TIMEOUT_SECONDS")
        if timeout_value:
            try:
                self.timeout_seconds = float(timeout_value)
            except ValueError as exc:
                raise ConfigurationError("UPBIT_TIMEOUT_SECONDS must be a number") from exc

    def require_auth(self) -> None:
        """Ensure that the config includes authenticated exchange credentials."""

        if self.access_key and self.secret_key:
            return
        raise ConfigurationError("UPBIT_ACCESS_KEY and UPBIT_SECRET_KEY are required")


def load_config(*, require_auth: bool = False) -> UpbitConfig:
    """Load configuration from the environment."""

    config = UpbitConfig()
    if require_auth:
        config.require_auth()
    return config
