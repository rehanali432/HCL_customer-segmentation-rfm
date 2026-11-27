# RFM Scoring & Segmentation Methodology (P7)

This specification defines the **single authoritative mathematical rules** shared identically across Python (`src/`), Oracle SQL (`sql/analysis_queries.sql`), SQLite validation queries, and Microsoft Excel (`excel/rfm_analysis.xlsx`) so all platforms reconcile to `0.00` discrepancy.

---

## 1. Analysis Reference Date ($D_{\text{ref}}$)

- **Clean Transaction Window:** `2025-01-01` through `2025-12-31`
- **Reference Date ($D_{\text{ref}}$):** **`2026-01-01`** ($\max(\text{Purchase Date}) + 1\text{ calendar day}$)
- **Rationale:** Ensures every customer who made a purchase in 2025—including on `2025-12-31`—receives `Recency >= 1` calendar day.

---

## 2. Customer-Level Metric Definitions

For each valid `CustomerID` in `clean_transactions.csv`:

1. **`LastPurchaseDate`:** Calendar date (`YYYY-MM-DD`, truncated from timestamp) of the customer's latest non-refund purchase (`IsRefund = 0`).
   - *Python:* `pd.to_datetime(ts).dt.normalize().max()`
   - *SQLite:* `MAX(DATE(invoice_timestamp))`
   - *Oracle:* `TRUNC(MAX(CAST(invoice_timestamp AS DATE)))`
2. **`Recency` ($R$):** Integer calendar days between $D_{\text{ref}}$ (`2026-01-01`) and `LastPurchaseDate`:
   $$\text{Recency} = (D_{\text{ref}} - \text{LastPurchaseDate})\text{ in days}$$
3. **`Frequency` ($F$):** Count of distinct non-refund purchase `InvoiceNo` values (`IsRefund = 0`).
   - *Single-order customers* have `Frequency = 1`.
   - *Refunds (`C`-prefixed invoices)* do **not** increment `Frequency`.
4. **`Monetary` ($M$):** Net customer revenue in INR across all clean lines (sales + refunds):
   $$\text{Monetary} = \text{ROUND}\left(\sum \text{LineTotal},\ 2\right) = \text{Gross Purchases} - \text{Refund Deductions}$$

---

## 3. Refund & Net-Zero Edge-Case Handling

- Customers whose net spend after refunds is $\le 0$ (`Monetary <= 0`) are **not silently dropped** and do **not** participate in the positive-spend 1–5 quintile rankings (which would distort active buyer quartiles).
- Instead, they are deterministically assigned `R_Score = 1`, `F_Score = 1`, `M_Score = 1`, `RFM_Code = "111"`, and mapped to segment **`Refunded / Zero-Spend` (`segment_id = 7`)** for CRM review and audit transparency.

---

## 4. Deterministic 1–5 Quintile Scoring & Tie-Breaking (`NTILE(5)`)

All active positive-spend customers (`Monetary > 0`) are ranked into 5 equal-size quintile buckets (`1 = lowest`, `5 = highest`) matching SQL `NTILE(5)` partition sizing ($n = 5q + r$: the first $r$ buckets receive $q+1$ customers and remaining buckets receive $q$ customers):

| Metric | Sort Order (`ASC`/`DESC`) for `NTILE(5)` | Score Semantics | Deterministic Tie-Breaking Rule |
|---|---|---|---|
| **R_Score** | `recency_days DESC, customer_id ASC` | `5` = fewest days since last purchase (most recent) | Equal `recency_days` resolved deterministically by `customer_id ASC` |
| **F_Score** | `frequency_orders ASC, monetary_net ASC, customer_id ASC` | `5` = highest distinct order count | Ties (e.g., `Frequency = 1` buyers) broken by `monetary_net ASC`, then `customer_id ASC` |
| **M_Score** | `monetary_net ASC, frequency_orders ASC, customer_id ASC` | `5` = highest net INR spend | Ties broken by `frequency_orders ASC`, then `customer_id ASC` |

> **Why this matters:** Standard `pandas.qcut(..., q=5)` raises duplicate bin-edge errors when >20% of customers share `Frequency = 1`, and unordered ranking causes Python vs. SQL drift. Using exact `NTILE(5)` partitioning with identical tie-breakers guarantees **100% agreement between Python, Oracle SQL, and SQLite**.

---

## 5. Mutually Exclusive Customer Segments (`dim_segment`)

Evaluated strictly in priority order (`1` through `7`) so every customer belongs to **exactly one** segment, while `dim_segment` preserves all 7 definitions (including empty segments with `0` count and `0.00` revenue):

| Priority / ID | Segment Name | Deterministic Rule | Business Interpretation & Action |
|---:|---|---|---|
| **7** | `Refunded / Zero-Spend` | `Monetary <= 0` | Full-refund/net-zero accounts; audit return reasons before re-targeting. |
| **1** | `Champions` | `R >= 4 AND F >= 4 AND M >= 4` | Recent, frequent, highest-spending VIPs; offer early access & referral rewards. |
| **2** | `Can't Lose Them` | `R = 1 AND F >= 4 AND M >= 4` | Historically top-frequent & top-spend buyers now dormant; high-priority concierge win-back. *(Naturally `0` customers in 2025 snapshot — tests empty-segment resilience.)* |
| **3** | `Loyal Customers` | `F >= 3 AND M >= 3` | Reliable repeat shoppers generating steady revenue; cross-sell & loyalty tiers. |
| **4** | `Potential Loyalists` | `R >= 3 AND F >= 2` | Recent multi-order buyers building habit; nurture with bundle incentives. |
| **5** | `New Customers` | `R >= 4 AND F = 1` | Recent single-order buyers; onboard with 2nd-order discount within 30 days. |
| **6** | `At Risk & Hibernating` | All remaining positive-spend customers | Older low-frequency or cooling buyers; run targeted reactivation campaigns. |
