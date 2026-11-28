"""Compute RFM outputs, executive KPIs, Python-vs-SQL reconciliation, and charts (P9).

Assumptions:
    - Currency is INR across all transactions in 2025.
    - Analysis Reference Date is fixed at 2026-01-01 (max clean InvoiceDate + 1 day).
    - Net Revenue = Gross Purchases - Refund Deductions.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import seaborn as sns

# Allow running directly as `python src/eda_and_kpis.py`
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rfm_calculation import compute_rfm_metrics
from segmentation import assign_segments, summarize_segments

ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data/processed/clean_transactions.csv"
SQL_RFM_PATH = ROOT / "data/outputs/sql_rfm_customers.csv"
OUTPUTS_DIR = ROOT / "data/outputs"
CHARTS_DIR = ROOT / "reports/charts"
KPIS_PATH = ROOT / "reports/kpis.json"

PALETTE_PRIMARY = "#1E3A8A"
PALETTE_TEAL = "#0F766E"
PALETTE_AMBER = "#D97706"
PALETTE_CORAL = "#DC2626"
PALETTE_SLATE = "#64748B"


def _style_ax(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.set_axisbelow(True)


def generate_charts(df_clean: pd.DataFrame, rfm_df: pd.DataFrame, seg_df: pd.DataFrame) -> list[str]:
    """Generate clean, restrained analytical charts saved to reports/charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    saved: list[str] = []

    df = df_clean.copy()
    df["InvoiceDate_dt"] = pd.to_datetime(df["InvoiceDate"])
    df["MonthNum"] = df["InvoiceDate_dt"].dt.month
    df["MonthName"] = df["InvoiceDate_dt"].dt.strftime("%b")

    # 1. Monthly Net Revenue Trend & Valid Orders
    monthly = (
        df.groupby(["MonthNum", "MonthName"], as_index=False)
        .agg(
            net_revenue=("LineTotal", "sum"),
            valid_orders=("InvoiceNo", lambda s: s[~s.str.startswith("C")].nunique()),
        )
        .sort_values("MonthNum")
    )
    fig, ax1 = plt.subplots(figsize=(10.5, 5.2), dpi=180)
    bars = ax1.bar(monthly["MonthName"], monthly["net_revenue"] / 1e5, color="#93C5FD", edgecolor=PALETTE_PRIMARY, linewidth=0.8, label="Net Revenue (INR Lakhs)")
    ax1.set_ylabel("Net Revenue (INR Lakhs)", color=PALETTE_PRIMARY, fontweight="bold")
    ax1.set_xlabel("Month (2025)", fontweight="bold")
    ax1.set_title("Monthly Net Revenue & Order Volume Trend (2025)", fontsize=13, fontweight="bold", pad=14)
    _style_ax(ax1)

    ax2 = ax1.twinx()
    ax2.plot(monthly["MonthName"], monthly["valid_orders"], color=PALETTE_TEAL, marker="o", linewidth=2.2, label="Valid Orders")
    ax2.set_ylabel("Valid Orders", color=PALETTE_TEAL, fontweight="bold")
    ax2.spines["top"].set_visible(False)
    ax2.grid(False)

    for bar in bars:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.8, f"{h:.1f}L", ha="center", va="bottom", fontsize=8, color="#1E293B")

    fig.tight_layout()
    p1 = CHARTS_DIR / "01_monthly_revenue_trend.png"
    fig.savefig(p1, dpi=180, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p1))

    # 2. Net Revenue & Customers by Country (Region)
    country_df = (
        df.groupby("Country", as_index=False)
        .agg(net_revenue=("LineTotal", "sum"), customers=("CustomerID", "nunique"))
        .sort_values("net_revenue", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=180)
    bars = ax.barh(country_df["Country"], country_df["net_revenue"] / 1e5, color=PALETTE_PRIMARY, alpha=0.88)
    ax.set_xlabel("Net Revenue (INR Lakhs)", fontweight="bold")
    ax.set_title("Net Revenue & Customer Reach by Region (Country)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(0, (country_df["net_revenue"].max() / 1e5) * 1.24)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.set_axisbelow(True)
    for bar, (_, row) in zip(bars, country_df.iterrows()):
        w = bar.get_width()
        ax.text(w + 3.0, bar.get_y() + bar.get_height() / 2, f"INR {w:.1f}L ({int(row['customers'])} cust.)", va="center", fontsize=8.8, color="#0F172A")
    fig.tight_layout()
    p2 = CHARTS_DIR / "02_revenue_by_country.png"
    fig.savefig(p2, dpi=180, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p2))

    # 3. Net Revenue & Refund Rate by Product Category
    cat_df = df.groupby("Category", as_index=False).agg(
        gross=("LineTotal", lambda s: s[s > 0].sum()),
        refund=("LineTotal", lambda s: abs(s[s < 0].sum())),
        net=("LineTotal", "sum"),
    )
    cat_df["refund_pct"] = (100.0 * cat_df["refund"] / cat_df["gross"]).round(2)
    cat_df = cat_df.sort_values("net", ascending=True)

    fig, ax = plt.subplots(figsize=(9.8, 4.8), dpi=180)
    bars = ax.barh(cat_df["Category"], cat_df["net"] / 1e5, color=PALETTE_TEAL, alpha=0.88)
    ax.set_xlabel("Net Revenue (INR Lakhs)", fontweight="bold")
    ax.set_title("Net Revenue & Refund Rate by Product Category", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(0, (cat_df["net"].max() / 1e5) * 1.24)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.set_axisbelow(True)
    for bar, (_, row) in zip(bars, cat_df.iterrows()):
        w = bar.get_width()
        ax.text(w + 1.8, bar.get_y() + bar.get_height() / 2, f"INR {w:.1f}L (Refund: {row['refund_pct']:.2f}%)", va="center", fontsize=8.8, color="#0F172A")
    fig.tight_layout()
    p3 = CHARTS_DIR / "03_revenue_by_category.png"
    fig.savefig(p3, dpi=180, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p3))

    # 4. Segment Size vs. Net Revenue Contribution (showing all 7 segments incl. empty)
    seg_plot = seg_df.sort_values("sort_order", ascending=False).copy()
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(13.2, 5.4), dpi=180, sharey=True)

    b1 = ax_l.barh(seg_plot["segment_name"], seg_plot["customer_count"], color=PALETTE_PRIMARY, alpha=0.9)
    ax_l.set_title("Customer Count by RFM Segment", fontsize=11.5, fontweight="bold")
    ax_l.set_xlabel("Customers")
    ax_l.set_xlim(0, seg_plot["customer_count"].max() * 1.28)
    ax_l.spines["top"].set_visible(False)
    ax_l.spines["right"].set_visible(False)
    for bar, (_, row) in zip(b1, seg_plot.iterrows()):
        w = bar.get_width()
        ax_l.text(w + 6, bar.get_y() + bar.get_height() / 2, f"{int(row['customer_count'])} ({row['customer_pct']:.1f}%)", va="center", fontsize=8.6)

    b2 = ax_r.barh(seg_plot["segment_name"], seg_plot["total_revenue"] / 1e5, color=PALETTE_TEAL, alpha=0.9)
    ax_r.set_title("Net Revenue by RFM Segment (INR Lakhs)", fontsize=11.5, fontweight="bold")
    ax_r.set_xlabel("Net Revenue (INR Lakhs)")
    ax_r.set_xlim(0, (seg_plot["total_revenue"].max() / 1e5) * 1.30)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)
    for bar, (_, row) in zip(b2, seg_plot.iterrows()):
        w = bar.get_width()
        ax_r.text(w + 3.0, bar.get_y() + bar.get_height() / 2, f"INR {w:.1f}L ({row['revenue_pct']:.1f}%)", va="center", fontsize=8.6)

    fig.suptitle("RFM Segment Size vs. Revenue Concentration (Includes Empty & Zero-Spend Tiers)", fontsize=13.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    p4 = CHARTS_DIR / "04_segment_size_and_revenue.png"
    fig.savefig(p4, dpi=180, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p4))

    # 5. Problem Area Analysis: Churn Recency Risk & Single-Order vs. Repeat Gap
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.0), dpi=180)

    active_segs = seg_df[seg_df["customer_count"] > 0].sort_values("avg_recency", ascending=True)
    colors = [PALETTE_CORAL if r > 150 else (PALETTE_AMBER if r > 60 else PALETTE_TEAL) for r in active_segs["avg_recency"]]
    bars1 = ax1.barh(active_segs["segment_name"], active_segs["avg_recency"], color=colors, alpha=0.9)
    ax1.set_title("Average Recency (Days) — Churn Vulnerability", fontsize=11.5, fontweight="bold")
    ax1.set_xlabel("Average Days Since Last Purchase")
    ax1.set_xlim(0, active_segs["avg_recency"].max() * 1.24)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + 3.5, bar.get_y() + bar.get_height() / 2, f"{w:.1f} d", va="center", fontsize=8.8)

    buyer_type = (
        rfm_df.assign(BuyerType=rfm_df["Frequency"].map(lambda f: "Single-Order\n(F = 1)" if f == 1 else "Repeat Buyer\n(F >= 2)"))
        .groupby("BuyerType", as_index=False)
        .agg(customers=("CustomerID", "count"), revenue=("Monetary", "sum"))
    )
    buyer_type["cust_pct"] = 100.0 * buyer_type["customers"] / buyer_type["customers"].sum()
    buyer_type["rev_pct"] = 100.0 * buyer_type["revenue"] / buyer_type["revenue"].sum()

    x = range(len(buyer_type))
    width = 0.35
    b_c = ax2.bar([i - width / 2 for i in x], buyer_type["cust_pct"], width=width, color=PALETTE_SLATE, label="% of Customers")
    b_r = ax2.bar([i + width / 2 for i in x], buyer_type["rev_pct"], width=width, color=PALETTE_PRIMARY, label="% of Net Revenue")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(buyer_type["BuyerType"], fontweight="bold")
    ax2.set_ylim(0, 112)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.set_title("Retention Gap: Single-Order vs. Repeat Buyers", fontsize=11.5, fontweight="bold")
    ax2.legend(frameon=False)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar in list(b_c) + list(b_r):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")

    fig.suptitle("Problem Area Diagnostics: Recency Risk & One-Time Buyer Drop-Off", fontsize=13.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    p5 = CHARTS_DIR / "05_problem_area_churn_and_retention.png"
    fig.savefig(p5, dpi=180, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p5))

    return saved


