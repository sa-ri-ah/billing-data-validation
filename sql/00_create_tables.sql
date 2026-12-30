-- 00_create_tables.sql
-- Creates the three empty tables. The Python runner then loads the CSV
-- files from /data into them. Each column has a type (TEXT, INTEGER,
-- REAL) so the database knows which values are numbers.

CREATE TABLE fee_schedule (
    charge_code   TEXT,     -- the item's ID, e.g. CHG1001
    description   TEXT,     -- what the item is
    cost_center   TEXT,     -- department that owns the charge
    revenue_code  TEXT,     -- 4-digit code used on hospital claims
    unit_price    REAL,     -- official price for one unit
    active        TEXT      -- Y = can be billed, N = retired
);

CREATE TABLE invoices (
    invoice_id         TEXT,
    account_id         TEXT,
    charge_code        TEXT,
    units              INTEGER,
    unit_price_billed  REAL,   -- price that was actually used on the bill
    billed_amount      REAL,   -- should equal units x unit_price_billed
    invoice_date       TEXT,
    payer              TEXT
);

CREATE TABLE payments (
    payment_id         TEXT,
    invoice_id         TEXT,   -- which invoice this payment belongs to
    paid_amount        REAL,   -- money received
    adjustment_amount  REAL,   -- contractual write-off allowed by the payer
    payment_date       TEXT
);
