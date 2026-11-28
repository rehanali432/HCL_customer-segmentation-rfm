# Power BI 3-Page Report Design, UI/UX & Build Guide (P13)

**Theme JSON:** `powerbi/rfm_theme.json`  
**Target PBIX File:** `powerbi/dashboard.pbix` (`1920 x 1080` canvas, already configured with P12 Star Schema & 15 DAX measures)  

---

## 1. UI/UX & Colour Guidelines (Restrained Executive Design)

1. **Apply Theme:** In Power BI Desktop, go to **View → Themes (dropdown) → Browse for themes** and select `powerbi/rfm_theme.json`.
2. **Colour Discipline:**
   - **Canvas Background:** Cool light slate `#F8FAFC`; **Visual Cards:** White `#FFFFFF` with subtle `#E2E8F0` 1px borders (`6px` corner radius, drop shadows OFF).
   - **Primary Accent (Customers / Revenue):** Deep Navy `#1E3A8A`; **Secondary Accent (Orders / Positive Benchmarks):** Teal `#0F766E`.
   - **Alert / Risk Accents:** Amber `#D97706` (`At Risk`) and Coral Red `#DC2626` (Refunds / High Recency Risk).
   - Avoid rainbow category palettes, glowing cards, 3D charts, and unnecessary background images.
3. **Number Formatting Polish:** On `_Measures`, consider changing `0.00` format strings (`Total Net Revenue`, `Avg Monetary Value (INR)`, `Gross Sales (Tx)`, `Refund Amount (Tx)`, `Net Revenue (Tx)`) to `#,##0.00` so cards and tables display clean thousands separators (`33,629,658.00`).
4. **Empty Segment Visibility (`Can't Lose Them = 0`):** On every visual using `dim_segment[segment_name]`, right-click `segment_name` in the visual's field well and tick **Show items with no data** (our `COALESCE(..., 0)` measures already return `0` rather than `BLANK`, ensuring `Can't Lose Them` displays clearly at `0` customers and `0.00` revenue).

---

## 2. Three-Page Report + One Drill-Through Architecture

| Page Name | Analytical Focus | Core Questions Answered |
|---|---|---|
| **1. Executive RFM Overview** | Segment size, revenue concentration, KPIs | How many customers and how much net revenue sit in each segment? |
| **2. Segment Deep-Dive** | RFM metrics, R×F behavior, country mix | How do Recency, Frequency, and Monetary differ across segments & countries? |
| **3. Transactions & Refunds** | Monthly trend, product categories, refund/1-order diagnostics | When do revenue peaks occur, which categories drive refunds, and how big is the 1-order gap? |
| **4. Customer Drill-Through** *(Hidden Drill-Through)* | Individual customer inspection | What are a specific customer's RFM scores, purchase count, and transaction lines? |

---

## 3. Page-by-Page Visual Layout & Exact Field Bindings

### Page 1: `Executive RFM Overview`
*Top Header Bar (`y: 0–85`): Title `"Customer Segmentation & RFM Performance (2025)"` + Slicer Strip (`dim_segment[segment_name]` dropdown, `dim_customer[country]` dropdown, `dim_date[month_name]` dropdown).*

| Position | Visual Type | Fields / Measures | Purpose |
|---|---|---|---|
| **Row 1 (5 KPI Cards)** | **Card (new)** or **5 Cards** | 1. `Total customers` (`1,200`)<br>2. `Total Net Revenue` (`33.63M`)<br>3. `Avg Recency (Days)` (`100.84`)<br>4. `Avg Frequency (Orders)` (`3.84`)<br>5. `Avg Monetary Value (INR)` (`28,024.72`) | Headline executive benchmarks |
| **Row 2 Left (50% width)** | **Clustered Bar Chart** | **Y-axis:** `dim_segment[segment_name]` (sorted by `sort_order`, *Show items with no data*)<br>**X-axis:** `Total customers`<br>**Data labels:** On (`Total customers` + `Customer Share %` in tooltip) | **Segment Size** (shows all 7 tiers including `Can't Lose Them = 0`) |
| **Row 2 Right (50% width)** | **Clustered Bar Chart** | **Y-axis:** `dim_segment[segment_name]`<br>**X-axis:** `Total Net Revenue`<br>**Data labels:** On (`Revenue Share %` in tooltip) | **Segment Revenue** (highlights `Champions = 60.73%`) |
| **Row 3 Full Width** | **Matrix / Table** | **Rows:** `dim_segment[segment_name]`<br>**Values:** `Total customers`, `Customer Share %`, `Total Net Revenue`, `Revenue Share %`, `Avg Recency (Days)`, `Avg Frequency (Orders)`, `Avg Monetary Value (INR)` | Full reconciled segment scorecard |

---

### Page 2: `Segment Deep-Dive`
*Header + Slicers: `dim_customer[country]`, `fact_customer_rfm[r_score]`, `fact_customer_rfm[f_score]`.*

