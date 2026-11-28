# QA Test Report & 20-Customer Manual RFM Verification (P15)

**Test Suite:** `tests/test_rfm.py`  
**Machine-Readable Results:** `reports/test_results.csv`  
**20-Customer Audit CSV:** `data/outputs/manual_20_customer_verification.csv`  
**Execution Status:** **`14 / 14 PASS`** (`pytest -v`: `14 passed in 4.43s`)

---

## 1. Automated & Integration Test Results

| Test ID | Test Case | Category | Status | Verified Scope / Outcome |
|---|---|---|---|---|
| **TC01** | Missing values handled & logged | Data Quality | **PASS** | `0` nulls remain in `clean_transactions.csv`; `300` guest rows quarantined; `65` blank descriptions backfilled via `StockCode`. |
| **TC02** | Duplicate rows quarantined & row conservation | Data Quality | **PASS** | `180` exact duplicate lines moved to `excluded_records.csv`; `11,685 + 640 == 12,325` raw rows conserved (`0` silent drops). |
| **TC03** | Invalid & out-of-window dates quarantined | Data Quality | **PASS** | `40` malformed/future dates quarantined; all clean dates fall inside `[2025-01-01, 2025-12-31]`. |
| **TC04** | Invalid/negative price & quantity quarantined | Data Quality | **PASS** | `55` zero/negative `UnitPrice` rows and `30` invalid non-refund `Quantity` rows quarantined; sale/refund sign consistency verified. |
| **TC05** | Incorrect CustomerID formats quarantined | Data Quality | **PASS** | `35` invalid IDs (`INVALID`, `CUST-ERR`, `00000`, `-99`, `UNKNOWN`) quarantined; 100% clean IDs match `^[1-9][0-9]{4}$`. |
| **TC06** | Customers with one order (`F = 1`) | RFM Edge Case | **PASS** | `348` single-order buyers (`29.0%`) in main dataset + synthetic 1-order fixture scored & segmented accurately. |
| **TC07** | Refund transactions & net-zero spend | RFM Edge Case | **PASS** | `373` `C`-refund lines reduce Monetary (`34,236,061 -> 33,629,658`) without inflating Frequency; `5` full-refund accounts placed in `Refunded / Zero-Spend`. |
| **TC08** | Tied RFM scores deterministic handling | RFM Edge Case | **PASS** | Tied `F=1` & `Monetary=349.0` buyers plus 10-customer identical-metric fixture scored deterministically (`NTILE(5)`) with zero crashes. |
| **TC09** | Empty customer segments preserved | RFM Edge Case | **PASS** | `Can't Lose Them` (`0` customers, `0.00` revenue) preserved across Python, SQL, and Excel; synthetic 1-customer fixture preserves all 6 empty segments. |
| **TC10** | 100% customer assignment across >=4 segments | Segmentation | **PASS** | All `1,200` unique valid customers assigned to exactly one of `6` populated segments (`>= 4` required). |
| **TC11** | Segment revenue sum reconciliation | Reconciliation | **PASS** | `SUM(segment_summary)` == `SUM(rfm_customers)` == `SUM(clean_transactions)` == `INR 33,629,658.00`. |
| **TC12** | Python vs. SQL & Star Schema integrity | Reconciliation | **PASS** | `1,200 / 1,200` exact customer match (`0` mismatches) between Python and SQLite `NTILE(5)`; `0` FK orphans or duplicate PKs. |
| **TC13** | Excel & Power BI source reconciliation | Reconciliation | **PASS** | Evaluated `excel/rfm_analysis.xlsx` (`0` formula errors, `20 / 20 MATCH`), `powerbi/data/*.csv`, and `powerbi/dashboard.pbix` (model totals + 4 pages / 42 visuals + Drill-Through) all match `1,200` customers and `33,629,658.00` INR. |
| **TC14** | 20-Customer manual RFM verification | Manual Audit | **PASS** | All 20 hand-recomputed sample customers match program outputs (`20 / 20 MATCH`). |

---

## 2. Cross-Platform Reconciliation Matrix

| Platform | Verification Method | Total Customers | Populated (+Empty) Segments | Net Revenue (INR) | Discrepancy |
|---|---|---:|---:|---:|---:|
| **Python (`src/`)** | Executed pipeline + `pytest` | `1,200` | `6 (+1 empty)` | `33,629,658.00` | `0.00` |
| **SQLite Star Schema (`src/sql_runner.py`)** | Executed DDL + `NTILE(5)` views | `1,200` | `6 (+1 empty)` | `33,629,658.00` | `0.00` |
| **Oracle SQL (`sql/schema.sql`, `analysis_queries.sql`)** | Syntax review (no local Oracle DB) | `N/A` (mirror) | `N/A` (mirror) | `N/A` (mirror) | Syntax aligned |
| **Microsoft Excel (`excel/rfm_analysis.xlsx`)** | Live Excel COM `CalculateFull()` | `1,200` | `6 (+1 empty)` | `33,629,658.00` | `0.00` |
| **Power BI (`powerbi/dashboard.pbix`)** | Direct `.pbix` VertiPaq inspection via `pbixray` | `1,200` | `6 (+1 empty)` | `33,629,658.00` | `0.00` |

