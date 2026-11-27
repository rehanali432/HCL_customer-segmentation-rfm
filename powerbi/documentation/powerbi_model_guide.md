# Power BI Data Model & DAX Setup Guide (P12)

**Source CSV Folder:** `powerbi/data/` (6 exported star-schema CSVs)  
**DAX Reference File:** `powerbi/dax_measures.dax`  
**Target Output File (built in Power BI Desktop):** `powerbi/dashboard.pbix`

---

## 1. Click-by-Click Steps to Load Data in Power BI Desktop

1. Open **Microsoft Power BI Desktop** and close the start splash screen.
2. Click **Home → Get data → Text/CSV**.
3. Import all **6** files from `powerbi/data/` one by one (click **Load** directly—types and headers are already clean):
   - `dim_customer.csv` (`1,200` rows)
   - `dim_product.csv` (`36` rows)
   - `dim_date.csv` (`365` rows)
   - `dim_segment.csv` (`7` rows)
   - `fact_transactions.csv` (`11,685` rows)
   - `fact_customer_rfm.csv` (`1,200` rows)
4. Open **Transform data** briefly to verify column types:
   - `dim_customer[customer_id]`, `fact_transactions[customer_id]`, `fact_customer_rfm[customer_id]` → **Text**
   - `dim_date[full_date]`, `dim_customer[first_purchase_date]`, `fact_customer_rfm[last_purchase_date]`, `fact_transactions[tx_date]` → **Date**
   - `dim_date[date_key]`, `fact_transactions[date_key]` → **Whole Number**
   - `fact_transactions[line_total]`, `fact_transactions[unit_price]`, `fact_customer_rfm[monetary_net]` → **Decimal Number**
   - Click **Close & Apply**.

---

## 2. Configure Star Schema Relationships (Model View)

Switch to **Model view** (left rail) and verify/create these exact 5 relationships:

| From Table (One Side) | To Table (Many / One Side) | Cardinality | Cross-Filter Direction |
|---|---|---|---|
| `dim_customer[customer_id]` | `fact_transactions[customer_id]` | `1 : *` (One-to-Many) | Single (`dim_customer` → `fact_transactions`) |
| `dim_product[stock_code]` | `fact_transactions[stock_code]` | `1 : *` (One-to-Many) | Single (`dim_product` → `fact_transactions`) |
| `dim_date[date_key]` | `fact_transactions[date_key]` | `1 : *` (One-to-Many) | Single (`dim_date` → `fact_transactions`) |
| `dim_customer[customer_id]` | `fact_customer_rfm[customer_id]` | `1 : 1` (One-to-One) | Both (allows `dim_segment` slicers to filter transactions!) |
| `dim_segment[segment_id]` | `fact_customer_rfm[segment_id]` | `1 : *` (One-to-Many) | Single (`dim_segment` → `fact_customer_rfm`) |

> **Why `1:1 (Both)` between `dim_customer` and `fact_customer_rfm`?**  
> There are zero cyclic paths in this star schema. Enabling **Both** on the 1:1 customer bridge allows a user clicking `Champions` in `dim_segment` to dynamically cross-filter both customer-level RFM metrics AND monthly/category transaction trends in `fact_transactions`.

---

## 3. Mark `dim_date` as Date Table & Sort Helpers

1. In **Data view** (or Fields pane), right-click `dim_date` → **Mark as date table → Mark as date table**.
2. Select **`full_date`** as the Date column and click **OK**.
3. Select `dim_date[month_name]` → **Column tools → Sort by column → `month_num`** (ensures `Jan, Feb, ..., Dec` sort chronologically rather than alphabetically!).
4. Select `dim_segment[segment_name]` → **Column tools → Sort by column → `sort_order`** (ensures `Champions` through `Refunded / Zero-Spend` appear in business priority order!).

---

## 4. Create the `_Measures` Table & Paste DAX Measures

1. On **Home → Enter data**, create an empty table named `_Measures` and click **Load**.
2. Create each measure from `powerbi/dax_measures.dax` via **New measure** (15 measures total).
3. Format currency measures (`Total Net Revenue`, `Avg Monetary Value (INR)`, `Gross Sales (Tx)`, `Refund Amount (Tx)`, `Net Revenue (Tx)`) as `#,##0.00` (or `₹#,##0`), percentage measures as `0.00%`, and counts as `#,##0`.
4. Hide the dummy `Column1` in `_Measures` so `_Measures` shows cleanly with the calculator icon at the top of the Data pane.

---

## 5. Reconciliation Check Inside Power BI (Before Building Report Pages)

Drop a quick verification table visual using `dim_segment[segment_name]`, `[Total Customers]`, `[Customer Share %]`, `[Total Net Revenue]`, and `[Revenue Share %]`, and confirm these exact totals match `reports/kpis.json`:
- **Total Customers:** `1,200` (with **`Can't Lose Them` visibly showing `0` customers and `0.00` revenue**!)
- **Total Net Revenue:** `33,629,658.00`
- **Avg Recency (Days):** `100.84`
- **Avg Frequency (Orders):** `3.84`
- **Avg Monetary Value (INR):** `28,024.72`
- **Refund Rate %:** `1.77%`
