"""Tests for the scraper module."""

from pathlib import Path

import pytest

from scraper import SignDetail, parse_random_page, parse_sign_detail


FIXTURES = Path(__file__).parent / "fixtures"


class TestParseRandomPage:
    """Test extraction of sign links from the random signs page HTML."""

    def test_extracts_signs_from_html(self):
        """Parses sign names and IDs from the random page HTML."""
        html = (FIXTURES / "random_page.html").read_text()
        signs = parse_random_page(html, base_url="https://signplanet.net")

        assert len(signs) >= 3
        first = signs[0]
        assert first["word"] == "please"
        assert first["sign_id"] == "585"
        assert first["url"] == "https://signplanet.net/sign/585"

    def test_extracts_multiple_signs(self):
        """All signs on the page are extracted."""
        html = (FIXTURES / "random_page.html").read_text()
        signs = parse_random_page(html, base_url="https://signplanet.net")

        words = [s["word"] for s in signs]
        assert "please" in words
        assert "star" in words
        assert "beer" in words

    def test_empty_page_returns_empty_list(self):
        """An empty/invalid page returns an empty list."""
        html = (FIXTURES / "random_page_empty.html").read_text()
        signs = parse_random_page(html, base_url="https://signplanet.net")
        assert signs == []

    def test_handles_garbage_html(self):
        """Completely invalid HTML doesn't crash, returns empty list."""
        signs = parse_random_page("<not>valid", base_url="https://signplanet.net")
        assert signs == []


class TestParseSignDetail:
    """Test extraction of sign details from a sign detail page."""

    def test_extracts_word(self):
        """Parses the English word from the page title."""
        html = (FIXTURES / "sign_detail.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/585")

        assert isinstance(detail, SignDetail)
        assert detail.word == "please"

    def test_extracts_description(self):
        """Parses the sign description from og:description meta tag."""
        html = (FIXTURES / "sign_detail.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/585")

        assert "hand flat" in detail.description
        assert "fingertips touching chin" in detail.description

    def test_extracts_image_url(self):
        """Parses the sign image URL from og:image meta tag."""
        html = (FIXTURES / "sign_detail.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/585")

        assert detail.image_url == "https://signplanet.net/images/signs/585_please.png"

    def test_preserves_sign_url(self):
        """The sign URL is preserved in the result."""
        html = (FIXTURES / "sign_detail.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/585")

        assert detail.sign_url == "https://signplanet.net/sign/585"

    def test_minimal_page_has_word(self):
        """A page with minimal metadata still extracts the word."""
        html = (FIXTURES / "sign_detail_minimal.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/999")

        assert detail.word == "unknown"

    def test_minimal_page_empty_description(self):
        """A page without og:description returns empty description."""
        html = (FIXTURES / "sign_detail_minimal.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/999")

        assert detail.description == ""

    def test_minimal_page_empty_image(self):
        """A page without og:image returns empty image_url."""
        html = (FIXTURES / "sign_detail_minimal.html").read_text()
        detail = parse_sign_detail(html, sign_url="https://signplanet.net/sign/999")

        assert detail.image_url == ""
