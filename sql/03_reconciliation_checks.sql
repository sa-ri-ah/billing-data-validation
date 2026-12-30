-- 03_reconciliation_checks.sql
-- Reconciles what was BILLED against what was COLLECTED.
-- Rule for every invoice:  billed = paid + contractual adjustment
-- Anything else is an exception to investigate, never a number to force.
-- Same four output columns: check_id | severity | record_id | detail


-- CHECK REC-01 | Invoice with no payment posted
SELECT
    'REC-01', 'Medium', i.invoice_id,
    'No payment posted, ' || printf('%.2f', i.billed_amount) || ' billed to ' || i.payer || ' on ' || i.invoice_date
FROM invoices i
LEFT JOIN payments p ON p.invoice_id = i.invoice_id
WHERE p.payment_id IS NULL;


-- CHECK REC-02 | Open balance: paid + adjustment is LESS than billed
-- How: first add up all payments per invoice (the inner SELECT),
-- then compare that total to the billed amount.
SELECT
    'REC-02', 'Medium', i.invoice_id,
    'Billed ' || printf('%.2f', i.billed_amount) || ', paid ' || printf('%.2f', t.paid) || ', adjusted ' || printf('%.2f', t.adjusted)
        || ', open balance ' || printf('%.2f', i.billed_amount - t.paid - t.adjusted)
FROM invoices i
JOIN (
    SELECT invoice_id,
           ROUND(SUM(paid_amount), 2)       AS paid,
           ROUND(SUM(adjustment_amount), 2) AS adjusted
    FROM payments
    GROUP BY invoice_id
) t ON t.invoice_id = i.invoice_id
WHERE i.billed_amount - t.paid - t.adjusted > 0.005;


-- CHECK REC-03 | Overpayment: paid + adjustment is MORE than billed
SELECT
    'REC-03', 'High', i.invoice_id,
    'Billed ' || printf('%.2f', i.billed_amount) || ', paid ' || printf('%.2f', t.paid) || ', adjusted ' || printf('%.2f', t.adjusted)
        || ', overpaid by ' || printf('%.2f', t.paid + t.adjusted - i.billed_amount)
FROM invoices i
JOIN (
    SELECT invoice_id,
           ROUND(SUM(paid_amount), 2)       AS paid,
           ROUND(SUM(adjustment_amount), 2) AS adjusted
    FROM payments
    GROUP BY invoice_id
) t ON t.invoice_id = i.invoice_id
WHERE t.paid + t.adjusted - i.billed_amount > 0.005;


-- CHECK REC-04 | Possible duplicate payment
-- Same invoice, same amount, same date, posted more than once.
SELECT
    'REC-04', 'High', invoice_id,
    COUNT(*) || ' payments of ' || printf('%.2f', paid_amount) || ' on ' || payment_date
        || ' (' || GROUP_CONCAT(payment_id, ', ') || ')'
FROM payments
GROUP BY invoice_id, paid_amount, payment_date
HAVING COUNT(*) > 1;


-- CHECK REC-05 | Payment that does not match any invoice
SELECT
    'REC-05', 'High', p.payment_id,
    'Payment of ' || printf('%.2f', p.paid_amount) || ' points to ' || p.invoice_id || ', which does not exist'
FROM payments p
LEFT JOIN invoices i ON i.invoice_id = p.invoice_id
WHERE i.invoice_id IS NULL;
