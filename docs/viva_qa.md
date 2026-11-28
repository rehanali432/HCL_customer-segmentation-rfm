# Demonstration Script & Viva Preparation Guide (P18)

**Project No.:** 2 — Customer Segmentation Using RFM  
**Target Audience:** 2nd-Year B.Tech Evaluation / HCL Tech Viva Defense  

---

## 1. Live Evaluation Demo Walkthrough (5-Minute Structure)

1. **Minute 1 — Problem & Architecture (`README.md`, `docs/images/star_schema_er.png`):**
   - State the 3-sentence retail marketing problem and show how raw transactions flow from `data/raw/` → `data/processed/` → Star Schema (`6` tables) → Python / SQL / Excel / Power BI.
2. **Minute 2 — Data Quality & Zero Silent Drops (`src/data_cleaning.py`, `data_quality_log.csv`):**
   - Show row conservation: `12,325` raw rows = `11,685` clean (`11,312` sales + `373` refunds) + `640` quarantined anomalies (`180` duplicates, `300` guest IDs, `35` invalid IDs, `40` bad dates, `55` non-positive prices, `30` bad quantities).
3. **Minute 3 — RFM Logic, Notebook & SQL Reconciliation (`notebooks/customer_segmentation_rfm.ipynb`, `sql/analysis_queries.sql`):**
   - Explain Reference Date `2026-01-01`, deterministic `NTILE(5)` scoring, `1,200 / 1,200` Python-vs-SQL parity (`0` mismatches), and `Can't Lose Them = 0` empty-segment handling.
4. **Minute 4 — Excel Validation & 20-Customer Hand-Check (`excel/rfm_analysis.xlsx`):**
   - Show `KPI Summary`, `Segment Summary`, and `Validation` sheet proving **`20 / 20 MATCH`** via live Excel `SUMIFS`, `DATE`, and `INDEX/MATCH` formulas (`0` errors).
5. **Minute 5 — Power BI Model, Business Insights & QA (`powerbi/dashboard.pbix`, `tests/test_rfm.py`):**
   - Show the 5 star-schema relationships, 15 DAX measures, `14 / 14` passing `pytest` cases, and headline insight: `Champions` + `Loyal Customers` (`58.25%` of buyers) drive **`94.22%` (`INR 31.68M`)** of net revenue.

---

## 2. Top 15 Viva Questions & Model Answers

### Q1. What is RFM analysis, and why is it useful in e-commerce?
**Answer:** RFM stands for **Recency** (days since last purchase), **Frequency** (distinct valid orders placed), and **Monetary** (net money spent). Unlike demographic profiling, RFM segments customers using actual observed purchase behaviour so marketing teams can reward loyal VIPs (`Champions`), nurture `New Customers`, and run targeted win-back campaigns for `At Risk` buyers.

### Q2. Why did you fix the Analysis Reference Date at `2026-01-01` instead of using `datetime.today()`?
**Answer:** Using `datetime.today()` changes `Recency` every day, breaking reproducibility and cross-tool reconciliation. Fixing $D_{\text{ref}} = \max(\text{InvoiceDate}) + 1\text{ calendar day}$ (`2026-01-01`) guarantees deterministic results and ensures even customers who bought on `2025-12-31` receive `Recency = 1` day (`>= 1`).

### Q3. Why did you avoid `pandas.qcut(..., q=5)` and use deterministic `NTILE(5)` partitioning instead?
**Answer:** In retail data, `348` single-order buyers (`29.0%`) share `Frequency = 1`. Because one value exceeds `20%` of the population, `pd.qcut(q=5)` crashes with duplicate bin edges unless dropped or distorted. By using exact SQL `NTILE(5)` partitioning with deterministic secondary tie-breakers (`CustomerID`, `Monetary`, `Frequency`), Python and SQL produce **1,200 / 1,200 identical scores** (`0` mismatches).

### Q4. How did you handle refund transactions (`C`-prefixed invoices) in RFM calculations?
**Answer:** Valid refund invoices (`373` rows) are flagged `IsRefund = 1` and retained in `clean_transactions.csv` and `refunds.csv`. When computing `Recency` and `Frequency`, we count **only valid sales (`IsRefund = 0`)** so a purchase followed by a return never artificially inflates Frequency to 2. When computing `Monetary`, we sum **all clean lines (sales + negative refund lines)** so `Monetary` reflects true net spend (`INR 33,629,658.00 = 34,236,061.00 - 606,403.00`).

### Q5. What happens to customers whose net spend after refunds is zero or negative?
**Answer:** `5` customers (`11196`–`11200`) returned 100% of their purchases (`Monetary = 0.00`). Rather than silently dropping them or letting zeros distort active buyer quintiles, we assign them floor scores (`111`) and isolate them in the dedicated **`Refunded / Zero-Spend`** segment.

### Q6. How does your pipeline ensure empty customer segments do not vanish?
**Answer:** We maintain a master **`dim_segment`** lookup containing all `7` segment definitions. In Python (`summarize_segments`), we `left merge` onto `SEGMENT_MASTER` and `.fillna(0.0)`; in SQL (`vw_segment_summary`), we use `LEFT JOIN` with `NVL`/`COALESCE(..., 0)`; in Excel, we wrap `AVERAGEIF` in `IFERROR(..., 0)`; and in Power BI DAX, we use `COALESCE(COUNTROWS(...), 0)`. As a result, **`Can't Lose Them`** renders cleanly with `0` customers and `0.00` revenue.

