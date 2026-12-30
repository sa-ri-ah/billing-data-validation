"""
generate_sample_data.py
-----------------------
Creates the FICTIONAL data used in this project.

Nothing here comes from a real hospital, patient, payer or employer.
The script builds three small CSV files and deliberately plants a few
known problems in them, so we can prove that the validation checks
actually catch what they are supposed to catch.

Run it with:  python python/generate_sample_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# A fixed "seed" means the random numbers come out the same every time,
# so anyone who runs this gets exactly the same files.
random.seed(42)

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# 1. FEE SCHEDULE (a simplified Charge Description Master, or CDM)
#    One row per billable item: its code, which department owns it,
#    the revenue code used on hospital claims, and its price.
# ---------------------------------------------------------------------------
# (description, cost_center, revenue_code, price)
ITEMS = [
    ("ER visit - level 1", "EMERGENCY", "0450", 250.00),
    ("ER visit - level 2", "EMERGENCY", "0450", 410.00),
    ("ER visit - level 3", "EMERGENCY", "0450", 690.00),
    ("ER visit - level 4", "EMERGENCY", "0450", 1050.00),
    ("Basic metabolic panel", "LABORATORY", "0300", 48.00),
    ("Complete blood count", "LABORATORY", "0300", 36.00),
    ("Lipid panel", "LABORATORY", "0300", 55.00),
    ("Urinalysis", "LABORATORY", "0300", 22.00),
    ("Blood culture", "LABORATORY", "0300", 95.00),
    ("Chest X-ray, 2 views", "RADIOLOGY", "0320", 180.00),
    ("Hand X-ray, 3 views", "RADIOLOGY", "0320", 140.00),
    ("CT head without contrast", "RADIOLOGY", "0350", 1250.00),
    ("CT abdomen with contrast", "RADIOLOGY", "0350", 1890.00),
    ("Ultrasound abdomen", "RADIOLOGY", "0402", 620.00),
    ("IV saline 1000 ml", "PHARMACY", "0258", 35.00),
    ("Ondansetron injection", "PHARMACY", "0636", 28.00),
    ("Ceftriaxone injection", "PHARMACY", "0636", 64.00),
    ("Semi-private room, per day", "ROOM AND BOARD", "0120", 2100.00),
    ("Private room, per day", "ROOM AND BOARD", "0110", 2600.00),
    ("Physical therapy evaluation", "THERAPY", "0424", 210.00),
    ("Physical therapy, 15 min", "THERAPY", "0420", 75.00),
    ("Occupational therapy, 15 min", "THERAPY", "0430", 78.00),
    ("Venipuncture", "LABORATORY", "0300", 18.00),
    ("EKG, 12 lead", "CARDIOLOGY", "0730", 160.00),
    ("Echocardiogram", "CARDIOLOGY", "0483", 1400.00),
]

fee_schedule = []
for i, (desc, cc, rev, price) in enumerate(ITEMS, start=1):
    fee_schedule.append({
        "charge_code": f"CHG{1000 + i}",
        "description": desc,
        "cost_center": cc,
        "revenue_code": rev,
        "unit_price": f"{price:.2f}",
        "active": "Y",
    })

# --- Planted problems in the fee schedule ---------------------------------
fee_schedule[7]["revenue_code"] = ""          # CHG1008: missing revenue code
fee_schedule[10]["cost_center"] = ""          # CHG1011: missing cost center
fee_schedule[22]["unit_price"] = "0.00"       # CHG1023: price of zero
fee_schedule[16]["active"] = "N"              # CHG1017: retired code
# CHG1005 appears twice with two different prices (a duplicate record)
fee_schedule.append({**fee_schedule[4], "unit_price": "52.00"})

with open(DATA / "fee_schedule.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fee_schedule[0].keys())
    w.writeheader()
    w.writerows(fee_schedule)

# ---------------------------------------------------------------------------
# 2. INVOICES (charges billed to a payer)
# ---------------------------------------------------------------------------
PAYERS = ["Northwind Health Plan", "Bluepeak Insurance", "Harbor Mutual",
          "State Medicaid (fictional)", "Self-pay"]
price_of = {r["charge_code"]: float(r["unit_price"]) for r in fee_schedule[:-1]}
description_of = {r["charge_code"]: r["description"] for r in fee_schedule}
usable_codes = [c for c in price_of if c not in ("CHG1017", "CHG1023")]

invoices = []
start = date(2026, 7, 1)
for n in range(1, 81):
    code = random.choice(usable_codes)
    # Timed services and room days can be billed in more than one unit
    desc = description_of[code]
    units = random.choice([1, 1, 2, 3]) if ("15 min" in desc or "per day" in desc) else 1
    unit_price = price_of[code]
    invoices.append({
        "invoice_id": f"INV-{20000 + n}",
        "account_id": f"ACCT-{random.randint(500, 560)}",
        "charge_code": code,
        "units": units,
        "unit_price_billed": f"{unit_price:.2f}",
        "billed_amount": f"{unit_price * units:.2f}",
        "invoice_date": (start + timedelta(days=random.randint(0, 88))).isoformat(),
        "payer": random.choice(PAYERS),
    })

# --- Planted problems in the invoices -------------------------------------
def reprice(inv, new_price):
    inv["unit_price_billed"] = f"{new_price:.2f}"
    inv["billed_amount"] = f"{new_price * int(inv['units']):.2f}"

reprice(invoices[3], float(invoices[3]["unit_price_billed"]) * 1.10)   # billed above fee schedule
reprice(invoices[18], float(invoices[18]["unit_price_billed"]) * 0.90) # billed below fee schedule
reprice(invoices[41], float(invoices[41]["unit_price_billed"]) + 15)   # billed above fee schedule
invoices[25]["charge_code"] = "CHG1099"                                # code not in fee schedule
invoices[56]["charge_code"] = "CHG1017"                                # retired code still billed
invoices[56]["unit_price_billed"] = "64.00"
invoices[56]["billed_amount"] = f"{64.00 * int(invoices[56]['units']):.2f}"
invoices[33]["billed_amount"] = f"{float(invoices[33]['billed_amount']) + 100:.2f}"  # math error
invoices[67]["units"] = 0                                              # zero units billed

with open(DATA / "invoices.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=invoices[0].keys())
    w.writeheader()
    w.writerows(invoices)

# ---------------------------------------------------------------------------
# 3. PAYMENTS (what payers actually paid, like a remittance)
#    For each invoice: paid_amount + adjustment_amount should equal
#    billed_amount. The adjustment is the contractual write-off the
#    payer is allowed to take.
# ---------------------------------------------------------------------------
payments = []
pid = 1
unpaid = {7, 22, 49, 71}           # no payment received yet
underpaid = {12, 30, 60}           # payment + adjustment falls short
overpaid = {44}                    # payer sent too much
duplicated = {15}                  # same payment posted twice

for idx, inv in enumerate(invoices):
    if idx in unpaid:
        continue
    billed = float(inv["billed_amount"])
    if inv["payer"] == "Self-pay":
        paid, adj = billed, 0.0
    else:
        adj = round(billed * random.choice([0.20, 0.25, 0.30, 0.35]), 2)
        paid = round(billed - adj, 2)
    if idx in underpaid:
        paid = round(paid - random.choice([25.0, 40.0, 75.0]), 2)
    if idx in overpaid:
        paid = round(paid + 50.0, 2)
    pay_date = date.fromisoformat(inv["invoice_date"]) + timedelta(days=random.randint(14, 45))
    row = {
        "payment_id": f"PMT-{70000 + pid}",
        "invoice_id": inv["invoice_id"],
        "paid_amount": f"{paid:.2f}",
        "adjustment_amount": f"{adj:.2f}",
        "payment_date": pay_date.isoformat(),
    }
    payments.append(row)
    pid += 1
    if idx in duplicated:
        payments.append({**row, "payment_id": f"PMT-{70000 + pid}"})
        pid += 1

# Two payments that point to invoices that do not exist
for ghost in ("INV-29991", "INV-29992"):
    payments.append({
        "payment_id": f"PMT-{70000 + pid}", "invoice_id": ghost,
        "paid_amount": "120.00", "adjustment_amount": "0.00",
        "payment_date": "2026-09-30",
    })
    pid += 1

with open(DATA / "payments.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=payments[0].keys())
    w.writeheader()
    w.writerows(payments)

print(f"fee_schedule.csv: {len(fee_schedule)} rows")
print(f"invoices.csv:     {len(invoices)} rows")
print(f"payments.csv:     {len(payments)} rows")
