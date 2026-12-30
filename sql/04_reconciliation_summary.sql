-- 04_reconciliation_summary.sql
-- One line per payer: how much was billed, collected, adjusted,
-- and what is still open. Payments that match no invoice are not
-- included here (they are reported by check REC-05).

SELECT
    i.payer,
    COUNT(*)                                         AS invoices,
    ROUND(SUM(i.billed_amount), 2)                   AS billed,
    ROUND(SUM(COALESCE(t.paid, 0)), 2)               AS collected,
    ROUND(SUM(COALESCE(t.adjusted, 0)), 2)           AS adjusted,
    ROUND(SUM(i.billed_amount - COALESCE(t.paid, 0) - COALESCE(t.adjusted, 0)), 2) AS open_balance
FROM invoices i
LEFT JOIN (
    SELECT invoice_id,
           SUM(paid_amount)       AS paid,
           SUM(adjustment_amount) AS adjusted
    FROM payments
    GROUP BY invoice_id
) t ON t.invoice_id = i.invoice_id
GROUP BY i.payer
ORDER BY open_balance DESC;
