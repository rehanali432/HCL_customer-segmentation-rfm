# Project Scope, Problem Statement, Objectives & KPI Definitions (P1)

**Project No.:** 2  
**Project Title:** Customer Segmentation using RFM  
**Domain:** Retail and E-Commerce  
**Track:** HCL Tech B.Tech 2nd-Year Data Analytics Project  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  

---

## 1. Problem Statement

Online retail businesses frequently treat all customers uniformly through generic marketing campaigns, leading to wasted promotional spend on inactive buyers and missed retention opportunities among high-value shoppers. Raw transaction logs often suffer from missing customer identifiers, duplicate rows, inconsistent text formatting, and unadjusted refund entries that distort revenue and customer purchase behaviour. This project builds an end-to-end Recency, Frequency, and Monetary (RFM) customer segmentation pipeline across Python, Oracle SQL, Microsoft Excel, and Microsoft Power BI to classify every valid customer into actionable segments and support targeted, revenue-focused business decisions.

---

## 2. Measurable Project Objectives

1. **Reproducible Data Cleaning & Full Row Accounting:** Clean and validate a seeded synthetic online retail transaction dataset with 100% row accounting (`raw rows = clean purchase rows + segregated refund rows + documented exclusions`), recording every rule and affected row count in `data_quality_log.csv` with zero silent drops.
2. **Deterministic RFM Scoring & Complete Customer Segmentation:** Compute Recency, Frequency, and Monetary metrics from an explicitly defined analysis reference date, assign 1–5 scores with deterministic tie-breaking, and classify 100% of active customers into at least four mutually exclusive, business-meaningful segments (explicitly handling one-order customers, refunds, score ties, and empty segments).
3. **Cross-Platform Reconciliation & 20-Customer Manual Verification:** Reconcile total customers, segment counts, and net revenue identically across Python, SQL, Excel, and Power BI DAX, and verify that 20 out of 20 manually hand-calculated sample customer RFM records match program outputs exactly.
4. **Actionable Business Intelligence & Academic Documentation:** Deliver an interactive Power BI dashboard (showing segment size, segment revenue, slicers, and drill-through), a multi-sheet Excel analysis workbook, Oracle SQL scripts, an executed Jupyter Notebook, an SRS, a final report, a presentation deck, and comprehensive QA and viva documentation.

---

## 3. Core Business Questions

1. **Customer & Revenue Concentration:** How are active customers distributed across RFM segments, and what share of total net revenue comes from top tiers (`Champions` and `Loyal Customers`) versus lower-engagement tiers?
2. **Single-Order Buyer Opportunity:** What share of the customer base consists of single-order buyers, and which recent one-time buyers (`New / Promising`) offer the highest conversion potential into repeat customers?
3. **Churn Risk & Win-Back Targets:** Which customers exhibit strong historical Monetary value and Frequency but high Recency gaps (`At Risk` / `Can't Lose Them`), warranting urgent retention offers?
4. **Refund Impact on Net Value:** How do order cancellations and product refunds alter gross versus net Monetary spend across segments, and how many customers experience net-zero or negative spend?
5. **Category, Geography & Temporal Patterns:** How do segment counts, average order frequency, and net revenue vary across purchase months, product categories, and customer regions to guide marketing allocation?

---

## 4. Official KPI Definitions

| KPI Name | Formula / Rule | Unit | Edge-Case Handling |
|---|---|---|---|
| **Analysis Reference Date ($D_{\text{ref}}$)** | $\max(\text{InvoiceDate}) + 1\text{ day}$ across clean transactions | Date | Fixed and documented so Recency $\ge 1$ day for all active customers |
| **Recency ($R$)** | $(D_{\text{ref}} - \max(\text{PurchaseDate}_{\text{customer}}))$ in days | Days (Integer) | Computed on valid non-refund purchases; single-order customers use that single purchase date |
| **Frequency ($F$)** | Count of distinct valid purchase `InvoiceNo` values per customer | Orders (Integer) | Excludes cancelled/refund (`C`-prefixed) invoices so returns do not inflate purchase count; single-order customers have $F = 1$ |
| **Monetary ($M$)** | $\sum(\text{Valid Purchase Amount}) - \sum(\text{Refund Amount})$ per customer (Net Spend) | Currency (INR/GBP/USD defined in schema) | Refunds reduce net spend; customers with net $M \le 0$ are flagged and tracked separately from positive-spend RFM quintiles (documented, never silently dropped) |
| **R, F, M Scores (1–5)** | Quintile / rank-based 1–5 scoring ($5 = \text{best}$: lowest $R$, highest $F$, highest $M$) | Integer (1–5) | Ties resolved deterministically via documented ranking rule; single-order ties ($F=1$) explicitly tested |
| **Composite RFM Score** | Concatenated `"R-F-M"` string (e.g., `555`) and average/weighted numeric score $\frac{R_{\text{score}} + F_{\text{score}} + M_{\text{score}}}{3}$ | String / Decimal | Used for segment mapping and tie diagnostics |
| **Total Customers** | `COUNT(DISTINCT CustomerID)` in active segmented RFM table | Count | Every valid customer belongs to exactly one segment |
| **Total Net Revenue** | $\sum M$ across all segmented customers (reconciles to clean transaction net amount) | Currency | Must match across Python, SQL, Excel, and Power BI |
| **Average Recency / Frequency / Monetary** | Mean of $R$, $F$, and $M$ across active customers (overall and per segment) | Days / Orders / Currency | Displayed as KPI cards and segment comparison benchmarks |
| **Segment Size & Share %** | Customer count per segment; $(\text{Segment Customers} / \text{Total Customers}) \times 100$ | Count / % | Empty segments preserved via segment dimension lookup with `0` count |
| **Segment Revenue & Share %** | $\sum M$ per segment; $(\text{Segment Revenue} / \text{Total Net Revenue}) \times 100$ | Currency / % | Empty segments display `0.00` revenue via `COALESCE` / outer join |

---

## 5. Official Acceptance Criteria & Approved Scope Decisions

### Mandatory Acceptance Criteria (Project No. 2)
- Every valid customer assigned to exactly one of at least **4 meaningful segments**.
- **20 sample customers** manually recomputed and verified to match program outputs (`CustomerID`, last purchase date, R, F, M, R/F/M scores, final segment).
- Explicit automated tests and handling rules for:
  1. Customers with only one order (`F = 1`)
  2. Refunds and cancellations
  3. Tied RFM scores
  4. Empty customer segments
- Segment size and segment revenue visibly displayed in the Power BI dashboard and Excel workbook.

### Approved Scope & Environment Decisions
- **Dataset Strategy (P4):** Seeded synthetic online retail transaction dataset generated in Python with a fixed random seed and documented injected data-quality anomalies.
- **P11 Streamlit:** Explicitly excluded per Master Prompt Section 3 (focus retained on Python, Oracle SQL, Microsoft Excel, and Microsoft Power BI). Documented formally at P11.
- **Demo Video:** Waived per user instruction (`Don't make the demo video`).
- **Power BI `.pbix` (P12–P13):** Built and verified in Microsoft Power BI Desktop (`powerbi/dashboard.pbix` with 6 star-schema tables, Date Table, 5 active relationships, 15 DAX measures, custom theme, and 4 pages / 42 visuals including hidden `Customer Drill-Through`).
- **Oracle SQL (P7–P8):** Full Oracle SQL scripts authored and syntax-reviewed; runtime execution and Python reconciliation performed via SQLite mirror due to absence of a local Oracle database server.
