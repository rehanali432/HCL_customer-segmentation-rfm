-- ============================================================================
-- Oracle SQL Analytical Queries, RFM NTILE(5) Scoring & Views (P8)
-- Target Platform: Oracle Database 19c / 21c / 23ai / Live SQL
-- Reference Date: 2026-01-01 (max InvoiceDate + 1 calendar day)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View 1: Customer RFM Profile View (with NTILE(5) scoring & CASE segments)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_customer_rfm_profile AS
WITH customer_base AS (
    SELECT
        t.customer_id,
        MAX(CASE WHEN t.is_refund = 0 THEN TRUNC(CAST(t.invoice_timestamp AS DATE)) END) AS last_purchase_date,
        COUNT(DISTINCT CASE WHEN t.is_refund = 0 THEN t.invoice_no END) AS frequency_orders,
        ROUND(SUM(t.line_total), 2) AS monetary_net
    FROM fact_transactions t
    GROUP BY t.customer_id
),
customer_metrics AS (
    SELECT
        customer_id,
        last_purchase_date,
        CAST(TO_DATE('2026-01-01', 'YYYY-MM-DD') - last_purchase_date AS NUMBER(10)) AS recency_days,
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
    TO_CHAR(cs.r_score) || TO_CHAR(cs.f_score) || TO_CHAR(cs.m_score) AS rfm_code,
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

-- ----------------------------------------------------------------------------
-- View 2: Segment Summary View (LEFT JOIN preserves empty segments with 0)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_segment_summary AS
SELECT
    s.segment_id,
    s.segment_name,
    s.sort_order,
    COUNT(r.customer_id) AS customer_count,
    ROUND(
        100.0 * COUNT(r.customer_id) / NULLIF(SUM(COUNT(r.customer_id)) OVER (), 0),
        2
    ) AS customer_pct,
    ROUND(NVL(SUM(r.monetary_net), 0), 2) AS total_revenue,
    ROUND(
        100.0 * NVL(SUM(r.monetary_net), 0) / NULLIF(SUM(NVL(SUM(r.monetary_net), 0)) OVER (), 0),
        2
    ) AS revenue_pct,
    ROUND(NVL(AVG(r.recency_days), 0), 2) AS avg_recency,
    ROUND(NVL(AVG(r.frequency_orders), 0), 2) AS avg_frequency,
    ROUND(NVL(AVG(r.monetary_net), 0), 2) AS avg_monetary
FROM dim_segment s
LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
GROUP BY s.segment_id, s.segment_name, s.sort_order;

-- ----------------------------------------------------------------------------
-- Q1: Executive KPI Summary
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN monetary_net > 0 THEN 1 ELSE 0 END) AS active_positive_customers,
    SUM(CASE WHEN monetary_net <= 0 THEN 1 ELSE 0 END) AS refunded_zero_customers,
    ROUND(SUM(monetary_net), 2) AS total_net_revenue_inr,
    ROUND(AVG(recency_days), 2) AS avg_recency_days,
    ROUND(AVG(frequency_orders), 2) AS avg_frequency_orders,
    ROUND(AVG(monetary_net), 2) AS avg_monetary_inr
FROM fact_customer_rfm;

-- ----------------------------------------------------------------------------
-- Q2: Computed RFM Customer Scores (via Oracle NTILE(5) View)
-- ----------------------------------------------------------------------------
SELECT * FROM vw_customer_rfm_profile ORDER BY customer_id;

-- ----------------------------------------------------------------------------
-- Q3: Segment Size & Revenue Contribution (including empty segments)
-- ----------------------------------------------------------------------------
SELECT
    segment_id,
    segment_name,
    customer_count,
    customer_pct,
    total_revenue,
    revenue_pct,
    avg_recency,
    avg_frequency,
    avg_monetary
FROM vw_segment_summary
ORDER BY sort_order;

