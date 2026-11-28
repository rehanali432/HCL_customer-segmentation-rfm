"""Generate a clean Star Schema ER diagram image for documentation and reports."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def draw_table_box(ax, x, y, w, h, title, rows, header_color="#1F4E78", body_color="#F8FAFC"):
    header_h = 0.55
    body = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=body_color, edgecolor="#334155", linewidth=1.3, zorder=2
    )
    header = FancyBboxPatch(
        (x, y + h - header_h), w, header_h, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=header_color, edgecolor="#1E293B", linewidth=1.3, zorder=3
    )
    ax.add_patch(body)
    ax.add_patch(header)
    ax.text(x + w / 2, y + h - header_h / 2, title, color="white", fontsize=10.5,
            fontweight="bold", ha="center", va="center", zorder=4)

    start_y = y + h - header_h - 0.32
    step = (h - header_h - 0.25) / max(len(rows), 1)
    for i, line in enumerate(rows):
        weight = "bold" if line.startswith("PK") or line.startswith("FK") else "normal"
        color = "#0F172A" if weight == "normal" else "#1E3A8A"
        ax.text(x + 0.16, start_y - i * step, line, color=color, fontsize=8.4,
                fontfamily="monospace", fontweight=weight, ha="left", va="center", zorder=4)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "docs/images"
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 8.5), dpi=200)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(7.0, 8.15, "Retail RFM Analytics — Star Schema ER Diagram",
            fontsize=15, fontweight="bold", color="#0F172A", ha="center", va="center")
    ax.text(7.0, 7.82, "Dimensions: dim_customer, dim_product, dim_date, dim_segment  |  Facts: fact_transactions, fact_customer_rfm",
            fontsize=9.5, color="#475569", ha="center", va="center")

    # Left: Dimensions
    draw_table_box(
        ax, 0.4, 5.2, 3.6, 2.2, "dim_date",
        [
            "PK  date_key (INT YYYYMMDD)",
            "    full_date (DATE)",
            "    year_num, quarter_num",
            "    month_num, month_name",
            "    day_of_week, is_weekend",
        ],
        header_color="#2563EB",
    )

    draw_table_box(
        ax, 0.4, 2.5, 3.6, 2.1, "dim_product",
        [
            "PK  stock_code (VARCHAR)",
            "    description (VARCHAR)",
            "    category (VARCHAR)",
            "    standard_unit_price",
        ],
        header_color="#2563EB",
    )

    draw_table_box(
        ax, 5.1, 0.35, 3.8, 2.0, "dim_customer",
        [
            "PK  customer_id (VARCHAR)",
            "    country (VARCHAR)",
            "    first_purchase_date",
        ],
        header_color="#2563EB",
    )

    # Center: fact_transactions
    draw_table_box(
        ax, 5.0, 3.3, 4.0, 4.0, "fact_transactions",
        [
            "PK  transaction_id (INT)",
            "    invoice_no (VARCHAR)",
            "FK  customer_id -> dim_customer",
            "FK  stock_code  -> dim_product",
            "FK  date_key    -> dim_date",
            "    invoice_timestamp",
            "    quantity, unit_price",
            "    line_total (INR)",
            "    is_refund (0/1)",
        ],
        header_color="#0F766E",
        body_color="#F0FDFA",
    )

    # Right: fact_customer_rfm & dim_segment
    draw_table_box(
        ax, 9.9, 3.4, 3.7, 3.9, "fact_customer_rfm",
        [
            "PK/FK customer_id -> dim_customer",
            "      last_purchase_date",
            "      recency_days (INT)",
            "      frequency_orders (INT)",
            "      monetary_net (INR)",
            "      r_score, f_score, m_score",
            "      rfm_code, rfm_avg_score",
            "FK    segment_id -> dim_segment",
        ],
        header_color="#0F766E",
        body_color="#F0FDFA",
    )

    draw_table_box(
        ax, 9.9, 0.35, 3.7, 2.2, "dim_segment",
        [
            "PK  segment_id (INT)",
            "    segment_name (UNIQUE)",
            "    segment_description",
            "    action_strategy",
            "    sort_order (INT)",
        ],
        header_color="#2563EB",
    )

    arrow_kw = dict(arrowstyle="-|>", color="#475569", lw=1.6, shrinkA=2, shrinkB=2)
    # dim_date -> fact_transactions
    ax.annotate("", xy=(5.0, 6.1), xytext=(4.0, 6.3), arrowprops=arrow_kw)
    ax.text(4.48, 6.38, "1 : *", fontsize=9, fontweight="bold", color="#334155")

    # dim_product -> fact_transactions
    ax.annotate("", xy=(5.0, 4.5), xytext=(4.0, 3.7), arrowprops=arrow_kw)
    ax.text(4.35, 4.3, "1 : *", fontsize=9, fontweight="bold", color="#334155")

    # dim_customer -> fact_transactions
    ax.annotate("", xy=(7.0, 3.3), xytext=(7.0, 2.35), arrowprops=arrow_kw)
    ax.text(7.15, 2.82, "1 : *", fontsize=9, fontweight="bold", color="#334155")

    # dim_customer -> fact_customer_rfm (orthogonal elbow through open gap x=9.4)
    ax.plot([8.92, 9.4, 9.4], [1.65, 1.65, 4.05], color="#475569", lw=1.6, zorder=1)
    ax.annotate("", xy=(9.9, 4.05), xytext=(9.38, 4.05), arrowprops=arrow_kw)
    ax.text(9.04, 2.95, "1 : 1", fontsize=9, fontweight="bold", color="#334155")

    # dim_segment -> fact_customer_rfm
    ax.annotate("", xy=(11.75, 3.4), xytext=(11.75, 2.55), arrowprops=arrow_kw)
    ax.text(11.9, 2.95, "1 : *", fontsize=9, fontweight="bold", color="#334155")

    out_path = out_dir / "star_schema_er.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved ER diagram to {out_path}")


if __name__ == "__main__":
    main()
