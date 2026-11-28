# Final Project Report: Customer Segmentation Using RFM Analysis

**Project No.:** 2 (HCL Tech B.Tech 2nd-Year Data Analytics Project)  
**Domain:** Retail and E-Commerce  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  

---

## 1. Abstract

This project delivers an end-to-end, reproducible **Recency, Frequency, and Monetary (RFM)** customer segmentation analytics system built with Python, Oracle SQL (mirrored and executed in SQLite), Microsoft Excel, and Microsoft Power BI. Starting from `12,325` seeded synthetic online retail transaction rows (`2025-01-01` to `2025-12-31`), the cleaning pipeline quarantined `640` anomalous rows without silent drops and retained `11,685` valid lines (`11,312` sales + `373` legitimate `C`-prefixed refunds) across `1,200` customers totaling **`INR 33,629,658.00`** in net revenue. Deterministic `NTILE(5)` scoring reconciled `1,200 / 1,200` customers identically between Python and SQL (`0` mismatches), classified `100%` of buyers into `6` populated segments plus `1` preserved empty segment (`Can't Lose Them`), passed `14 / 14` automated QA tests, and matched **`20 / 20`** manually verified sample customers.

---

## 2. Problem Statement

Online retail businesses frequently treat all customers uniformly through generic marketing campaigns, leading to wasted promotional spend on inactive buyers and missed retention opportunities among high-value shoppers. Raw transaction logs often suffer from missing customer identifiers, duplicate rows, inconsistent text formatting, and unadjusted refund entries that distort revenue and customer purchase behaviour. This project builds an end-to-end Recency, Frequency, and Monetary (RFM) customer segmentation pipeline across Python, Oracle SQL, Microsoft Excel, and Microsoft Power BI to classify every valid customer into actionable segments and support targeted, revenue-focused business decisions.

---

## 3. Data and Cleaning