def run_p9_pipeline() -> dict:
    """Compute Python RFM, segment summaries, KPIs, charts, and verify SQL reconciliation."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    KPIS_PATH.parent.mkdir(parents=True, exist_ok=True)

    df_clean = pd.read_csv(CLEAN_PATH, dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    rfm_df = compute_rfm_metrics(df_clean)
    segmented_df = assign_segments(rfm_df)
    seg_summary_df = summarize_segments(segmented_df)

    rfm_out_path = OUTPUTS_DIR / "rfm_customers.csv"
    seg_out_path = OUTPUTS_DIR / "segment_summary.csv"
    segmented_df.to_csv(rfm_out_path, index=False)
    seg_summary_df.to_csv(seg_out_path, index=False)

    # Reconcile Python RFM outputs bit-for-bit against SQLite SQL NTILE(5) output
    reconciliation = {"sql_file_checked": False, "exact_match": False}
    if SQL_RFM_PATH.exists():
        sql_df = pd.read_csv(SQL_RFM_PATH, dtype={"customer_id": str})
        merged = segmented_df.merge(sql_df, left_on="CustomerID", right_on="customer_id", how="outer")
        mismatches = merged[
            (merged["Recency"] != merged["recency_days"])
            | (merged["Frequency"] != merged["frequency_orders"])
            | ((merged["Monetary"] - merged["monetary_net"]).abs() > 0.01)
            | (merged["R_Score"] != merged["r_score"])
            | (merged["F_Score"] != merged["f_score"])
            | (merged["M_Score"] != merged["m_score"])
            | (merged["Segment"] != merged["segment_name"])
        ]
        reconciliation = {
            "sql_file_checked": True,
            "customers_compared": int(len(merged)),
            "mismatch_count": int(len(mismatches)),
            "exact_match": bool(len(mismatches) == 0),
        }
        assert len(mismatches) == 0, f"Python vs SQL mismatch on {len(mismatches)} customers!"

    chart_paths = generate_charts(df_clean, segmented_df, seg_summary_df)

    # Assemble verified KPI JSON
    gross_sales = round(float(df_clean.loc[df_clean["IsRefund"] == 0, "LineTotal"].sum()), 2)
    refund_amt = round(float(abs(df_clean.loc[df_clean["IsRefund"] == 1, "LineTotal"].sum())), 2)
    net_rev = round(float(df_clean["LineTotal"].sum()), 2)
    single_order_df = segmented_df[segmented_df["Frequency"] == 1]

    kpis = {
        "analysis_reference_date": "2026-01-01",
        "currency": "INR",
        "total_customers": int(len(segmented_df)),
        "active_positive_customers": int((segmented_df["Monetary"] > 0).sum()),
        "refunded_zero_customers": int((segmented_df["Monetary"] <= 0).sum()),
        "total_clean_transactions": int(len(df_clean)),
        "valid_purchase_orders": int(df_clean.loc[df_clean["IsRefund"] == 0, "InvoiceNo"].nunique()),
        "refund_invoice_count": int(df_clean.loc[df_clean["IsRefund"] == 1, "InvoiceNo"].nunique()),
        "gross_sales_inr": gross_sales,
        "refund_amount_inr": refund_amt,
        "refund_rate_pct": round(100.0 * refund_amt / gross_sales, 2),
        "total_net_revenue_inr": net_rev,
        "avg_recency_days": round(float(segmented_df["Recency"].mean()), 2),
        "avg_frequency_orders": round(float(segmented_df["Frequency"].mean()), 2),
        "avg_monetary_inr": round(float(segmented_df["Monetary"].mean()), 2),
        "single_order_customers": int(len(single_order_df)),
        "single_order_customer_pct": round(100.0 * len(single_order_df) / len(segmented_df), 2),
        "single_order_revenue_inr": round(float(single_order_df["Monetary"].sum()), 2),
        "populated_segments_count": int((seg_summary_df["customer_count"] > 0).sum()),
        "defined_segments_count": int(len(seg_summary_df)),
        "empty_segments": seg_summary_df.loc[seg_summary_df["customer_count"] == 0, "segment_name"].tolist(),
        "top_country_by_revenue": str(df_clean.groupby("Country")["LineTotal"].sum().idxmax()),
        "top_category_by_revenue": str(df_clean.groupby("Category")["LineTotal"].sum().idxmax()),
        "python_sql_reconciliation": reconciliation,
        "charts_generated": chart_paths,
        "segment_summary": seg_summary_df[
            ["segment_id", "segment_name", "customer_count", "customer_pct", "total_revenue", "revenue_pct", "avg_recency", "avg_frequency", "avg_monetary"]
        ].to_dict(orient="records"),
    }
    KPIS_PATH.write_text(json.dumps(kpis, indent=2), encoding="utf-8")
    return kpis


if __name__ == "__main__":
    summary = run_p9_pipeline()
    print(json.dumps(summary, indent=2))
