"""RFM metric computation and deterministic NTILE(5) scoring module (P9).

Matches the exact specification in docs/methodology.md and sql/analysis_queries.sql
so Python and SQL outputs reconcile to 0.00 discrepancy.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

DEFAULT_REFERENCE_DATE = pd.Timestamp("2026-01-01")


def assign_ntile(df: pd.DataFrame, sort_cols: list[str], ascending: list[bool], n_bins: int = 5) -> pd.Series:
    """Assign exact SQL NTILE(n_bins) bucket numbers (1..n_bins) with deterministic tie-breakers."""
    n = len(df)
    if n == 0:
        return pd.Series(dtype="int64")

    ordered = df.sort_values(by=sort_cols, ascending=ascending, kind="mergesort")
    q, rem = divmod(n, n_bins)
    labels: list[int] = []
    for bucket in range(1, n_bins + 1):
        size = q + (1 if bucket <= rem else 0)
        if size > 0:
            labels.extend([bucket] * size)

    return pd.Series(labels, index=ordered.index, dtype="int64").reindex(df.index)


def compute_rfm_metrics(
    clean_df: pd.DataFrame,
    reference_date: str | pd.Timestamp = DEFAULT_REFERENCE_DATE,
) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary, and 1-5 scores for every valid customer."""
    if clean_df.empty:
        return pd.DataFrame(
            columns=[
                "CustomerID",
                "Country",
                "LastPurchaseDate",
                "Recency",
                "Frequency",
                "Monetary",
                "GrossSales",
                "RefundAmount",
                "R_Score",
                "F_Score",
                "M_Score",
                "RFM_Code",
                "RFM_Avg_Score",
            ]
        )

    ref_dt = pd.Timestamp(reference_date).normalize()
    df = clean_df.copy()
    df["CustomerID"] = df["CustomerID"].astype(str).str.strip()
    df["InvoiceDate_dt"] = pd.to_datetime(df["InvoiceDate"]).dt.normalize()

    sales = df[df["IsRefund"] == 0]
    if sales.empty:
        raise ValueError("No valid non-refund sales rows found to compute Recency and Frequency.")

    cust_sales = sales.groupby("CustomerID", as_index=False).agg(
        Country=("Country", "first"),
        LastPurchaseDate_dt=("InvoiceDate_dt", "max"),
        Frequency=("InvoiceNo", "nunique"),
        GrossSales=("LineTotal", "sum"),
    )

    cust_refunds = (
        df[df["IsRefund"] == 1]
        .groupby("CustomerID", as_index=False)["LineTotal"]
        .sum()
        .rename(columns={"LineTotal": "RefundLineSum"})
    )

    cust_net = (
        df.groupby("CustomerID", as_index=False)["LineTotal"]
        .sum()
        .rename(columns={"LineTotal": "Monetary"})
    )

    rfm = cust_sales.merge(cust_refunds, on="CustomerID", how="left").merge(
        cust_net, on="CustomerID", how="left"
    )
    rfm["RefundAmount"] = (-rfm["RefundLineSum"].fillna(0.0)).round(2)
    rfm["GrossSales"] = rfm["GrossSales"].round(2)
    rfm["Monetary"] = rfm["Monetary"].round(2)
    rfm["Recency"] = (ref_dt - rfm["LastPurchaseDate_dt"]).dt.days.astype(int)
    rfm["LastPurchaseDate"] = rfm["LastPurchaseDate_dt"].dt.strftime("%Y-%m-%d")

    # Separate positive-spend customers from net-zero/negative full-refund customers
    pos_mask = rfm["Monetary"] > 0
    pos_df = rfm.loc[pos_mask].copy()

    if not pos_df.empty:
        pos_df["R_Score"] = assign_ntile(pos_df, ["Recency", "CustomerID"], [False, True], n_bins=5)
        pos_df["F_Score"] = assign_ntile(
            pos_df, ["Frequency", "Monetary", "CustomerID"], [True, True, True], n_bins=5
        )
        pos_df["M_Score"] = assign_ntile(
            pos_df, ["Monetary", "Frequency", "CustomerID"], [True, True, True], n_bins=5
        )
        rfm.loc[pos_mask, ["R_Score", "F_Score", "M_Score"]] = pos_df[["R_Score", "F_Score", "M_Score"]]

    # Full-refund / zero-spend edge cases receive floor score 111 and dedicated segment
    rfm.loc[~pos_mask, ["R_Score", "F_Score", "M_Score"]] = 1

    for col in ["R_Score", "F_Score", "M_Score"]:
        rfm[col] = rfm[col].astype(int)

    rfm["RFM_Code"] = (
        rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)
    )
    rfm["RFM_Avg_Score"] = ((rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]) / 3.0).round(2)

    cols = [
        "CustomerID",
        "Country",
        "LastPurchaseDate",
        "Recency",
        "Frequency",
        "Monetary",
        "GrossSales",
        "RefundAmount",
        "R_Score",
        "F_Score",
        "M_Score",
        "RFM_Code",
        "RFM_Avg_Score",
    ]
    return rfm[cols].sort_values("CustomerID").reset_index(drop=True)


if __name__ == "__main__":
    df_clean = pd.read_csv(Path(__file__).resolve().parent.parent / "data/processed/clean_transactions.csv", dtype={"CustomerID": str})
    rfm_out = compute_rfm_metrics(df_clean)
    print(f"Computed RFM for {len(rfm_out)} customers. Net Monetary total: {rfm_out['Monetary'].sum():,.2f}")
    print(rfm_out.head(5).to_string(index=False))
