# Verification checklist

The sample data was generated with 22 problems planted on purpose. This checklist confirms, one by one, that each problem appears in [`outputs/exception_report.csv`](../outputs/exception_report.csv).

To verify: open the exception report, find the record in the third column, and confirm the check ID matches.

| # | Planted problem | Record | Expected check | Found |
|---|---|---|---|---|
| 1 | Charge code listed twice with two prices | CHG1005 | FS-01 | ☐ |
| 2 | Missing revenue code | CHG1008 | FS-02 | ☐ |
| 3 | Missing cost center | CHG1011 | FS-03 | ☐ |
| 4 | Active code priced at $0 | CHG1023 | FS-04 | ☐ |
| 5 | Billed with a code that does not exist | INV-20026 | INV-01 | ☐ |
| 6 | Retired code still billed | INV-20057 | INV-02 | ☐ |
| 7 | Billed 10% above the fee schedule | INV-20004 | INV-03 | ☐ |
| 8 | Billed 10% below the fee schedule | INV-20019 | INV-03 | ☐ |
| 9 | Billed $15 above the fee schedule | INV-20042 | INV-03 | ☐ |
| 10 | Billed amount does not match units × price | INV-20034 | INV-04 | ☐ |
| 11 | Zero units billed | INV-20068 | INV-05 (also INV-04) | ☐ |
| 12 | No payment posted | INV-20008 | REC-01 | ☐ |
| 13 | No payment posted | INV-20023 | REC-01 | ☐ |
| 14 | No payment posted | INV-20050 | REC-01 | ☐ |
| 15 | No payment posted | INV-20072 | REC-01 | ☐ |
| 16 | Underpaid | INV-20013 | REC-02 | ☐ |
| 17 | Underpaid | INV-20031 | REC-02 | ☐ |
| 18 | Underpaid | INV-20061 | REC-02 | ☐ |
| 19 | Overpaid by $50 | INV-20045 | REC-03 | ☐ |
| 20 | Same payment posted twice | INV-20016 | REC-04 (also REC-03) | ☐ |
| 21 | Payment to an invoice that does not exist | PMT-70078 | REC-05 | ☐ |
| 22 | Payment to an invoice that does not exist | PMT-70079 | REC-05 | ☐ |

**Result:** 22 planted problems, 24 exceptions. Problems 11 and 20 each trip two checks, which accounts for the two extra exceptions.

**Nothing extra:** every row in the exception report maps to a planted problem above, so the checks produced no false alarms on this data.
