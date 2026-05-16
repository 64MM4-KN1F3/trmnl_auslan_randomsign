"""Tests for the TRMNL webhook client module."""

import httpx
import pytest
import respx

from scraper import SignDetail
from trmnl_client import push_sign_to_trmnl, build_merge_variables


WEBHOOK_URL = "https://trmnl.com/api/custom_plugins/test_uuid_123"


@pytest.fixture
def sample_sign():
    """A sample SignDetail for testing."""
    return SignDetail(
        word="please",
        image_url="https://signplanet.net/images/signs/585_please.png",
        description="Start with hand flat, fingertips touching chin.",
        sign_url="https://signplanet.net/sign/585",
    )


class TestBuildMergeVariables:
    """Test the merge variable payload construction."""

    def test_contains_word(self, sample_sign):
        """Merge variables include the English word."""
        mv = build_merge_variables(sample_sign)
        assert mv["word"] == "please"

    def test_contains_image_url(self, sample_sign):
        """Merge variables include the sign image URL."""
        mv = build_merge_variables(sample_sign)
        assert mv["image_url"] == "https://signplanet.net/images/signs/585_please.png"

    def test_contains_description(self, sample_sign):
        """Merge variables include the sign description."""
        mv = build_merge_variables(sample_sign)
        assert "hand flat" in mv["description"]

    def test_contains_sign_url(self, sample_sign):
        """Merge variables include the link back to signplanet."""
        mv = build_merge_variables(sample_sign)
        assert mv["sign_url"] == "https://signplanet.net/sign/585"

    def test_word_is_title_case(self, sample_sign):
        """The word is formatted in title case for display."""
        mv = build_merge_variables(sample_sign)
        assert mv["word_display"] == "Please"


class TestPushSignToTrmnl:
    """Test the TRMNL webhook POST request."""

    @respx.mock
    def test_successful_push(self, sample_sign):
        """A successful POST returns True."""
        route = respx.post(WEBHOOK_URL).mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        result = push_sign_to_trmnl(WEBHOOK_URL, sample_sign)

        assert result is True
        assert route.called
        request = route.calls[0].request
        # Verify payload structure
        import json

        body = json.loads(request.content)
        assert "merge_variables" in body
        assert body["merge_variables"]["word"] == "please"

    @respx.mock
    def test_failed_push_returns_false(self, sample_sign):
        """A failed POST (non-2xx) returns False."""
        respx.post(WEBHOOK_URL).mock(
            return_value=httpx.Response(500, json={"error": "server error"})
        )

        result = push_sign_to_trmnl(WEBHOOK_URL, sample_sign)

        assert result is False

    @respx.mock
    def test_rate_limited_returns_false(self, sample_sign):
        """A 429 rate-limited response returns False."""
        respx.post(WEBHOOK_URL).mock(
            return_value=httpx.Response(429, json={"error": "rate limited"})
        )

        result = push_sign_to_trmnl(WEBHOOK_URL, sample_sign)

        assert result is False

    @respx.mock
    def test_network_error_returns_false(self, sample_sign):
        """A network error returns False without crashing."""
        respx.post(WEBHOOK_URL).mock(side_effect=httpx.ConnectError("connection refused"))

        result = push_sign_to_trmnl(WEBHOOK_URL, sample_sign)

        assert result is False
