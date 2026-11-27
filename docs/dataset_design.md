# Dataset Design & Source Verification (P4)

**Dataset File:** `data/raw/online_retail_transactions_raw.csv`  
**Generator Script:** `src/generate_dataset.py` (Fixed Seed: `42`)  
**Manifest File:** `data/raw/dataset_manifest.json`  
**Licence / Usage:** Self-generated synthetic educational dataset released under MIT / CC0 for HCL Tech B.Tech 2nd-Year analytics evaluation (zero third-party copyright restrictions).  

---

## 1. Synthetic Schema Overview

| Column | Raw Type | Description | Constraints / Expected Domain |
|---|---|---|---|
| `InvoiceNo` | Text (`str`) | Transaction invoice identifier (`INVxxxxxx` for sales; `Cxxxxxx` for refunds/cancellations) | Non-null; `C`-prefix indicates customer return/cancellation |
| `StockCode` | Text (`str`) | Product SKU identifier across 36 catalog items | Format `AA999` (e.g., `EL101`, `HL202`) |
| `Description` | Text (`str`) | Product name | May contain missing values or casing/whitespace noise in raw data |
| `Category` | Text (`str`) | Retail category (`Electronics`, `Home & Living`, `Fashion & Apparel`, `Beauty & Personal Care`, `Books & Stationery`) | May contain inconsistent casing/whitespace in raw data |
| `Quantity` | Integer (`int`) | Units purchased (`> 0`) or refunded (`< 0` on `C` invoices) | Corrupted non-refund `<= 0` rows injected for cleaning tests |
| `InvoiceDate` | Text (`str`) | Order timestamp (`YYYY-MM-DD HH:MM:SS`) within `2025-01-01` to `2025-12-31` | Invalid/future dates injected for validation tests |
| `UnitPrice` | Decimal (`float`) | Per-unit selling price in **INR** | Valid prices `> 0`; zero/negative prices injected for QA |
| `CustomerID` | Text (`str`) | 5-digit customer identifier (`10001`–`11200`) | Missing (`NaN`) and malformed tokens injected for cleaning tests |
| `Country` | Text (`str`) | Customer country (`India`, `United Kingdom`, `United Arab Emirates`, `Singapore`, `Germany`) | Casing/abbreviation variants (`"U.K."`, `"  india  "`) injected |

---

## 2. Seeded Customer Archetypes (1,200 Customers)

1. **Champions Profile (`10001`–`10180`, 180 customers):** Frequent repeat buyers (`7–14` orders) active through late Q4 2025.
2. **Loyal Profile (`10181`–`10450`, 270 customers):** Steady buyers (`4–7` orders) with strong engagement and late-year activity.
3. **Potential Loyalists Profile (`10451`–`10700`, 250 customers):** Growing buyers (`2–3` orders) in H2 2025.
4. **Single-Order New Buyers (`10701`–`10860`, 160 customers):** Exactly `1` order in Oct–Dec 2025, purchasing popular items to test `Frequency = 1` and tied RFM metrics.
5. **At Risk / Dormant Profile (`10861`–`11195`, 335 customers):** `1–2` orders early in H1 2025 (`Jan–Jun`), creating low-recency segments while naturally leaving the ultra-high-spend dormant tier (`Can't Lose Them`) at `0` customers for empty-segment verification.
6. **Full-Refund Edge Profile (`11196`–`11200`, 5 customers):** Placed an order and fully cancelled/returned it, testing `net Monetary <= 0` handling.

---

## 3. Injected Data-Quality Anomalies (Verified in `dataset_manifest.json`)

| Anomaly Category | Seeded Count | Purpose in Cleaning & QA Pipeline |
|---|---|---|
| Exact duplicate rows | `180` | Deduplication test without inflating Frequency/Monetary |
| Missing `CustomerID` | `300` | Guest checkout isolation and non-silent drop logging |
| Invalid `CustomerID` formats | `35` | Format validation (`INVALID`, `CUST-ERR`, `00000`, `-99`, `UNKNOWN`) |
| Invalid or future `InvoiceDate` | `40` | Date parsing and analysis-window enforcement |
| Zero or negative `UnitPrice` | `55` | Price validity rule enforcement |
| Non-refund `Quantity <= 0` | `30` | Distinguishing valid `C`-refunds from corrupted quantities |
| Missing `Description` | `65` | Reference backfill using `StockCode` catalog mapping |
| Inconsistent whitespace & casing | `450` | Text trimming, standardization, and `"U.K."` normalization |
| Legitimate `C`-prefixed refunds | `373` (`360` partial + `13` full-refund lines) | Testing net Monetary adjustment and non-inflated Frequency |

**Verified Generated Row Total (`SEED = 42`):** `12,325` raw rows (`11,685` base valid/refund rows + `640` injected duplicate/missing/invalid rows).
