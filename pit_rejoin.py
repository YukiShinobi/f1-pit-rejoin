"""Which cars will bracket your car after a pit stop?"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

FIELDS = {'car': 'id', 'gap_s': 'nonneg', 'pit_loss_s': 'nonneg', 'target': 'flag'}


def parse(field, value, kind):
    if value is None or not value.strip():
        raise ValueError(f"missing {field}")
    value = value.strip()
    if kind == "id":
        return value
    if kind == "flag":
        if value not in ("0", "1"):
            raise ValueError(f"{field} must be 0 or 1")
        return int(value)
    if kind == "lap":
        number = int(value)
        if number < 1:
            raise ValueError(f"{field} must be a positive integer")
        return number
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field} must be finite")
    if kind == "pos" and number <= 0:
        raise ValueError(f"{field} must be positive")
    if kind in ("nonneg", "pct") and number < 0:
        raise ValueError(f"{field} cannot be negative")
    if kind == "pct" and number > 100:
        raise ValueError(f"{field} must be at most 100")
    return number


def read_rows(stream):
    reader = csv.DictReader(stream, strict=True)
    header = reader.fieldnames or []
    if len(header) != len(set(header)) or not FIELDS.keys() <= set(header):
        raise ValueError("expected unique columns including " + ", ".join(FIELDS))
    rows = []
    for raw in reader:
        if None in raw or None in raw.values():
            raise ValueError(f"row {reader.line_num} has the wrong column count")
        try:
            rows.append({key: parse(key, raw[key], kind) for key, kind in FIELDS.items()})
        except ValueError as error:
            raise ValueError(f"row {reader.line_num} - {error}") from error
    if not rows:
        raise ValueError("no data rows")
    return rows


def analyse(rows):
    cars = {r["car"]: r["gap_s"] + r["pit_loss_s"] for r in rows}
    target = [r["car"] for r in rows if r["target"]]
    if len(target) != 1 or len(cars) != len(rows):
        raise ValueError("provide unique cars and a single target")
    me = target[0]
    delta = {car: round(t - cars[me], 6) for car, t in cars.items() if car != me}
    ahead = sorted((-d, car) for car, d in delta.items() if d < 0)
    behind = sorted((d, car) for car, d in delta.items() if d > 0)

    def nearest(group):
        return {"car": group[0][1], "gap_s": group[0][0]} if group else None

    return {"car": me, "position": 1 + len(ahead), "ahead": nearest(ahead),
            "behind": nearest(behind), "level": sorted(c for c, d in delta.items() if d == 0)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", type=Path,
                        default=Path(__file__).with_name("example.csv"))
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as source:
            result = analyse(read_rows(source))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
