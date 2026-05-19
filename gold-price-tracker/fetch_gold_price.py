#!/usr/bin/env python3
"""Fetch the current gold price and append it with a timestamp to gold_price.log."""

import os
import sys
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gold_price.log")

GOLD_PRICE_URL = "https://www.kitco.com/gold-price-today-usa/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def fetch_gold_price() -> str:
    """Scrape the current gold spot price (USD/oz) from Kitco."""
    resp = requests.get(GOLD_PRICE_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # Kitco renders spot price in an element with class containing 'spot-price'
    # Try multiple selectors for resilience
    selectors = [
        "span.spot-price--price",
        "[class*='spot-price'] [class*='price']",
        "div.price",
    ]
    for sel in selectors:
        tag = soup.select_one(sel)
        if tag and tag.get_text(strip=True):
            return tag.get_text(strip=True)

    # Fallback: look for a meta tag or any prominent price-like text
    for tag in soup.find_all(["span", "div", "td"]):
        text = tag.get_text(strip=True)
        # Match patterns like "$3,245.30" or "3,245.30"
        if text and len(text) < 15:
            cleaned = text.replace("$", "").replace(",", "")
            try:
                val = float(cleaned)
                if 500 < val < 50000:  # reasonable gold price range
                    return text
            except ValueError:
                continue

    raise RuntimeError("Could not find gold price on the page")


def log_price(price: str, log_path: str = LOG_FILE) -> str:
    """Append a timestamped price entry to the log file and return the line."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"{ts} | Gold Price (USD/oz): {price}"
    with open(log_path, "a") as f:
        f.write(line + "\n")
    return line


def main() -> None:
    try:
        price = fetch_gold_price()
        entry = log_price(price)
        print(entry)
    except Exception as exc:
        print(f"Error fetching gold price: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
