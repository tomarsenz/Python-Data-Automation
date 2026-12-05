"""
Demo 1 — Validate and clean one order file.

Shows data entry rules + cleanup + Python automation:
- trim and standardise text
- check required fields, email shape, dates, amounts, allowed status
- drop duplicate order_id (keep first clean row)
- write clean CSV + rejected rows with a reason on each row
- safe re-run: overwrites output instead of appending

Run from the data-cleanup-automation folder:
  python scripts/01_validate_cleanup.py
"""

from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "sample_input" / "messy_orders.csv"
OUT_DIR = ROOT / "sample_output"
CLEAN_FILE = OUT_DIR / "orders_clean.csv"
REJECT_FILE = OUT_DIR / "orders_rejected.csv"
RUN_LOG = OUT_DIR / "run_log.txt"

REQUIRED = ("order_id", "customer_name", "email", "order_date", "amount", "status")
ALLOWED_STATUS = {"complete", "pending", "shipped"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%d/%m/%Y")


def parse_date(value: str) -> str | None:
    raw = (value or "").strip()
    if not raw:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def parse_amount(value: str) -> str | None:
    raw = (value or "").strip().replace(",", "")
    if not raw:
        return None
    try:
        amount = float(raw)
    except ValueError:
        return None
    if amount < 0:
        return None
    return f"{amount:.2f}"


def clean_name(value: str) -> str:
    parts = (value or "").strip().split()
    return " ".join(p.capitalize() for p in parts)


def validate_row(row: dict[str, str]) -> tuple[dict[str, str] | None, str | None]:
    order_id = (row.get("order_id") or "").strip()
    if not order_id:
        return None, "missing order_id"

    name = clean_name(row.get("customer_name") or "")
    if not name:
        return None, "missing customer_name"

    email = (row.get("email") or "").strip().lower()
    if not email or not EMAIL_RE.match(email):
        return None, "invalid email"

    order_date = parse_date(row.get("order_date") or "")
    if not order_date:
        return None, "invalid order_date"

    amount = parse_amount(row.get("amount") or "")
    if amount is None:
        return None, "invalid amount"

    status = (row.get("status") or "").strip().lower()
    if status not in ALLOWED_STATUS:
        return None, f"status not allowed ({status or 'blank'})"

    return {
        "order_id": order_id,
        "customer_name": name,
        "email": email,
        "order_date": order_date,
        "amount": amount,
        "status": status,
    }, None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    clean_rows: list[dict[str, str]] = []
    rejected: list[dict[str, str]] = []
    seen_ids: set[str] = set()

    for row in rows:
        cleaned, reason = validate_row(row)
        if reason:
            rejected.append(
                {
                    "order_id": (row.get("order_id") or "").strip(),
                    "customer_name": (row.get("customer_name") or "").strip(),
                    "email": (row.get("email") or "").strip(),
                    "order_date": (row.get("order_date") or "").strip(),
                    "amount": (row.get("amount") or "").strip(),
                    "status": (row.get("status") or "").strip(),
                    "reject_reason": reason,
                }
            )
            continue

        assert cleaned is not None
        if cleaned["order_id"] in seen_ids:
            rejected.append({**cleaned, "reject_reason": "duplicate order_id"})
            continue

        seen_ids.add(cleaned["order_id"])
        clean_rows.append(cleaned)

    with CLEAN_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(REQUIRED))
        writer.writeheader()
        writer.writerows(clean_rows)

    with REJECT_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[*REQUIRED, "reject_reason"],
        )
        writer.writeheader()
        writer.writerows(rejected)

    summary = (
        f"input={INPUT_FILE.name}\n"
        f"rows_read={len(rows)}\n"
        f"rows_clean={len(clean_rows)}\n"
        f"rows_rejected={len(rejected)}\n"
        f"clean_file={CLEAN_FILE.name}\n"
        f"reject_file={REJECT_FILE.name}\n"
        f"re_run_safe=yes (outputs replaced)\n"
    )
    RUN_LOG.write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
