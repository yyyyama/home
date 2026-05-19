# Gold Price Tracker

A simple Python script that scrapes the current gold spot price from [Kitco](https://www.kitco.com/gold-price-today-usa/) and logs it with a UTC timestamp.

## Setup

```bash
pip install requests beautifulsoup4 pytest
```

## Usage

```bash
python fetch_gold_price.py
```

Each run appends a line to `gold_price.log`:

```
2026-05-19 23:30:00 UTC | Gold Price (USD/oz): $3,245.30
```

## Tests

```bash
pytest test_fetch_gold_price.py -v
```

## Scheduled Execution

This script is configured to run every hour via a Devin scheduled session.
