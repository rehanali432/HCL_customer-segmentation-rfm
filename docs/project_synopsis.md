# One-Page Project Synopsis: Customer Segmentation Using RFM

**Project No.:** 2 (HCL Tech B.Tech 2nd-Year Data Analytics Project)  
**Domain:** Retail and E-Commerce  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  

---

## 1. Problem

Online retail stores often send the same promotional offers to every customer, which wastes marketing budget on inactive buyers and fails to retain high-spending repeat shoppers. Raw transaction logs also contain missing customer IDs, duplicate records, formatting errors, and unadjusted product refunds that distort sales totals and customer value. To solve this, we need an automated, validated RFM (Recency, Frequency, Monetary) analytics workflow that cleans raw retail orders, scores every valid customer, and places them into clear business segments.

---

## 2. Objectives

1. **Clean & Audit Raw Data:** Clean a seeded synthetic online retail dataset and record every data-quality fix in `data_quality_log.csv` with 100% row accounting (no silent drops).
2. **Calculate & Score RFM:** Compute Recency (days since last purchase), Frequency (distinct valid orders), and Monetary (net spend after refunds) for every customer, assign 1–5 scores, and handle one-order buyers, refunds, score ties, and empty segments.
3. **Cross-Verify Across Tools:** Reconcile totals identically across Python, SQL, Excel, and Power BI, and manually verify RFM metrics for 20 sample customers with a 100% match.
4. **Deliver Insights & Documentation:** Build an interactive Power BI dashboard, Excel workbook, Oracle SQL scripts, Jupyter Notebook, SRS, final report, presentation, and QA test suite.

---

## 3. Scope (In-Scope / Out-of-Scope)

### In-Scope
- Seeded synthetic online retail transaction dataset with realistic sales, refunds, and injected data-quality anomalies.
- Python data cleaning, EDA, RFM scoring, and customer segmentation into at least four distinct segments.
- Star schema database design with Oracle SQL scripts (DDL, quality checks, `NTILE`, `LAG`, segment views) and SQLite runtime validation.
- Multi-sheet Microsoft Excel workbook with formulas, pivots, and 20-customer manual RFM verification.
- Interactive Microsoft Power BI dashboard (`.pbix`) showing segment size, segment revenue, slicers, and customer drill-through.
- Automated QA test suite, SRS, final report, presentation deck (`.pptx`/`.pdf`), code documentation PDF, and GitHub version control.

### Out-of-Scope
- Real-time streaming ingestion or live payment gateway integration.
- Predictive machine-learning churn forecasting beyond RFM segmentation (noted under future scope).
- Streamlit web dashboard (excluded per official project guidelines) and demo video recording (waived by project sponsor).

---

## 4. Data Source

A deterministic, Python-generated **seeded synthetic online retail dataset** (`data/raw/`) modeled after real e-commerce transaction logs. It includes order invoices, customer IDs, product SKUs and categories, quantities, unit prices, order timestamps, and customer countries/regions, alongside controlled anomalies (duplicates, missing customer IDs, invalid dates, negative prices, text whitespace, refunds, one-order shoppers, and tied scores) for rigorous testing.

---

## 5. Tools & Technologies

| Tool / Technology | Role in Project |
|---|---|
| **Python (Pandas, NumPy, Matplotlib, Seaborn)** | Synthetic dataset generation, data cleaning, EDA, RFM calculation, segmentation, automated testing |
| **Jupyter Notebook** | Reproducible step-by-step analysis and visual storytelling |
| **Oracle SQL (with SQLite Validation Mirror)** | Star schema DDL, constraints, quality checks, `NTILE` RFM queries, window functions, views |
| **Microsoft Excel** | Data inspection, Power Query concepts, Excel formulas, pivot analysis, 20-customer manual check |
| **Microsoft Power BI** | Star-schema data model, DAX KPIs, interactive 3-page dashboard with slicers and drill-through |
| **Git & GitHub** | Stage-by-stage version control and deliverable hosting |

---

## 6. Deliverables

- Scope, Synopsis, Data Dictionary, Methodology & Data-Quality Report (`docs/`)
- Software Requirements Specification (`docs/SRS.md`, `reports/SRS.pdf`)
- Python scripts (`src/`) and executed Jupyter Notebook (`notebooks/customer_segmentation_rfm.ipynb`)
- Oracle SQL and SQLite validation scripts (`sql/`)
- Star-schema Power BI dataset, DAX measures, theme, build guides, and dashboard (`powerbi/dashboard.pbix`)
- Multi-sheet Excel analysis & validation workbook (`excel/rfm_analysis.xlsx`)
- Automated QA test suite & 20-customer verification (`tests/test_rfm.py`, `reports/test_results.csv`, `docs/test_report.md`)
- Final Report PDF, Code Documentation PDF, Presentation (`.pptx` & `.pdf`), Viva Q&A, and verified `README.md`

---

## 7. 6-Week Execution Plan

| Week | Phase | Key Activities |
|---|---|---|
| **Week 1** | Planning & Requirements | Define problem, KPIs, project synopsis, and complete SRS; initialize GitHub repository. |
| **Week 2** | Dataset & Cleaning | Generate seeded retail dataset, build data dictionary, implement Python cleaning & quality log. |
| **Week 3** | Database & SQL | Design star schema & ER diagram; write Oracle SQL DDL, `NTILE`/window queries, and run SQLite checks. |
| **Week 4** | RFM Analytics & Notebook | Implement Python RFM calculation, scoring, segmentation, charts, and executed Jupyter Notebook. |
| **Week 5** | Power BI & Excel | Build Power BI model, DAX KPIs, 3-page `.pbix` dashboard, and multi-sheet Excel analysis workbook. |
| **Week 6** | QA, Documentation & Review | Run automated tests & 20-customer hand-check; finalize README, PDFs, PPTX, viva prep, and final audit. |

---

## 8. Expected Outcome

A complete, reproducible, and cross-verified RFM analytics solution that classifies 100% of valid online retail customers into clear actionable segments (such as `Champions`, `Loyal Customers`, `Potential Loyalists`, `At Risk`, and `Hibernating`), highlights where revenue is concentrated, quantifies refund and single-order impacts, and equips marketing teams with targeted retention and growth strategies.
