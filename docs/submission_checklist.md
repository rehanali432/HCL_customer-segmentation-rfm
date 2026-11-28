# Strict Final Evaluator Review & Submission Checklist (P20)

**Project No.:** 2 — Customer Segmentation Using RFM  
**GitHub Repository:** https://github.com/rehanali432/HCL_customer-segmentation-rfm  
**Audit Method:** Verified against Master Prompt Sections 4, 5, 14, 15, 18 and Official HCL Project List (Project No. 2).

---

## 1. Final Acceptance Checklist (Verified Against Disk & GitHub)

| # | Requirement / Deliverable | Status | Verified Artifact / Evidence |
|---|---|---|---|
| 1 | All applicable P1–P20 stages completed | **PASS** | P1–P20 logged in `docs/project_tracker.md` (P11 documented as excluded per Section 3) |
| 2 | Every completed prompt has its own GitHub commit | **PASS** | Dedicated sequential commits `P1` through `P20` on `main` |
| 3 | Every commit pushed and verified on GitHub | **PASS** | Verified via `git push` + `git ls-remote --heads origin` |
| 4 | Dataset source and licence documented | **PASS** | `src/generate_dataset.py` (`SEED=42`), `data/raw/dataset_manifest.json`, `docs/dataset_design.md` (MIT/CC0) |
| 5 | Python notebook runs cleanly top-to-bottom | **PASS** | `notebooks/customer_segmentation_rfm.ipynb` (`31` cells executed via `nbconvert --execute`, `0` errors) |
| 6 | Data cleaning is reproducible (no silent drops) | **PASS** | `src/data_cleaning.py` (`11,685` clean + `640` quarantined = `12,325` raw rows) |
| 7 | RFM calculations validated | **PASS** | `src/rfm_calculation.py` + `tests/test_rfm.py` (`14/14 PASS`) |
| 8 | At least four customer segments created | **PASS** | `6` populated segments (`Champions`, `Loyal Customers`, `Potential Loyalists`, `New Customers`, `At Risk & Hibernating`, `Refunded / Zero-Spend`) + `1` empty (`Can't Lose Them`) |
| 9 | 20 sample customers manually verified | **PASS** | **`20 / 20 MATCH`** in `data/outputs/manual_20_customer_verification.csv` and `excel/rfm_analysis.xlsx` (`Validation` sheet) |
| 10 | Single-order customers (`F = 1`) handled | **PASS** | `348` single-order buyers (`29.00%`) handled & tested (`TC06`) |
| 11 | Refunds handled accurately | **PASS** | `373` `C`-refund lines net `Monetary` (`INR 606,403.00`) without inflating `Frequency`; `5` net-zero buyers in `Refunded / Zero-Spend` (`TC07`) |
| 12 | Tied RFM scores handled deterministically | **PASS** | Exact `NTILE(5)` sort tie-breakers tested (`TC08`) with `0` mismatches |
| 13 | Empty segments handled cleanly | **PASS** | `Can't Lose Them` (`0` count, `0.00` revenue) preserved across Python, SQL, Excel, and Power BI DAX (`TC09`) |
| 14 | Segment size and revenue displayed | **PASS** | Shown in `reports/charts/04_segment_size_and_revenue.png`, `excel/rfm_analysis.xlsx`, and `powerbi/dashboard.pbix` (`Segment Deep-Dive` & `Executive RFM Overview`) |
| 15 | SQL scripts documented & tested to extent possible | **PASS** | Oracle SQL scripts (`sql/schema.sql`, `data_quality.sql`, `analysis_queries.sql`) syntax-reviewed; SQLite mirror executed (`1,200/1,200` match, `0` orphans) |
| 16 | Excel workbook completed | **PASS** | `excel/rfm_analysis.xlsx` (8 sheets, live formulas, charts, `0` errors via Excel COM full recalculation) |
| 17 | Power BI `.pbix` completed with report visuals | **PASS** | `powerbi/dashboard.pbix` verified with 6 star-schema tables, Date Table, 5 active relationships, 15 formatted DAX measures, `rfm_theme.json`, and 4 report pages (`42` visuals including hidden `Customer Drill-Through`) validated via PBIR schemas & `PowerBIPackager` |
| 18 | Python, SQL, Excel & Power BI data reconciled | **PASS** | `1,200` customers and `INR 33,629,658.00` net revenue verified identical across all 4 tools (`0.00` discrepancy) |
| 19 | Data-quality report completed | **PASS** | `data/outputs/data_quality_log.csv` + `docs/data_quality_report.md` |
| 20 | Test report completed | **PASS** | `reports/test_results.csv` + `docs/test_report.md` (`14/14 PASS`) |
| 21 | SRS completed with actual GitHub URL | **PASS** | `docs/SRS.md` & `reports/SRS.pdf` (20 sections + `https://github.com/rehanali432/HCL_customer-segmentation-rfm`) |
| 22 | README completed & synced | **PASS** | `README.md` verified against real numbers & final repository tree |
| 23 | PPTX completed & converted to PDF | **PASS** | `presentation/project_presentation.pptx` (14 slides) + `reports/presentation.pdf` |
| 24 | Code documentation PDF completed | **PASS** | `reports/code_documentation.pdf` (11 pages) |
| 25 | Required CSV outputs completed | **PASS** | `data/raw/*`, `data/processed/*`, `data/outputs/*`, `powerbi/data/*`, `reports/test_results.csv` |
| 26 | Final report completed | **PASS** | `docs/final_report.md` + `reports/final_report.pdf` (6 pages) |
| 27 | Viva Q&As & demo script prepared | **PASS** | `docs/viva_qa.md` (5-min demo script + 15 Q&As + 10 self-test questions) |
| 28 | Demo video deliverable | **WAIVED BY USER** | Explicitly excluded per user instruction (`Don't make the demo video`) |

---

## 2. Evaluator Submission Notes

- **All technical deliverables are complete and verified** on `main` (`README.md`, `src/`, `sql/`, `notebooks/`, `excel/rfm_analysis.xlsx`, `powerbi/dashboard.pbix`, `reports/*.pdf`, `presentation/project_presentation.pptx`, and `tests/test_rfm.py`).
- **Oracle SQL Scope Note:** Oracle SQL scripts (`sql/schema.sql`, `sql/data_quality.sql`, `sql/analysis_queries.sql`) are syntax-reviewed while automated SQL runtime checks execute on the SQLite mirror (`src/sql_runner.py`).
- **Demo Video Note:** Explicitly waived per project sponsor instruction (`Don't make the demo video`).
