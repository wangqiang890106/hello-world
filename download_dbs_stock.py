#!/usr/bin/env python3
"""Download DBS Group Holdings (SGX: D05) historical stock data and save to CSV.

The script tries multiple data providers in order so it keeps working even if
one source is unavailable:

  1. Yahoo Finance      (via yfinance)          ticker: D05.SI
  2. Stooq              (direct CSV download)   ticker: d05.sg

Requirements:
    pip install yfinance requests

Usage:
    python download_dbs_stock.py
    python download_dbs_stock.py --start 2020-01-01 --end 2026-07-01 \
        --output DBS_stock_history.csv
"""

import argparse
import io
import sys

# DBS Group Holdings Ltd is listed on the Singapore Exchange (SGX).
YAHOO_TICKER = "D05.SI"   # Yahoo Finance symbol
STOOQ_TICKER = "d05.sg"   # Stooq symbol


def from_yahoo(start, end, auto_adjust):
    """Try downloading via yfinance. Returns a DataFrame or None."""
    try:
        import yfinance as yf
    except ImportError:
        print("yfinance not installed; skipping Yahoo Finance.", file=sys.stderr)
        return None

    try:
        df = yf.download(YAHOO_TICKER, start=start, end=end, auto_adjust=auto_adjust)
    except Exception as exc:  # network / provider errors
        print(f"Yahoo Finance failed: {exc}", file=sys.stderr)
        return None

    if df is None or df.empty:
        print("Yahoo Finance returned no data.", file=sys.stderr)
        return None
    print("Source: Yahoo Finance (yfinance)")
    return df


def from_stooq(start, end):
    """Try downloading a CSV directly from Stooq. Returns a DataFrame or None."""
    try:
        import pandas as pd
        import requests
    except ImportError:
        print("pandas/requests not installed; skipping Stooq.", file=sys.stderr)
        return None

    # Stooq daily CSV endpoint. Dates are YYYYMMDD.
    d1 = start.replace("-", "")
    d2 = end.replace("-", "")
    url = f"https://stooq.com/q/d/l/?s={STOOQ_TICKER}&d1={d1}&d2={d2}&i=d"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except Exception as exc:
        print(f"Stooq failed: {exc}", file=sys.stderr)
        return None

    text = resp.text.strip()
    if not text or text.lower().startswith("no data") or "," not in text:
        print(f"Stooq returned no usable data: {text[:80]!r}", file=sys.stderr)
        return None

    df = pd.read_csv(io.StringIO(text), parse_dates=["Date"], index_col="Date")
    if df.empty:
        print("Stooq returned an empty table.", file=sys.stderr)
        return None
    print("Source: Stooq")
    return df


def download(start, end, output, auto_adjust=False):
    """Download DBS history from the first working source and save to `output`."""
    df = from_yahoo(start, end, auto_adjust)
    if df is None:
        df = from_stooq(start, end)

    if df is None:
        print(
            "\nAll data sources failed. This is usually a network/egress "
            "restriction. Run the script from a machine with open internet "
            "access, or allow the provider hosts "
            "(query1.finance.yahoo.com / stooq.com).",
            file=sys.stderr,
        )
        return None

    df.to_csv(output)
    print(f"Saved {len(df)} rows to {output}")
    print(df.tail())
    return df


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", default="2020-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default="2026-07-01", help="End date (YYYY-MM-DD)")
    parser.add_argument("--output", default="DBS_stock_history.csv",
                        help="Output CSV file path")
    parser.add_argument("--auto-adjust", action="store_true",
                        help="Adjust OHLC for splits/dividends (Yahoo only)")
    return parser.parse_args()


def main():
    args = parse_args()
    df = download(args.start, args.end, args.output, auto_adjust=args.auto_adjust)
    return 0 if df is not None else 1


if __name__ == "__main__":
    sys.exit(main())
