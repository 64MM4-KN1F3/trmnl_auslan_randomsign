"""TRMNL webhook client for pushing sign data.

Sends merge variables to a TRMNL private plugin webhook endpoint,
which TRMNL uses to render the sign on the e-ink display.
"""

from __future__ import annotations

import json
import logging

import httpx

from scraper import SignDetail

logger = logging.getLogger(__name__)


def build_merge_variables(sign: SignDetail) -> dict:
    """Build the merge_variables payload for a TRMNL webhook.

    Constructs a flat dictionary of template variables that TRMNL's
    Liquid templating engine can interpolate into the plugin markup.

    Args:
        sign: The sign details to include.

    Returns:
        Dictionary of merge variable key-value pairs.
    """
    return {
        "word": sign.word,
        "word_display": sign.word.title(),
        "image_url": sign.image_url,
        "description": sign.description,
        "sign_url": sign.sign_url,
    }


def push_sign_to_trmnl(webhook_url: str, sign: SignDetail) -> bool:
    """Push sign data to a TRMNL private plugin via webhook.

    Sends a POST request with merge_variables containing the sign's
    word, image URL, description, and source link.

    Args:
        webhook_url: The TRMNL webhook URL (includes plugin UUID).
        sign: The sign details to push.

    Returns:
        True if the push was successful (2xx response), False otherwise.
    """
    payload = {"merge_variables": build_merge_variables(sign)}

    try:
        response = httpx.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30.0,
        )

        if response.is_success:
            logger.info("Successfully pushed sign '%s' to TRMNL", sign.word)
            return True

        logger.warning(
            "TRMNL webhook returned %d: %s",
            response.status_code,
            response.text[:200],
        )
        return False

    except httpx.HTTPError as exc:
        logger.error("Failed to push to TRMNL: %s", exc)
        return False
