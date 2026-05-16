"""Tests for the main orchestrator."""

from pathlib import Path
from unittest.mock import patch, MagicMock

import httpx
import pytest
import respx

from main import fetch_and_push_sign
from scraper import SignDetail


FIXTURES = Path(__file__).parent / "fixtures"
WEBHOOK_URL = "https://trmnl.com/api/custom_plugins/test_uuid_123"
BASE_URL = "https://signplanet.net"


class TestFetchAndPushSign:
    """Test the end-to-end orchestration of scraping + pushing."""

    @respx.mock
    def test_full_pipeline_success(self):
        """Scrapes random page, fetches detail, pushes to TRMNL."""
        random_html = (FIXTURES / "random_page.html").read_text()
        detail_html = (FIXTURES / "sign_detail.html").read_text()

        # Mock signplanet requests
        respx.get(f"{BASE_URL}/explore/sign/random").mock(
            return_value=httpx.Response(200, text=random_html)
        )
        respx.get(f"{BASE_URL}/sign/585").mock(
            return_value=httpx.Response(200, text=detail_html)
        )
        # Mock TRMNL webhook
        trmnl_route = respx.post(WEBHOOK_URL).mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        result = fetch_and_push_sign(
            webhook_url=WEBHOOK_URL,
            base_url=BASE_URL,
        )

        assert result is True
        assert trmnl_route.called

    @respx.mock
    def test_scrape_failure_returns_false(self):
        """Returns False when scraping the random page fails."""
        respx.get(f"{BASE_URL}/explore/sign/random").mock(
            return_value=httpx.Response(500)
        )

        result = fetch_and_push_sign(
            webhook_url=WEBHOOK_URL,
            base_url=BASE_URL,
        )

        assert result is False

    @respx.mock
    def test_empty_signs_returns_false(self):
        """Returns False when no signs are found on the page."""
        empty_html = (FIXTURES / "random_page_empty.html").read_text()
        respx.get(f"{BASE_URL}/explore/sign/random").mock(
            return_value=httpx.Response(200, text=empty_html)
        )

        result = fetch_and_push_sign(
            webhook_url=WEBHOOK_URL,
            base_url=BASE_URL,
        )

        assert result is False

    @respx.mock
    def test_detail_fetch_failure_returns_false(self):
        """Returns False when fetching the sign detail page fails."""
        random_html = (FIXTURES / "random_page.html").read_text()
        respx.get(f"{BASE_URL}/explore/sign/random").mock(
            return_value=httpx.Response(200, text=random_html)
        )
        respx.get(f"{BASE_URL}/sign/585").mock(
            return_value=httpx.Response(404)
        )

        result = fetch_and_push_sign(
            webhook_url=WEBHOOK_URL,
            base_url=BASE_URL,
        )

        assert result is False
