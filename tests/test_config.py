"""Tests for the config module."""

import os
from unittest.mock import patch

import pytest

from config import Config, ConfigError


class TestConfig:
    """Test configuration loading from environment variables."""

    def test_valid_config_from_env(self):
        """Config loads successfully when TRMNL_WEBHOOK_URL is set."""
        env = {"TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123"}
        with patch.dict(os.environ, env, clear=False):
            cfg = Config.from_env()
            assert cfg.webhook_url == "https://trmnl.com/api/custom_plugins/abc123"

    def test_missing_webhook_url_raises(self):
        """Config raises ConfigError when TRMNL_WEBHOOK_URL is missing."""
        env = {}
        with patch.dict(os.environ, env, clear=True):
            with pytest.raises(ConfigError, match="TRMNL_WEBHOOK_URL"):
                Config.from_env()

    def test_default_refresh_interval(self):
        """Default refresh interval is 15 minutes."""
        env = {"TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123"}
        with patch.dict(os.environ, env, clear=False):
            cfg = Config.from_env()
            assert cfg.refresh_interval_minutes == 15

    def test_custom_refresh_interval(self):
        """Refresh interval can be overridden via env var."""
        env = {
            "TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123",
            "REFRESH_INTERVAL_MINUTES": "30",
        }
        with patch.dict(os.environ, env, clear=False):
            cfg = Config.from_env()
            assert cfg.refresh_interval_minutes == 30

    def test_default_base_url(self):
        """Default signplanet base URL is correct."""
        env = {"TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123"}
        with patch.dict(os.environ, env, clear=False):
            cfg = Config.from_env()
            assert cfg.signplanet_base_url == "https://signplanet.net"

    def test_custom_base_url(self):
        """Signplanet base URL can be overridden."""
        env = {
            "TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123",
            "SIGNPLANET_BASE_URL": "https://custom.example.com",
        }
        with patch.dict(os.environ, env, clear=False):
            cfg = Config.from_env()
            assert cfg.signplanet_base_url == "https://custom.example.com"

    def test_invalid_refresh_interval_raises(self):
        """Non-integer refresh interval raises ConfigError."""
        env = {
            "TRMNL_WEBHOOK_URL": "https://trmnl.com/api/custom_plugins/abc123",
            "REFRESH_INTERVAL_MINUTES": "not_a_number",
        }
        with patch.dict(os.environ, env, clear=False):
            with pytest.raises(ConfigError, match="REFRESH_INTERVAL_MINUTES"):
                Config.from_env()
