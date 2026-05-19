"""Tests for fetch_gold_price module."""

import os
import tempfile

import pytest

from fetch_gold_price import fetch_gold_price, log_price


def test_log_price_creates_and_appends():
    """Verify that log_price writes a correctly-formatted line to the log file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
        log_path = f.name

    try:
        line1 = log_price("$3,245.30", log_path=log_path)
        assert "Gold Price (USD/oz): $3,245.30" in line1
        assert "UTC" in line1

        line2 = log_price("$3,250.00", log_path=log_path)

        with open(log_path) as f:
            lines = f.readlines()
        assert len(lines) == 2, "Log file should contain exactly two entries"
        assert "$3,245.30" in lines[0]
        assert "$3,250.00" in lines[1]
    finally:
        os.unlink(log_path)


def test_fetch_gold_price_returns_value():
    """Integration test: actually fetch the gold price and verify it looks valid."""
    price = fetch_gold_price()
    assert price, "Price should not be empty"
    cleaned = price.replace("$", "").replace(",", "")
    val = float(cleaned)
    assert 500 < val < 50000, f"Price {val} outside reasonable range"


def test_end_to_end_log_update():
    """Fetch the live price, log it, and verify the file was updated."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
        log_path = f.name

    try:
        price = fetch_gold_price()
        entry = log_price(price, log_path=log_path)

        assert os.path.getsize(log_path) > 0, "Log file should not be empty"
        with open(log_path) as f:
            content = f.read()
        assert "Gold Price (USD/oz):" in content
        assert "UTC" in content
    finally:
        os.unlink(log_path)
