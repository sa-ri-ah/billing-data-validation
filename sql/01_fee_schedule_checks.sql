-- 01_fee_schedule_checks.sql
-- Checks on the fee schedule (the price list) BEFORE anything is billed.
-- If the price list is wrong, every invoice built from it is wrong too.
--
-- Every check returns the same four columns so they can be stacked into
-- one exception report:
--   check_id | severity | record_id | detail


-- CHECK FS-01 | Duplicate charge codes in the fee schedule
-- Why: one code should have one price. Two rows = two possible prices.
SELECT
    'FS-01'      AS check_id,
    'High'       AS severity,
    charge_code  AS record_id,
    'Appears ' || COUNT(*) || ' times with prices: ' || GROUP_CONCAT(printf('%.2f', unit_price), ', ') AS detail
FROM fee_schedule
GROUP BY charge_code
HAVING COUNT(*) > 1;


-- CHECK FS-02 | Missing revenue code
-- Why: a hospital claim line cannot be built without a revenue code.
SELECT
    'FS-02', 'High', charge_code,
    'No revenue code for "' || description || '"'
FROM fee_schedule
WHERE revenue_code IS NULL OR TRIM(revenue_code) = '';


-- CHECK FS-03 | Missing cost center
-- Why: revenue cannot be reported to the right department.
SELECT
    'FS-03', 'Medium', charge_code,
    'No cost center for "' || description || '"'
FROM fee_schedule
WHERE cost_center IS NULL OR TRIM(cost_center) = '';


-- CHECK FS-04 | Zero or negative price on an active code
-- Why: an active item with no price would be billed for $0.
SELECT
    'FS-04', 'High', charge_code,
    'Active code with price ' || printf('%.2f', unit_price) || ' for "' || description || '"'
FROM fee_schedule
WHERE active = 'Y' AND unit_price <= 0;
