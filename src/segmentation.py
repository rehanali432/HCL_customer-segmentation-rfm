"""Customer segmentation and empty-segment-safe summary module (P9)."""

from __future__ import annotations

import pandas as pd

SEGMENT_MASTER = [
    {
        "segment_id": 1,
        "segment_name": "Champions",
        "segment_description": "Recent, frequent, high-spending loyal customers",
        "action_strategy": "Reward with VIP early access, referral perks, and exclusive bundles",
        "sort_order": 1,
    },
    {
        "segment_id": 2,
        "segment_name": "Can't Lose Them",
        "segment_description": "Historically top-frequent and high-spend buyers now dormant (R=1)",
        "action_strategy": "High-priority personal win-back outreach and exclusive retention credit",
        "sort_order": 2,
    },
    {
        "segment_id": 3,
        "segment_name": "Loyal Customers",
        "segment_description": "Consistent repeat buyers with strong frequency and spend",
        "action_strategy": "Upsell premium tiers and enroll in points-based loyalty program",
        "sort_order": 3,
    },
    {
        "segment_id": 4,
        "segment_name": "Potential Loyalists",
        "segment_description": "Recent multi-order buyers developing purchase habit",
        "action_strategy": "Offer curated cross-category recommendations and free-shipping thresholds",
        "sort_order": 4,
    },
    {
        "segment_id": 5,
        "segment_name": "New Customers",
        "segment_description": "Recent first-time buyers (Frequency = 1)",
        "action_strategy": "Send onboarding sequence and time-bound second-order incentive",
        "sort_order": 5,
    },
    {
        "segment_id": 6,
        "segment_name": "At Risk & Hibernating",
        "segment_description": "Infrequent or older buyers with declining recency",
        "action_strategy": "Launch targeted reactivation discounts and seasonal reminders",
        "sort_order": 6,
    },
    {
        "segment_id": 7,
        "segment_name": "Refunded / Zero-Spend",
        "segment_description": "Customers whose refunds equal or exceed purchases (Monetary <= 0)",
        "action_strategy": "Audit product return reasons before including in promotional spend",
        "sort_order": 7,
    },
]

SEGMENT_NAME_BY_ID = {row["segment_id"]: row["segment_name"] for row in SEGMENT_MASTER}


def classify_customer_row(row: pd.Series) -> int:
    """Assign deterministic mutually exclusive segment_id (1..7) per docs/methodology.md."""
    if float(row["Monetary"]) <= 0:
        return 7
    r, f, m = int(row["R_Score"]), int(row["F_Score"]), int(row["M_Score"])
    if r >= 4 and f >= 4 and m >= 4:
        return 1
    if r == 1 and f >= 4 and m >= 4:
        return 2
    if f >= 3 and m >= 3:
        return 3
    if r >= 3 and f >= 2:
        return 4
    if r >= 4 and f == 1:
        return 5
    return 6


def assign_segments(rfm_df: pd.DataFrame) -> pd.DataFrame:
    """Attach segment_id and Segment name to every customer in rfm_df."""
    out = rfm_df.copy()
    if out.empty:
        out["segment_id"] = pd.Series(dtype="int64")
        out["Segment"] = pd.Series(dtype="string")
        return out

    out["segment_id"] = out.apply(classify_customer_row, axis=1).astype(int)
    out["Segment"] = out["segment_id"].map(SEGMENT_NAME_BY_ID)
    return out


def summarize_segments(segmented_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate segment size, revenue, and averages while preserving empty segments."""
    master_df = pd.DataFrame(SEGMENT_MASTER)

    if segmented_df.empty:
        agg = pd.DataFrame(
            columns=[
                "segment_id",
                "customer_count",
                "total_revenue",
                "gross_sales",
                "refund_amount",
                "avg_recency",
                "avg_frequency",
                "avg_monetary",
            ]
        )
    else:
        agg = segmented_df.groupby("segment_id", as_index=False).agg(
            customer_count=("CustomerID", "count"),
            total_revenue=("Monetary", "sum"),
            gross_sales=("GrossSales", "sum"),
            refund_amount=("RefundAmount", "sum"),
            avg_recency=("Recency", "mean"),
            avg_frequency=("Frequency", "mean"),
            avg_monetary=("Monetary", "mean"),
        )

    summary = master_df.merge(agg, on="segment_id", how="left").sort_values("sort_order")

    fill_zero_cols = [
        "customer_count",
        "total_revenue",
        "gross_sales",
        "refund_amount",
        "avg_recency",
        "avg_frequency",
        "avg_monetary",
    ]
    for col in fill_zero_cols:
        summary[col] = summary[col].fillna(0.0)

    summary["customer_count"] = summary["customer_count"].astype(int)
    total_cust = int(summary["customer_count"].sum())
    total_rev = float(summary["total_revenue"].sum())

    summary["customer_pct"] = (
        (100.0 * summary["customer_count"] / total_cust).round(2) if total_cust > 0 else 0.0
    )
    summary["revenue_pct"] = (
        (100.0 * summary["total_revenue"] / total_rev).round(2) if total_rev != 0 else 0.0
    )

    for col in ["total_revenue", "gross_sales", "refund_amount", "avg_recency", "avg_frequency", "avg_monetary"]:
        summary[col] = summary[col].round(2)

    ordered_cols = [
        "segment_id",
        "segment_name",
        "sort_order",
        "customer_count",
        "customer_pct",
        "total_revenue",
        "revenue_pct",
        "gross_sales",
        "refund_amount",
        "avg_recency",
        "avg_frequency",
        "avg_monetary",
        "segment_description",
        "action_strategy",
    ]
    return summary[ordered_cols].reset_index(drop=True)
