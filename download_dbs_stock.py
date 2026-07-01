#!/usr/bin/env python3
"""Download DBS Group Holdings (SGX: D05.SI) historical stock data.

Uses yfinance to pull daily OHLCV history and save it to a CSV file.

Requirements:
    pip install yfinance

Usage:
    python download_dbs_stock.py
    python download_dbs_stock.py --start 2020-01-01 --end 2026-07-01 --output DBS_stock_history.csv
"""

import argparse
import sys

import yfinance as yf

# DBS Group Holdings Ltd is listed on the Singapore Exchange under ticker D05.
TICKER = "D05.SI"


def download(ticker, start, end, output, auto_adjust=False):
    """Download historical data for `ticker` and write it to `output` as CSV."""
    df = yf.download(ticker, start=start, end=end, auto_adjust=auto_adjust)

    if df.empty:
        print(
            f"No data returned for {ticker} between {start} and {end}.",
            file=sys.stderr,
        )
        return None

    df.to_csv(output)
    print(f"Saved {len(df)} rows for {ticker} to {output}")
    print(df.tail())
    return df


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticker", default=TICKER, help="Yahoo Finance ticker symbol")
    parser.add_argument("--start", default="2020-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default="2026-07-01", help="End date (YYYY-MM-DD)")
    parser.add_argument(
        "--output",
        default="DBS_stock_history.csv",
        help="Output CSV file path",
    )
    parser.add_argument(
        "--auto-adjust",
        action="store_true",
        help="Adjust OHLC for splits/dividends (default: off)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    df = download(
        args.ticker,
        args.start,
        args.end,
        args.output,
        auto_adjust=args.auto_adjust,
    )
    return 0 if df is not None else 1


if __name__ == "__main__":
    sys.exit(main())
