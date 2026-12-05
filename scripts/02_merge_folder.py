"""
Demo 2 — Merge every CSV in a folder.

Shows batch data entry hygiene + cleanup + Python automation:
- read each CSV dropped in sample_input/batch
- require matching columns
- skip a bad or non-CSV file without losing the good ones
- write one combined clean file + a skip log

Run from the data-cleanup-automation folder:
  python scripts/02_merge_folder.py
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BATCH_DIR = ROOT / "sample_input" / "batch"
OUT_DIR = ROOT / "sample_output"
MERGED_FILE = OUT_DIR / "batch_merged.csv"
SKIP_LOG = OUT_DIR / "batch_skip_log.csv"

EXPECTED_COLUMNS = [
    "order_id",
    "customer_name",
    "email",
    "order_date",
    "amount",
    "status",
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    merged: list[dict[str, str]] = []
    skips: list[dict[str, str]] = []

    files = sorted(BATCH_DIR.iterdir())
    for path in files:
        if path.is_dir():
            continue
        if path.suffix.lower() != ".csv":
            skips.append({"file": path.name, "reason": "not a CSV"})
            continue

        try:
            with path.open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                fieldnames = list(reader.fieldnames or [])
                if fieldnames != EXPECTED_COLUMNS:
                    skips.append(
                        {
                            "file": path.name,
                            "reason": f"columns do not match expected ({','.join(fieldnames)})",
                        }
                    )
                    continue
                rows = list(reader)
        except OSError as exc:
            skips.append({"file": path.name, "reason": f"could not read ({exc})"})
            continue

        for row in rows:
            merged.append({col: (row.get(col) or "").strip() for col in EXPECTED_COLUMNS})

    with MERGED_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=EXPECTED_COLUMNS)
        writer.writeheader()
        writer.writerows(merged)

    with SKIP_LOG.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "reason"])
        writer.writeheader()
        writer.writerows(skips)

    print(
        f"files_seen={len(files)}\n"
        f"rows_merged={len(merged)}\n"
        f"files_skipped={len(skips)}\n"
        f"merged_file={MERGED_FILE.name}\n"
        f"skip_log={SKIP_LOG.name}\n"
    )


if __name__ == "__main__":
    main()
