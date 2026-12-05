# CSV & Excel Data Cleanup Automation (Python)

**One-page demo** — messy order files in, clean files out, with a reject log.

This public sample shows how I handle **data entry rules**, **cleanup**, and **Python automation** in one small, repeatable package. No pandas required — Python standard library only.

---

## What you get

| Output | Purpose |
|--------|---------|
| Clean CSV | Rows that passed the rules |
| Reject log | Bad rows with a clear reason on each line |
| Batch merge | Combine daily CSVs; skip broken files without losing good ones |
| Summary | Quick counts and total amount from the clean file |

---

## Skills covered

| Skill | In this demo |
|-------|----------------|
| **Data entry** | Required fields, allowed status values, careful row checks |
| **Cleanup** | Trim names, normalise email / date / amount, remove duplicates |
| **Python** | Scripts you can re-run; outputs replaced safely (no double-append) |

---

## Quick start

```bash
# clone
git clone https://github.com/tomarsenz/csv-data-cleanup-automation.git
cd csv-data-cleanup-automation

# run the three demos
python scripts/01_validate_cleanup.py
python scripts/02_merge_folder.py
python scripts/03_summary_report.py
```

Requires **Python 3.10+**. No extra packages.

---

## Demo results (sample data)

From `sample_input/messy_orders.csv` (**10** rows):

| Result | Count |
|--------|------:|
| Clean rows | 5 |
| Rejected rows | 5 |

Reject reasons include: duplicate `order_id`, missing name, invalid email/date/amount, status not allowed.

Batch folder: **4** rows merged from good CSVs; **2** files skipped (wrong columns + non-CSV) and listed in `batch_skip_log.csv`.

---

## Folder map

```
sample_input/
  messy_orders.csv      ← before (demo 1)
  batch/                ← daily files (demo 2)
scripts/
  01_validate_cleanup.py
  02_merge_folder.py
  03_summary_report.py
sample_output/          ← after (generated)
  orders_clean.csv
  orders_rejected.csv
  batch_merged.csv
  batch_skip_log.csv
  orders_summary.csv
  run_log.txt
```

---

## Rules the validator applies

1. `order_id`, `customer_name`, `email`, `order_date`, `amount`, `status` required  
2. Email must look valid; stored lowercase  
3. Dates normalised to `YYYY-MM-DD`  
4. Amount must be a non-negative number  
5. Status must be one of: `complete`, `pending`, `shipped`  
6. Duplicate `order_id` → reject (first clean row kept)  
7. Re-running the script **replaces** outputs (safe second run)

---

## Hire / use this pattern

Typical freelance use:

- Clean one Excel/CSV list and return a reject log  
- Merge a folder of exports every day/week  
- Hand over a small script the client can run again  

**Pitch line:**  
*I clean Excel/CSV files with Python: field checks, duplicate removal, standardised dates and amounts, a clean file, and a reject log with the reason on each row.*

---

## Author

**Thomson Arnauld** — data entry, cleanup, and Python automation samples.

Issues and suggestions welcome on this repo.
