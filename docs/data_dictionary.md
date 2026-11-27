# Data Dictionary — Customer Segmentation Using RFM (P5)

**Raw Source File:** `data/raw/online_retail_transactions_raw.csv` (`12,325` rows, `9` columns)  
**Target Cleaned & Analytical Tables:** `data/processed/`, `data/outputs/`, and Star Schema (`sql/schema.sql`)

---

## 1. Raw Source Table (`online_retail_transactions_raw.csv`)

> Copy-pasteable Markdown table (also aligned column-by-column for Excel import).

| Table | Column | Python / Pandas Type | Oracle SQL Type | Nullable (Raw) | Description | Example / Business & Cleaning Rule |
|---|---|---|---|---|---|---|
| `online_retail_transactions_raw` | `InvoiceNo` | `string` (`str`) | `VARCHAR2(20)` | No | Unique invoice identifier per order or cancellation | Example: `INV503893`, `C900012`. Prefix `C` denotes a valid refund/cancellation invoice; `INV` denotes a standard sale. |
| `online_retail_transactions_raw` | `StockCode` | `string` (`str`) | `VARCHAR2(20)` | No | Product Stock Keeping Unit (SKU) code | Example: `EL105`, `BS503`. Trimmed and uppercased during cleaning; links to product catalog for description backfill. |
| `online_retail_transactions_raw` | `Description` | `string` (`str`) | `VARCHAR2(150)` | Yes (`12,258 / 12,325` populated) | Product item name | Example: `Laptop Aluminum Stand`. Trim whitespace, normalize to Title Case, and backfill missing entries via `StockCode`. |
| `online_retail_transactions_raw` | `Category` | `string` (`str`) | `VARCHAR2(60)` | No | Merchandise category of the product | Example: `Electronics`, `Books & Stationery`. Trim spaces and standardize casing across all 5 categories. |
| `online_retail_transactions_raw` | `Quantity` | `int64` | `NUMBER(10)` | No | Units ordered (`> 0`) or returned (`< 0` on `C` invoices) | Example: `3`, `-1`. Valid sales require `Quantity > 0`; valid `C`-refunds require `Quantity < 0`. Non-`C` rows with `Quantity <= 0` are logged and excluded. |
| `online_retail_transactions_raw` | `InvoiceDate` | `datetime64[ns]` | `TIMESTAMP` / `DATE` | No (contains corrupt strings) | Transaction timestamp | Example: `2025-12-29 19:24:00`. Must parse cleanly and fall inside `2025-01-01` to `2025-12-31`; unparseable or future dates (`2099-01-01`) are logged and excluded. |
| `online_retail_transactions_raw` | `UnitPrice` | `float64` | `NUMBER(10, 2)` | No | Price per unit in INR | Example: `1199.00`. Must be strictly `> 0`; zero or negative prices (`0.0`, `-150.0`) are logged and excluded. |
| `online_retail_transactions_raw` | `CustomerID` | `string` (`str`) | `VARCHAR2(20)` | Yes (`12,025 / 12,325` populated) | Unique 5-digit customer identifier | Example: `10676`. Trim spaces; must match `^[1-9][0-9]{4}$`. Missing (guest) or malformed tokens (`INVALID`, `00000`, `-99`) are logged and excluded from RFM scoring. |
| `online_retail_transactions_raw` | `Country` | `string` (`str`) | `VARCHAR2(60)` | No | Customer billing/shipping country | Example: `India`, `United Kingdom`. Trim spaces, normalize casing, and map abbreviations (`U.K.` → `United Kingdom`). |

---

## 2. Inspected Raw Sample Rows (First 5 Records)

| InvoiceNo | StockCode | Description | Category | Quantity | InvoiceDate | UnitPrice | CustomerID | Country |
|---|---|---|---|---|---|---|---|---|
| `INV503893` | `EL105` | `Laptop Aluminum Stand` | `Electronics` | `3` | `2025-12-29 19:24:00` | `1199.0` | `10676` | `United Kingdom` |
| `INV500484` | `BS503` | `Data Analytics Handbook` | `Books & Stationery` | `4` | `2025-11-15 16:49:00` | `799.0` | `10048` | `India` |
| `INV502357` | `EL101` | `Wireless Bluetooth Earbuds` | `Electronics` | `2` | `2025-03-05 12:14:00` | `1499.0` | `10277` | `India` |
| `INV504991` | `HL203` | `Cotton Bed Sheet Queen` | `Home & Living` | `2` | `2025-11-21 17:25:00` | `-150.0` | `10174` | `India` |
| `INV501867` | `BP403` | `Matte Sunscreen SPF 50` | `Beauty & Personal Care` | `1` | `2025-11-21 09:29:00` | `449.0` | `10186` | `India` |

*Note: Row 4 (`INV504991`) illustrates an injected negative `UnitPrice` (`-150.0`) captured by data-quality rule checks.*

---

## 3. Derived Cleaned & RFM Analytical Columns (Produced in P6 & P9)

| Table | Column | Python Type | Oracle SQL Type | Description | Example / Rule |
|---|---|---|---|---|---|
| `clean_transactions` | `LineTotal` | `float64` | `NUMBER(12, 2)` | Line-level transaction value in INR | `Quantity * UnitPrice`; positive for sales, negative for refunds |
| `clean_transactions` | `IsRefund` | `bool` (`0/1`) | `NUMBER(1)` | Flag identifying refund/cancellation lines | `1` if `InvoiceNo` starts with `C`, else `0` |
| `rfm_customers` | `LastPurchaseDate` | `datetime64[ns]` | `DATE` | Date of customer's latest valid purchase (`IsRefund = 0`) | Example: `2025-12-28` |
| `rfm_customers` | `Recency` | `int64` | `NUMBER(10)` | Days between `AnalysisReferenceDate` (`2026-01-01`) and `LastPurchaseDate` | `(2026-01-01 - LastPurchaseDate).days` (`>= 1`) |
| `rfm_customers` | `Frequency` | `int64` | `NUMBER(10)` | Count of distinct valid purchase `InvoiceNo` values | Example: `1` (single-order) to `14`; excludes `C` refunds |
| `rfm_customers` | `Monetary` | `float64` | `NUMBER(12, 2)` | Net customer spend (`GrossPurchases - Refunds`) in INR | Example: `1499.00`; net `<= 0` tracked in `Refunded / Zero-Spend` |
| `rfm_customers` | `R_Score`, `F_Score`, `M_Score` | `int64` | `NUMBER(1)` | 1–5 quintile scores (`5 = best`) with deterministic tie-breaking | Computed identically in Python and SQL (`NTILE(5)`) |
| `rfm_customers` | `RFM_Code` | `string` | `VARCHAR2(3)` | Concatenated `R_Score` + `F_Score` + `M_Score` | Example: `555`, `412` |
| `rfm_customers` | `Segment` | `string` | `VARCHAR2(40)` | Mutually exclusive customer segment name | `Champions`, `Loyal Customers`, `Potential Loyalists`, `New Customers`, `At Risk`, `Can't Lose Them`, `Refunded / Zero-Spend` |
