# SQL Execution & Oracle / SQLite Verification Guide (P8)

**SQLite Execution Script:** `src/sql_runner.py`  
**Oracle SQL Scripts:** `sql/schema.sql`, `sql/data_quality.sql`, `sql/analysis_queries.sql`  
**SQLite Validation Scripts:** `sql/schema_sqlite.sql`, `sql/data_quality_sqlite.sql`, `sql/analysis_queries_sqlite.sql`  

---

## 1. Execution Status Transparency

| Target Platform | Status in Local Environment | Verification Performed |
|---|---|---|
| **SQLite 3 (via Python `sqlite3`)** | **Executed & Validated Live** | Full DDL creation, FK/PK/`CHECK` constraints, data loading, `NTILE(5)` RFM scoring, `LAG()` window queries, `LEFT JOIN` empty-segment queries, and CSV exports executed via `python src/sql_runner.py`. |
| **Oracle Database (19c/21c/Live SQL)** | **Syntax-Reviewed (No Local Server)** | No local Oracle XE / `sqlplus` / Docker container is installed in this Windows environment. All Oracle scripts follow standard Oracle SQL (`NUMBER`, `VARCHAR2`, `TRUNC`, `TO_DATE`, `NVL`, `GENERATED ALWAYS AS IDENTITY`, `CREATE OR REPLACE VIEW`). |

---

## 2. How to Run Locally (SQLite Validation Mirror)

From the repository root:

```bash
python src/sql_runner.py
```

This creates `rfm_analytics.db`, loads all dimensions and `fact_transactions`, materializes `fact_customer_rfm` from the `NTILE(5)` view, runs all 5 data-quality checks + 7 analytical queries, and saves results to `data/outputs/sql_*.csv` and `data/outputs/sql_dq_checks.json`.

---

## 3. How to Execute on Oracle Database / Oracle Live SQL

1. Run DDL in SQL*Plus, SQLcl, or Oracle Live SQL:
   ```sql
   @sql/schema.sql
   ```
2. Load `dim_customer`, `dim_product`, `dim_date`, `dim_segment`, and `fact_transactions` from the generated Power BI / processed CSVs using SQLcl `LOAD` or SQL*Loader.
3. Populate `fact_customer_rfm` using the `vw_customer_rfm_profile` view in `sql/analysis_queries.sql` (or load `data/outputs/rfm_customers.csv`).
4. Run data-quality verification:
   ```sql
   @sql/data_quality.sql
   ```
5. Run analytical queries and views:
   ```sql
   @sql/analysis_queries.sql
   ```

---

## 4. Key Oracle vs. SQLite Differences Documented in Scripts

- `NVL(expr, 0)` (Oracle) vs. `COALESCE(expr, 0)` (SQLite / ANSI)
- `TRUNC(CAST(invoice_timestamp AS DATE))` (Oracle) vs. `DATE(invoice_timestamp)` (SQLite)
- `TO_DATE('2026-01-01', 'YYYY-MM-DD') - last_purchase_date` (Oracle) vs. `JULIANDAY('2026-01-01') - JULIANDAY(last_purchase_date)` (SQLite)
- `FROM DUAL` (Oracle single-row select) vs. omitted `FROM` clause (SQLite)
- `CREATE OR REPLACE VIEW` (Oracle) vs. `DROP VIEW IF EXISTS ...; CREATE VIEW ...` (SQLite)
