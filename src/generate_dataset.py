"""Generate a deterministic seeded synthetic online retail dataset for RFM analytics.

Run from the repository root:
    python src/generate_dataset.py

Outputs:
    - data/raw/online_retail_transactions_raw.csv
    - data/raw/dataset_manifest.json
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)

# Product catalog spanning 5 retail categories (UnitPrice in INR)
PRODUCT_CATALOG = [
    ("EL101", "Wireless Bluetooth Earbuds", "Electronics", 1499.00),
    ("EL102", "USB-C Fast Charging Cable", "Electronics", 349.00),
    ("EL103", "Mechanical Gaming Keyboard", "Electronics", 2899.00),
    ("EL104", "Ergonomic Wireless Mouse", "Electronics", 899.00),
    ("EL105", "Laptop Aluminum Stand", "Electronics", 1199.00),
    ("EL106", "1080p Webcam HD Pro", "Electronics", 2199.00),
    ("EL107", "Portable Power Bank 20000mAh", "Electronics", 1699.00),
    ("EL108", "Smart LED Desk Lamp", "Electronics", 1099.00),
    ("HL201", "Stainless Steel Insulated Flask", "Home & Living", 699.00),
    ("HL202", "Ceramic Coffee Mug Set", "Home & Living", 549.00),
    ("HL203", "Cotton Bed Sheet Queen", "Home & Living", 1299.00),
    ("HL204", "Aroma Diffuser Essential Oil Set", "Home & Living", 849.00),
    ("HL205", "Memory Foam Neck Pillow", "Home & Living", 999.00),
    ("HL206", "Glass Food Storage Containers", "Home & Living", 1149.00),
    ("HL207", "Non-Stick Frying Pan 26cm", "Home & Living", 1399.00),
    ("HL208", "Bamboo Desk Organizer", "Home & Living", 649.00),
    ("FA301", "Classic Cotton Crew T-Shirt", "Fashion & Apparel", 499.00),
    ("FA302", "Slim Fit Denim Jeans", "Fashion & Apparel", 1599.00),
    ("FA303", "Lightweight Running Sneakers", "Fashion & Apparel", 2499.00),
    ("FA304", "Canvas Everyday Backpack", "Fashion & Apparel", 1349.00),
    ("FA305", "Polarized UV Sunglasses", "Fashion & Apparel", 799.00),
    ("FA306", "Leather Minimalist Wallet", "Fashion & Apparel", 899.00),
    ("FA307", "Cotton Pullover Hoodie", "Fashion & Apparel", 1449.00),
    ("FA308", "Sports Ankle Socks Pack", "Fashion & Apparel", 349.00),
    ("BP401", "Vitamin C Face Serum 30ml", "Beauty & Personal Care", 599.00),
    ("BP402", "Hydrating Aloe Vera Gel", "Beauty & Personal Care", 299.00),
    ("BP403", "Matte Sunscreen SPF 50", "Beauty & Personal Care", 449.00),
    ("BP404", "Herbal Anti-Dandruff Shampoo", "Beauty & Personal Care", 399.00),
    ("BP405", "Electric Beard Trimmer", "Beauty & Personal Care", 1299.00),
    ("BP406", "Charcoal Peel-Off Face Mask", "Beauty & Personal Care", 349.00),
    ("BS501", "Hardcover Dotted Bullet Journal", "Books & Stationery", 399.00),
    ("BS502", "Fine Liner Gel Pen Set", "Books & Stationery", 249.00),
    ("BS503", "Data Analytics Handbook", "Books & Stationery", 799.00),
    ("BS504", "Acrylic Desk Calendar", "Books & Stationery", 449.00),
    ("BS505", "Sticky Note & Tab Combo", "Books & Stationery", 199.00),
    ("BS506", "Python & SQL Interview Guide", "Books & Stationery", 699.00),
]

COUNTRIES = ["India", "United Kingdom", "United Arab Emirates", "Singapore", "Germany"]
COUNTRY_WEIGHTS = [0.58, 0.16, 0.10, 0.09, 0.07]


def _random_date(rng: np.random.Generator, start: datetime, end: datetime) -> datetime:
    delta_days = (end - start).days
    day_offset = int(rng.integers(0, delta_days + 1))
    hour = int(rng.integers(8, 23))
    minute = int(rng.integers(0, 60))
    return start + timedelta(days=day_offset, hours=hour, minutes=minute)


def build_raw_transactions(seed: int = SEED) -> tuple[pd.DataFrame, dict]:
    """Generate clean base transactions and inject documented data-quality anomalies."""
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    invoice_counter = 500001
    refund_counter = 900001

    # Define customer archetypes (CustomerIDs 10001..11200 => 1200 customers)
    # Kept mutually distinct in recency/frequency behavior to reflect realistic retail tiers
    # while leaving high-frequency high-spend ultra-dormant ('Can't Lose Them') naturally at 0.
    archetypes = (
        [("champion", cid) for cid in range(10001, 10181)]          # 180
        + [("loyal", cid) for cid in range(10181, 10451)]           # 270
        + [("potential", cid) for cid in range(10451, 10701)]       # 250
        + [("new_one_order", cid) for cid in range(10701, 10861)]   # 160
        + [("at_risk", cid) for cid in range(10861, 11196)]         # 335
        + [("full_refund", cid) for cid in range(11196, 11201)]     # 5
    )

    purchase_records_for_refunds: list[dict] = []

    for arch, cid in archetypes:
        country = str(rng.choice(COUNTRIES, p=COUNTRY_WEIGHTS))

        if arch == "champion":
            n_orders = int(rng.integers(7, 15))
            win_start, win_end = datetime(2025, 2, 1), END_DATE
            must_have_recent = True
            qty_range = (2, 6)
        elif arch == "loyal":
            n_orders = int(rng.integers(4, 8))
            win_start, win_end = datetime(2025, 1, 15), END_DATE
            must_have_recent = True
            qty_range = (1, 5)
        elif arch == "potential":
            n_orders = int(rng.integers(2, 4))
            win_start, win_end = datetime(2025, 7, 1), END_DATE
            must_have_recent = False
            qty_range = (1, 3)
        elif arch == "new_one_order":
            n_orders = 1
            win_start, win_end = datetime(2025, 10, 15), END_DATE
            must_have_recent = False
            qty_range = (1, 2)
        elif arch == "at_risk":
            n_orders = int(rng.integers(1, 3))
            win_start, win_end = START_DATE, datetime(2025, 6, 15)
            must_have_recent = False
            qty_range = (1, 3)
        else:  # full_refund
            n_orders = 1
            win_start, win_end = datetime(2025, 5, 1), datetime(2025, 9, 30)
            must_have_recent = False
            qty_range = (1, 3)

        for order_idx in range(n_orders):
            inv_no = f"INV{invoice_counter}"
            invoice_counter += 1

            if must_have_recent and order_idx == n_orders - 1:
                inv_dt = _random_date(rng, datetime(2025, 10, 20), END_DATE)
            else:
                inv_dt = _random_date(rng, win_start, win_end)

            # Single-order buyers intentionally pick popular items to create natural score/amount ties
            if arch == "new_one_order":
                n_lines = 1
                item_indices = [int(rng.choice([0, 1, 8, 16, 24, 30]))]
            else:
                n_lines = int(rng.integers(1, 5))
                item_indices = rng.choice(len(PRODUCT_CATALOG), size=n_lines, replace=False)

            for idx in item_indices:
                stock, desc, cat, price = PRODUCT_CATALOG[int(idx)]
                qty = int(rng.integers(qty_range[0], qty_range[1] + 1))
                row = {
                    "InvoiceNo": inv_no,
                    "StockCode": stock,
                    "Description": desc,
                    "Category": cat,
                    "Quantity": qty,
                    "InvoiceDate": inv_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "UnitPrice": price,
                    "CustomerID": str(cid),
                    "Country": country,
                }
                rows.append(row)
                purchase_records_for_refunds.append(row)

            # For full_refund edge customers, issue a full refund invoice 3-10 days later
            if arch == "full_refund":
                ref_dt = inv_dt + timedelta(days=int(rng.integers(3, 11)))
                ref_inv = f"C{refund_counter}"
                refund_counter += 1
                for line in rows[-len(item_indices) :]:
                    rows.append(
                        {
                            "InvoiceNo": ref_inv,
                            "StockCode": line["StockCode"],
                            "Description": line["Description"],
                            "Category": line["Category"],
                            "Quantity": -int(line["Quantity"]),
                            "InvoiceDate": ref_dt.strftime("%Y-%m-%d %H:%M:%S"),
                            "UnitPrice": line["UnitPrice"],
                            "CustomerID": line["CustomerID"],
                            "Country": line["Country"],
                        }
                    )

    # Inject partial legitimate refunds (~3.0% of non-full-refund lines)
    eligible_for_partial = [
        r for r in purchase_records_for_refunds if int(r["CustomerID"]) < 11196
    ]
    partial_idx = rng.choice(len(eligible_for_partial), size=360, replace=False)
    for i in partial_idx:
        src = eligible_for_partial[int(i)]
        src_dt = datetime.strptime(src["InvoiceDate"], "%Y-%m-%d %H:%M:%S")
        ref_dt = min(END_DATE, src_dt + timedelta(days=int(rng.integers(2, 16))))
        ref_qty = -1 if int(src["Quantity"]) == 1 else -int(rng.integers(1, int(src["Quantity"])))
        ref_inv = f"C{refund_counter}"
        refund_counter += 1
        rows.append(
            {
                "InvoiceNo": ref_inv,
                "StockCode": src["StockCode"],
                "Description": src["Description"],
                "Category": src["Category"],
                "Quantity": ref_qty,
                "InvoiceDate": ref_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "UnitPrice": src["UnitPrice"],
                "CustomerID": src["CustomerID"],
                "Country": src["Country"],
            }
        )

    df = pd.DataFrame(rows)
    base_clean_and_refund_count = len(df)

    # --- Inject Data-Quality Issues (tracked in manifest) ---
    # 1. Missing CustomerID rows (guest checkouts)
    guest_rows = df.sample(n=300, random_state=seed).copy()
    guest_rows["InvoiceNo"] = [f"INV{invoice_counter + i}" for i in range(len(guest_rows))]
    invoice_counter += len(guest_rows)
    guest_rows["CustomerID"] = np.nan

    # 2. Invalid CustomerID formats
    bad_cid_rows = df.sample(n=35, random_state=seed + 1).copy()
    bad_cid_rows["InvoiceNo"] = [f"INV{invoice_counter + i}" for i in range(len(bad_cid_rows))]
    invoice_counter += len(bad_cid_rows)
    bad_tokens = ["INVALID", "CUST-ERR", "00000", "-99", "UNKNOWN"]
    bad_cid_rows["CustomerID"] = [bad_tokens[i % len(bad_tokens)] for i in range(len(bad_cid_rows))]

    # 3. Invalid / future InvoiceDate rows
    bad_date_rows = df.sample(n=40, random_state=seed + 2).copy()
    bad_date_rows["InvoiceNo"] = [f"INV{invoice_counter + i}" for i in range(len(bad_date_rows))]
    invoice_counter += len(bad_date_rows)
    bad_dates = ["2025-13-45 10:00:00", "N/A", "TBD", "2099-01-01 00:00:00"]
    bad_date_rows["InvoiceDate"] = [bad_dates[i % len(bad_dates)] for i in range(len(bad_date_rows))]

    # 4. Zero or negative UnitPrice rows
    bad_price_rows = df.sample(n=55, random_state=seed + 3).copy()
    bad_price_rows["InvoiceNo"] = [f"INV{invoice_counter + i}" for i in range(len(bad_price_rows))]
    invoice_counter += len(bad_price_rows)
    bad_price_rows["UnitPrice"] = [0.0 if i % 2 == 0 else -150.0 for i in range(len(bad_price_rows))]

    # 5. Non-refund corrupted Quantity <= 0 (without 'C' prefix)
    bad_qty_rows = df[~df["InvoiceNo"].str.startswith("C")].sample(n=30, random_state=seed + 4).copy()
    bad_qty_rows["InvoiceNo"] = [f"INV{invoice_counter + i}" for i in range(len(bad_qty_rows))]
    invoice_counter += len(bad_qty_rows)
    bad_qty_rows["Quantity"] = [0 if i % 2 == 0 else -2 for i in range(len(bad_qty_rows))]

    df_all = pd.concat(
        [df, guest_rows, bad_cid_rows, bad_date_rows, bad_price_rows, bad_qty_rows],
        ignore_index=True,
    )

    # 6. Missing Description (recoverable via StockCode during cleaning)
    valid_mask = ~df_all["InvoiceNo"].isin(
        pd.concat([guest_rows, bad_cid_rows, bad_date_rows, bad_price_rows, bad_qty_rows])["InvoiceNo"]
    )
    missing_desc_idx = df_all[valid_mask].sample(n=65, random_state=seed + 5).index
    df_all.loc[missing_desc_idx, "Description"] = np.nan

    # 7. Inconsistent whitespace & casing on Description, Category, Country, and CustomerID
    text_mess_idx = df_all[valid_mask].sample(n=450, random_state=seed + 6).index
    for k, idx in enumerate(text_mess_idx):
        if k % 3 == 0:
            df_all.loc[idx, "Country"] = f"  {str(df_all.loc[idx, 'Country']).lower()}  "
        elif k % 3 == 1:
            country_val = str(df_all.loc[idx, "Country"])
            df_all.loc[idx, "Country"] = "U.K." if country_val == "United Kingdom" else f"{country_val.upper()} "
        else:
            df_all.loc[idx, "Category"] = f" {str(df_all.loc[idx, 'Category']).lower()} "
        if pd.notna(df_all.loc[idx, "Description"]):
            df_all.loc[idx, "Description"] = f"  {str(df_all.loc[idx, 'Description']).lower()} "
        if pd.notna(df_all.loc[idx, "CustomerID"]):
            df_all.loc[idx, "CustomerID"] = f" {df_all.loc[idx, 'CustomerID']} "

    # 8. Exact duplicate lines (180 cloned rows)
    dup_rows = df_all[valid_mask].sample(n=180, random_state=seed + 7).copy()
    df_all = pd.concat([df_all, dup_rows], ignore_index=True)

    # Shuffle deterministically so anomalies appear throughout the file
    df_all = df_all.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    manifest = {
        "seed": seed,
        "generated_at": datetime(2026, 1, 2, 10, 0, 0).isoformat(),
        "date_window": {"start": START_DATE.strftime("%Y-%m-%d"), "end": END_DATE.strftime("%Y-%m-%d")},
        "currency": "INR",
        "total_raw_rows": int(len(df_all)),
        "base_valid_and_refund_rows": int(base_clean_and_refund_count),
        "unique_seeded_customers": 1200,
        "injected_issues": {
            "exact_duplicate_rows": 180,
            "missing_customer_id": 300,
            "invalid_customer_id_format": 35,
            "invalid_or_out_of_window_dates": 40,
            "zero_or_negative_unit_price": 55,
            "non_refund_non_positive_quantity": 30,
            "missing_description": 65,
            "inconsistent_text_formatting": 450,
            "refund_invoice_lines": int(df["InvoiceNo"].str.startswith("C").sum()),
            "single_order_customers_seeded": 160,
            "full_refund_net_zero_customers_seeded": 5,
        },
    }
    return df_all, manifest


def main() -> None:
    raw_dir = Path(__file__).resolve().parent.parent / "data/raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    df_raw, manifest = build_raw_transactions(SEED)
    csv_path = raw_dir / "online_retail_transactions_raw.csv"
    manifest_path = raw_dir / "dataset_manifest.json"

    df_raw.to_csv(csv_path, index=False)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Generated {csv_path} with {len(df_raw):,} rows and {df_raw.shape[1]} columns.")
    print(f"Saved manifest to {manifest_path}.")


if __name__ == "__main__":
    main()
