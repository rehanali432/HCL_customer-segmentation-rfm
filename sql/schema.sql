-- ============================================================================
-- Oracle SQL Star Schema DDL for Customer Segmentation Using RFM (P7)
-- Target Platform: Oracle Database 19c / 21c / 23ai / Oracle Live SQL
--
-- Data Loading Instructions (Oracle SQL*Loader / SQLcl):
--   1. Execute this DDL script in SQL*Plus or SQLcl: @sql/schema.sql
--   2. Load dimensions first (dim_customer, dim_product, dim_date, dim_segment)
--      from powerbi/data/*.csv using SQL*Loader (sqlldr) or SQLcl `LOAD` command:
--        LOAD dim_customer powerbi/data/dim_customer.csv
--        LOAD dim_product  powerbi/data/dim_product.csv
--        LOAD dim_date     powerbi/data/dim_date.csv
--        LOAD dim_segment  powerbi/data/dim_segment.csv
--   3. Load fact_transactions from data/processed/clean_transactions.csv
--      (mapping date_key = TO_NUMBER(TO_CHAR(invoice_timestamp, 'YYYYMMDD'))).
--   4. Populate fact_customer_rfm via INSERT INTO ... SELECT using the RFM
--      NTILE(5) logic in sql/analysis_queries.sql (or load powerbi/data/fact_customer_rfm.csv).
-- ============================================================================

BEGIN EXECUTE IMMEDIATE 'DROP TABLE fact_customer_rfm CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE fact_transactions CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_segment CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_date CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_product CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE dim_customer CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

-- 1. Customer Dimension
CREATE TABLE dim_customer (
    customer_id          VARCHAR2(20)  NOT NULL,
    country              VARCHAR2(60)  NOT NULL,
    first_purchase_date  DATE          NOT NULL,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_id),
    CONSTRAINT chk_dim_cust_id_len CHECK (LENGTH(TRIM(customer_id)) = 5)
);

-- 2. Product Dimension
CREATE TABLE dim_product (
    stock_code           VARCHAR2(20)   NOT NULL,
    description          VARCHAR2(150)  NOT NULL,
    category             VARCHAR2(60)   NOT NULL,
    standard_unit_price  NUMBER(10, 2)  NOT NULL,
    CONSTRAINT pk_dim_product PRIMARY KEY (stock_code),
    CONSTRAINT chk_dim_prod_price CHECK (standard_unit_price > 0)
);

-- 3. Calendar Date Dimension
CREATE TABLE dim_date (
    date_key             NUMBER(8)     NOT NULL,
    full_date            DATE          NOT NULL,
    year_num             NUMBER(4)     NOT NULL,
    quarter_num          NUMBER(1)     NOT NULL,
    month_num            NUMBER(2)     NOT NULL,
    month_name           VARCHAR2(15)  NOT NULL,
    day_of_week          VARCHAR2(15)  NOT NULL,
    is_weekend           NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT uq_dim_date_full UNIQUE (full_date),
    CONSTRAINT chk_dim_date_year CHECK (year_num = 2025),
    CONSTRAINT chk_dim_date_qtr  CHECK (quarter_num BETWEEN 1 AND 4),
    CONSTRAINT chk_dim_date_mth  CHECK (month_num BETWEEN 1 AND 12),
    CONSTRAINT chk_dim_date_wknd CHECK (is_weekend IN (0, 1))
);

-- 4. RFM Segment Master Dimension (preserves empty segments in BI & reporting)
CREATE TABLE dim_segment (
    segment_id           NUMBER(2)      NOT NULL,
    segment_name         VARCHAR2(40)   NOT NULL,
    segment_description  VARCHAR2(250)  NOT NULL,
    action_strategy      VARCHAR2(250)  NOT NULL,
    sort_order           NUMBER(2)      NOT NULL,
    CONSTRAINT pk_dim_segment PRIMARY KEY (segment_id),
    CONSTRAINT uq_dim_seg_name UNIQUE (segment_name),
    CONSTRAINT uq_dim_seg_sort UNIQUE (sort_order)
);

-- 5. Transaction Line Fact Table
CREATE TABLE fact_transactions (
    transaction_id       NUMBER(12) GENERATED ALWAYS AS IDENTITY,
    invoice_no           VARCHAR2(20)   NOT NULL,
    customer_id          VARCHAR2(20)   NOT NULL,
    stock_code           VARCHAR2(20)   NOT NULL,
    date_key             NUMBER(8)      NOT NULL,
    invoice_timestamp    TIMESTAMP      NOT NULL,
    quantity             NUMBER(10)     NOT NULL,
    unit_price           NUMBER(10, 2)  NOT NULL,
    line_total           NUMBER(12, 2)  NOT NULL,
    is_refund            NUMBER(1)      NOT NULL,
    CONSTRAINT pk_fact_transactions PRIMARY KEY (transaction_id),
    CONSTRAINT chk_fact_tx_qty     CHECK (quantity <> 0),
    CONSTRAINT chk_fact_tx_price   CHECK (unit_price > 0),
    CONSTRAINT chk_fact_tx_refund  CHECK (is_refund IN (0, 1)),
    CONSTRAINT chk_fact_tx_sign    CHECK (
        (is_refund = 0 AND quantity > 0 AND line_total > 0)
        OR (is_refund = 1 AND quantity < 0 AND line_total < 0)
    ),
    CONSTRAINT fk_fact_tx_customer FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    CONSTRAINT fk_fact_tx_product  FOREIGN KEY (stock_code)  REFERENCES dim_product (stock_code),
    CONSTRAINT fk_fact_tx_date     FOREIGN KEY (date_key)    REFERENCES dim_date (date_key)
);

-- 6. Customer RFM Analytical Fact Table
CREATE TABLE fact_customer_rfm (
    customer_id          VARCHAR2(20)   NOT NULL,
    last_purchase_date   DATE           NOT NULL,
    recency_days         NUMBER(10)     NOT NULL,
    frequency_orders     NUMBER(10)     NOT NULL,
    monetary_net         NUMBER(12, 2)  NOT NULL,
    r_score              NUMBER(1)      NOT NULL,
    f_score              NUMBER(1)      NOT NULL,
    m_score              NUMBER(1)      NOT NULL,
    rfm_code             VARCHAR2(3)    NOT NULL,
    rfm_avg_score        NUMBER(4, 2)   NOT NULL,
    segment_id           NUMBER(2)      NOT NULL,
    CONSTRAINT pk_fact_cust_rfm   PRIMARY KEY (customer_id),
    CONSTRAINT chk_rfm_recency    CHECK (recency_days >= 1),
    CONSTRAINT chk_rfm_freq       CHECK (frequency_orders >= 1),
    CONSTRAINT chk_rfm_r_score    CHECK (r_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_f_score    CHECK (f_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_m_score    CHECK (m_score BETWEEN 1 AND 5),
    CONSTRAINT chk_rfm_code_len   CHECK (LENGTH(rfm_code) = 3),
    CONSTRAINT chk_rfm_avg        CHECK (rfm_avg_score BETWEEN 1.00 AND 5.00),
    CONSTRAINT fk_rfm_customer    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    CONSTRAINT fk_rfm_segment     FOREIGN KEY (segment_id)  REFERENCES dim_segment (segment_id)
);

CREATE INDEX idx_fact_tx_customer ON fact_transactions (customer_id);
CREATE INDEX idx_fact_tx_date     ON fact_transactions (date_key);
CREATE INDEX idx_fact_tx_product  ON fact_transactions (stock_code);
CREATE INDEX idx_fact_rfm_seg     ON fact_customer_rfm (segment_id);
