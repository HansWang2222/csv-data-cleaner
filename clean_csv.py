#!/usr/bin/env python3
"""Clean a messy CSV file and produce a short quality report.

Features
--------
- trims leading/trailing whitespace in headers and cells
- normalises headers to snake_case (``Customer Name`` -> ``customer_name``)
- drops fully empty rows
- optionally drops exact duplicate rows (on by default)
- writes a JSON report describing what changed

Only the Python standard library is used, so the tool runs anywhere
Python 3.9+ is available.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path


def normalise_header(header: str) -> str:
    """Convert a header such as 'Customer Name (PLN)' to 'customer_name_pln'."""
    header = header.strip().lower()
    header = re.sub(r"[^a-z0-9]+", "_", header)
    return header.strip("_") or "column"


def make_unique(headers: list[str]) -> list[str]:
    """Append _2, _3, ... to repeated header names."""
    seen: dict[str, int] = {}
    unique = []
    for header in headers:
        count = seen.get(header, 0) + 1
        seen[header] = count
        unique.append(header if count == 1 else f"{header}_{count}")
    return unique


def clean_rows(rows: list[list[str]], drop_duplicates: bool = True):
    """Return (cleaned_rows, stats) for raw rows including the header row."""
    if not rows:
        return [], {"input_rows": 0, "output_rows": 0}

    headers = make_unique([normalise_header(h) for h in rows[0]])
    width = len(headers)

    cleaned: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    empty_removed = 0
    duplicates_removed = 0

    for raw in rows[1:]:
        # Pad short rows and ignore surplus cells so every row has `width` cells.
        cells = [cell.strip() for cell in (raw + [""] * width)[:width]]
        if not any(cells):
            empty_removed += 1
            continue
        key = tuple(cells)
        if drop_duplicates and key in seen:
            duplicates_removed += 1
            continue
        seen.add(key)
        cleaned.append(cells)

    missing_cells = sum(cell == "" for row in cleaned for cell in row)
    stats = {
        "input_rows": len(rows) - 1,
        "output_rows": len(cleaned),
        "empty_rows_removed": empty_removed,
        "duplicate_rows_removed": duplicates_removed,
        "missing_cells_in_output": missing_cells,
        "columns": headers,
    }
    return [headers, *cleaned], stats


def clean_file(input_path: Path, output_path: Path, drop_duplicates: bool = True) -> dict:
    with input_path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))

    cleaned, stats = clean_rows(rows, drop_duplicates=drop_duplicates)

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(cleaned)
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean a messy CSV file.")
    parser.add_argument("input", type=Path, help="input CSV file")
    parser.add_argument("output", type=Path, help="where to write the cleaned CSV")
    parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="keep exact duplicate rows instead of dropping them",
    )
    parser.add_argument(
        "--report",
        type=Path,
        help="optional path for a JSON quality report",
    )
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"Input file not found: {args.input}", file=sys.stderr)
        return 2

    stats = clean_file(args.input, args.output, drop_duplicates=not args.keep_duplicates)
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    if args.report:
        args.report.write_text(
            json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
