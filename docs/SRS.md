# Software Requirements Specification (SRS)
## Customer Segmentation Using RFM Analysis

**Project No.:** 2  
**Program:** HCL Tech B.Tech 2nd-Year Data Analytics Project  
**Submitted By:** Rehan Ali (`2500320100907`)  
**Version:** 1.0  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  

---

## 1. Introduction

This Software Requirements Specification (SRS) defines the functional, non-functional, data, database, analytical, visualization, and quality assurance requirements for the **Customer Segmentation Using RFM Analysis** system. The project applies Python, Oracle SQL (with an executable SQLite validation mirror), Microsoft Excel, and Microsoft Power BI to transform raw online retail transaction logs into validated customer segments and actionable business insights.

---

## 2. Purpose

The purpose of this system is to provide a reproducible, cross-verified analytics solution that:
- Cleans and audits raw retail transaction records without silently discarding anomalies.
- Computes Recency ($R$), Frequency ($F$), and Monetary ($M$) metrics per customer using transparent business rules.
- Scores and classifies every valid customer into actionable marketing segments.
- Reconciles metrics identically across Python, SQL, Excel, and Power BI while fulfilling all official HCL Project No. 2 acceptance criteria.

---

## 3. Scope

### 3.1 In-Scope
- Deterministic seeded synthetic online retail dataset generation (`data/raw/`) with realistic sales, refunds, and controlled data-quality defects.
- Python-based data cleaning, quality logging, RFM metric calculation, 1–5 quintile scoring, customer segmentation, EDA visualizations, and automated testing.
- Reproducible Jupyter Notebook (`notebooks/customer_segmentation_rfm.ipynb`).
- Star-schema data model with Oracle SQL DDL, quality checks, `NTILE(5)` RFM scoring, `LAG()` analytical queries, and views (`sql/`), paired with SQLite execution scripts.
- Multi-sheet Microsoft Excel analysis workbook (`excel/rfm_analysis.xlsx`) including a 20-customer manual verification worksheet.
- Interactive Microsoft Power BI dashboard (`powerbi/dashboard.pbix`) showing segment size, segment revenue, slicers, and customer drill-through.
- Complete documentation (`docs/`, `reports/`, `presentation/`, `README.md`) hosted on GitHub.

### 3.2 Out-of-Scope
- Real-time API or streaming ingestion from live point-of-sale systems.
- Predictive machine-learning churn modeling beyond deterministic RFM rules.
- Streamlit web dashboard (excluded per official project guidelines) and demo video recording (waived by project sponsor).

---

## 4. Problem Statement

Online retail businesses frequently treat all customers uniformly through generic marketing campaigns, leading to wasted promotional spend on inactive buyers and missed retention opportunities among high-value shoppers. Raw transaction logs often suffer from missing customer identifiers, duplicate rows, inconsistent text formatting, and unadjusted refund entries that distort revenue and customer purchase behaviour. This project builds an end-to-end Recency, Frequency, and Monetary (RFM) customer segmentation pipeline across Python, Oracle SQL, Microsoft Excel, and Microsoft Power BI to classify every valid customer into actionable segments and support targeted, revenue-focused business decisions.

---

## 5. Stakeholders, Users, Assumptions & Constraints

### 5.1 Stakeholders & Target Users
| Stakeholder / User | Role & Interest |
|---|---|
| **Marketing & CRM Team** | Uses customer segments (`Champions`, `At Risk`, etc.) to design targeted retention, upsell, and win-back campaigns. |
| **Retail Business Manager** | Reviews segment revenue share, KPIs, and refund impacts via the Power BI dashboard and Excel summary. |
| **Data Analyst / Developer** | Maintains Python cleaning/RFM scripts, Oracle SQL views, Excel validation, and automated QA tests. |
| **Project Evaluators (HCL / ABES Faculty)** | Evaluates code quality, reproducibility, SQL accuracy, dashboard UX, 20-customer hand verification, and GitHub commit history. |

