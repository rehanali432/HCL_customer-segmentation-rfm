"""Build and query the SQLite Star Schema database mirroring Oracle SQL logic.

Reads:
    data/processed/clean_transactions.csv
    sql/schema_sqlite.sql
    sql/analysis_queries_sqlite.sql
    sql/data_quality_sqlite.sql

Writes:
    rfm_analytics.db (ignored by git)
    data/outputs/sql_rfm_customers.csv
    data/outputs/sql_q1_kpis.csv
    data/outputs/sql_q3_segment_summary.csv
    data/outputs/sql_q4_monthly_trend.csv
    data/outputs/sql_q5_country_category.csv
    data/outputs/sql_q6_single_vs_repeat.csv
    data/outputs/sql_q7_refund_impact.csv
    data/outputs/sql_dq_checks.json
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data/processed/clean_transactions.csv"
DB_PATH = ROOT / "rfm_analytics.db"
OUTPUTS_DIR = ROOT / "data/outputs"

SEGMENT_DEFINITIONS = [
    (1, "Champions", "Recent, frequent, high-spending loyal customers", "Reward with VIP early access, referral perks, and exclusive bundles", 1),
    (2, "Can't Lose Them", "Historically top-frequent and high-spend buyers now dormant (R=1)", "High-priority personal win-back outreach and exclusive retention credit", 2),
    (3, "Loyal Customers", "Consistent repeat buyers with strong frequency and spend", "Upsell premium tiers and enroll in points-based loyalty program", 3),
    (4, "Potential Loyalists", "Recent multi-order buyers developing purchase habit", "Offer curated cross-category recommendations and free-shipping thresholds", 4),
    (5, "New Customers", "Recent first-time buyers (Frequency = 1)", "Send onboarding sequence and time-bound second-order incentive", 5),
    (6, "At Risk & Hibernating", "Infrequent or older buyers with declining recency", "Launch targeted reactivation discounts and seasonal reminders", 6),
    (7, "Refunded / Zero-Spend", "Customers whose refunds equal or exceed purchases (Monetary <= 0)", "Audit product return reasons before including in promotional spend", 7),
]

# Analytical queries mirroring sql/analysis_queries.sql (Q1, Q3..Q7)
SQL_QUERIES = {
    "sql_q1_kpis": """
        SELECT
            COUNT(*) AS total_customers,
            SUM(CASE WHEN monetary_net > 0 THEN 1 ELSE 0 END) AS active_positive_customers,
            SUM(CASE WHEN monetary_net <= 0 THEN 1 ELSE 0 END) AS refunded_zero_customers,
            ROUND(SUM(monetary_net), 2) AS total_net_revenue_inr,
            ROUND(AVG(recency_days), 2) AS avg_recency_days,
            ROUND(AVG(frequency_orders), 2) AS avg_frequency_orders,
            ROUND(AVG(monetary_net), 2) AS avg_monetary_inr
        FROM fact_customer_rfm;
    """,
    "sql_q3_segment_summary": """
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
    """,
    "sql_q4_monthly_trend": """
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
    """,
    "sql_q5_country_category": """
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
    """,
    "sql_q6_single_vs_repeat": """
        SELECT
            CASE
                WHEN r.frequency_orders = 1 THEN 'Single-Order (F = 1)'
                ELSE 'Repeat Buyer (F >= 2)'
            END AS buyer_type,
            COUNT(*) AS customer_count,
            ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_customer_rfm), 2) AS customer_pct,
            ROUND(SUM(r.monetary_net), 2) AS total_net_revenue,
            ROUND(100.0 * SUM(r.monetary_net) / (SELECT SUM(monetary_net) FROM fact_customer_rfm), 2) AS revenue_pct,
            ROUND(AVG(r.recency_days), 2) AS avg_recency,
            ROUND(AVG(r.monetary_net), 2) AS avg_monetary
        FROM fact_customer_rfm r
        GROUP BY CASE WHEN r.frequency_orders = 1 THEN 'Single-Order (F = 1)' ELSE 'Repeat Buyer (F >= 2)' END
        ORDER BY customer_count DESC;
    """,
    "sql_q7_refund_impact": """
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
            ROUND(COALESCE(SUM(ct.gross_sales), 0), 2) AS gross_sales_inr,
            ROUND(COALESCE(SUM(ct.refund_amount), 0), 2) AS refund_deductions_inr,
            ROUND(COALESCE(SUM(ct.net_sales), 0), 2) AS net_revenue_inr,
            ROUND(
                COALESCE(100.0 * SUM(ct.refund_amount) / NULLIF(SUM(ct.gross_sales), 0), 0),
                2
            ) AS segment_refund_rate_pct
        FROM dim_segment s
        LEFT JOIN fact_customer_rfm r ON s.segment_id = r.segment_id
        LEFT JOIN cust_tx ct ON r.customer_id = ct.customer_id
        GROUP BY s.segment_id, s.segment_name, s.sort_order
        ORDER BY s.sort_order;
    """,
}


def run_sql_pipeline(clean_path: Path = CLEAN_PATH, db_path: Path = DB_PATH) -> dict:
    """Create SQLite DB, load dimensions & facts, compute SQL RFM, and export CSVs."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(clean_path, dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    df["InvoiceDate_dt"] = pd.to_datetime(df["InvoiceDate"])

    # Build dimension DataFrames
    dim_customer = (
        df[df["IsRefund"] == 0]
        .groupby("CustomerID", as_index=False)
        .agg(country=("Country", "first"), first_dt=("InvoiceDate_dt", "min"))
    )
    dim_customer["first_purchase_date"] = dim_customer["first_dt"].dt.strftime("%Y-%m-%d")
    dim_customer = dim_customer[["CustomerID", "country", "first_purchase_date"]].rename(
        columns={"CustomerID": "customer_id"}
    )

    dim_product = (
        df[df["IsRefund"] == 0]
        .groupby("StockCode", as_index=False)
        .agg(
            description=("Description", "first"),
            category=("Category", "first"),
            standard_unit_price=("UnitPrice", "median"),
        )
        .rename(columns={"StockCode": "stock_code"})
    )

    # Complete 2025 calendar dimension (365 days)
    all_dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    dim_date = pd.DataFrame(
        {
            "date_key": all_dates.strftime("%Y%m%d").astype(int),
            "full_date": all_dates.strftime("%Y-%m-%d"),
            "year_num": all_dates.year,
            "quarter_num": all_dates.quarter,
            "month_num": all_dates.month,
            "month_name": all_dates.strftime("%b"),
            "day_of_week": all_dates.strftime("%A"),
            "is_weekend": (all_dates.weekday >= 5).astype(int),
        }
    )

    dim_segment = pd.DataFrame(
        SEGMENT_DEFINITIONS,
        columns=["segment_id", "segment_name", "segment_description", "action_strategy", "sort_order"],
    )

    fact_tx = pd.DataFrame(
        {
            "invoice_no": df["InvoiceNo"],
            "customer_id": df["CustomerID"],
            "stock_code": df["StockCode"],
            "date_key": df["InvoiceDate_dt"].dt.strftime("%Y%m%d").astype(int),
            "invoice_timestamp": df["InvoiceDate"],
            "quantity": df["Quantity"].astype(int),
            "unit_price": df["UnitPrice"].round(2),
            "line_total": df["LineTotal"].round(2),
            "is_refund": df["IsRefund"].astype(int),
        }
    )

    if db_path.exists():
        db_path.unlink()

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript((ROOT / "sql/schema_sqlite.sql").read_text(encoding="utf-8"))

        dim_customer.to_sql("dim_customer", conn, if_exists="append", index=False)
        dim_product.to_sql("dim_product", conn, if_exists="append", index=False)
        dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
        dim_segment.to_sql("dim_segment", conn, if_exists="append", index=False)
        fact_tx.to_sql("fact_transactions", conn, if_exists="append", index=False)

        # Create views and materialize fact_customer_rfm from SQL NTILE(5) view
        conn.executescript((ROOT / "sql/analysis_queries_sqlite.sql").read_text(encoding="utf-8"))
        conn.execute(
            """
            INSERT INTO fact_customer_rfm (
                customer_id, last_purchase_date, recency_days, frequency_orders,
                monetary_net, r_score, f_score, m_score, rfm_code, rfm_avg_score, segment_id
            )
            SELECT
                customer_id, last_purchase_date, recency_days, frequency_orders,
                monetary_net, r_score, f_score, m_score, rfm_code, rfm_avg_score, segment_id
            FROM vw_customer_rfm_profile;
            """
        )
        conn.commit()

        # Export SQL RFM table joined with segment name (Q2)
        sql_rfm_df = pd.read_sql_query(
            """
            SELECT
                r.customer_id,
                c.country,
                r.last_purchase_date,
                r.recency_days,
                r.frequency_orders,
                r.monetary_net,
                r.r_score,
                r.f_score,
                r.m_score,
                r.rfm_code,
                r.rfm_avg_score,
                r.segment_id,
                s.segment_name
            FROM fact_customer_rfm r
            JOIN dim_customer c ON r.customer_id = c.customer_id
            JOIN dim_segment  s ON r.segment_id  = s.segment_id
            ORDER BY r.customer_id;
            """,
            conn,
        )
        sql_rfm_df.to_csv(OUTPUTS_DIR / "sql_rfm_customers.csv", index=False)

        # Run analytical queries and save CSV outputs
        query_outputs: dict[str, list[dict]] = {}
        for name, query in SQL_QUERIES.items():
            res_df = pd.read_sql_query(query, conn)
            res_df.to_csv(OUTPUTS_DIR / f"{name}.csv", index=False)
            query_outputs[name] = res_df.to_dict(orient="records")

        # Run Data Quality SQL checks
        dq_blocks = [
            stmt.strip()
            for stmt in (ROOT / "sql/data_quality_sqlite.sql").read_text(encoding="utf-8").split(";")
            if stmt.strip() and not all(line.strip().startswith("--") or not line.strip() for line in stmt.strip().splitlines())
        ]
        dq_results = [pd.read_sql_query(q, conn).to_dict(orient="records") for q in dq_blocks]
        (OUTPUTS_DIR / "sql_dq_checks.json").write_text(json.dumps(dq_results, indent=2), encoding="utf-8")

    return {"query_outputs": query_outputs, "dq_checks": dq_results}


if __name__ == "__main__":
    out = run_sql_pipeline()
    print("Q1 KPIs:", json.dumps(out["query_outputs"]["sql_q1_kpis"], indent=2))
    print("\nQ3 Segment Summary:")
    print(pd.DataFrame(out["query_outputs"]["sql_q3_segment_summary"]).to_string(index=False))
    print("\nDQ Checks:")
    print(json.dumps(out["dq_checks"], indent=2))
