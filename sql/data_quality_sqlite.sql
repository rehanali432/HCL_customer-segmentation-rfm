-- ============================================================================
-- SQLite Data-Quality & Reconciliation Queries (Executed by src/sql_runner.py)
-- ============================================================================

-- DQ1: Row count inventory
SELECT 'dim_customer' AS table_name, COUNT(*) AS row_count FROM dim_customer
UNION ALL SELECT 'dim_product', COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL SELECT 'dim_segment', COUNT(*) FROM dim_segment
UNION ALL SELECT 'fact_transactions', COUNT(*) FROM fact_transactions
UNION ALL SELECT 'fact_customer_rfm', COUNT(*) FROM fact_customer_rfm;

-- DQ2: Orphan foreign key check
SELECT
    COUNT(*) AS total_tx_rows,
    SUM(CASE WHEN c.customer_id IS NULL THEN 1 ELSE 0 END) AS orphan_customers,
    SUM(CASE WHEN p.stock_code  IS NULL THEN 1 ELSE 0 END) AS orphan_products,
    SUM(CASE WHEN d.date_key    IS NULL THEN 1 ELSE 0 END) AS orphan_dates
FROM fact_transactions f
LEFT JOIN dim_customer c ON f.customer_id = c.customer_id
LEFT JOIN dim_product  p ON f.stock_code  = p.stock_code
LEFT JOIN dim_date     d ON f.date_key    = d.date_key;

-- DQ3: Sign consistency check
SELECT
    is_refund,
    COUNT(*) AS line_count,
    MIN(quantity) AS min_qty,
    MAX(quantity) AS max_qty,
    MIN(unit_price) AS min_price,
    ROUND(SUM(line_total), 2) AS total_inr
FROM fact_transactions
GROUP BY is_refund
ORDER BY is_refund;

-- DQ4: Customer assignment completeness
SELECT
    (SELECT COUNT(*) FROM dim_customer) AS dim_customers,
    (SELECT COUNT(*) FROM fact_customer_rfm) AS rfm_customers,
    (SELECT COUNT(*)
     FROM dim_customer c
     LEFT JOIN fact_customer_rfm r ON c.customer_id = r.customer_id
     WHERE r.customer_id IS NULL) AS unassigned_customers,
    (SELECT COUNT(*)
     FROM fact_customer_rfm r
     LEFT JOIN dim_segment s ON r.segment_id = s.segment_id
     WHERE s.segment_id IS NULL) AS invalid_segment_rows;

-- DQ5: Revenue reconciliation between transaction fact and customer RFM fact
SELECT
    ROUND((SELECT SUM(line_total) FROM fact_transactions), 2) AS fact_tx_net_revenue,
    ROUND((SELECT SUM(monetary_net) FROM fact_customer_rfm), 2) AS rfm_net_revenue,
    ROUND(
        (SELECT SUM(line_total) FROM fact_transactions)
        - (SELECT SUM(monetary_net) FROM fact_customer_rfm),
        2
    ) AS discrepancy;