---

## 3. Official 20-Customer Manual RFM Verification

Reference Date: **`2026-01-01`** | Sample spans all 6 populated segments, partial refunds (`10001`, `10002`, `10028`, `10214`, `10327`, `10470`), single-order ties (`10778`, `10786`), tied `RFM_Code` (`355`, `111`), and full-refund zero-spend customers (`11196`–`11198`).

| CustomerID | LastPurchaseDate | Manual R | Prog R | Manual F | Prog F | Manual Monetary | Prog Monetary | R-F-M Scores | Manual Segment | Program Segment | Status |
|---|---|---:|---:|---:|---:|---:|---:|:---:|---|---|---|
| `10001` | `2025-12-06` | `26` | `26` | `12` | `12` | `87,036.00` | `87,036.00` | `4-5-5` | Champions | Champions | **MATCH** |
| `10002` | `2025-12-29` | `3` | `3` | `11` | `11` | `46,680.00` | `46,680.00` | `5-5-4` | Champions | Champions | **MATCH** |
| `10003` | `2025-12-28` | `4` | `4` | `14` | `14` | `120,342.00` | `120,342.00` | `5-5-5` | Champions | Champions | **MATCH** |
| `10004` | `2025-12-21` | `11` | `11` | `7` | `7` | `36,650.00` | `36,650.00` | `5-5-4` | Champions | Champions | **MATCH** |
| `10008` | `2025-11-23` | `39` | `39` | `9` | `9` | `88,810.00` | `88,810.00` | `3-5-5` | Loyal Customers | Loyal Customers | **MATCH** |
| `10018` | `2025-11-22` | `40` | `40` | `7` | `7` | `90,870.00` | `90,870.00` | `3-5-5` | Loyal Customers | Loyal Customers | **MATCH** |
| `10023` | `2025-11-27` | `35` | `35` | `8` | `8` | `64,021.00` | `64,021.00` | `3-5-5` | Loyal Customers | Loyal Customers | **MATCH** |
| `10028` | `2025-11-19` | `43` | `43` | `8` | `8` | `91,868.00` | `91,868.00` | `3-5-5` | Loyal Customers | Loyal Customers | **MATCH** |
| `10214` | `2025-11-06` | `56` | `56` | `4` | `4` | `6,640.00` | `6,640.00` | `3-4-2` | Potential Loyalists | Potential Loyalists | **MATCH** |
| `10327` | `2025-12-20` | `12` | `12` | `4` | `4` | `8,789.00` | `8,789.00` | `5-4-2` | Potential Loyalists | Potential Loyalists | **MATCH** |
| `10457` | `2025-12-30` | `2` | `2` | `2` | `2` | `7,493.00` | `7,493.00` | `5-2-2` | Potential Loyalists | Potential Loyalists | **MATCH** |
| `10701` | `2025-12-18` | `14` | `14` | `1` | `1` | `998.00` | `998.00` | `4-1-1` | New Customers | New Customers | **MATCH** |
| `10778` | `2025-12-04` | `28` | `28` | `1` | `1` | `349.00` | `349.00` | `4-1-1` | New Customers | New Customers | **MATCH** |
| `10786` | `2025-12-25` | `7` | `7` | `1` | `1` | `349.00` | `349.00` | `5-1-1` | New Customers | New Customers | **MATCH** |
| `10467` | `2025-10-23` | `70` | `70` | `3` | `3` | `4,045.00` | `4,045.00` | `2-3-2` | At Risk & Hibernating | At Risk & Hibernating | **MATCH** |
| `10470` | `2025-08-06` | `148` | `148` | `2` | `2` | `4,396.00` | `4,396.00` | `2-2-2` | At Risk & Hibernating | At Risk & Hibernating | **MATCH** |
| `10702` | `2025-11-26` | `36` | `36` | `1` | `1` | `399.00` | `399.00` | `3-1-1` | At Risk & Hibernating | At Risk & Hibernating | **MATCH** |
| `11196` | `2025-05-23` | `223` | `223` | `1` | `1` | `0.00` | `0.00` | `1-1-1` | Refunded / Zero-Spend | Refunded / Zero-Spend | **MATCH** |
| `11197` | `2025-05-23` | `223` | `223` | `1` | `1` | `0.00` | `0.00` | `1-1-1` | Refunded / Zero-Spend | Refunded / Zero-Spend | **MATCH** |
| `11198` | `2025-05-01` | `245` | `245` | `1` | `1` | `0.00` | `0.00` | `1-1-1` | Refunded / Zero-Spend | Refunded / Zero-Spend | **MATCH** |
