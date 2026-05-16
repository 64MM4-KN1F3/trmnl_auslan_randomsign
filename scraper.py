"""Scraper for signplanet.net Auslan sign data.

Parses HTML from the random signs page and individual sign detail pages
to extract sign words, descriptions, and instructional images.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup


@dataclass(frozen=True)
class SignDetail:
    """Details of a single Auslan sign.

    Attributes:
        word: The English word for the sign.
        image_url: URL to the instructional sign image.
        description: Text description of how to perform the sign.
        sign_url: Link back to the sign's page on signplanet.net.
    """

    word: str
    image_url: str
    description: str
    sign_url: str


def parse_random_page(html: str, base_url: str) -> list[dict]:
    """Parse the signplanet random signs page and extract sign entries.

    Looks for links to individual sign pages (pattern: /sign/{id})
    and their associated word labels.

    Args:
        html: Raw HTML content of the random signs page.
        base_url: Base URL for constructing absolute sign URLs.

    Returns:
        List of dicts with keys: word, sign_id, url.
        Empty list if no signs are found.
    """
    soup = BeautifulSoup(html, "lxml")
    signs: list[dict] = []
    seen_ids: set[str] = set()

    # Strategy 1: Look for links matching /sign/{id} pattern
    sign_pattern = re.compile(r"/sign/(\d+)$")

    for link in soup.find_all("a", href=sign_pattern):
        href = link.get("href", "")
        match = sign_pattern.search(href)
        if not match:
            continue

        sign_id = match.group(1)
        if sign_id in seen_ids:
            continue
        seen_ids.add(sign_id)

        # Try to find the word from the link text, card title, or surrounding context
        word = _extract_word_from_link(link)
        if not word:
            continue

        # Build absolute URL
        url = f"{base_url.rstrip('/')}/sign/{sign_id}"
        signs.append({"word": word, "sign_id": sign_id, "url": url})

    return signs


def _extract_word_from_link(link_element) -> str:
    """Extract the sign word from a link element and its context.

    Tries multiple strategies:
    1. Card title sibling (e.g. <h5 class="card-title">word</h5>)
    2. Link text itself (cleaned of 'More Info' suffix)
    3. Alt text from adjacent image

    Args:
        link_element: BeautifulSoup Tag for the <a> element.

    Returns:
        The extracted word, or empty string if not found.
    """
    # Strategy 1: Look for a card-title in the same parent container
    parent = link_element.find_parent(["div", "li", "article"])
    if parent:
        title_el = parent.find(class_="card-title")
        if title_el and title_el.get_text(strip=True):
            return title_el.get_text(strip=True).lower()

        # Also try any img alt text in the parent
        img = parent.find("img")
        if img and img.get("alt"):
            return img["alt"].strip().lower()

    # Strategy 2: Clean the link text
    text = link_element.get_text(strip=True)
    # Remove common suffixes like "More Info"
    text = re.sub(r"\s*More\s*Info\s*$", "", text, flags=re.IGNORECASE).strip()
    if text:
        return text.lower()

    return ""


def parse_sign_detail(html: str, sign_url: str) -> SignDetail:
    """Parse a sign detail page and extract sign information.

    Extracts:
    - Word from the page title ("Sign for {word}")
    - Description from og:description meta tag
    - Image URL from og:image meta tag, falling back to first sign image

    Args:
        html: Raw HTML content of the sign detail page.
        sign_url: The URL of this sign page (preserved in result).

    Returns:
        A SignDetail dataclass with the extracted information.
    """
    soup = BeautifulSoup(html, "lxml")

    word = _extract_word_from_title(soup)
    description = _extract_meta_content(soup, "og:description")
    image_url = _extract_meta_content(soup, "og:image")

    # Fallback: look for sign images in the page body
    if not image_url:
        image_url = _find_sign_image(soup)

    return SignDetail(
        word=word,
        image_url=image_url,
        description=description,
        sign_url=sign_url,
    )


def _extract_word_from_title(soup: BeautifulSoup) -> str:
    """Extract the sign word from the page title.

    Expected format: "Sign for {word}" or "Auslan Sign for {word}".

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        The extracted word in lowercase, or empty string.
    """
    # Try <title> tag first
    title_tag = soup.find("title")
    if title_tag:
        title_text = title_tag.get_text(strip=True)
        match = re.search(r"(?:Sign\s+for\s+)(.+)", title_text, re.IGNORECASE)
        if match:
            return match.group(1).strip().lower()

    # Try <h1> tag
    h1 = soup.find("h1")
    if h1:
        h1_text = h1.get_text(strip=True)
        match = re.search(r"(?:Sign\s+for\s+)(.+)", h1_text, re.IGNORECASE)
        if match:
            return match.group(1).strip().lower()

    return ""


def _extract_meta_content(soup: BeautifulSoup, property_name: str) -> str:
    """Extract content from a meta tag by property or name attribute.

    Args:
        soup: Parsed BeautifulSoup document.
        property_name: The property or name attribute to search for.

    Returns:
        The meta tag's content value, or empty string if not found.
    """
    # Try property attribute (Open Graph)
    tag = soup.find("meta", attrs={"property": property_name})
    if tag and tag.get("content"):
        return tag["content"].strip()

    # Try name attribute
    tag = soup.find("meta", attrs={"name": property_name})
    if tag and tag.get("content"):
        return tag["content"].strip()

    return ""


def _find_sign_image(soup: BeautifulSoup) -> str:
    """Find a sign image in the page body as a fallback.

    Looks for img tags with 'sign' in the class name, alt text, or src.

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        The image URL, or empty string if not found.
    """
    # Look for images with sign-related attributes
    for img in soup.find_all("img"):
        classes = " ".join(img.get("class", []))
        alt = img.get("alt", "")
        src = img.get("src", "")

        if "sign" in classes.lower() or "sign" in alt.lower() or "sign" in src.lower():
            return src

    return ""