### Q7. How did you ensure zero silent drops during data cleaning?
**Answer:** `src/data_cleaning.py` quarantines every rejected row (exact duplicates, missing `CustomerID`, malformed IDs, invalid dates, non-positive `UnitPrice`, invalid `Quantity`) into `data/processed/excluded_records.csv` with an explicit `exclusion_reason`, logs every rule count in `data_quality_log.csv`, and asserts `len(clean) + len(excluded) == len(raw)` (`11,685 + 640 == 12,325`).

### Q8. Explain why `dim_customer` and `fact_customer_rfm` use a `1:1 (Both)` relationship in Power BI.
**Answer:** Each valid customer has one row in `dim_customer` and one row in `fact_customer_rfm`. Setting cross-filter direction to **Both** on this `1:1` bridge (while keeping all `1:*` dimension filters Single-direction) introduces zero ambiguity and lets a user slicing by `dim_segment[segment_name]` filter both RFM KPIs AND `fact_transactions` visuals (monthly trend, category sales).

### Q9. What are the key differences between your Oracle SQL and SQLite SQL scripts?
**Answer:** Oracle uses `VARCHAR2`, `NUMBER(p, s)`, `GENERATED ALWAYS AS IDENTITY`, `NVL()`, `TRUNC(CAST(ts AS DATE))`, `TO_DATE(...)`, `FROM DUAL`, and `CREATE OR REPLACE VIEW`. SQLite uses `TEXT`, `INTEGER`/`REAL`, `AUTOINCREMENT`, `COALESCE()`, `DATE(ts)`, `JULIANDAY()`, and `DROP VIEW IF EXISTS ...; CREATE VIEW`. Because no local Oracle database was installed, Oracle scripts are syntax-reviewed while runtime SQL tests execute on SQLite.

### Q10. Why is `LastPurchaseDate` truncated to calendar date before subtracting from `2026-01-01`?
**Answer:** Without date truncation (`.dt.normalize()` in Python, `DATE()` in SQLite, `TRUNC()` in Oracle), a purchase at `2025-12-31 19:00:00` minus `2026-01-01 00:00:00` yields `.days == 0` in Python while SQL date arithmetic yields `1` day. Truncating timestamps to date guarantees `Recency >= 1` and exact Python-SQL-Excel equality.

### Q11. What did your 20-customer manual verification test prove?
**Answer:** We independently recomputed `LastPurchaseDate`, `Recency`, `Frequency`, `Monetary`, R/F/M scores, and `Segment` from raw clean transaction lines for 20 sample customers covering all 6 active segments, partial refunds, single-order ties (`10778`, `10786`), tied `355` scores, and full refunds (`11196`–`11198`). All **20 / 20 matched** in both Python (`tests/test_rfm.py`) and live Excel formulas (`Validation` sheet).

### Q12. What is your biggest business insight from the RFM results?
**Answer:** **Revenue is heavily concentrated:** `Champions` (`315`, `26.25%`) and `Loyal Customers` (`384`, `32.00%`) represent `58.25%` of buyers yet drive **`94.22%` (`INR 31.68M`)** of total net revenue. Meanwhile, `380` `At Risk & Hibernating` customers (`31.67%`) average `209.13` days since their last purchase and require targeted win-back outreach.

### Q13. How should marketing treat `New Customers` (`71` buyers) vs. `Champions` (`315` buyers)?
**Answer:** `Champions` should receive VIP early access and referral rewards without eroding margins via heavy discounts. `New Customers` (`Frequency = 1`, `avg_recency = 14.70` days) should receive an automated 14-day onboarding sequence with a second-order incentive to convert them into repeat buyers (since repeat buyers generate `96.91%` of revenue).

### Q14. Why was Streamlit (`P11`) excluded from this project?
**Answer:** Master Prompt Section 3 specifies that Streamlit is optional and should only be included if required. Official HCL Project No. 2 specifies Python, Oracle SQL, Microsoft Excel, and Power BI (`.pbix`), so P11 was formally documented as excluded (`docs/p11_scope_decision.md`) to keep focus on mandated BI tools.

### Q15. What would you add if extending this project in the future?
**Answer:** (1) Compare rule-based RFM quintiles against unsupervised **K-Means clustering**; (2) add **Customer Lifetime Value (CLV)** / BG-NBD churn probability; and (3) deploy the Oracle DDL directly onto **Oracle Autonomous Database** with automated incremental ETL.

---

## 3. Practice Self-Test Quiz (10 Rapid-Fire Questions)

Test yourself before your viva (cover Section 2 answers while practicing!):
1. What is the exact formula for `Recency`, `Frequency`, and `Monetary` in this project?
2. How many raw rows entered the pipeline, how many were quarantined, and how many remained clean?
3. Why does `Can't Lose Them` appear with `0` rows instead of disappearing from `segment_summary.csv`?
4. Which sort keys break ties on `F_Score` when `Frequency = 1`?
5. Why does `fact_transactions` use a `CHECK` constraint linking `is_refund`, `quantity`, and `line_total`?
6. Which month recorded peak net revenue in 2025, and which SQL window function computed MoM growth?
7. Name two customers from your 20-customer audit who had partial refunds and explain how their `Monetary` changed.
8. Why did you wrap Excel `AVERAGEIF` inside `IFERROR(..., 0)` on the `Segment Summary` sheet?
9. What does `COALESCE(COUNTROWS(fact_customer_rfm), 0)` prevent in Power BI visuals?
10. What percentage of total net revenue comes from repeat buyers (`F >= 2`) versus single-order buyers (`F = 1`)?
