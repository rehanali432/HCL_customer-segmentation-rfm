-- ============================================================================
-- SQLite Analytical Queries & NTILE(5) Views (Executable Mirror of Oracle SQL)
-- Reference Date: 2026-01-01
-- ============================================================================

DROP VIEW IF EXISTS vw_segment_summary;
DROP VIEW IF EXISTS vw_customer_rfm_profile;

CREATE VIEW vw_customer_rfm_profile AS
WITH customer_base AS (
    SELECT
        t.customer_id,
        MAX(CASE WHEN t.is_refund = 0 THEN DATE(t.invoice_timestamp) END) AS last_purchase_date,
        COUNT(DISTINCT CASE WHEN t.is_refund = 0 THEN t.invoice_no END) AS frequency_orders,
        ROUND(SUM(t.line_total), 2) AS monetary_net
    FROM fact_transactions t
    GROUP BY t.customer_id
),
customer_metrics AS (
    SELECT
        customer_id,
        last_purchase_date,
        CAST(ROUND(JULIANDAY('2026-01-01') - JULIANDAY(last_purchase_date)) AS INTEGER) AS recency_days,
        frequency_orders,
        monetary_net
    FROM customer_base
),
positive_scored AS (
    SELECT
        customer_id,
        last_purchase_date,
        recency_days,
        frequency_orders,
        monetary_net,
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net ASC, customer_id ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary_net ASC, frequency_orders ASC, customer_id ASC) AS m_score
    FROM customer_metrics
    WHERE monetary_net > 0
),
combined_scores AS (
    SELECT
        customer_id,
        last_purchase_date,
        recency_days,
        frequency_orders,
        monetary_net,
        r_score,
        f_score,
        m_score
    FROM positive_scored
    UNION ALL
    SELECT
        customer_id,
        last_purchase_date,
        recency_days,
        frequency_orders,
        monetary_net,
        1 AS r_score,
        1 AS f_score,
        1 AS m_score
    FROM customer_metrics
    WHERE monetary_net <= 0
)
SELECT
    cs.customer_id,
    c.country,
    cs.last_purchase_date,
    cs.recency_days,
    cs.frequency_orders,
    cs.monetary_net,
    cs.r_score,
    cs.f_score,
    cs.m_score,
    CAST(cs.r_score AS TEXT) || CAST(cs.f_score AS TEXT) || CAST(cs.m_score AS TEXT) AS rfm_code,
    ROUND((cs.r_score + cs.f_score + cs.m_score) / 3.0, 2) AS rfm_avg_score,
    CASE
        WHEN cs.monetary_net <= 0 THEN 7
        WHEN cs.r_score >= 4 AND cs.f_score >= 4 AND cs.m_score >= 4 THEN 1
        WHEN cs.r_score = 1  AND cs.f_score >= 4 AND cs.m_score >= 4 THEN 2
        WHEN cs.f_score >= 3 AND cs.m_score >= 3 THEN 3
        WHEN cs.r_score >= 3 AND cs.f_score >= 2 THEN 4
        WHEN cs.r_score >= 4 AND cs.f_score = 1  THEN 5
        ELSE 6
    END AS segment_id
FROM combined_scores cs
JOIN dim_customer c ON cs.customer_id = c.customer_id;

CREATE VIEW vw_segment_summary AS
SELECT
    s.segment_id,
    s.segment_name,
    s.sort_order,
    COUNT(r.customer_id) AS customer_count,
    ROUND(
        100.0 * COUNT(r.customer_id) / NULLIF((SELECT COUNT(*) FROM fact_customer_rfm), 0),
        2
    ) AS customer_pct,
    ROUND(COALESCE(SUM(r.monetary_net), 0), 2) AS total_revenue,
    ROUND(
        100.0 * COALESCE(SUM(r.monetary_net), 0) / NULLIF((SELECT SUM(monetary_net) FROM fact_customer_rfm), 0),
        2
    ) AS revenue_pct,
    ROUND(COALESCE(AVG(r.recency_days), 0), 2) AS avg_recency,
    ROUND(COALESCE(AVG(r.frequency_orders), 0), 2) AS avg_frequency,
    ROUND(COALESCE(AVG(r.monetary_net), 0), 2) AS avg_monetary
FROM dim_segment s
LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
GROUP BY s.segment_id, s.segment_name, s.sort_order;
