# P11 Scope Decision: Exclusion of Streamlit Dashboard

**Project No.:** 2 — Customer Segmentation Using RFM  
**Decision Status:** Formally Excluded (`Skipped by Official Requirement & User Approval`)  
**Reference:** Master Prompt Section 3 & Section 6; Official HCL Project List (Project No. 2)

---

## 1. Decision Rationale

Prompt `P11` in the generic Prompt Pack prescribes building a Streamlit web application (`app/streamlit_app.py`). However, per Master Prompt Section 3:

> *"P11 of the Prompt Pack is Streamlit-specific. Do not automatically make Streamlit a mandatory deliverable. Use it only if the official requirements or a deliberate project decision justify it. P12–P13 should be adapted to Power BI, and P14 to Excel."*

Checking the official HCL / ABES Project No. 2 deliverables confirms that the mandated interactive visualization platform is **Microsoft Power BI (`.pbix`)**, complemented by **Microsoft Excel** and **Jupyter Notebook (`.ipynb`)**—Streamlit is **not** required.

---

## 2. Where Interactive Visuals & Exploration Live Instead

| Requirement | Covered By | Location |
|---|---|---|
| Interactive KPI cards, segment size, segment revenue, slicers, and customer drill-through | **Microsoft Power BI (`.pbix`)** | `powerbi/` (P12–P13) |
| Pivot-driven spreadsheet exploration, formulas, and manual verification | **Microsoft Excel (`.xlsx`)** | `excel/rfm_analysis.xlsx` (P14) |
| Reproducible programmatic charts and narrative tables | **Jupyter Notebook & Python** | `notebooks/customer_segmentation_rfm.ipynb`, `reports/charts/` (P9–P10) |

---

## 3. Verification Note

No `app/streamlit_app.py` is included in this repository by deliberate architectural decision. All P1–P20 accountability rules remain satisfied through documented rationale and dedicated stage tracking.
