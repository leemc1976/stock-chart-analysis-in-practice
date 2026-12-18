#!/usr/bin/env python3
"""Reproduce the book's chart indicators from daily OHLCV bars.

Run: python indicator_calculator.py calculator_sample.csv -o calculated.csv
Input: date, open, high, low, close, volume in chronological order.
An empty result cell means the calculation has no value on that bar.
"""

import argparse
import csv
from dataclasses import dataclass
from datetime import date
from math import fsum, isfinite
from pathlib import Path
import sys


INPUT_COLUMNS = ("date", "open", "high", "low", "close", "volume")
RESULT_COLUMNS = (
    "sma20", "ema12", "ema26", "rsi14", "macd", "signal9", "histogram",
    "true_range", "atr14", "volume_prior20_avg", "relative_volume",
)


@dataclass(frozen=True)
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


def read_bars(path):
    """Read and validate strictly increasing ISO dates and numerical bars."""
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames or []
        if not all(name in fields for name in INPUT_COLUMNS) or len(set(fields)) != len(fields):
            raise ValueError("Require distinct CSV columns: " + ", ".join(INPUT_COLUMNS))

        bars = []
        prior_day = None
        for row in reader:
            try:
                day = date.fromisoformat(row["date"].strip())
                if day.isoformat() != row["date"].strip():
                    raise ValueError("date must use YYYY-MM-DD")
                prices = [float(row[name]) for name in ("open", "high", "low", "close")]
                volume = float(row["volume"])
                if not all(isfinite(value) and value > 0 for value in prices):
                    raise ValueError("OHLC prices must be finite and positive")
                open_price, high, low, close = prices
                if low > min(open_price, close) or high < max(open_price, close):
                    raise ValueError("high and low must enclose open and close")
                if not isfinite(volume) or volume < 0 or not volume.is_integer():
                    raise ValueError("volume must be a nonnegative whole number of shares")
                if prior_day is not None and day <= prior_day:
                    raise ValueError("dates must be unique and strictly increasing")
            except (TypeError, ValueError, AttributeError) as error:
                raise ValueError(f"CSV line {reader.line_num}: {error}") from error
            bars.append(Bar(day.isoformat(), open_price, high, low, close, volume))
            prior_day = day

    if not bars:
        raise ValueError("The CSV contains no daily bars.")
    return bars


def window_average(values, period):
    """Return the arithmetic mean through and including the indexed bar."""
    unavailable = min(period - 1, len(values))
    return [None] * unavailable + [
        fsum(values[index - period + 1:index + 1]) / period
        for index in range(period - 1, len(values))
    ]


def seeded_average(values, period, weight):
    """Use the first full arithmetic mean, then a one-step weighted update."""
    if len(values) < period:
        return [None] * len(values)
    average = fsum(values[:period]) / period
    result = [None] * (period - 1) + [average]
    for value in values[period:]:
        average = (1 - weight) * average + weight * value
        result.append(average)
    return result


def relative_strength(closes):
    """Return Wilder RSI(14), with neutral 50 after flat initialized history."""
    changes = [value - previous for previous, value in zip(closes, closes[1:])]
    gains = seeded_average([max(0, change) for change in changes], 14, 1 / 14)
    losses = seeded_average([max(0, -change) for change in changes], 14, 1 / 14)
    values = [None] if closes else []
    for gain, loss in zip(gains, losses):
        if gain is None:
            values.append(None)
        elif gain == 0 and loss == 0:
            values.append(50.0)
        elif loss == 0:
            values.append(100.0)
        else:
            values.append(100 - 100 / (1 + gain / loss))
    return values


def indicator_rows(bars):
    """Return indicators in RESULT_COLUMNS order, aligned one row per bar."""
    closes = [bar.close for bar in bars]
    sma20 = window_average(closes, 20)
    ema12 = seeded_average(closes, 12, 2 / 13)
    ema26 = seeded_average(closes, 26, 2 / 27)
    rsi14 = relative_strength(closes)

    macd_values = [fast - slow for fast, slow in zip(ema12[25:], ema26[25:])]
    macd = [None] * min(25, len(bars)) + macd_values
    signal9 = [None] * min(25, len(bars)) + seeded_average(macd_values, 9, 2 / 10)
    histogram = [
        value - signal if signal is not None else None
        for value, signal in zip(macd, signal9)
    ]

    ranges = []
    for index, bar in enumerate(bars):
        previous = bars[index - 1].close if index else bar.close
        ranges.append(max(bar.high - bar.low, abs(bar.high - previous), abs(bar.low - previous)))
    atr14 = seeded_average(ranges, 14, 1 / 14)

    prior_volume = [None]
    prior_volume.extend(window_average([bar.volume for bar in bars[:-1]], 20))
    relative_volume = [
        bar.volume / average if average else None
        for bar, average in zip(bars, prior_volume)
    ]
    return list(zip(
        sma20, ema12, ema26, rsi14, macd, signal9, histogram,
        ranges, atr14, prior_volume, relative_volume,
    ))


def number(value):
    """Keep enough precision for a visual check while trimming trailing zeros."""
    return "" if value is None else f"{value:.8f}".rstrip("0").rstrip(".")


def write_bars(output, bars, indicators):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow((*INPUT_COLUMNS, *RESULT_COLUMNS))
    for bar, calculated in zip(bars, indicators):
        inputs = (bar.open, bar.high, bar.low, bar.close, bar.volume)
        writer.writerow((bar.date, *(number(value) for value in (*inputs, *calculated))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=Path, help="daily OHLCV CSV in oldest-first order")
    parser.add_argument("-o", "--output", type=Path, help="write CSV to this file")
    args = parser.parse_args()
    try:
        if args.output and args.output.resolve() == args.prices.resolve():
            raise ValueError("Choose a separate output file.")
        bars = read_bars(args.prices)
        output_rows = indicator_rows(bars)
        if args.output:
            with args.output.open("w", encoding="utf-8", newline="") as output:
                write_bars(output, bars, output_rows)
        else:
            write_bars(sys.stdout, bars, output_rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