### 5.2 Assumptions
1. All dates and monetary amounts in the generated dataset represent a single retail currency (`INR`) and consistent timezone.
2. Customers with missing `CustomerID` cannot be assigned to an individual RFM profile and must be documented and isolated rather than silently deleted.
3. Cancelled/refund transactions (`InvoiceNo` starting with `C` or negative quantity) represent valid reversals against customer monetary spend and must not count as positive purchase frequency.

### 5.3 Constraints
1. **Local Database Constraint:** No local Oracle Database server (`sqlplus`/XE) is installed in the development environment; therefore, Oracle SQL scripts are syntax-reviewed while full query execution and reconciliation run against a SQLite mirror.
2. **Power BI Implementation:** Compiled and verified in Microsoft Power BI Desktop (`powerbi/dashboard.pbix`) containing 6 star-schema tables, Date Table, 5 active relationships, 15 DAX measures, custom theme (`powerbi/rfm_theme.json`), and 4 report pages (`42` visuals including `Customer Drill-Through`).
3. **Academic Clarity:** All code and documentation must remain readable and defensible by a 2nd-year B.Tech student while meeting industry-grade QA standards.

---

## 6. Functional Requirements

| ID | Requirement Description | Priority |
|---|---|---|
| **FR1** | The dataset generator shall produce seeded, reproducible raw retail CSV data containing valid purchases, single-order customers, refunds/cancellations, missing `CustomerID`s, duplicate rows, invalid dates, invalid prices, and inconsistent text casing/whitespace. | High |
| **FR2** | The cleaning module (`src/data_cleaning.py`) shall clean and standardize transaction data into `data/processed/` without silently dropping rows, recording every rule and affected row count in `data/outputs/data_quality_log.csv`. | High |
| **FR3** | The cleaning module shall segregate refunds and unattributable/invalid records into explicit audit outputs so total raw rows equal clean purchase rows plus segregated/excluded audit rows. | High |
| **FR4** | The RFM module (`src/rfm_calculation.py`) shall compute `Recency`, `Frequency`, and `Monetary` per valid `CustomerID` relative to an explicitly defined `Analysis Reference Date` ($D_{\text{ref}} = \max(\text{InvoiceDate}) + 1\text{ day}$). | High |
| **FR5** | The RFM module shall assign deterministic 1–5 `R_Score`, `F_Score`, and `M_Score` values (`5 = best`), explicitly resolving tied metric values (including large ties at `Frequency = 1`). | High |
| **FR6** | The segmentation module (`src/segmentation.py`) shall classify 100% of active customers into at least four mutually exclusive, business-meaningful segments and preserve empty segments (`count = 0`, `revenue = 0.00`) via a segment dimension table. | High |
| **FR7** | The SQL layer (`sql/`) shall provide Oracle SQL DDL (`schema.sql`), data-quality audit queries (`data_quality.sql`), and analytical queries (`analysis_queries.sql` using `JOIN`, `GROUP BY`, `CASE`, `NTILE(5)`, and `LAG`), alongside an automated SQLite runner (`src/sql_runner.py`). | High |
| **FR8** | The Jupyter Notebook (`notebooks/customer_segmentation_rfm.ipynb`) shall execute the full pipeline from loading to recommendations across all 19 structured sections. | High |
| **FR9** | The Excel workbook (`excel/rfm_analysis.xlsx`) shall contain Raw sample, Cleaned sample, Data Quality, RFM Analysis formulas, Customer Segments, Segment Summary, KPI Summary, and a 20-customer manual verification sheet. | High |
| **FR10** | The Power BI model and report (`powerbi/`) shall expose KPIs (`Total Customers`, `Total Revenue`, `Avg Recency`, `Avg Frequency`, `Avg Monetary`), segment size & revenue visuals, slicers, and a customer drill-through page. | High |
| **FR11** | The automated QA suite (`tests/test_rfm.py`) shall execute unit, edge-case, reconciliation, and 20-customer verification checks and output `reports/test_results.csv`. | High |
| **FR12** | Each project stage (P1–P20) shall be committed individually with descriptive messages and verified pushed on GitHub. | Medium |

---

## 7. Non-Functional Requirements

