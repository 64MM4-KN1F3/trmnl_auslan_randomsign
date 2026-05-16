"""TRMNL Auslan Random Sign — Main orchestrator.

Scrapes a random Auslan sign from signplanet.net and pushes it
to a TRMNL e-ink display via the webhook API.

Usage:
    # One-shot (for cron):
    python main.py

    # Continuous loop:
    python main.py --loop
"""

from __future__ import annotations

import logging
import random
import sys
import time

import httpx

from config import Config, ConfigError
from scraper import parse_random_page, parse_sign_detail
from trmnl_client import push_sign_to_trmnl

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# User-agent to identify our scraper politely
USER_AGENT = (
    "TRMNLAuslanPlugin/0.1 "
    "(+https://github.com/alexweatherley/trmnl_auslan_randomsign)"
)


def fetch_and_push_sign(webhook_url: str, base_url: str) -> bool:
    """Fetch a random sign from signplanet and push it to TRMNL.

    This is the core pipeline:
    1. Fetch the random signs page
    2. Parse out sign entries
    3. Pick the first sign
    4. Fetch the sign detail page
    5. Extract word, image, description
    6. Push to TRMNL webhook

    Args:
        webhook_url: TRMNL webhook URL for the private plugin.
        base_url: signplanet.net base URL.

    Returns:
        True if a sign was successfully pushed, False otherwise.
    """
    client = httpx.Client(
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
        timeout=30.0,
    )

    try:
        # Step 1: Fetch random signs page
        random_url = f"{base_url.rstrip('/')}/explore/sign/random"
        logger.info("Fetching random signs from %s", random_url)

        try:
            response = client.get(random_url)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error("Failed to fetch random signs page: %s", exc)
            return False

        # Step 2: Parse sign entries
        signs = parse_random_page(response.text, base_url=base_url)
        if not signs:
            logger.warning("No signs found on the random page")
            return False

        logger.info("Found %d signs, selecting first", len(signs))

        # Step 3: Pick the first sign
        sign_entry = signs[0]
        sign_url = sign_entry["url"]

        # Step 4: Fetch sign detail page
        logger.info("Fetching sign detail for '%s' at %s", sign_entry["word"], sign_url)

        try:
            detail_response = client.get(sign_url)
            detail_response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error("Failed to fetch sign detail page: %s", exc)
            return False

        # Step 5: Parse sign details
        sign_detail = parse_sign_detail(detail_response.text, sign_url=sign_url)
        logger.info(
            "Parsed sign: word='%s', image='%s', desc='%s'",
            sign_detail.word,
            sign_detail.image_url[:80] if sign_detail.image_url else "(none)",
            sign_detail.description[:60] if sign_detail.description else "(none)",
        )

        # Step 6: Push to TRMNL
        return push_sign_to_trmnl(webhook_url, sign_detail)

    finally:
        client.close()


def main():
    """Entry point for the CLI.

    Supports two modes:
    - One-shot (default): Fetch one sign and push, then exit.
    - Loop (--loop): Continuously fetch and push at the configured interval.
    """
    try:
        config = Config.from_env()
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        sys.exit(1)

    loop_mode = "--loop" in sys.argv

    if loop_mode:
        logger.info(
            "Starting in loop mode, refreshing every %d minutes",
            config.refresh_interval_minutes,
        )
        while True:
            success = fetch_and_push_sign(
                webhook_url=config.webhook_url,
                base_url=config.signplanet_base_url,
            )
            if success:
                logger.info("Sign pushed successfully ✓")
            else:
                logger.warning("Failed to push sign ✗")

            logger.info("Sleeping for %d minutes...", config.refresh_interval_minutes)
            time.sleep(config.refresh_interval_minutes * 60)
    else:
        logger.info("Running in one-shot mode")
        success = fetch_and_push_sign(
            webhook_url=config.webhook_url,
            base_url=config.signplanet_base_url,
        )
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
