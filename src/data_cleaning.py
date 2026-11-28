"""Data cleaning and quality audit pipeline for online retail RFM transactions.

Reads:
    data/raw/online_retail_transactions_raw.csv

Writes:
    data/processed/clean_transactions.csv     (valid sales + retained refund lines)
    data/processed/refunds.csv                (subset of clean_transactions where IsRefund == 1)
    data/processed/excluded_records.csv       (all quarantined rows with exclusion_reason)
    data/outputs/data_quality_log.csv         (rule-level row counts and disposition)

Rule: Zero silent drops. Every raw row is accounted for in either
clean_transactions.csv or excluded_records.csv.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data/raw/online_retail_transactions_raw.csv"
PROCESSED_DIR = ROOT / "data/processed"
OUTPUTS_DIR = ROOT / "data/outputs"

WINDOW_START = pd.Timestamp("2025-01-01 00:00:00")
WINDOW_END = pd.Timestamp("2025-12-31 23:59:59")
CUSTOMER_ID_PATTERN = re.compile(r"^[1-9][0-9]{4}$")

COUNTRY_MAP = {
    "india": "India",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "united arab emirates": "United Arab Emirates",
    "uae": "United Arab Emirates",
    "singapore": "Singapore",
    "germany": "Germany",
}

CATEGORY_MAP = {
    "electronics": "Electronics",
    "home & living": "Home & Living",
    "fashion & apparel": "Fashion & Apparel",
    "beauty & personal care": "Beauty & Personal Care",
    "books & stationery": "Books & Stationery",
}


def _clean_text(val: object) -> str:
    if pd.isna(val):
        return ""
    return re.sub(r"\s+", " ", str(val).strip())


def clean_transactions(raw_path: Path = RAW_PATH) -> dict:
    """Clean raw online retail CSV with full row accounting and audit logging."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    df_raw = pd.read_csv(raw_path, dtype=str, keep_default_na=False)
    total_raw_rows = len(df_raw)

    quality_log: list[dict] = []
    excluded_frames: list[pd.DataFrame] = []

    def quarantine(mask: pd.Series, issue: str, rule_applied: str, reason: str) -> None:
        nonlocal working
        flagged = working[mask].copy()
        count = int(len(flagged))
        if count > 0:
            flagged["exclusion_reason"] = reason
            excluded_frames.append(flagged)
            working = working[~mask].copy()
        quality_log.append(
            {
                "issue": issue,
                "rule_applied": rule_applied,
                "rows_affected": count,
                "disposition": "Segregated to excluded_records.csv",
            }
        )

    working = df_raw.copy()

    # 1. Remove exact duplicate lines (keeping first occurrence)
    dup_mask = working.duplicated(keep="first")
    quarantine(
        dup_mask,
        issue="Exact duplicate transaction rows",
        rule_applied="Drop exact duplicate rows (keep='first') and archive copies to excluded_records.csv.",
        reason="Exact duplicate row",
    )

    # 2. Standardize whitespace, casing, and country abbreviations in place
    text_changed_mask = pd.Series(False, index=working.index)
    for col in ["InvoiceNo", "StockCode", "Description", "Category", "CustomerID", "Country"]:
        cleaned_col = working[col].map(_clean_text)
        text_changed_mask = text_changed_mask | (cleaned_col != working[col])
        working[col] = cleaned_col

    working["InvoiceNo"] = working["InvoiceNo"].str.upper()
    working["StockCode"] = working["StockCode"].str.upper()

    norm_country = working["Country"].str.lower().map(lambda x: COUNTRY_MAP.get(x, x.title()))
    text_changed_mask = text_changed_mask | (norm_country != working["Country"])
    working["Country"] = norm_country

    norm_cat = working["Category"].str.lower().map(lambda x: CATEGORY_MAP.get(x, x.title()))
    text_changed_mask = text_changed_mask | (norm_cat != working["Category"])
    working["Category"] = norm_cat

    # Preserve clean Title Case on non-empty descriptions while preserving exact acronym cases like USB-C / HD / LED / UV / SPF
    def _normalize_desc(text: str) -> str:
        if not text:
            return ""
        titled = text.title()
        for token, repl in [
            ("Usb-C", "USB-C"),
            ("Hd ", "HD "),
            ("Led ", "LED "),
            ("Uv ", "UV "),
            ("Spf ", "SPF "),
            ("20000Mah", "20000mAh"),
            ("26Cm", "26cm"),
            ("30Ml", "30ml"),
            ("1080P", "1080p"),
            ("Sql ", "SQL "),
        ]:
            titled = titled.replace(token, repl)
        return titled

    norm_desc = working["Description"].map(_normalize_desc)
    text_changed_mask = text_changed_mask | (norm_desc != working["Description"])
    working["Description"] = norm_desc

    quality_log.append(
        {
            "issue": "Inconsistent whitespace and letter casing",
            "rule_applied": "Trim whitespace, collapse internal spaces, standardize Category/Country/Description casing and map 'U.K.' to 'United Kingdom'.",
            "rows_affected": int(text_changed_mask.sum()),
            "disposition": "Standardized in-place",
        }
    )

    # 3. Backfill missing Description from StockCode modal description
    desc_lookup = (
        working[working["Description"] != ""]
        .groupby("StockCode")["Description"]
        .agg(lambda s: s.mode().iloc[0])
        .to_dict()
    )
    missing_desc_mask = working["Description"] == ""
    missing_desc_count = int(missing_desc_mask.sum())
    if missing_desc_count > 0:
        working.loc[missing_desc_mask, "Description"] = (
            working.loc[missing_desc_mask, "StockCode"].map(desc_lookup).fillna("Unknown Product")
        )
    quality_log.append(
        {
            "issue": "Missing product Description",
            "rule_applied": "Impute blank Description values using the canonical StockCode product name lookup.",
            "rows_affected": missing_desc_count,
            "disposition": "Backfilled in-place",
        }
    )

    # 4. Quarantine missing CustomerID (guest checkouts)
    missing_cid_mask = working["CustomerID"] == ""
    quarantine(
        missing_cid_mask,
        issue="Missing CustomerID (guest checkouts)",
        rule_applied="Isolate rows without CustomerID because customer-level RFM cannot be attributed anonymously.",
        reason="Missing CustomerID",
    )

    # 5. Quarantine invalid CustomerID format
    bad_cid_mask = ~working["CustomerID"].str.match(CUSTOMER_ID_PATTERN)
    quarantine(
        bad_cid_mask,
        issue="Malformed or invalid CustomerID",
        rule_applied="Isolate rows whose CustomerID fails 5-digit positive identifier pattern ^[1-9][0-9]{4}$.",
        reason="Invalid CustomerID format",
    )

    # 6. Quarantine invalid or out-of-window InvoiceDate
    parsed_dates = pd.to_datetime(working["InvoiceDate"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    bad_date_mask = parsed_dates.isna() | (parsed_dates < WINDOW_START) | (parsed_dates > WINDOW_END)
    working["InvoiceDate"] = parsed_dates
    quarantine(
        bad_date_mask,
        issue="Invalid or out-of-window InvoiceDate",
        rule_applied="Isolate unparseable dates or dates outside the 2025-01-01 to 2025-12-31 analysis window.",
        reason="Invalid or out-of-window InvoiceDate",
    )

    # 7. Quarantine invalid / non-positive UnitPrice
    num_price = pd.to_numeric(working["UnitPrice"], errors="coerce")
    bad_price_mask = num_price.isna() | (num_price <= 0)
    working["UnitPrice"] = num_price
    quarantine(
        bad_price_mask,
        issue="Zero or negative UnitPrice",
        rule_applied="Isolate rows with missing, zero, or negative UnitPrice (UnitPrice <= 0).",
        reason="Zero or negative UnitPrice",
    )

    # 8. Quarantine non-refund rows with Quantity <= 0 (or refund rows with Quantity >= 0)
    num_qty = pd.to_numeric(working["Quantity"], errors="coerce")
    working["Quantity"] = num_qty
    is_refund_invoice = working["InvoiceNo"].str.startswith("C")
    bad_qty_mask = (
        num_qty.isna()
        | (~is_refund_invoice & (num_qty <= 0))
        | (is_refund_invoice & (num_qty >= 0))
    )
    quarantine(
        bad_qty_mask,
        issue="Corrupted Quantity inconsistent with invoice type",
        rule_applied="Isolate non-refund invoices with Quantity <= 0 or 'C'-refund invoices with Quantity >= 0.",
        reason="Invalid Quantity for invoice type",
    )

    # Finalize types and derived columns on clean transactions
    working["Quantity"] = working["Quantity"].astype(int)
    working["UnitPrice"] = working["UnitPrice"].round(2)
    working["IsRefund"] = working["InvoiceNo"].str.startswith("C").astype(int)
    working["LineTotal"] = (working["Quantity"] * working["UnitPrice"]).round(2)
    working["InvoiceDate"] = pd.to_datetime(working["InvoiceDate"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    working = working.sort_values(["InvoiceDate", "InvoiceNo", "StockCode"]).reset_index(drop=True)

    refunds_df = working[working["IsRefund"] == 1].copy().reset_index(drop=True)
    quality_log.append(
        {
            "issue": "Legitimate refund/cancellation invoices ('C' prefix)",
            "rule_applied": "Retain valid 'C' refunds (IsRefund=1) in clean_transactions.csv to net Monetary spend without inflating Frequency; also export to refunds.csv.",
            "rows_affected": int(len(refunds_df)),
            "disposition": "Retained with IsRefund=1",
        }
    )

    excluded_df = (
        pd.concat(excluded_frames, ignore_index=True)
        if excluded_frames
        else pd.DataFrame(columns=list(df_raw.columns) + ["exclusion_reason"])
    )
    log_df = pd.DataFrame(quality_log)

    # Verify strict row conservation (zero silent drops)
    assert len(working) + len(excluded_df) == total_raw_rows, (
        f"Row conservation failed: {len(working)} + {len(excluded_df)} != {total_raw_rows}"
    )

    clean_path = PROCESSED_DIR / "clean_transactions.csv"
    refunds_path = PROCESSED_DIR / "refunds.csv"
    excluded_path = PROCESSED_DIR / "excluded_records.csv"
    log_path = OUTPUTS_DIR / "data_quality_log.csv"

    working.to_csv(clean_path, index=False)
    refunds_df.to_csv(refunds_path, index=False)
    excluded_df.to_csv(excluded_path, index=False)
    log_df.to_csv(log_path, index=False)

    summary = {
        "total_raw_rows": total_raw_rows,
        "clean_total_rows": int(len(working)),
        "clean_sales_rows": int((working["IsRefund"] == 0).sum()),
        "clean_refund_rows": int(len(refunds_df)),
        "excluded_rows": int(len(excluded_df)),
        "unique_clean_customers": int(working["CustomerID"].nunique()),
        "gross_sales_inr": round(float(working.loc[working["IsRefund"] == 0, "LineTotal"].sum()), 2),
        "refund_amount_inr": round(float(abs(refunds_df["LineTotal"].sum())), 2),
        "net_revenue_inr": round(float(working["LineTotal"].sum()), 2),
        "quality_log": quality_log,
    }
    (OUTPUTS_DIR / "cleaning_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = clean_transactions()
    print(json.dumps(result, indent=2))