| Position | Visual Type | Fields / Measures | Purpose |
|---|---|---|---|
| **Top Left (50%)** | **Scatter Chart** | **Values:** `fact_customer_rfm[customer_id]`<br>**X-axis:** `Avg Recency (Days)`<br>**Y-axis:** `Avg Frequency (Orders)`<br>**Size:** `Total Net Revenue`<br>**Legend:** `dim_segment[segment_name]` | Visualizes RFM cluster separation (`Champions` low-R/high-F vs. `At Risk` high-R/low-F) |
| **Top Right (50%)** | **Matrix (R × F Heatmap)** | **Rows:** `fact_customer_rfm[r_score]` (5→1)<br>**Columns:** `fact_customer_rfm[f_score]` (1→5)<br>**Values:** `Total customers` (conditional background shading: light `#E2E8F0` → `#1E3A8A`) | Shows customer concentration across RFM score cells & score ties |
| **Bottom Left (50%)** | **Stacked Bar Chart** | **Y-axis:** `dim_customer[country]`<br>**X-axis:** `Total Net Revenue`<br>**Legend:** `dim_segment[segment_name]` | Regional revenue breakdown by segment (`India` lead) |
| **Bottom Right (50%)** | **Table (Drill-Through Source)** | **Columns:** `fact_customer_rfm[customer_id]`, `dim_customer[country]`, `dim_segment[segment_name]`, `fact_customer_rfm[rfm_code]`, `fact_customer_rfm[recency_days]`, `fact_customer_rfm[frequency_orders]`, `fact_customer_rfm[monetary_net]` | Customer-level ranking (right-click any `customer_id` → **Drill through → Customer Drill-Through**) |

---

### Page 3: `Transactions & Refunds`
*Header + Slicers: `dim_product[category]`, `dim_customer[country]`, `dim_date[quarter_num]`.*

| Position | Visual Type | Fields / Measures | Purpose |
|---|---|---|---|
| **Row 1 (4 KPI Cards)** | **Card** | 1. `Gross Sales (Tx)` (`34.24M`)<br>2. `Refund Amount (Tx)` (`606.40K`)<br>3. `Refund Rate %` (`1.77%`)<br>4. `Single-Order Customer %` (`29.00%`) | Tracks return leakage & 1-order share |
| **Row 2 Full Width** | **Line and Clustered Column Chart** | **X-axis:** `dim_date[month_name]` (sorted by `month_num`)<br>**Column Y-axis:** `Net Revenue (Tx)`<br>**Line Y-axis:** `Valid Order Count` | Monthly seasonality & Q4 December peak (`4.85M`) |
| **Row 3 Left (50%)** | **Clustered Bar Chart** | **Y-axis:** `dim_product[category]`<br>**X-axis:** `Net Revenue (Tx)`<br>**Tooltips:** `Gross Sales (Tx)`, `Refund Amount (Tx)`, `Refund Rate %` | Product category net sales & return comparison |
| **Row 3 Right (50%)** | **Line and Clustered Column Chart** | **X-axis:** `dim_segment[segment_name]`<br>**Column Y-axis:** `Refund Amount (Tx)`<br>**Line Y-axis:** `Refund Rate %` | Identifies refund impact per segment on dual axes (`Refunded / Zero-Spend = 100%`, `Potential Loyalists = 5.06%`) |

---

### Page 4 (Hidden): `Customer Drill-Through`
1. Create a new page named **`Customer Drill-Through`** and toggle **Page information → Page type: Drillthrough** (or drag **`dim_customer[customer_id]`** into the **Drillthrough** well in the Visualizations pane; Power BI adds a **Back** arrow automatically).
2. Add:
   - **Customer Banner Cards:** `dim_customer[customer_id]`, `dim_customer[country]`, `dim_segment[segment_name]`, `fact_customer_rfm[rfm_code]`
   - **Customer KPI Cards:** `Avg Recency (Days)` (shows customer's exact recency), `Avg Frequency (Orders)`, `Total Net Revenue`, `Refund Amount (Tx)`
   - **Transaction History Table:** `fact_transactions[invoice_no]`, `fact_transactions[tx_date]`, `dim_product[stock_code]`, `dim_product[description]`, `dim_product[category]`, `fact_transactions[quantity]`, `fact_transactions[unit_price]`, `fact_transactions[line_total]`, `fact_transactions[is_refund]`

---

## 4. Final Visual Verification Checklist in Power BI Desktop

- [x] Theme `powerbi/rfm_theme.json` applied (`#F8FAFC` background, white bordered cards).
- [x] All 7 segments appear in Segment Size & Revenue visuals (`showAll = true`, including **`Can't Lose Them = 0`**).
- [x] Totals match P12 reconciliation (`1,200` customers, `33,629,658.00` INR net revenue, `1.77%` refund rate).
- [x] `4` report pages (`42` visuals) and `Customer Drill-Through` (`HiddenInViewMode` + Back actionButton) configured.
- [x] Saved & validated `powerbi/dashboard.pbix` via `PowerBIPackager::Validate`, `ValidateSecurityBindings`, and `tests/test_rfm.py`.
