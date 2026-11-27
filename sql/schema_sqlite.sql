-- ============================================================================
-- SQLite Star Schema DDL for Customer Segmentation Using RFM (P7)
-- Executable validation schema matching Oracle SQL schema.sql semantics.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_customer_rfm;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS dim_segment;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;

-- 1. Customer Dimension
CREATE TABLE dim_customer (
    customer_id          TEXT PRIMARY KEY,
    country              TEXT NOT NULL,
    first_purchase_date  TEXT NOT NULL,
    CHECK (LENGTH(TRIM(customer_id)) = 5)
);

-- 2. Product Dimension
CREATE TABLE dim_product (
    stock_code           TEXT PRIMARY KEY,
    description          TEXT NOT NULL,
    category             TEXT NOT NULL,
    standard_unit_price  REAL NOT NULL CHECK (standard_unit_price > 0)
);

-- 3. Calendar Date Dimension (YYYYMMDD surrogate integer key)
CREATE TABLE dim_date (
    date_key             INTEGER PRIMARY KEY,
    full_date            TEXT NOT NULL UNIQUE,
    year_num             INTEGER NOT NULL CHECK (year_num = 2025),
    quarter_num          INTEGER NOT NULL CHECK (quarter_num BETWEEN 1 AND 4),
    month_num            INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name           TEXT NOT NULL,
    day_of_week          TEXT NOT NULL,
    is_weekend           INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

-- 4. RFM Segment Master Dimension (preserves empty segments)
CREATE TABLE dim_segment (
    segment_id           INTEGER PRIMARY KEY,
    segment_name         TEXT NOT NULL UNIQUE,
    segment_description  TEXT NOT NULL,
    action_strategy      TEXT NOT NULL,
    sort_order           INTEGER NOT NULL UNIQUE
);

-- 5. Transaction Line Fact Table
CREATE TABLE fact_transactions (
    transaction_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no           TEXT NOT NULL,
    customer_id          TEXT NOT NULL,
    stock_code           TEXT NOT NULL,
    date_key             INTEGER NOT NULL,
    invoice_timestamp    TEXT NOT NULL,
    quantity             INTEGER NOT NULL CHECK (quantity <> 0),
    unit_price           REAL NOT NULL CHECK (unit_price > 0),
    line_total           REAL NOT NULL,
    is_refund            INTEGER NOT NULL CHECK (is_refund IN (0, 1)),
    CHECK ((is_refund = 0 AND quantity > 0 AND line_total > 0)
        OR (is_refund = 1 AND quantity < 0 AND line_total < 0)),
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    FOREIGN KEY (stock_code)  REFERENCES dim_product (stock_code),
    FOREIGN KEY (date_key)    REFERENCES dim_date (date_key)
);

-- 6. Customer RFM Analytical Fact Table
CREATE TABLE fact_customer_rfm (
    customer_id          TEXT PRIMARY KEY,
    last_purchase_date   TEXT NOT NULL,
    recency_days         INTEGER NOT NULL CHECK (recency_days >= 1),
    frequency_orders     INTEGER NOT NULL CHECK (frequency_orders >= 1),
    monetary_net         REAL NOT NULL,
    r_score              INTEGER NOT NULL CHECK (r_score BETWEEN 1 AND 5),
    f_score              INTEGER NOT NULL CHECK (f_score BETWEEN 1 AND 5),
    m_score              INTEGER NOT NULL CHECK (m_score BETWEEN 1 AND 5),
    rfm_code             TEXT NOT NULL CHECK (LENGTH(rfm_code) = 3),
    rfm_avg_score        REAL NOT NULL CHECK (rfm_avg_score BETWEEN 1.0 AND 5.0),
    segment_id           INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    FOREIGN KEY (segment_id)  REFERENCES dim_segment (segment_id)
);

CREATE INDEX idx_fact_tx_customer ON fact_transactions (customer_id);
CREATE INDEX idx_fact_tx_date     ON fact_transactions (date_key);
CREATE INDEX idx_fact_tx_product  ON fact_transactions (stock_code);
CREATE INDEX idx_fact_rfm_seg     ON fact_customer_rfm (segment_id);
