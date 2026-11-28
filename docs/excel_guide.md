# Microsoft Excel Analysis, Power Query & Pivot Guide (P14)

**Workbook Deliverable:** `excel/rfm_analysis.xlsx`  
**Builder Script:** `src/build_excel_workbook.py`  

---

## 1. Workbook Architecture (8 Sheets)

| Sheet Name | Contents | Key Formulas & Features |
|---|---|---|
| **`KPI Summary`** | Executive scorecard + 2 embedded Excel bar charts | Live `COUNTA`, `COUNTIF`, `SUMIF`, `AVERAGE` formulas referencing `RFM Analysis` & `Cleaned Data` |
| **`Segment Summary`** | All 7 segments (incl. empty `Can't Lose Them = 0`) + Overall total | `COUNTIF`, `SUMIF`, `IFERROR(AVERAGEIF(...),0)`, data bars, zero `#DIV/0!` errors |
| **`Customer Segments`** | Priority rules, descriptions, and CRM strategies | Cross-linked customer counts & revenues from `Segment Summary` |
| **`RFM Analysis`** | All `1,200` customers (`CustomerID`, `Recency`, `Frequency`, `Monetary`, scores, segment) | Live `SUMIFS`, `DATE(2026,1,1)-LastPurchaseDate`, `AVERAGE`, nested `IF` segment rule, `MATCH` check |
| **`Validation`** | Cross-tool reconciliation + **20-Customer Manual Verification** | Recomputed R/F/M/Segment checked side-by-side against program outputs (`20 / 20 MATCH`) |
| **`Data Quality`** | Rule-by-rule data-quality log + row conservation proof | `Raw = Clean + Excluded` live formula verification (`12,325 = 11,685 + 640`) |
| **`Cleaned Data`** | All `11,685` cleaned sales and refund transaction rows | `LineTotal = Quantity * UnitPrice`, Excel date column `TxDate`, AutoFilter |
| **`Raw Data`** | All `12,325` raw source rows preserved intact | Baseline audit sheet for Power Query reproduction |

---

## 2. How to Reproduce Data Cleaning in Excel Power Query

If cleaning `data/raw/online_retail_transactions_raw.csv` directly inside Microsoft Excel:

1. **Load CSV:** Go to **Data → Get Data → From File → From Text/CSV**, choose `online_retail_transactions_raw.csv`, and click **Transform Data**.
2. **Remove Exact Duplicates:** Select all 9 columns (`Ctrl + A`) → **Home → Remove Rows → Remove Duplicates** (`180` rows removed).
3. **Trim & Standardize Text:** Select `InvoiceNo`, `StockCode`, `Description`, `Category`, `CustomerID`, `Country` → **Transform → Format → Trim** & **Clean**; apply **Uppercase** to `InvoiceNo`/`StockCode`, **Capitalize Each Word** to `Category`/`Description`, and **Replace Values** (`"U.K."` → `"United Kingdom"`).
4. **Filter Missing/Malformed CustomerID:** Filter `CustomerID` to exclude `null`/`blank` (`300` rows) and malformed tokens (`INVALID`, `CUST-ERR`, `00000`, `-99`, `UNKNOWN` — `35` rows).
5. **Parse & Validate Dates:** Change `InvoiceDate` type to **Date/Time**; right-click column → **Remove Errors** (`30` unparseable strings) and apply a Date Filter between `2025-01-01` and `2025-12-31` (removes `10` future `2099` rows).
6. **Filter Invalid Prices & Quantities:** Filter `UnitPrice > 0` (removes `55` zero/negative rows). Add a Custom Column `IsRefund = if Text.StartsWith([InvoiceNo], "C") then 1 else 0`, then keep rows where `(IsRefund = 0 and Quantity > 0) or (IsRefund = 1 and Quantity < 0)` (removes `30` corrupted rows; retains `373` legitimate refunds).
7. **Add `LineTotal` & Close:** Add Custom Column `LineTotal = [Quantity] * [UnitPrice]` and click **Home → Close & Load**.

---

## 3. Recommended Pivot Tables & Slicers (Interactive Exploration)

On a new sheet (or inside Excel directly from `Cleaned Data` / `RFM Analysis`):
1. **Pivot 1 — Segment Size & Revenue (`RFM Analysis`):** Rows = `Formula_Segment`, Values = `Count of CustomerID`, `Sum of Net Monetary (INR)`, `Average of Recency (Days)`.
2. **Pivot 2 — Monthly Revenue & Refunds (`Cleaned Data`):** Rows = `TxDate` (Grouped by **Months**), Columns = `IsRefund`, Values = `Sum of LineTotal`.
3. **Pivot 3 — Country × Category Matrix (`Cleaned Data`):** Rows = `Country`, Columns = `Category`, Values = `Sum of LineTotal`.
4. **Slicers:** Insert slicers for `Country`, `Category`, and `Formula_Segment` (`PivotTable Analyze → Insert Slicer`).

---

## 4. Key Cross-Check Formulas Used in `rfm_analysis.xlsx`

- **Row Conservation:** `=COUNTA('Raw Data'!A2:A12326)` vs `=COUNTIF('Cleaned Data'!J2:J11686,0) + COUNTIF('Cleaned Data'!J2:J11686,1) + Excluded`
- **Customer Net Monetary:** `=SUMIFS('Cleaned Data'!$K$2:$K$11686,'Cleaned Data'!$H$2:$H$11686, A2)`
- **Empty-Segment-Safe Average:** `=IFERROR(AVERAGEIF('RFM Analysis'!$N$2:$N$1201, B5, 'RFM Analysis'!$D$2:$D$1201), 0)`
- **Segment Revenue Reconciliation:** `=IF(AND(ROUND(B7,2)=ROUND(C7,2), ROUND(C7,2)=ROUND(D7,2), ROUND(D7,2)=ROUND(E7,2)), "MATCH", "MISMATCH")`
- **20-Customer Verification Check:** `=COUNTIF(P13:P32,"MATCH") & " / " & COUNTA(P13:P32) & " MATCH"`
