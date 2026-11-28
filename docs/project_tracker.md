# Project Progress Tracker — Customer Segmentation Using RFM

**Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  
**Workflow Rule:** Validate -> Commit -> Push -> Verify Remote after every completed prompt (P1–P20).

| Prompt | Stage Name | Status | Primary Deliverable(s) | Commit Message / Status |
|---|---|---|---|---|
| **P1** | Choose & Define | `Completed` | `.gitignore`, `docs/project_scope.md`, `docs/project_tracker.md` | `P1: Define RFM project scope, KPIs, and repo setup` |
| **P2** | Project Synopsis | `Completed` | `docs/project_synopsis.md` | `P2: Add RFM project synopsis and 6-week plan` |
| **P3** | Software Requirements Specification | `Completed` | `docs/SRS.md` | `P3: Author Software Requirements Specification (SRS)` |
| **P4** | Dataset Generation & Verification | `Completed` | `requirements.txt`, `src/generate_dataset.py`, `docs/dataset_design.md`, `data/raw/*` | `P4: Generate seeded synthetic online retail dataset` |
| **P5** | Data Dictionary | `Completed` | `docs/data_dictionary.md` | `P5: Create complete raw and RFM data dictionary` |
| **P6** | Data Cleaning Pipeline | `Completed` | `src/data_cleaning.py`, `data/processed/*`, `data/outputs/data_quality_log.csv`, `docs/data_quality_report.md` | `P6: Implement Python data cleaning pipeline and quality log` |
| **P7** | Star Schema & Data Model | `Completed` | `sql/schema.sql`, `sql/schema_sqlite.sql`, `src/draw_er_diagram.py`, `docs/images/star_schema_er.png`, `docs/star_schema.md`, `docs/methodology.md` | `P7: Design star schema, ER diagram, and SQL DDL` |
| **P8** | SQL Loader & Analytical Queries | `Completed` | `src/sql_runner.py`, `sql/data_quality.sql`, `sql/analysis_queries.sql`, `sql/*_sqlite.sql`, `docs/sql_guide.md`, `data/outputs/sql_*.csv` | `P8: Implement Oracle/SQLite analytics queries and DB loader` |
| **P9** | RFM Scoring, Segmentation & EDA | `Completed` | `src/rfm_calculation.py`, `src/segmentation.py`, `src/eda_and_kpis.py`, `data/outputs/rfm_customers.csv`, `data/outputs/segment_summary.csv`, `reports/kpis.json`, `reports/charts/*` | `P9: Implement RFM scoring, segmentation, KPIs, and charts` |
| **P10** | Executed Jupyter Notebook | `Completed` | `notebooks/customer_segmentation_rfm.ipynb` | `P10: Create and execute end-to-end RFM Jupyter notebook` |
| **P11** | Streamlit Decision (Excluded) | `Completed` | `docs/p11_scope_decision.md` | `P11: Document Streamlit exclusion per project guidelines` |
| **P12** | Power BI Model & DAX (Verified `.pbix`) | `Completed` | `src/export_powerbi_data.py`, `powerbi/data/*`, `powerbi/dax_measures.dax`, `powerbi/documentation/powerbi_model_guide.md`, `powerbi/dashboard.pbix` | `P12: Verify and commit Power BI model (.pbix) with 15 DAX measures` |
| **P13** | Power BI Report UX & `.pbix` | `Completed` | `powerbi/rfm_theme.json`, `powerbi/documentation/powerbi_report_guide.md`, `powerbi/dashboard.pbix` (4 pages, 42 visuals) | `P13: Complete and verify 4-page Power BI dashboard (.pbix) and update final docs` |
| **P14** | Excel Analysis Workbook | `Completed` | `src/build_excel_workbook.py`, `excel/rfm_analysis.xlsx`, `docs/excel_guide.md` | `P14: Build multi-sheet Excel RFM workbook and verification` |
| **P15** | QA Test Suite & 20-Customer Verification | `Completed` | `tests/test_rfm.py`, `reports/test_results.csv`, `data/outputs/manual_20_customer_verification.csv`, `docs/test_report.md` | `P15: Add 14-case QA test suite and 20-customer manual audit` |
| **P16** | Project README | `Completed` | `README.md` | `P16: Write verified project README.md` |
| **P17** | Final Report, SRS PDF & Presentation | `Completed` | `docs/final_report.md`, `reports/SRS.pdf`, `reports/final_report.pdf`, `presentation/project_presentation.pptx`, `reports/presentation.pdf` | `P17: Generate SRS PDF, final report, and presentation deck` |
| **P18** | Code Documentation PDF & Viva Prep | `Completed` | `reports/code_documentation.pdf`, `docs/viva_qa.md` | `P18: Add code documentation PDF and viva preparation guide` |
| **P19** | Reproducibility Audit & Troubleshooting | `Completed` | `src/*.py` (root-anchored paths), `docs/troubleshooting_log.md` | `P19: Verify clean reproducibility and add troubleshooting log` |
| **P20** | Strict Final Review & Checklist | `Completed` | `README.md` (synced), `docs/submission_checklist.md`, `docs/project_tracker.md` | `P20: Complete strict final review and submission checklist` |