| ID | Requirement Description | How Measured / Verified |
|---|---|---|
| **NFR1** | **Reproducibility:** Running the pipeline scripts with the fixed random seed must produce byte-consistent counts, RFM metrics, and KPIs across runs. | Re-run full pipeline in P19 and compare `reports/kpis.json` hashes/values. |
| **NFR2** | **Cross-Tool Accuracy:** Customer count, segment sizes, and net revenue must match identically across Python, SQLite SQL, Excel formulas, and Power BI DAX. | Automated assertions in `tests/test_rfm.py` verifying `0.00` discrepancy (`<= 0.01` rounding tolerance). |
| **NFR3** | **Traceability & Zero Silent Drops:** Every input record must be accounted for in clean, refund, or documented exclusion logs. | Row-conservation assertion: `raw_rows == clean_purchase_rows + clean_refund_rows + excluded_rows`. |
| **NFR4** | **Usability & Visual Restraint:** Dashboard, notebook, Excel sheets, and PDFs must follow a restrained colour palette, readable labels, and clean typography. | Design inspection checklist in P13, P14, and P20. |
| **NFR5** | **Performance:** End-to-end Python cleaning, RFM scoring, SQL loading, and test suite execution shall complete within 60 seconds on a standard student laptop. | Measured execution time during P15 and P19 validation runs. |
| **NFR6** | **Maintainability:** Code shall be modular (`src/`), commented for non-obvious rules, and documented in `reports/code_documentation.pdf`. | Code review and documentation completeness audit in P18 & P20. |

---

## 8. Hardware & Software Requirements

### 8.1 Hardware Requirements
- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher (64-bit)
- **RAM:** Minimum 8 GB recommended (for running Python, Excel, and Power BI Desktop simultaneously)
- **Storage:** At least 2 GB free disk space for dataset outputs, Excel workbooks, Power BI files, and PDFs

### 8.2 Software Requirements
- **Operating System:** Windows 10 / Windows 11 (64-bit)
- **Python:** Python 3.10+ (environment running Python 3.14.7) with `pandas`, `numpy`, `matplotlib`, `seaborn`, `xlsxwriter`, `openpyxl`, `pytest`, `nbformat`, `ipykernel`, `nbconvert`, `python-pptx`, `fpdf2`
- **Database:** Oracle SQL (target scripts) and SQLite 3 (`sqlite3` built into Python for local execution)
- **Spreadsheet & BI:** Microsoft Excel (Office 16 installed), Microsoft Power BI Desktop (installed & verified), Microsoft PowerPoint (installed)
- **Version Control:** Git 2.x+ and GitHub repository hosting

---

## 9. Dataset Description & Data Requirements

- **Source Type:** Seeded synthetic online retail transaction log generated via `src/generate_dataset.py` (fixed random seed).
- **Required Entities/Attributes:** `InvoiceNo`, `StockCode`, `Description`, `Category`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
- **Mandatory Injected Test Conditions:**
  - Missing `CustomerID` values and invalid/corrupted dates
  - Exact duplicate transaction lines
  - Negative or zero `UnitPrice` entries
  - Inconsistent whitespace and letter casing in `Description` and `Country`
  - Refund/cancellation transactions (`InvoiceNo` prefixed with `C` and negative `Quantity`)
  - Single-order customers (`Frequency = 1`), net-zero/negative refund-only customers, and tied RFM metrics
- **Data Governance:** Raw data resides untouched in `data/raw/`; cleaned outputs reside in `data/processed/`; analytical CSVs reside in `data/outputs/`.

---

## 10. RFM Methodology

1. **Reference Date ($D_{\text{ref}}$):** Defined as $\max(\text{InvoiceDate}) + 1\text{ day}$ over cleaned valid purchases so all active customers have `Recency >= 1`.
2. **Customer Metric Aggregation:**
   - **Recency ($R$):** Number of calendar days between $D_{\text{ref}}$ and the customer's most recent valid purchase date.
   - **Frequency ($F$):** Count of distinct non-cancelled purchase `InvoiceNo` values for the customer.
   - **Monetary ($M$):** Net customer spend = $\sum(\text{Valid Purchase LineTotal}) + \sum(\text{Refund LineTotal})$ (where refund `LineTotal < 0`). Customers with net $M \le 0$ after refunds are flagged in a documented audit/exception segment or tracked transparently without distorting positive-spend quintiles.