-- ----------------------------------------------------------------------------
-- Q4: Monthly Net Revenue Trend with LAG() Month-over-Month Growth
-- ----------------------------------------------------------------------------
WITH monthly_stats AS (
    SELECT
        d.year_num,
        d.month_num,
        d.month_name,
        COUNT(DISTINCT CASE WHEN t.is_refund = 0 THEN t.invoice_no END) AS valid_orders,
        COUNT(DISTINCT t.customer_id) AS active_customers,
        ROUND(SUM(CASE WHEN t.is_refund = 0 THEN t.line_total ELSE 0 END), 2) AS gross_sales_inr,
        ROUND(SUM(CASE WHEN t.is_refund = 1 THEN ABS(t.line_total) ELSE 0 END), 2) AS refund_amount_inr,
        ROUND(SUM(t.line_total), 2) AS net_revenue_inr
    FROM fact_transactions t
    JOIN dim_date d ON t.date_key = d.date_key
    GROUP BY d.year_num, d.month_num, d.month_name
)
SELECT
    year_num,
    month_num,
    month_name,
    valid_orders,
    active_customers,
    gross_sales_inr,
    refund_amount_inr,
    net_revenue_inr,
    LAG(net_revenue_inr) OVER (ORDER BY year_num, month_num) AS prev_month_revenue,
    ROUND(
        100.0 * (net_revenue_inr - LAG(net_revenue_inr) OVER (ORDER BY year_num, month_num))
        / NULLIF(LAG(net_revenue_inr) OVER (ORDER BY year_num, month_num), 0),
        2
    ) AS mom_growth_pct
FROM monthly_stats
ORDER BY year_num, month_num;

-- ----------------------------------------------------------------------------
-- Q5: Country & Product Category Revenue and Refund Analysis
-- ----------------------------------------------------------------------------
SELECT
    c.country,
    p.category,
    COUNT(DISTINCT CASE WHEN t.is_refund = 0 THEN t.invoice_no END) AS valid_orders,
    COUNT(DISTINCT t.customer_id) AS customers,
    ROUND(SUM(CASE WHEN t.is_refund = 0 THEN t.line_total ELSE 0 END), 2) AS gross_sales_inr,
    ROUND(SUM(CASE WHEN t.is_refund = 1 THEN ABS(t.line_total) ELSE 0 END), 2) AS refund_inr,
    ROUND(SUM(t.line_total), 2) AS net_revenue_inr,
    ROUND(
        100.0 * SUM(CASE WHEN t.is_refund = 1 THEN ABS(t.line_total) ELSE 0 END)
        / NULLIF(SUM(CASE WHEN t.is_refund = 0 THEN t.line_total ELSE 0 END), 0),
        2
    ) AS refund_rate_pct
FROM fact_transactions t
JOIN dim_customer c ON t.customer_id = c.customer_id
JOIN dim_product  p ON t.stock_code  = p.stock_code
GROUP BY c.country, p.category
ORDER BY c.country, net_revenue_inr DESC;

-- ----------------------------------------------------------------------------
-- Q6: Single-Order (Frequency = 1) vs. Repeat Buyers Analysis
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN r.frequency_orders = 1 THEN 'Single-Order (F = 1)'
        ELSE 'Repeat Buyer (F >= 2)'
    END AS buyer_type,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_pct,
    ROUND(SUM(r.monetary_net), 2) AS total_net_revenue,
    ROUND(100.0 * SUM(r.monetary_net) / SUM(SUM(r.monetary_net)) OVER (), 2) AS revenue_pct,
    ROUND(AVG(r.recency_days), 2) AS avg_recency,
    ROUND(AVG(r.monetary_net), 2) AS avg_monetary
FROM fact_customer_rfm r
GROUP BY CASE WHEN r.frequency_orders = 1 THEN 'Single-Order (F = 1)' ELSE 'Repeat Buyer (F >= 2)' END
ORDER BY customer_count DESC;

-- ----------------------------------------------------------------------------
-- Q7: Segment-Level Gross Sales vs. Refund Impact
-- ----------------------------------------------------------------------------
WITH cust_tx AS (
    SELECT
        customer_id,
        ROUND(SUM(CASE WHEN is_refund = 0 THEN line_total ELSE 0 END), 2) AS gross_sales,
        ROUND(SUM(CASE WHEN is_refund = 1 THEN ABS(line_total) ELSE 0 END), 2) AS refund_amount,
        ROUND(SUM(line_total), 2) AS net_sales
    FROM fact_transactions
    GROUP BY customer_id
)
SELECT
    s.segment_name,
    COUNT(r.customer_id) AS customer_count,
    ROUND(NVL(SUM(ct.gross_sales), 0), 2) AS gross_sales_inr,
    ROUND(NVL(SUM(ct.refund_amount), 0), 2) AS refund_deductions_inr,
    ROUND(NVL(SUM(ct.net_sales), 0), 2) AS net_revenue_inr,
    ROUND(
        NVL(100.0 * SUM(ct.refund_amount) / NULLIF(SUM(ct.gross_sales), 0), 0),
        2
    ) AS segment_refund_rate_pct
FROM dim_segment s
LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
LEFT JOIN cust_tx ct ON r.customer_id = ct.customer_id
GROUP BY s.segment_id, s.segment_name, s.sort_order
ORDER BY s.sort_order;
