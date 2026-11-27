# Star Schema & Database Design Documentation (P7)

**ER Diagram Image:** `docs/images/star_schema_er.png`  
**Oracle SQL DDL:** `sql/schema.sql`  
**SQLite Validation DDL:** `sql/schema_sqlite.sql`  

---

## 1. Visual Star Schema Diagram

![Retail RFM Star Schema ER Diagram](images/star_schema_er.png)

---

## 2. Mermaid ER Diagram (draw.io / Documentation Reference)

```mermaid
erDiagram
    dim_customer ||--o{ fact_transactions : places
    dim_product  ||--o{ fact_transactions : included_in
    dim_date     ||--o{ fact_transactions : occurs_on
    dim_customer ||--|| fact_customer_rfm : summarized_as
    dim_segment  ||--o{ fact_customer_rfm : classifies

    dim_customer {
        varchar customer_id PK
        varchar country
        date first_purchase_date
    }
    dim_product {
        varchar stock_code PK
        varchar description
        varchar category
        number standard_unit_price
    }
    dim_date {
        int date_key PK
        date full_date
        int year_num
        int quarter_num
        int month_num
        varchar month_name
        varchar day_of_week
        int is_weekend
    }
    dim_segment {
        int segment_id PK
        varchar segment_name
        varchar segment_description
        varchar action_strategy
        int sort_order
    }
    fact_transactions {
        int transaction_id PK
        varchar invoice_no
        varchar customer_id FK
        varchar stock_code FK
        int date_key FK
        timestamp invoice_timestamp
        int quantity
        number unit_price
        number line_total
        int is_refund
    }
    fact_customer_rfm {
        varchar customer_id PK_FK
        date last_purchase_date
        int recency_days
        int frequency_orders
        number monetary_net
        int r_score
        int f_score
        int m_score
        varchar rfm_code
        number rfm_avg_score
        int segment_id FK
    }
```

---

## 3. Star Schema Tables & Design Rationale

1. **`fact_transactions` (Transaction Line Grain):** Stores every cleaned sales and refund line item (`11,685` rows). Enforces sign integrity via `CHECK` constraint: valid sales have `is_refund = 0, quantity > 0, line_total > 0`, whereas valid cancellations have `is_refund = 1, quantity < 0, line_total < 0`.
2. **`fact_customer_rfm` (Customer Grain):** Stores one analytical RFM row per customer (`1,200` rows) linked 1:1 to `dim_customer` and many-to-one to `dim_segment`.
3. **`dim_customer`:** Stores the `1,200` valid customers with country and `first_purchase_date`.
4. **`dim_product`:** Stores the `36` normalized retail SKUs (`StockCode`, `Description`, `Category`, `standard_unit_price`).
5. **`dim_date`:** Complete 2025 calendar dimension (`365` daily rows from `2025-01-01` to `2025-12-31`, `date_key = YYYYMMDD`) enabling continuous monthly trend visuals and Power BI Time Intelligence.
6. **`dim_segment`:** Master lookup of all `7` defined segments (`Champions`, `Can't Lose Them`, `Loyal Customers`, `Potential Loyalists`, `New Customers`, `At Risk & Hibernating`, `Refunded / Zero-Spend`) so zero-count empty segments remain visible via `LEFT JOIN`.

---

## 4. Oracle SQL vs. SQLite Dialect Differences

| Feature | SQLite (`sql/schema_sqlite.sql`) | Oracle SQL (`sql/schema.sql`) |
|---|---|---|
| **String Data Type** | `TEXT` | `VARCHAR2(n)` |
| **Numeric Types** | `INTEGER`, `REAL` | `NUMBER(p)`, `NUMBER(p, s)` |
| **Date / Time** | ISO-8601 `TEXT` (`'YYYY-MM-DD'`) | Native `DATE` and `TIMESTAMP` |
| **Auto-Increment Key** | `INTEGER PRIMARY KEY AUTOINCREMENT` | `NUMBER(12) GENERATED ALWAYS AS IDENTITY` |
| **Named Constraints** | Inline `PRIMARY KEY` / `CHECK` / `FOREIGN KEY` | Explicit `CONSTRAINT pk_...`, `fk_...`, `chk_...` |
| **Drop If Exists** | `DROP TABLE IF EXISTS ...;` | PL/SQL `EXECUTE IMMEDIATE 'DROP TABLE ... CASCADE CONSTRAINTS'` handling `ORA-00942` |
| **Date Arithmetic** | `CAST(JULIANDAY('2026-01-01') - JULIANDAY(DATE(ts)) AS INTEGER)` | `TO_DATE('2026-01-01','YYYY-MM-DD') - TRUNC(CAST(ts AS DATE))` |

---

## 5. Step-by-Step Guide to Draw This Diagram in draw.io

1. Open [app.diagrams.net](https://app.diagrams.net) and create a blank diagram.
2. Enable **Entity Relation** shape library (bottom-left `+ More Shapes` → `Entity Relation`).
3. Place `fact_transactions` in the center and `fact_customer_rfm` to the right, styled with teal headers (`#0F766E`).
4. Place `dim_date`, `dim_product`, `dim_customer`, and `dim_segment` around the facts with blue headers (`#2563EB`).
5. Connect PK→FK pairs using crow's-foot connectors (`1` on dimension side, `0..*` on fact side, and `1..1` between `dim_customer` and `fact_customer_rfm`).
6. Export as PNG or SVG for presentations if re-editing externally (`docs/images/star_schema_er.png` is already generated from Python).
