# Data Quality Report — Customer Segmentation Using RFM (P6)

**Pipeline Script:** `src/data_cleaning.py`  
**Raw Input:** `data/raw/online_retail_transactions_raw.csv` (`12,325` rows)  
**Audit Log:** `data/outputs/data_quality_log.csv`  
**Summary JSON:** `data/outputs/cleaning_summary.json`  

---

## 1. Row Conservation Reconciliation (Zero Silent Drops)

Every record from the raw dataset is strictly accounted for without silent deletion:

| Metric | Row Count | Share of Raw | Output Artifact |
|---|---:|---:|---|
| **Total Raw Rows** | **12,325** | **100.00%** | `data/raw/online_retail_transactions_raw.csv` |
| Valid Sales Rows (`IsRefund = 0`) | 11,312 | 91.78% | `data/processed/clean_transactions.csv` |
| Retained Refund Rows (`IsRefund = 1`) | 373 | 3.03% | `data/processed/clean_transactions.csv` & `refunds.csv` |
| **Total Clean Rows** | **11,685** | **94.81%** | `data/processed/clean_transactions.csv` |
| **Quarantined / Excluded Rows** | **640** | **5.19%** | `data/processed/excluded_records.csv` |
| **Reconciliation Check (`Clean + Excluded`)** | **12,325** | **100.00%** | **Verified (`0` unaccounted rows)** |

---

## 2. Financial & Customer Impact Summary

- **Unique Valid Customers:** `1,200` (`CustomerID` `10001`–`11200`)
- **Gross Purchase Revenue:** `INR 34,236,061.00`
- **Legitimate Refund Deductions (`373` lines):** `INR 606,403.00` (`1.77%` of gross sales)
- **Net Validated Revenue:** `INR 33,629,658.00`

---

## 3. Data Quality Rules & Affected Row Log

| Issue Detected | Rule Applied (One-Line Summary) | Rows Affected | Disposition |
|---|---|---:|---|
| Exact duplicate transaction rows | Drop exact duplicate rows (`keep='first'`) and archive copies to `excluded_records.csv`. | `180` | Segregated |
| Inconsistent whitespace and letter casing | Trim whitespace, collapse spaces, standardize `Category`/`Country`/`Description` casing, and map `U.K.` → `United Kingdom`. | `450` | Fixed in-place |
| Missing product `Description` | Impute blank `Description` values using canonical `StockCode` product name lookup. | `65` | Fixed in-place |
| Missing `CustomerID` (guest checkouts) | Isolate rows without `CustomerID` because customer-level RFM cannot be attributed anonymously. | `300` | Segregated |
| Malformed or invalid `CustomerID` | Isolate rows failing the 5-digit positive identifier pattern `^[1-9][0-9]{4}$`. | `35` | Segregated |
| Invalid or out-of-window `InvoiceDate` | Isolate unparseable timestamps or dates outside `2025-01-01` to `2025-12-31`. | `40` | Segregated |
| Zero or negative `UnitPrice` | Isolate rows with missing, zero, or negative `UnitPrice` (`<= 0`). | `55` | Segregated |
| Corrupted `Quantity` inconsistent with invoice type | Isolate non-refund invoices with `Quantity <= 0` or `C`-refund invoices with `Quantity >= 0`. | `30` | Segregated |
| Legitimate refund/cancellation invoices (`C` prefix) | Retain valid `C` refunds (`IsRefund=1`) to net Monetary spend without inflating Frequency; also export to `refunds.csv`. | `373` | Retained (`IsRefund=1`) |

---

## 4. Verification Status

- Null values remaining in `data/processed/clean_transactions.csv`: `0` across all 11 columns.
- Unique standardized `Country` values (`5`): `Germany`, `India`, `Singapore`, `United Arab Emirates`, `United Kingdom`.
- Unique standardized `Category` values (`5`): `Beauty & Personal Care`, `Books & Stationery`, `Electronics`, `Fashion & Apparel`, `Home & Living`.
