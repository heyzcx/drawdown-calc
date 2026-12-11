#!/usr/bin/env python3
"""Compute maximum drawdown from a price series.

Reads a CSV with a price column (default: close) and an optional date
column, or plain one-number-per-line input. Reports the maximum
drawdown, its peak and trough, the current drawdown from the all-time
peak, and whether the series has recovered to a new high.
"""
import argparse
import csv
import sys


def read_series(path, price_col, date_col):
    rows = []
    stream = sys.stdin if path == "-" else open(path, newline="", encoding="utf-8-sig")
    try:
        sample = stream.read()
    finally:
        if stream is not sys.stdin:
            stream.close()
    lines = [ln for ln in sample.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("input is empty")
    # Plain numbers, one per line.
    try:
        return [(str(i + 1), float(ln.strip())) for i, ln in enumerate(lines)]
    except ValueError:
        pass
    reader = csv.DictReader(lines)
    if not reader.fieldnames:
        raise ValueError("could not detect a CSV header")
    fields = {f.strip().lower(): f for f in reader.fieldnames if f}
    if price_col.lower() not in fields:
        raise ValueError(
            f"price column {price_col!r} not found; columns: {', '.join(reader.fieldnames)}"
        )
    pfield = fields[price_col.lower()]
    dfield = fields.get(date_col.lower()) if date_col else None
    for i, row in enumerate(reader):
        raw = (row.get(pfield) or "").strip().replace(",", "").replace("$", "")
        if not raw:
            continue
        try:
            price = float(raw)
        except ValueError:
            continue
        label = (row.get(dfield) or "").strip() if dfield else str(i + 1)
        rows.append((label or str(i + 1), price))
    if len(rows) < 2:
        raise ValueError("need at least two price points")
    return rows


def analyze(series):
    peak_label, peak = series[0]
    max_dd = 0.0
    max_peak = (peak_label, peak)
    max_trough = (peak_label, peak)
    for label, price in series:
        if price > peak:
            peak, peak_label = price, label
        dd = (price - peak) / peak if peak else 0.0
        if dd < max_dd:
            max_dd = dd
            max_peak = (peak_label, peak)
            max_trough = (label, price)
    last_label, last = series[-1]
    current_dd = (last - peak) / peak if peak else 0.0
    gain_needed = (peak / last - 1) if last else float("inf")
    return {
        "points": len(series),
        "max_drawdown_pct": max_dd * 100,
        "peak": max_peak,
        "trough": max_trough,
        "all_time_peak": (peak_label, peak),
        "last": (last_label, last),
        "current_drawdown_pct": current_dd * 100,
        "gain_to_recover_pct": gain_needed * 100,
        "recovered": current_dd == 0.0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Maximum drawdown calculator for a price series")
    ap.add_argument("file", nargs="?", default="-", help="CSV file, or - for stdin (default)")
    ap.add_argument("--price-col", default="close", help="price column name (default: close)")
    ap.add_argument("--date-col", default="date", help="date/label column name (default: date)")
    args = ap.parse_args(argv)
    try:
        series = read_series(args.file, args.price_col, args.date_col)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    r = analyze(series)
    print(f"points:            {r['points']}")
    print(f"max drawdown:      {r['max_drawdown_pct']:.2f}%")
    print(f"  peak:            {r['peak'][0]}  {r['peak'][1]:g}")
    print(f"  trough:          {r['trough'][0]}  {r['trough'][1]:g}")
    print(f"all-time peak:     {r['all_time_peak'][0]}  {r['all_time_peak'][1]:g}")
    print(f"last:              {r['last'][0]}  {r['last'][1]:g}")
    print(f"current drawdown:  {r['current_drawdown_pct']:.2f}%")
    if r["recovered"]:
        print("status:            at all-time high (recovered)")
    else:
        print(f"gain to recover:   {r['gain_to_recover_pct']:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
