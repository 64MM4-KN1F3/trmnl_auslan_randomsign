"""Configuration management for the TRMNL Auslan Random Sign plugin.

Loads settings from environment variables with sensible defaults.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


class ConfigError(Exception):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class Config:
    """Immutable configuration for the plugin.

    Attributes:
        webhook_url: TRMNL webhook endpoint URL for the private plugin.
        refresh_interval_minutes: How often to push a new sign (minutes).
        signplanet_base_url: Base URL for signplanet.net.
    """

    webhook_url: str
    refresh_interval_minutes: int = 15
    signplanet_base_url: str = "https://signplanet.net"

    @classmethod
    def from_env(cls) -> Config:
        """Load configuration from environment variables.

        Required:
            TRMNL_WEBHOOK_URL: The webhook URL from your TRMNL private plugin.

        Optional:
            REFRESH_INTERVAL_MINUTES: Minutes between sign updates (default: 15).
            SIGNPLANET_BASE_URL: Override the signplanet base URL (default: https://signplanet.net).

        Raises:
            ConfigError: If required variables are missing or values are invalid.
        """
        webhook_url = os.environ.get("TRMNL_WEBHOOK_URL", "").strip()
        if not webhook_url:
            raise ConfigError(
                "TRMNL_WEBHOOK_URL environment variable is required. "
                "Get your webhook URL from your TRMNL private plugin settings."
            )

        refresh_raw = os.environ.get("REFRESH_INTERVAL_MINUTES", "15").strip()
        try:
            refresh_interval = int(refresh_raw)
        except ValueError:
            raise ConfigError(
                f"REFRESH_INTERVAL_MINUTES must be an integer, got: '{refresh_raw}'"
            )

        base_url = os.environ.get(
            "SIGNPLANET_BASE_URL", "https://signplanet.net"
        ).strip()

        return cls(
            webhook_url=webhook_url,
            refresh_interval_minutes=refresh_interval,
            signplanet_base_url=base_url,
        )
