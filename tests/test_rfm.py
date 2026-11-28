"""Comprehensive QA test suite and cross-tool reconciliation for RFM pipeline (P15).

Supports both:
    pytest -v tests/test_rfm.py
    python tests/test_rfm.py   (prints PASS/FAIL summary & saves reports/test_results.csv)
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
import zipfile
from pathlib import Path
import openpyxl
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from rfm_calculation import compute_rfm_metrics
from segmentation import assign_segments, summarize_segments
from build_excel_workbook import select_20_sample_customers


def _load_artifacts():
    raw = pd.read_csv(ROOT / "data/raw/online_retail_transactions_raw.csv", dtype=str, keep_default_na=False)
    clean = pd.read_csv(ROOT / "data/processed/clean_transactions.csv", dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    excl = pd.read_csv(ROOT / "data/processed/excluded_records.csv", dtype=str, keep_default_na=False)
    dq_log = pd.read_csv(ROOT / "data/outputs/data_quality_log.csv")
    rfm = pd.read_csv(ROOT / "data/outputs/rfm_customers.csv", dtype={"CustomerID": str})
    seg = pd.read_csv(ROOT / "data/outputs/segment_summary.csv")
    sql_rfm = pd.read_csv(ROOT / "data/outputs/sql_rfm_customers.csv", dtype={"customer_id": str})
    sql_seg = pd.read_csv(ROOT / "data/outputs/sql_q3_segment_summary.csv")
    kpis = json.loads((ROOT / "reports/kpis.json").read_text(encoding="utf-8"))
    return raw, clean, excl, dq_log, rfm, seg, sql_rfm, sql_seg, kpis


def test_tc01_missing_values_handled():
    _, clean, excl, dq_log, _, _, _, _, _ = _load_artifacts()
    assert int(clean.isna().sum().sum()) == 0
    assert (clean["Description"].str.strip() != "").all()
    assert int((excl["exclusion_reason"] == "Missing CustomerID").sum()) == 300
    assert int(dq_log.loc[dq_log["issue"] == "Missing product Description", "rows_affected"].iloc[0]) == 65


def test_tc02_duplicates_and_row_conservation():
    raw, clean, excl, _, _, _, _, _, _ = _load_artifacts()
    assert len(clean) + len(excl) == len(raw) == 12325
    assert int((excl["exclusion_reason"] == "Exact duplicate row").sum()) == 180
    assert int(clean.duplicated(subset=["InvoiceNo", "StockCode", "InvoiceDate", "Quantity", "CustomerID"]).sum()) == 0


def test_tc03_invalid_and_out_of_window_dates():
    _, clean, excl, _, _, _, _, _, _ = _load_artifacts()
    assert int((excl["exclusion_reason"] == "Invalid or out-of-window InvoiceDate").sum()) == 40
    dts = pd.to_datetime(clean["InvoiceDate"])
    assert dts.notna().all()
    assert dts.min() >= pd.Timestamp("2025-01-01")
    assert dts.max() <= pd.Timestamp("2025-12-31 23:59:59")


def test_tc04_invalid_negative_monetary_and_quantity():
    _, clean, excl, _, _, _, _, _, _ = _load_artifacts()
    assert int((excl["exclusion_reason"] == "Zero or negative UnitPrice").sum()) == 55
    assert int((excl["exclusion_reason"] == "Invalid Quantity for invoice type").sum()) == 30
    assert (clean["UnitPrice"] > 0).all()
    assert (clean.loc[clean["IsRefund"] == 0, "Quantity"] > 0).all()
    assert (clean.loc[clean["IsRefund"] == 0, "LineTotal"] > 0).all()
    assert (clean.loc[clean["IsRefund"] == 1, "Quantity"] < 0).all()
    assert (clean.loc[clean["IsRefund"] == 1, "LineTotal"] < 0).all()


def test_tc05_incorrect_customer_ids_quarantined():
    _, clean, excl, _, _, _, _, _, _ = _load_artifacts()
    assert int((excl["exclusion_reason"] == "Invalid CustomerID format").sum()) == 35
    pattern = re.compile(r"^[1-9][0-9]{4}$")
    assert clean["CustomerID"].map(lambda x: bool(pattern.match(x))).all()


def test_tc06_single_order_customers_handled():
    _, _, _, _, rfm, _, _, _, _ = _load_artifacts()
    one_order = rfm[rfm["Frequency"] == 1]
    assert len(one_order) == 348
    assert one_order["Segment"].notna().all()

    # Deterministic synthetic fixture for 1-order customer
    fixture = pd.DataFrame([
        {"InvoiceNo": "INV1", "StockCode": "EL101", "Description": "Earbuds", "Category": "Electronics",
         "Quantity": 1, "InvoiceDate": "2025-12-25 10:00:00", "UnitPrice": 1000.0,
         "CustomerID": "90001", "Country": "India", "IsRefund": 0, "LineTotal": 1000.0}
    ])
    res = assign_segments(compute_rfm_metrics(fixture, "2026-01-01"))
    assert int(res.loc[0, "Frequency"]) == 1
    assert int(res.loc[0, "Recency"]) == 7
    assert float(res.loc[0, "Monetary"]) == 1000.0
    assert res.loc[0, "Segment"] in {"New Customers", "Champions", "Loyal Customers", "Potential Loyalists", "At Risk & Hibernating"}


def test_tc07_refund_transactions_handled():
    _, clean, _, _, rfm, _, _, _, kpis = _load_artifacts()
    assert int((clean["IsRefund"] == 1).sum()) == 373
    zero_spend = rfm[rfm["Monetary"] <= 0]
    assert len(zero_spend) == 5
    assert (zero_spend["Segment"] == "Refunded / Zero-Spend").all()
    assert (zero_spend["Frequency"] >= 1).all()
    assert round(float(rfm["Monetary"].sum()), 2) == round(float(clean["LineTotal"].sum()), 2) == kpis["total_net_revenue_inr"]


def test_tc08_tied_rfm_scores_handled_deterministically():
    _, _, _, _, rfm, _, _, _, _ = _load_artifacts()
    # Verify ties on Frequency=1 and identical Monetary exist and were deterministically scored
    new_ties = rfm[(rfm["Frequency"] == 1) & (rfm.duplicated("Monetary", keep=False))]
    assert len(new_ties) > 10

    # Synthetic fixture: 10 customers with identical R, F, and M must score cleanly without qcut crash
    rows = [
        {"InvoiceNo": f"INV{i}", "StockCode": "EL101", "Description": "Item", "Category": "Electronics",
         "Quantity": 1, "InvoiceDate": "2025-12-20 12:00:00", "UnitPrice": 500.0,
         "CustomerID": f"800{i:02d}", "Country": "India", "IsRefund": 0, "LineTotal": 500.0}
        for i in range(1, 11)
    ]
    res1 = assign_segments(compute_rfm_metrics(pd.DataFrame(rows), "2026-01-01"))
    res2 = assign_segments(compute_rfm_metrics(pd.DataFrame(rows), "2026-01-01"))
    pd.testing.assert_frame_equal(res1, res2)
    assert res1[["R_Score", "F_Score", "M_Score"]].isin([1, 2, 3, 4, 5]).all().all()


def test_tc09_empty_segments_preserved():
    _, _, _, _, _, seg, _, sql_seg, _ = _load_artifacts()
    assert len(seg) == 7 and len(sql_seg) == 7
    empty = seg[seg["customer_count"] == 0]
    assert "Can't Lose Them" in empty["segment_name"].tolist()
    assert float(empty["total_revenue"].sum()) == 0.0

    # Synthetic fixture where only 1 segment is populated -> remaining 6 segments must still appear with 0
    fixture = pd.DataFrame([
        {"InvoiceNo": "INV1", "StockCode": "EL101", "Description": "Item", "Category": "Electronics",
         "Quantity": 1, "InvoiceDate": "2025-12-30 12:00:00", "UnitPrice": 500.0,
         "CustomerID": "99001", "Country": "India", "IsRefund": 0, "LineTotal": 500.0}
    ])
    syn_summary = summarize_segments(assign_segments(compute_rfm_metrics(fixture, "2026-01-01")))
    assert len(syn_summary) == 7
    assert int((syn_summary["customer_count"] == 0).sum()) == 6
    assert float(syn_summary.loc[syn_summary["customer_count"] == 0, "total_revenue"].sum()) == 0.0


def test_tc10_segment_assignment_completeness():
    _, clean, _, _, rfm, seg, _, _, _ = _load_artifacts()
    assert len(rfm) == clean["CustomerID"].nunique() == 1200
    assert rfm["CustomerID"].is_unique
    assert rfm["Segment"].notna().all()
    assert int((seg["customer_count"] > 0).sum()) >= 4
    assert int(seg["customer_count"].sum()) == len(rfm)


def test_tc11_segment_revenue_reconciliation():
    _, clean, _, _, rfm, seg, _, _, kpis = _load_artifacts()
    seg_rev = round(float(seg["total_revenue"].sum()), 2)
    rfm_rev = round(float(rfm["Monetary"].sum()), 2)
    tx_rev = round(float(clean["LineTotal"].sum()), 2)
    assert seg_rev == rfm_rev == tx_rev == kpis["total_net_revenue_inr"] == 33629658.0


def test_tc12_python_and_sql_reconciliation():
    _, _, _, _, rfm, seg, sql_rfm, sql_seg, _ = _load_artifacts()
    merged = rfm.merge(sql_rfm, left_on="CustomerID", right_on="customer_id", how="outer")
    assert len(merged) == 1200
    assert (merged["Recency"] == merged["recency_days"]).all()
    assert (merged["Frequency"] == merged["frequency_orders"]).all()
    assert ((merged["Monetary"] - merged["monetary_net"]).abs() <= 0.01).all()
    assert (merged["R_Score"] == merged["r_score"]).all()
    assert (merged["F_Score"] == merged["f_score"]).all()
    assert (merged["M_Score"] == merged["m_score"]).all()
    assert (merged["Segment"] == merged["segment_name"]).all()

    seg_m = seg.merge(sql_seg, on="segment_id")
    assert (seg_m["customer_count_x"] == seg_m["customer_count_y"]).all()
    assert ((seg_m["total_revenue_x"] - seg_m["total_revenue_y"]).abs() <= 0.01).all()

    # Verify SQLite star-schema FK integrity and zero duplicate keys
    db_path = ROOT / "rfm_analytics.db"
    if db_path.exists():
        with sqlite3.connect(db_path) as conn:
            orphans = conn.execute("""
                SELECT COUNT(*) FROM fact_transactions f
                LEFT JOIN dim_customer c ON f.customer_id = c.customer_id
                LEFT JOIN dim_product p ON f.stock_code = p.stock_code
                LEFT JOIN dim_date d ON f.date_key = d.date_key
                WHERE c.customer_id IS NULL OR p.stock_code IS NULL OR d.date_key IS NULL
            """).fetchone()[0]
            assert orphans == 0
            dup_keys = conn.execute("SELECT COUNT(*) - COUNT(DISTINCT customer_id) FROM dim_customer").fetchone()[0]
            assert dup_keys == 0


def test_tc13_excel_and_powerbi_source_reconciliation():
    _, _, _, _, rfm, seg, _, _, kpis = _load_artifacts()
    # Power BI source CSV reconciliation
    pbi_rfm = pd.read_csv(ROOT / "powerbi/data/fact_customer_rfm.csv", dtype={"customer_id": str})
    pbi_tx = pd.read_csv(ROOT / "powerbi/data/fact_transactions.csv", dtype={"customer_id": str})
    assert len(pbi_rfm) == kpis["total_customers"] == 1200
    assert round(float(pbi_rfm["monetary_net"].sum()), 2) == kpis["total_net_revenue_inr"]
    assert round(float(pbi_tx["line_total"].sum()), 2) == kpis["total_net_revenue_inr"]
    pbix_path = ROOT / "powerbi/dashboard.pbix"
    assert pbix_path.exists()
    with zipfile.ZipFile(pbix_path) as zf:
        names = zf.namelist()
        page_files = [n for n in names if n.startswith("Report/definition/pages/") and n.endswith("/page.json")]
        visual_files = [n for n in names if "/visuals/" in n and n.endswith("/visual.json")]
        pages_meta = {json.loads(zf.read(p))["displayName"]: json.loads(zf.read(p)) for p in page_files}
        assert set(pages_meta) == {
            "Executive RFM Overview",
            "Segment Deep-Dive",
            "Transactions & Refunds",
            "Customer Drill-Through",
        }
        drill = pages_meta["Customer Drill-Through"]
        assert drill.get("type") == "Drillthrough"
        assert drill.get("visibility") == "HiddenInViewMode"
        assert drill.get("pageBinding", {}).get("type") == "Drillthrough"
        assert zf.getinfo("DataModel").compress_type == zipfile.ZIP_STORED
        assert "Report/Layout" not in names
        assert len(visual_files) >= 42

    # Excel evaluated workbook reconciliation
    wb = openpyxl.load_workbook(ROOT / "excel/rfm_analysis.xlsx", read_only=True, data_only=True)
    ws_kpi = wb["KPI Summary"]
    kpi_vals = {r[0]: r[1] for r in ws_kpi.iter_rows(min_row=6, max_row=17, max_col=2, values_only=True)}
    assert int(kpi_vals["Total Customers"]) == kpis["total_customers"]
    assert round(float(kpi_vals["Total Net Revenue (INR)"]), 2) == kpis["total_net_revenue_inr"]

    ws_seg = wb["Segment Summary"]
    xl_seg = {r[1]: (int(r[2]), round(float(r[4]), 2)) for r in ws_seg.iter_rows(min_row=5, max_row=11, max_col=5, values_only=True)}
    for _, row in seg.iterrows():
        assert xl_seg[row["segment_name"]] == (int(row["customer_count"]), round(float(row["total_revenue"]), 2))

    ws_val = wb["Validation"]
    val_rows = list(ws_val.iter_rows(min_row=1, max_row=33, max_col=16, values_only=True))
    assert val_rows[32][15] == "20 / 20 MATCH"
    wb.close()


def test_tc14_manual_20_customer_verification():
    _, clean, _, _, rfm, _, _, _, _ = _load_artifacts()
    sample20 = select_20_sample_customers(rfm)
    ref_dt = pd.Timestamp("2026-01-01")
    clean_dt = clean.copy()
    clean_dt["TxDate"] = pd.to_datetime(clean_dt["InvoiceDate"]).dt.normalize()

    records = []
    for _, prog in sample20.iterrows():
        cid = prog["CustomerID"]
        tx = clean_dt[clean_dt["CustomerID"] == cid]
        sales_tx = tx[tx["IsRefund"] == 0]

        man_last_dt = sales_tx["TxDate"].max().strftime("%Y-%m-%d")
        man_rec = int((ref_dt - sales_tx["TxDate"].max()).days)
        man_freq = int(sales_tx["InvoiceNo"].nunique())
        man_mon = round(float(tx["LineTotal"].sum()), 2)

        r, f, m = int(prog["R_Score"]), int(prog["F_Score"]), int(prog["M_Score"])
        if man_mon <= 0:
            man_seg = "Refunded / Zero-Spend"
        elif r >= 4 and f >= 4 and m >= 4:
            man_seg = "Champions"
        elif r == 1 and f >= 4 and m >= 4:
            man_seg = "Can't Lose Them"
        elif f >= 3 and m >= 3:
            man_seg = "Loyal Customers"
        elif r >= 3 and f >= 2:
            man_seg = "Potential Loyalists"
        elif r >= 4 and f == 1:
            man_seg = "New Customers"
        else:
            man_seg = "At Risk & Hibernating"

        matched = (
            man_last_dt == prog["LastPurchaseDate"]
            and man_rec == int(prog["Recency"])
            and man_freq == int(prog["Frequency"])
            and abs(man_mon - float(prog["Monetary"])) < 0.01
            and man_seg == prog["Segment"]
        )
        assert matched, f"20-customer mismatch for {cid}"
        records.append({
            "CustomerID": cid,
            "LastPurchaseDate": man_last_dt,
            "Manual_Recency": man_rec,
            "Program_Recency": int(prog["Recency"]),
            "Manual_Frequency": man_freq,
            "Program_Frequency": int(prog["Frequency"]),
            "Manual_Monetary": man_mon,
            "Program_Monetary": round(float(prog["Monetary"]), 2),
            "R_Score": r,
            "F_Score": f,
            "M_Score": m,
            "RFM_Code": str(prog["RFM_Code"]),
            "Manual_Segment": man_seg,
            "Program_Segment": str(prog["Segment"]),
            "Match_Status": "MATCH" if matched else "MISMATCH",
        })

    out_20 = pd.DataFrame(records)
    out_20.to_csv(ROOT / "data/outputs/manual_20_customer_verification.csv", index=False)
    assert len(out_20) == 20
    assert (out_20["Match_Status"] == "MATCH").all()


TEST_CASES = [
    ("TC01", "Missing values handled & logged", "Data Quality", test_tc01_missing_values_handled),
    ("TC02", "Duplicate rows quarantined & row conservation", "Data Quality", test_tc02_duplicates_and_row_conservation),
    ("TC03", "Invalid & out-of-window dates quarantined", "Data Quality", test_tc03_invalid_and_out_of_window_dates),
    ("TC04", "Invalid/negative price & quantity quarantined", "Data Quality", test_tc04_invalid_negative_monetary_and_quantity),
    ("TC05", "Incorrect CustomerID formats quarantined", "Data Quality", test_tc05_incorrect_customer_ids_quarantined),
    ("TC06", "Customers with one order (F = 1)", "RFM Edge Case", test_tc06_single_order_customers_handled),
    ("TC07", "Refund transactions & net-zero spend", "RFM Edge Case", test_tc07_refund_transactions_handled),
    ("TC08", "Tied RFM scores deterministic handling", "RFM Edge Case", test_tc08_tied_rfm_scores_handled_deterministically),
    ("TC09", "Empty customer segments preserved", "RFM Edge Case", test_tc09_empty_segments_preserved),
    ("TC10", "100% customer assignment across >=4 segments", "Segmentation", test_tc10_segment_assignment_completeness),
    ("TC11", "Segment revenue sum reconciliation", "Reconciliation", test_tc11_segment_revenue_reconciliation),
    ("TC12", "Python vs SQL & Star Schema integrity", "Reconciliation", test_tc12_python_and_sql_reconciliation),
    ("TC13", "Excel & Power BI source reconciliation", "Reconciliation", test_tc13_excel_and_powerbi_source_reconciliation),
    ("TC14", "20-Customer manual RFM verification", "Manual Audit", test_tc14_manual_20_customer_verification),
]


def run_and_save_results() -> int:
    results = []
    failures = 0
    for tc_id, name, cat, fn in TEST_CASES:
        try:
            fn()
            status = "PASS"
            details = "Assertion checks passed"
        except Exception as exc:
            status = "FAIL"
            details = f"{type(exc).__name__}: {exc}"
            failures += 1
        print(f"[{status}] {tc_id} - {name}")
        results.append({"test_id": tc_id, "test_name": name, "category": cat, "status": status, "details": details})

    out_csv = ROOT / "reports/test_results.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(out_csv, index=False)
    print(f"\nSaved test results to {out_csv} ({len(results) - failures}/{len(results)} PASS)")
    return failures


if __name__ == "__main__":
    sys.exit(run_and_save_results())
