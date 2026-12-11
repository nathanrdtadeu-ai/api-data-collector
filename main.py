#!/usr/bin/env python3
"""
API Data Collector — USD/EUR/BRL exchange rates
================================================

Fetches daily exchange rates from the free Frankfurter API
(https://api.frankfurter.dev/v1), no API key required,
cleans the data and saves it to data/rates.csv.

Usage:
    python3 main.py

Output:
    data/rates.csv  — columns: date,base,currency,rate
"""

import csv
import json
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

API_BASE = "https://api.frankfurter.dev/v1"
BASE_CURRENCY = "USD"
CURRENCIES = ["EUR", "BRL"]
DAYS_OF_HISTORY = 7  # latest day + previous 6 days
TIMEOUT_SECONDS = 15

OUTPUT_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "rates.csv"


def fetch_json(url):
    """Fetch JSON from a URL, with a timeout and clear errors."""
    request = urllib.request.Request(url, headers={"User-Agent": "api-data-collector/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"API returned HTTP {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error while calling {url}: {exc.reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError(f"Request timed out after {TIMEOUT_SECONDS}s: {url}") from exc


def fetch_history():
    """Fetch the last DAYS_OF_HISTORY days of rates.

    Returns a list of dicts: {"date": ..., "base": ..., "currency": ..., "rate": ...}
    Falls back to the latest rates only if the history endpoint fails.
    """
    end = date.today()
    start = end - timedelta(days=DAYS_OF_HISTORY - 1)
    symbols = ",".join(CURRENCIES)
    url = f"{API_BASE}/{start}..{end}?base={BASE_CURRENCY}&symbols={symbols}"

    try:
        data = fetch_json(url)
    except RuntimeError as exc:
        print(f"Warning: history request failed ({exc}), using latest rates only.", file=sys.stderr)
        return fetch_latest()

    rows = []
    for day, rates in sorted(data.get("rates", {}).items()):
        for currency in CURRENCIES:
            if currency in rates:
                rows.append({
                    "date": day,
                    "base": data.get("base", BASE_CURRENCY),
                    "currency": currency,
                    "rate": rates[currency],
                })
    if not rows:
        raise RuntimeError("API returned no rates for the requested period.")
    return rows


def fetch_latest():
    """Fetch only the latest rates (fallback)."""
    symbols = ",".join(CURRENCIES)
    data = fetch_json(f"{API_BASE}/latest?base={BASE_CURRENCY}&symbols={symbols}")
    day = data.get("date", date.today().isoformat())
    return [
        {"date": day, "base": data.get("base", BASE_CURRENCY),
         "currency": currency, "rate": rate}
        for currency, rate in sorted(data.get("rates", {}).items())
    ]


def save_csv(rows):
    """Save cleaned rows to data/rates.csv."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["date", "base", "currency", "rate"])
        writer.writeheader()
        writer.writerows(rows)
    return OUTPUT_FILE


def print_summary(rows):
    """Print a short human-readable summary."""
    dates = sorted({row["date"] for row in rows})
    latest_date = dates[-1]
    latest = {row["currency"]: row["rate"] for row in rows if row["date"] == latest_date}
    print(f"Base currency: {BASE_CURRENCY}")
    print(f"Period: {dates[0]} to {latest_date} ({len(dates)} days)")
    print(f"Rows saved: {len(rows)} -> {OUTPUT_FILE}")
    for currency in CURRENCIES:
        if currency in latest:
            print(f"Latest {BASE_CURRENCY} -> {currency}: {latest[currency]} (on {latest_date})")


def main():
    try:
        rows = fetch_history()
        save_csv(rows)
        print_summary(rows)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
