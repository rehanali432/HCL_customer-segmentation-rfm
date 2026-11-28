# Reproducibility Audit & Troubleshooting Log (P19)

This document records the clean end-to-end reproducibility run and real issues diagnosed and fixed during development (P1–P19).

---

## 1. Real Issues Diagnosed & Resolved (Root-Cause Log)

| Stage | Issue / Error Encountered | Root Cause | Fix Applied |
|---|---|---|---|
| **P6** | `Python & SQL Interview Guide` altered to `Python & Sql Interview Guide` (`807` text fixes instead of `450`) | `str.title()` in `_normalize_desc()` lowercased `SQL` and inflated changed-row counter | Added explicit acronym preservation `("Sql ", "SQL ")`; text-standardization count reconciled cleanly to exact `450` seeded rows |
| **P7 / P9** | Potential 1-day `Recency` mismatch for `2025-12-31` orders between Python and SQL | Subtracting `2026-01-01 00:00:00` minus timestamp `2025-12-31 19:00:00` gives `0` days in Python while SQL `DATE()`/`TRUNC()` gives `1` day | Standardized calendar-date truncation (`.dt.normalize()` in Python, `DATE()` in SQLite, `TRUNC()` in Oracle) |
| **P9** | `pandas.qcut(q=5)` duplicate-edge failures on `Frequency = 1` buyers (`29%` of base) | `29% > 20%` single-value density violates equal-frequency quantile cuts | Implemented deterministic SQL `NTILE(5)` partition sizing in `assign_ntile()` with secondary tie-breakers, yielding `0 / 1,200` Python-vs-SQL mismatches |
| **P10 / P12** | Executing `notebooks/customer_segmentation_rfm.ipynb` created stray `notebooks/data/` folder | `src/` scripts used relative `Path("data/...")` instead of anchoring paths to repository root | Anchored all module paths in `src/*.py` to `ROOT = Path(__file__).resolve().parent.parent` so scripts work from any CWD |
| **P14** | Excel COM verification caught `#VALUE!` in `Data Quality` cell `B24` / `C24` | 0-based vs 1-based Excel row index offset (`=B17-B22` referenced text header `"Row Count"` instead of `B18-B23`) | Fixed exact row formulas (`=B19+B20`, `=B21+B22`, `=B18-B23`) and verified zero errors across all 8 sheets in live Excel COM |
| **P17** | Alternating rows in `fpdf2` tables rendered dark navy background over black text | `cell_fill_mode="ROWS"` inherited header fill color without per-row `FontFace` override | Explicitly styled alternating data rows with `FontFace(color=(15,23,42), fill_color=...)` and re-verified rendered PDFs |
| **P17** | Slide 6 (`star_schema_er.png`) and Slide 10 chart clipped slightly near bottom footer | Width-driven scaling exceeded vertical canvas clearance above `y = 7.12"` footer | Constrained picture `height` (`5.85"` on Slide 6, `4.75"` on Slide 10) and verified exported `presentation.pdf` |

---

## 2. Clean End-to-End Reproducibility Run (Verified in P19)

Running the full pipeline from scratch after all path-anchoring fixes:

```bash
python src/generate_dataset.py
python src/data_cleaning.py
python src/sql_runner.py
python src/eda_and_kpis.py
python src/export_powerbi_data.py
python -m nbconvert --to notebook --execute --inplace notebooks/customer_segmentation_rfm.ipynb
pytest -v tests/test_rfm.py
```

- **Notebook Execution:** Completed cleanly from `notebooks/` working directory without creating any stray `notebooks/data/` directory (`0` cell errors).
- **Determinism & Outputs:** `reports/kpis.json`, `data/outputs/rfm_customers.csv`, `data/outputs/segment_summary.csv`, `data/outputs/sql_*.csv`, and `powerbi/data/*.csv` remained byte-consistent and reconciled `100%` (`1,200` customers, `INR 33,629,658.00`).
- **Automated QA Suite:** `14 / 14` tests passed in `pytest -v` (`0` failures), `20 / 20` manual customer audit matched.
