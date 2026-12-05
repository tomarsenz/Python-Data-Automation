"""
Demo 3 — Build a short summary from the clean file.

Shows reporting after data entry / cleanup:
- read orders_clean.csv (run demo 1 first)
- count rows by status
- total amount
- write a small summary CSV a client can send on

Run from the data-cleanup-automation folder:
  python scripts/03_summary_report.py
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "sample_output"
CLEAN_FILE = OUT_DIR / "orders_clean.csv"
SUMMARY_FILE = OUT_DIR / "orders_summary.csv"


def main() -> None:
    if not CLEAN_FILE.exists():
        raise SystemExit(
            f"Missing {CLEAN_FILE.name}. Run scripts/01_validate_cleanup.py first."
        )

    with CLEAN_FILE.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    status_counts = Counter((row.get("status") or "").strip() or "blank" for row in rows)
    total_amount = sum(float(row["amount"]) for row in rows if row.get("amount"))

    summary_rows = [
        {"metric": "clean_rows", "value": str(len(rows))},
        {"metric": "total_amount", "value": f"{total_amount:.2f}"},
    ]
    for status, count in sorted(status_counts.items()):
        summary_rows.append({"metric": f"status_{status}", "value": str(count)})

    with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["metric", "value"])
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"wrote {SUMMARY_FILE.name}")
    for row in summary_rows:
        print(f"{row['metric']}={row['value']}")


if __name__ == "__main__":
    main()
