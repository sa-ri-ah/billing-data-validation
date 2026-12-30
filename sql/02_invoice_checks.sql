-- 02_invoice_checks.sql
-- Checks that each invoice line matches the official fee schedule
-- and that its math is right.
-- Same four output columns: check_id | severity | record_id | detail


-- CHECK INV-01 | Charge code not found in the fee schedule
-- How: LEFT JOIN keeps every invoice. If no fee schedule row matches,
-- the fee schedule columns come back empty (NULL).
SELECT
    'INV-01', 'High', i.invoice_id,
    'Code ' || i.charge_code || ' does not exist in the fee schedule'
FROM invoices i
LEFT JOIN fee_schedule f ON f.charge_code = i.charge_code
WHERE f.charge_code IS NULL;


-- CHECK INV-02 | Retired code still being billed
SELECT
    'INV-02', 'High', i.invoice_id,
    'Code ' || i.charge_code || ' is marked inactive but was billed on ' || i.invoice_date
FROM invoices i
JOIN fee_schedule f ON f.charge_code = i.charge_code
WHERE f.active = 'N';


-- CHECK INV-03 | Billed price differs from the fee schedule price
-- Note: codes with duplicate fee schedule rows are skipped here on
-- purpose. Check FS-01 already flags them, and comparing against two
-- prices would create false alarms.
SELECT
    'INV-03', 'Medium', i.invoice_id,
    'Billed ' || printf('%.2f', i.unit_price_billed) || ' per unit vs fee schedule price ' || printf('%.2f', f.unit_price)
        || ' (difference ' || printf('%.2f', i.unit_price_billed - f.unit_price) || ')'
FROM invoices i
JOIN (
    SELECT charge_code, MAX(unit_price) AS unit_price, MAX(active) AS active
    FROM fee_schedule
    GROUP BY charge_code
    HAVING COUNT(*) = 1
) f ON f.charge_code = i.charge_code
WHERE f.active = 'Y'
  AND ABS(i.unit_price_billed - f.unit_price) > 0.005;


-- CHECK INV-04 | Billed amount does not equal units x unit price
-- ABS(...) > 0.005 ignores tiny rounding differences below half a cent.
SELECT
    'INV-04', 'High', invoice_id,
    'Billed ' || printf('%.2f', billed_amount) || ' but ' || units || ' x ' || printf('%.2f', unit_price_billed)
        || ' = ' || printf('%.2f', units * unit_price_billed)
FROM invoices
WHERE ABS(billed_amount - units * unit_price_billed) > 0.005;


-- CHECK INV-05 | Zero or negative units
SELECT
    'INV-05', 'Medium', invoice_id,
    'Units = ' || units || ' for code ' || charge_code
FROM invoices
WHERE units <= 0;
