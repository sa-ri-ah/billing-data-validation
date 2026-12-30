"""
run_checks.py
-------------
Runs every validation check and writes three output files.

What it does, step by step:
  1. Creates a temporary database in memory (nothing is installed).
  2. Loads the three CSV files from /data into tables.
  3. Runs each check in the /sql folder.
  4. Writes:
       outputs/exception_report.csv      every problem found, one per row
       outputs/audit_log.csv             every check that ran and its result
       outputs/reconciliation_summary.csv  billed vs collected, per payer

Only Python's built-in libraries are used, so there is nothing to install.
Run it with:  python python/run_checks.py
"""

import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, SQL, OUT = ROOT / "data", ROOT / "sql", ROOT / "outputs"
OUT.mkdir(exist_ok=True)

CHECK_FILES = [
    "01_fee_schedule_checks.sql",
    "02_invoice_checks.sql",
    "03_reconciliation_checks.sql",
]


def load_csv(db, table, filename):
    """Read a CSV file and insert every row into a table."""
    with open(DATA / filename, newline="") as f:
        rows = list(csv.DictReader(f))
    columns = list(rows[0].keys())
    placeholders = ", ".join("?" for _ in columns)          # ?, ?, ?, ...
    db.executemany(
        f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})",
        [[r[c] for c in columns] for r in rows],
    )
    return len(rows)


def split_checks(sql_text):
    """
    Split a .sql file into separate checks.
    Each check starts with a comment line like:
        -- CHECK FS-01 | Duplicate charge codes in the fee schedule
    and everything until the next "-- CHECK" line is that check's query.
    Returns a list of (check_id, check_name, query).
    """
    checks = []
    for block in sql_text.split("-- CHECK")[1:]:      # [1:] skips the file's intro comments
        header, _, query = block.partition("\n")
        check_id, check_name = header.split("|", 1)
        # Control: a check with no SELECT would silently "pass". Stop instead.
        if "SELECT" not in query.upper():
            raise ValueError(f"Check {check_id.strip()} has no query. Fix the .sql file.")
        checks.append((check_id.strip(), check_name.strip(), query))
    return checks


def main():
    run_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    db = sqlite3.connect(":memory:")

    # Steps 1 and 2: build the tables and load the data
    db.executescript((SQL / "00_create_tables.sql").read_text())
    counts = {
        "fee_schedule": load_csv(db, "fee_schedule", "fee_schedule.csv"),
        "invoices": load_csv(db, "invoices", "invoices.csv"),
        "payments": load_csv(db, "payments", "payments.csv"),
    }
    print("Loaded:", ", ".join(f"{t} = {n} rows" for t, n in counts.items()))

    # Step 3: run every check
    exceptions, audit = [], []
    for filename in CHECK_FILES:
        for check_id, check_name, query in split_checks((SQL / filename).read_text()):
            found = db.execute(query).fetchall()
            exceptions.extend(found)
            audit.append({
                "run_at": run_at,
                "check_id": check_id,
                "check_name": check_name,
                "source_file": filename,
                "exceptions_found": len(found),
                "result": "PASS" if not found else "REVIEW",
            })

    # Step 4: write the outputs
    with open(OUT / "exception_report.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["check_id", "severity", "record_id", "detail"])
        w.writerows(exceptions)

    with open(OUT / "audit_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=audit[0].keys())
        w.writeheader()
        w.writerows(audit)

    summary = db.execute((SQL / "04_reconciliation_summary.sql").read_text())
    with open(OUT / "reconciliation_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([col[0] for col in summary.description])
        w.writerows(summary.fetchall())

    # Short summary on screen
    print(f"\nChecks run: {len(audit)}   Exceptions found: {len(exceptions)}\n")
    for a in audit:
        print(f"  {a['check_id']:7} {a['result']:7} {a['exceptions_found']:>3}  {a['check_name']}")
    print("\nOutputs written to the /outputs folder.")


if __name__ == "__main__":
    main()