3. **Scoring (1–5):**
   - **R_Score:** Lower Recency receives a higher score (`5 = most recent`, `1 = least recent`).
   - **F_Score:** Higher Frequency receives a higher score (`5 = most frequent`, `1 = single/fewest orders`).
   - **M_Score:** Higher Monetary receives a higher score (`5 = highest net spend`, `1 = lowest spend`).
   - **Deterministic Tie Breaking:** Using rank-based quintile assignment (documented identically in `docs/methodology.md`, Python, and Oracle/SQLite `NTILE(5)` with stable secondary ordering) so tied customers never cause `qcut` bin-edge crashes or SQL/Python mismatches.
4. **Customer Segmentation:** At least four (target: 6) mutually exclusive segments mapped deterministically from `(R_Score, F_Score, M_Score)`, backed by a `dim_segment` master lookup table so even zero-count segments appear cleanly in summaries and visuals.

---

## 11. System Architecture

The system follows a four-layer local analytics pipeline:
1. **Ingestion & Raw Layer (`data/raw/`):** Synthetic generator writes raw dirty CSV data.
2. **Processing & Analytical Layer (`src/`, `notebooks/`):** Python cleans data, logs quality fixes, computes RFM metrics/scores/segments, generates charts, and runs automated QA tests.
3. **Relational Star-Schema Layer (`sql/`, SQLite & Oracle SQL):** Persists cleaned dimensions/facts and executes analytical & validation SQL queries.
4. **Presentation & Reporting Layer (`excel/`, `powerbi/`, `reports/`, `presentation/`):** Surfaces KPIs and insights in Excel, Power BI, PDFs, and slides.

---

## 12. Database Design

A **Retail Star Schema** tailored for transaction and RFM analytics:
- **Fact Tables:**
  - `fact_transactions`: Transaction line grain (`transaction_id`, `invoice_no`, `customer_key`, `product_key`, `date_key`, `quantity`, `unit_price`, `line_total`, `is_refund`)
  - `fact_customer_rfm`: Customer analytical grain (`customer_id`, `last_purchase_date`, `recency_days`, `frequency_orders`, `monetary_net`, `r_score`, `f_score`, `m_score`, `rfm_code`, `segment_id`)
- **Dimension Tables:**
  - `dim_customer` (`customer_key`, `customer_id`, `country`, `first_purchase_date`)
  - `dim_product` (`product_key`, `stock_code`, `description`, `category`)
  - `dim_date` (`date_key`, `full_date`, `year`, `quarter`, `month_num`, `month_name`, `day_of_week`)
  - `dim_segment` (`segment_id`, `segment_name`, `segment_description`, `action_strategy`, `sort_order`)

---

## 13. Data Flow

```text
[src/generate_dataset.py]
         │
         ▼
  data/raw/*.csv  ──► [src/data_cleaning.py] ──► data/outputs/data_quality_log.csv
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
   data/processed/clean_*.csv      data/processed/refunds_and_excluded.csv
              │
    ┌─────────┴──────────────────┐
    ▼                            ▼
[src/sql_runner.py]     [src/rfm_calculation.py + segmentation.py]
 (SQLite / Oracle SQL)           │
    │                            ├──► data/outputs/rfm_customers.csv
    │                            ├──► data/outputs/segment_summary.csv
    └──────────► Cross-Tool ◄────┴──► reports/kpis.json + charts
                Reconciliation
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
  Excel (.xlsx)  Power BI (.pbix)  QA Suite (tests/test_rfm.py)
```

---

## 14. Dashboard Requirements