### 3.1 Dataset Overview
- **Source:** `data/raw/online_retail_transactions_raw.csv` generated deterministically via `src/generate_dataset.py` (`SEED = 42`, MIT/CC0 educational licence).
- **Coverage:** `12,325` raw transaction rows, `9` columns (`InvoiceNo`, `StockCode`, `Description`, `Category`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`), `36` catalog SKUs across `5` categories and `5` countries in `INR`.

### 3.2 Data Quality Audit Summary (`data_quality_log.csv`)

| Issue Detected | Rule Applied | Rows Affected | Disposition |
|---|---|---:|---|
| Exact duplicate transaction rows | Drop exact duplicates (`keep='first'`) and archive copies | `180` | Quarantined (`excluded_records.csv`) |
| Inconsistent whitespace & casing | Trim spaces, collapse whitespace, normalize `Category`/`Description`, map `U.K.` → `United Kingdom` | `450` | Fixed in-place |
| Missing product `Description` | Impute blanks via canonical `StockCode` modal lookup | `65` | Backfilled in-place |
| Missing `CustomerID` (guest checkouts) | Isolate anonymous checkouts unsuitable for customer RFM | `300` | Quarantined (`excluded_records.csv`) |
| Malformed / invalid `CustomerID` | Isolate tokens failing `^[1-9][0-9]{4}$` | `35` | Quarantined (`excluded_records.csv`) |
| Invalid / out-of-window `InvoiceDate` | Isolate unparseable dates or dates outside `2025-01-01`–`2025-12-31` | `40` | Quarantined (`excluded_records.csv`) |
| Zero or negative `UnitPrice` | Isolate rows with `UnitPrice <= 0` | `55` | Quarantined (`excluded_records.csv`) |
| Corrupted `Quantity` vs. invoice type | Isolate non-`C` invoices with `Quantity <= 0` or `C` invoices with `Quantity >= 0` | `30` | Quarantined (`excluded_records.csv`) |
| Legitimate refund invoices (`C` prefix) | Retain with `IsRefund = 1` to net `Monetary` without inflating `Frequency` | `373` | Retained (`clean_transactions.csv` & `refunds.csv`) |

**Row Conservation Proof:** `11,685` clean + `640` quarantined = **`12,325` raw rows** (`0` unaccounted rows).

---

## 4. Design

1. **Star Schema (`sql/schema.sql`, `sql/schema_sqlite.sql`):**
   - Dimensions: `dim_customer` (`1,200`), `dim_product` (`36`), `dim_date` (`365`), `dim_segment` (`7`).
   - Facts: `fact_transactions` (`11,685` lines) and `fact_customer_rfm` (`1,200` customers).
2. **RFM Methodology (`docs/methodology.md`):**
   - **Analysis Reference Date:** `2026-01-01` ($\max(\text{InvoiceDate}) + 1\text{ day}$).
   - **Metrics:** `Recency` (calendar days since last valid non-refund order), `Frequency` (distinct valid non-refund invoices), `Monetary` (net INR spend after refunds).
   - **Scoring & Tie Handling:** Active buyers (`Monetary > 0`, `1,195` customers) ranked via deterministic `NTILE(5)` with tie-breaking sort keys (`CustomerID`, `Monetary`, `Frequency`); `5` net-zero full-refund customers (`Monetary <= 0`) assigned `111` and mapped to `Refunded / Zero-Spend`.
   - **Empty Segment Handling:** `dim_segment` master lookup preserves `Can't Lose Them` (`0` customers) across Python `merge(..., how='left')`, SQL `LEFT JOIN`, Excel `IFERROR(AVERAGEIF(...), 0)`, and Power BI `COALESCE(..., 0)` DAX measures.

---

## 5. Implementation

- **Python Pipeline (`src/`):** Modular scripts for generation (`generate_dataset.py`), cleaning (`data_cleaning.py`), SQLite loading/querying (`sql_runner.py`), RFM scoring (`rfm_calculation.py`), segmentation (`segmentation.py`), KPI/chart generation (`eda_and_kpis.py`), Power BI CSV export (`export_powerbi_data.py`), and Excel workbook generation (`build_excel_workbook.py`).
- **Jupyter Notebook (`notebooks/customer_segmentation_rfm.ipynb`):** Complete 19-section executable analysis (`31` cells, `0` execution errors).
- **SQL Layer (`sql/`):** Oracle SQL DDL, data-quality checks, `NTILE(5)` / `LAG()` analytical queries, and views (`vw_customer_rfm_profile`, `vw_segment_summary`), paired with executable SQLite equivalents.
- **Excel Workbook (`excel/rfm_analysis.xlsx`):** 8 sheets (`KPI Summary`, `Segment Summary`, `Customer Segments`, `RFM Analysis`, `Validation`, `Data Quality`, `Cleaned Data`, `Raw Data`) verified via live Excel COM recalculation with `0` formula errors.
- **Power BI (`powerbi/dashboard.pbix`):** Verified star schema with 5 active relationships, `dim_date` marked as Date Table, 15 formatted DAX measures in `_Measures`, plus custom theme JSON (`rfm_theme.json`) and 3-page + drill-through build specification (`powerbi_report_guide.md`).

---

## 6. Results

### 6.1 Overall KPIs
- **Total Customers:** `1,200` (`1,195` positive-spend + `5` in `Refunded / Zero-Spend`)
- **Valid Purchase Orders:** `4,606` (`365` refund invoices / `373` refund lines)
- **Gross Sales:** `INR 34,236,061.00` | **Refund Deductions:** `INR 606,403.00` (`1.77%`) | **Net Revenue:** `INR 33,629,658.00`
- **Average RFM Benchmarks:** Recency `100.84` days · Frequency `3.84` orders · Monetary `INR 28,024.72`
- **Single-Order Buyers (`F = 1`):** `348` customers (`29.00%` of base; `INR 1,037,577.00` or `3.09%` of revenue)

### 6.2 Segment Performance Table (`segment_summary.csv`)

| Segment Name | Customers | Share % | Net Revenue (INR) | Revenue % | Avg Recency (d) | Avg Frequency | Avg Monetary (INR) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Champions** | 315 | 26.25% | 20,422,173.00 | 60.73% | 13.39 | 7.59 | 64,832.30 |
| **Can't Lose Them** | 0 | 0.00% | 0.00 | 0.00% | 0.00 | 0.00 | 0.00 |
| **Loyal Customers** | 384 | 32.00% | 11,261,139.00 | 33.49% | 88.55 | 4.02 | 29,325.88 |
| **Potential Loyalists** | 45 | 3.75% | 276,391.00 | 0.82% | 29.04 | 2.31 | 6,142.02 |
| **New Customers** | 71 | 5.92% | 78,995.00 | 0.23% | 14.70 | 1.00 | 1,112.61 |
| **At Risk & Hibernating** | 380 | 31.67% | 1,590,960.00 | 4.73% | 209.13 | 1.29 | 4,186.74 |
| **Refunded / Zero-Spend** | 5 | 0.42% | 0.00 | 0.00% | 193.20 | 1.00 | 0.00 |
| **Total / Overall** | **1,200** | **100.00%** | **33,629,658.00** | **100.00%** | **100.84** | **3.84** | **28,024.72** |

---

## 7. Insights and Recommendations

1. **Pareto Revenue Concentration (`94.22%` from 2 Segments):** `Champions` (`315`, `26.25%`) and `Loyal Customers` (`384`, `32.00%`) generate **`INR 31,683,312.00` (`94.22%`)** of net revenue. *Recommendation:* Protect `Champions` via exclusive early-access perks and referral rewards rather than blanket price cuts; cross-sell `Loyal Customers` (`avg_recency = 88.55` days) into higher-basket orders.
2. **Large Dormant Pool (`31.67%` At Risk):** `At Risk & Hibernating` contains `380` buyers averaging `209.13` days since last order and `INR 1,590,960.00` (`4.73%`). *Recommendation:* Launch time-bound win-back promotions focused on their past categories before full churn.
3. **Single-Order Conversion Lever:** `348` single-order buyers represent `29.00%` of the customer base, including `71` recent `New Customers` (`avg_recency = 14.70` days). *Recommendation:* Automate a 14-day post-purchase onboarding offer to convert `New Customers` into repeat buyers (`852` repeat buyers contribute `96.91%` of revenue).
4. **Seasonality, Region & Return Control:** Revenue surged `+26.62%` MoM in **December 2025** (`INR 4,845,742.00`); **India** leads regional revenue (`INR 19.12M`), and **Electronics** (`INR 11.20M`) carries the highest category refund rate (`2.01%`). *Recommendation:* Pre-stage Q4 inventory in India and review Electronics product quality/sizing descriptions; exclude the `5` full-refund accounts from acquisition promos.

---

## 8. Testing

- **Automated Test Suite (`tests/test_rfm.py`):** **`14 / 14 PASS`** (`pytest -v` in `4.43s`), explicitly validating missing values, duplicates, invalid dates, negative monetary/quantity, malformed IDs, `F = 1` single-order customers, refunds, score ties, empty segments, 100% assignment, and revenue totals.
- **Cross-Tool Reconciliation:** `1,200 / 1,200` exact match (`0` mismatches) across Python, SQLite `NTILE(5)`, Excel evaluated formulas (`0` formula errors), and Power BI `.pbix` VertiPaq tables (`INR 33,629,658.00`).
- **20-Customer Manual Verification:** **`20 / 20 MATCH`** recorded in `data/outputs/manual_20_customer_verification.csv` and `excel/rfm_analysis.xlsx` (`Validation` sheet).

---

## 9. Limitations

1. **Synthetic Data Scope:** Transaction dynamics come from a deterministic seeded generator (`SEED = 42`) rather than proprietary live company logs.
2. **Oracle Server Availability:** No local Oracle database instance was installed; Oracle SQL scripts are syntax-reviewed while runtime SQL testing executed on SQLite.
3. **Power BI Report Visuals Pending Manual Layout:** `powerbi/dashboard.pbix` contains the verified star schema, Date Table, and 15 DAX measures; the 3-page visual canvas is specified in `powerbi/documentation/powerbi_report_guide.md` for final layout placement.

---

## 10. Conclusion

All mandatory objectives and HCL Project No. 2 acceptance criteria were achieved with full mathematical reproducibility: zero silent data drops (`12,325` raw rows accounted), deterministic segmentation across `6` populated (+`1` empty) segments, `14 / 14` passing QA tests, `20 / 20` manual customer matches, and reconciled totals across Python, SQL, Excel, and Power BI.

---

## 11. References

1. Hughes, A. M. (1994). *Strategic Database Marketing*. Probus Publishing.
2. Chen, D., Sain, S. L., & Guo, K. (2012). *Data mining for the online retail industry: A case study of RFM model-based customer segmentation*. Journal of Database Marketing & Customer Strategy Management.
3. Official HCL Tech / ABES 2nd-Year B.Tech Data Analyst Project List — Project No. 2 (*Customer Segmentation using RFM*).
4. Project Repository & Documentation: https://github.com/rehanali432/HCL_customer-segmentation-rfm
