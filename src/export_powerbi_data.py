"""Export validated Star Schema tables into powerbi/data/ for Power BI Desktop (P12)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "rfm_analytics.db"
PBI_DATA_DIR = ROOT / "powerbi/data"
KPIS_PATH = ROOT / "reports/kpis.json"

TABLES = [
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_segment",
    "fact_transactions",
    "fact_customer_rfm",
]


def export_star_schema(db_path: Path = DB_PATH, out_dir: Path = PBI_DATA_DIR) -> dict:
    """Export all 6 star-schema tables from SQLite DB to CSVs and verify totals."""
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found at {db_path}. Run python src/sql_runner.py first.")

    out_dir.mkdir(parents=True, exist_ok=True)
    row_counts: dict[str, int] = {}

    with sqlite3.connect(db_path) as conn:
        for table in TABLES:
            df = pd.read_sql_query(f"SELECT * FROM {table};", conn)
            if table == "fact_transactions":
                df["tx_date"] = pd.to_datetime(df["invoice_timestamp"]).dt.strftime("%Y-%m-%d")
            df.to_csv(out_dir / f"{table}.csv", index=False)
            row_counts[table] = int(len(df))

    # Reconcile exported CSV totals against reports/kpis.json
    rfm_csv = pd.read_csv(out_dir / "fact_customer_rfm.csv", dtype={"customer_id": str})
    tx_csv = pd.read_csv(out_dir / "fact_transactions.csv", dtype={"customer_id": str})
    kpis = json.loads(KPIS_PATH.read_text(encoding="utf-8"))

    assert len(rfm_csv) == kpis["total_customers"], "Customer count mismatch!"
    assert round(float(rfm_csv["monetary_net"].sum()), 2) == kpis["total_net_revenue_inr"], "RFM revenue mismatch!"
    assert round(float(tx_csv["line_total"].sum()), 2) == kpis["total_net_revenue_inr"], "Fact tx revenue mismatch!"

    return row_counts


if __name__ == "__main__":
    counts = export_star_schema()
    print("Exported Power BI Star Schema CSVs to powerbi/data/:")
    print(json.dumps(counts, indent=2))