The Power BI dashboard (`powerbi/dashboard.pbix`) must include:
- **KPI Cards:** Total Customers, Total Net Revenue, Average Recency (Days), Average Frequency (Orders), Average Monetary Value.
- **Core Visuals:** Customer Count by Segment (Segment Size), Net Revenue Contribution by Segment (Segment Revenue), R vs. F vs. M comparison across segments, Monthly Revenue & Order Trend, Refund Impact visual.
- **Interactivity:** Slicers for Segment, Country, Product Category, and Date Range, plus a Customer-Level Drill-Through view showing individual customer RFM scores and transactions.
- **UI/UX Standard:** Restrained cohesive palette, readable labels, aligned grid spacing, zero cluttered 3D effects or excessive gradients.

---

## 15. Validation, Testing & Acceptance Criteria

### 15.1 Required Test Coverage (`tests/test_rfm.py`)
- Missing values, duplicate records, invalid dates, invalid/negative prices, and bad `CustomerID` formats
- Single-order customers (`Frequency = 1`)
- Refund/cancellation transactions (`C`-prefixed invoices & negative amounts)
- Tied RFM scores and deterministic scoring consistency
- Empty customer segments preserved in segment output/model (`0` count, `0.00` revenue)
- 100% customer segment assignment completeness (no unassigned or multi-assigned active customers)
- Segment revenue sum equals total net revenue
- Python vs. SQL reconciliation
- **20-Customer Manual Verification:** Hand-calculated `Last Purchase Date`, `Recency`, `Frequency`, `Monetary`, `R/F/M` scores, and `Final Segment` matching programmatic output for 20 out of 20 sampled customers.

### 15.2 Official Acceptance Criteria & Deliverables Mapping (Project No. 2)
1. Every valid customer assigned to exactly one of at least **4 segments** (`6` populated + `1` preserved empty tier).
2. Hand-check of **20 sample customers** matches automated outputs 100% (`20 / 20 MATCH`).
3. Segment size and revenue clearly displayed in the Power BI dashboard and Excel workbook.
4. All official columns (`Core Focus`, `Data Source & Verification`, `Key Test Cases`, `Acceptance Criteria`, `Industry-Grade Deliverables`) satisfied across Python (`.ipynb`, `src/`), SQL (`sql/`), Power BI (`.pbix`), Excel (`.xlsx`), QA report, README, SRS, PPTX, and GitHub (with the optional demo video explicitly waived by project sponsor).

---

## 16. Limitations

1. **Synthetic Dataset Scope:** Insights reflect seeded synthetic patterns designed for realistic retail modelling rather than proprietary live company transactions.
2. **Local Oracle Environment:** Oracle SQL scripts are syntax-checked and functionally mirrored in SQLite because no local Oracle database server is installed.
3. **Static Snapshot:** RFM calculations rely on a fixed batch `Analysis Reference Date` rather than real-time streaming updates.

---

## 17. Expected Outcomes

- A clean, verified, reproducible analytics repository demonstrating end-to-end B.Tech 2nd-year mastery of Python, SQL, Excel, Power BI, QA testing, and Git.
- Clear identification of high-value `Champions`, churn-vulnerable `At Risk` customers, single-order conversion pools, and refund-heavy segments backed by reconciled numbers.

---

## 18. Future Enhancements

1. Integrate automated K-Means clustering alongside rule-based RFM quintiles to compare statistical vs. heuristic segment boundaries.
2. Add Customer Lifetime Value (CLV) forecasting and probabilistic churn modeling (BG/NBD).
3. Connect the SQL layer to a live Oracle Autonomous Database or scheduled ETL pipeline.

---

## 19. References

1. Hughes, A. M. (1994). *Strategic Database Marketing*. Probus Publishing (Foundational RFM framework).
2. Chen, D., Sain, S. L., & Guo, K. (2012). *Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining*. Journal of Database Marketing & Customer Strategy Management.
3. Official HCL Tech / ABES 2nd-Year B.Tech Data Analyst Project List — Project No. 2 (*Customer Segmentation using RFM*).
4. Pandas, NumPy, SQLite, Oracle SQL `NTILE`, Microsoft Excel, and Power BI DAX official documentation.

---

## 20. GitHub Repository URL

- **Official Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm
