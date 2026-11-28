# Customer Segmentation Using RFM Analysis

**HCL Tech B.Tech 2nd-Year Data Analytics Project — Project No. 2**  
**Domain:** Retail and E-Commerce  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  

---

## 1. Problem Statement

Online retail businesses frequently treat all customers uniformly through generic marketing campaigns, leading to wasted promotional spend on inactive buyers and missed retention opportunities among high-value shoppers. Raw transaction logs often suffer from missing customer identifiers, duplicate rows, inconsistent text formatting, and unadjusted refund entries that distort revenue and customer purchase behaviour. This project builds an end-to-end Recency, Frequency, and Monetary (RFM) customer segmentation pipeline across Python, Oracle SQL, Microsoft Excel, and Microsoft Power BI to classify every valid customer into actionable segments and support targeted, revenue-focused business decisions.

---

## 2. Verified Key Results & Findings

- **Data Quality & Row Accounting:** `12,325` raw rows audited with zero silent drops → `11,685` clean rows (`11,312` valid sales + `373` retained `C`-refund lines) + `640` quarantined rows (`180` exact duplicates, `300` missing `CustomerID`, `35` invalid `CustomerID`, `40` invalid/out-of-window dates, `55` non-positive `UnitPrice`, `30` invalid `Quantity`).
- **Executive KPIs (`Reference Date: 2026-01-01`):**
  - **Total Customers:** `1,200` (`1,195` positive-spend + `5` in `Refunded / Zero-Spend`)
  - **Gross Sales:** `INR 34,236,061.00` | **Refund Deductions:** `INR 606,403.00` (`1.77%`) | **Net Revenue:** `INR 33,629,658.00`
  - **Valid Purchase Orders:** `4,606` | **Avg Recency:** `100.84` days | **Avg Frequency:** `3.84` orders | **Avg Monetary:** `INR 28,024.72`
- **Segment Size & Net Revenue Breakdown:**

| Segment | Customers | Customer % | Net Revenue (INR) | Revenue % | Avg Recency | Avg Frequency |
|---|---:|---:|---:|---:|---:|---:|
| **Champions** | 315 | 26.25% | 20,422,173.00 | 60.73% | 13.39 d | 7.59 |
| **Can't Lose Them** *(Empty Tier)* | 0 | 0.00% | 0.00 | 0.00% | 0.00 d | 0.00 |
| **Loyal Customers** | 384 | 32.00% | 11,261,139.00 | 33.49% | 88.55 d | 4.02 |
| **Potential Loyalists** | 45 | 3.75% | 276,391.00 | 0.82% | 29.04 d | 2.31 |
| **New Customers** (`F = 1`) | 71 | 5.92% | 78,995.00 | 0.23% | 14.70 d | 1.00 |
| **At Risk & Hibernating** | 380 | 31.67% | 1,590,960.00 | 4.73% | 209.13 d | 1.29 |
| **Refunded / Zero-Spend** | 5 | 0.42% | 0.00 | 0.00% | 193.20 d | 1.00 |
| **Total / Overall** | **1,200** | **100.00%** | **33,629,658.00** | **100.00%** | **100.84 d** | **3.84** |

- **Pareto & Retention Insights:**
  - `Champions` + `Loyal Customers` represent `58.25%` of customers (`699`) and generate **`94.22%` (`INR 31.68M`)** of net revenue.
  - `348` single-order buyers (`29.00%`) contribute `INR 1,037,577.00` (`3.09%`), while `852` repeat buyers (`71.00%`) generate `INR 32,592,081.00` (`96.91%`).
  - Peak month: **December 2025** (`INR 4,845,742.00`, `+26.62%` MoM); Top Country: **India**; Top Category: **Electronics** (`2.01%` refund rate).
- **Cross-Tool Verification & QA:**
  - **14 / 14** automated tests passed (`tests/test_rfm.py`).
  - **1,200 / 1,200** customer match (`0` mismatches) between Python and SQLite `NTILE(5)` queries.
  - **20 / 20** manual RFM customer verifications matched (`data/outputs/manual_20_customer_verification.csv` and `excel/rfm_analysis.xlsx`).

---

## 3. Repository Structure

```text
HCL_customer-segmentation-rfm/
├── .gitignore
├── Customer Segmentation using RFM_Rehan Ali_2500320100907.pdf  # Final Submission Report PDF
├── README.md
├── requirements.txt
│
├── data/
│   ├── raw/                        # Seeded raw CSV (12,325 rows) & manifest JSON
│   ├── processed/                  # clean_transactions.csv, refunds.csv, excluded_records.csv
│   └── outputs/                    # rfm_customers.csv, segment_summary.csv, sql_*.csv, logs
│
├── docs/
│   ├── images/star_schema_er.png   # Star Schema ER diagram
│   ├── project_scope.md            # P1 problem statement, objectives, KPIs
│   ├── project_synopsis.md         # P2 one-page synopsis & 6-week plan
│   ├── SRS.md                      # P3 Software Requirements Specification
│   ├── dataset_design.md           # P4 synthetic dataset specification
│   ├── data_dictionary.md          # P5 data dictionary
│   ├── data_quality_report.md      # P6 row-accounting & cleaning report
│   ├── star_schema.md              # P7 star schema & Oracle/SQLite comparison
│   ├── methodology.md              # P7 shared RFM NTILE(5) & tie-breaking spec
│   ├── sql_guide.md                # P8 SQL execution & platform notes
│   ├── p11_scope_decision.md       # P11 Streamlit exclusion rationale
│   ├── excel_guide.md              # P14 Excel Power Query & Pivot guide
│   ├── test_report.md              # P15 QA results & 20-customer audit
│   ├── final_report.md             # P17 markdown source for final project report
│   ├── viva_qa.md                  # P18 demo walkthrough & viva Q&As
│   ├── troubleshooting_log.md      # P19 reproducibility audit & bug-fix log
│   ├── submission_checklist.md     # P20 strict evaluator acceptance checklist
│   └── project_tracker.md          # P1–P20 progress & commit log
│
├── excel/
│   └── rfm_analysis.xlsx           # 8-sheet workbook with live formulas & 20-customer check
│
├── notebooks/
│   ├── customer_segmentation_rfm.ipynb  # Executed 19-section Jupyter Notebook
│   └── customer_segmentation_rfm.pdf    # PDF export of executed Python Notebook
│
├── powerbi/
│   ├── dashboard.pbix              # Verified star-schema model, 15 DAX measures, 4 pages (42 visuals)
│   ├── dax_measures.dax            # 15 documented DAX measures
│   ├── rfm_theme.json              # Custom executive colour theme
│   ├── data/                       # 6 clean star-schema CSVs
│   └── documentation/              # powerbi_model_guide.md & powerbi_report_guide.md
│
├── presentation/
│   └── project_presentation.pptx   # P17 14-slide evaluation presentation
│
├── reports/
│   ├── charts/                     # 5 analytical PNG charts (monthly, country, category, RFM)
│   ├── SRS.pdf                     # P17 Software Requirements Specification PDF
│   ├── final_report.pdf            # P17 Final Project Report PDF
│   ├── presentation.pdf            # P17 Exported PowerPoint presentation PDF
│   ├── code_documentation.pdf      # P18 Code documentation & execution guide PDF
│   ├── kpis.json                   # Verified KPI metrics & Python-SQL reconciliation
│   └── test_results.csv            # 14 QA test-case results
│
├── sql/
│   ├── schema.sql                  # Oracle SQL Star Schema DDL
│   ├── data_quality.sql            # Oracle SQL audit queries
│   ├── analysis_queries.sql        # Oracle SQL NTILE(5), LAG(), CASE & views
│   ├── schema_sqlite.sql           # Executable SQLite validation DDL
│   ├── data_quality_sqlite.sql     # Executable SQLite audit queries
│   └── analysis_queries_sqlite.sql # Executable SQLite NTILE(5) & summary views
│
├── src/
│   ├── generate_dataset.py         # Seeded raw dataset generator (SEED = 42)
│   ├── data_cleaning.py            # Cleaning & zero-silent-drop audit pipeline
│   ├── draw_er_diagram.py          # Generates docs/images/star_schema_er.png
│   ├── sql_runner.py               # Builds SQLite DB, executes queries & exports CSVs
│   ├── rfm_calculation.py          # Recency, Frequency, Monetary & NTILE(5) scoring
│   ├── segmentation.py             # Mutually exclusive 7-segment classifier & summary
│   ├── eda_and_kpis.py             # KPIs, Python-SQL reconciliation & 5 PNG charts
│   ├── export_powerbi_data.py      # Exports star-schema CSVs to powerbi/data/
│   └── build_excel_workbook.py     # Builds 8-sheet excel/rfm_analysis.xlsx
│
└── tests/
    └── test_rfm.py                 # 14-case pytest & standalone QA verification suite
```

---

## 4. How to Run in 5 Steps

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Generate seeded raw data and run the cleaning pipeline:**
   ```bash
   python src/generate_dataset.py && python src/data_cleaning.py
   ```
3. **Execute the SQLite Star Schema loader & analytical SQL queries:**
   ```bash
   python src/sql_runner.py
   ```
4. **Run Python RFM scoring, segmentation, KPI generation & chart export:**
   ```bash
   python src/eda_and_kpis.py && python src/export_powerbi_data.py
   ```
5. **Run the full 14-case automated QA & reconciliation test suite:**
   ```bash
   pytest -v tests/test_rfm.py
   ```

---

## 5. Data Source, Assumptions & Methodology Highlights

- **Data Source:** Deterministic seeded synthetic online retail transactions (`src/generate_dataset.py`, `SEED = 42`, released under MIT/CC0) modeled on 12 months (`2025-01-01` to `2025-12-31`) of retail orders across 5 countries (`India`, `United Kingdom`, `United Arab Emirates`, `Singapore`, `Germany`) and 5 product categories in **INR**.
- **Key Assumptions:**
  - `Analysis Reference Date` is fixed at **`2026-01-01`** ($\max(\text{InvoiceDate}) + 1\text{ day}$) so `Recency >= 1` for all buyers.
  - Legitimate `C`-prefixed refund lines (`373` rows) are retained (`IsRefund = 1`) to net `Monetary` spend without inflating `Frequency`.
  - Customers with net `Monetary <= 0` (`5` accounts) are assigned to `Refunded / Zero-Spend` (`111`) before quintile ranking active buyers (`Monetary > 0`).
  - Deterministic `NTILE(5)` sort tie-breakers guarantee identical `R_Score`, `F_Score`, `M_Score`, and `Segment` outputs across Python and SQL (`0 / 1200` mismatches).
  - Oracle SQL scripts (`sql/schema.sql`, `sql/data_quality.sql`, `sql/analysis_queries.sql`) are syntax-reviewed; runtime SQL tests execute on the SQLite mirror (`src/sql_runner.py`) because no local Oracle server is installed.

---

## 6. AI Usage Disclosure

AI assistance (Google Antigravity) was used to scaffold modular Python pipelines, draft Oracle/SQLite SQL queries, generate Excel workbook automation, author structured project documentation, and design QA validation tests. All generated datasets, formula evaluations, SQL executions, Power BI model checks, and 20-customer manual reconciliations were verified directly against repository outputs.

---

## 7. Dashboard, Notebook & Presentation Links

- **Power BI Dashboard:** [powerbi/dashboard.pbix](powerbi/dashboard.pbix) (verified star schema, Date Table, 15 DAX measures, custom [rfm_theme.json](powerbi/rfm_theme.json), and 4 report pages / 42 visuals including `Customer Drill-Through`; build spec in [powerbi_report_guide.md](powerbi/documentation/powerbi_report_guide.md))
- **Jupyter Notebook & PDF:** [customer_segmentation_rfm.ipynb](notebooks/customer_segmentation_rfm.ipynb) | [customer_segmentation_rfm.pdf](notebooks/customer_segmentation_rfm.pdf)
- **Excel Workbook:** [excel/rfm_analysis.xlsx](excel/rfm_analysis.xlsx)
- **Final Submission PDF (Named Copy):** [Customer Segmentation using RFM_Rehan Ali_2500320100907.pdf](Customer%20Segmentation%20using%20RFM_Rehan%20Ali_2500320100907.pdf)
- **Presentation & PDF Reports:** [project_presentation.pptx](presentation/project_presentation.pptx) | [presentation.pdf](reports/presentation.pdf) | [final_report.pdf](reports/final_report.pdf) | [SRS.pdf](reports/SRS.pdf) | [code_documentation.pdf](reports/code_documentation.pdf)
- **Demo Video:** Waived per project sponsor instruction (`demo video` not required).
