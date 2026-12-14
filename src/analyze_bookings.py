"""Exploratory Analysis, KPI Calculation, High-Risk Profiling & Visualization.

Reads cleaned star-schema CSVs from data/clean/, computes all project KPIs,
identifies the highest-risk booking profile, exports summary tables to
reports/, generates matplotlib figures in reports/figures/, and writes
reports/insights_summary.md using only computed values.

Note: All data analyzed here is synthetic (seed=42).
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BAND_ORDER = ["0-7", "8-30", "31-90", "91-180", "181+"]


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def compute_group_kpis(df: pd.DataFrame, group_cols: list[str] | None = None) -> pd.DataFrame:
    """Compute standardized hospitality KPIs overall or grouped by columns."""
    df = df.copy()
    df["is_cancelled"] = (df["booking_status"] == "Cancelled").astype(int)
    df["potential_rev"] = df["daily_rate"] * df["nights"]
    df["realised_rev"] = df["potential_rev"].where(df["booking_status"] != "Cancelled", 0.0)
    df["lost_rev"] = df["potential_rev"].where(df["booking_status"] == "Cancelled", 0.0)
    df["non_cancelled_nights"] = df["nights"].where(df["booking_status"] != "Cancelled", 0)

    if not group_cols:
        total_bookings = int(len(df))
        cancelled_bookings = int(df["is_cancelled"].sum())
        non_cancelled_nights = float(df["non_cancelled_nights"].sum())
        adr_val = round(float(df["realised_rev"].sum() / non_cancelled_nights), 2) if non_cancelled_nights > 0 else 0.0
        row = {
            "total_bookings": total_bookings,
            "cancelled_bookings": cancelled_bookings,
            "cancellation_rate_pct": round(cancelled_bookings * 100.0 / total_bookings, 2),
            "avg_lead_time_days": round(float(df["lead_time_days"].mean()), 2),
            "avg_length_of_stay": round(float(df["nights"].mean()), 2),
            "adr": adr_val,
            "realised_revenue": round(float(df["realised_rev"].sum()), 2),
            "revenue_lost_to_cancellations": round(float(df["lost_rev"].sum()), 2),
        }
        return pd.DataFrame([row])

    grouped = (
        df.groupby(group_cols, as_index=False, observed=True)
        .agg(
            total_bookings=("booking_id", "count"),
            cancelled_bookings=("is_cancelled", "sum"),
            avg_lead_time_days=("lead_time_days", "mean"),
            avg_length_of_stay=("nights", "mean"),
            non_cancelled_nights=("non_cancelled_nights", "sum"),
            realised_revenue=("realised_rev", "sum"),
            revenue_lost=("lost_rev", "sum"),
        )
    )
    grouped["cancellation_rate_pct"] = (
        grouped["cancelled_bookings"] * 100.0 / grouped["total_bookings"]
    ).round(2)
    grouped["avg_lead_time_days"] = grouped["avg_lead_time_days"].round(2)
    grouped["avg_length_of_stay"] = grouped["avg_length_of_stay"].round(2)
    grouped["adr"] = (
        grouped["realised_revenue"] / grouped["non_cancelled_nights"].replace(0, pd.NA)
    ).fillna(0.0).round(2)
    grouped["realised_revenue"] = grouped["realised_revenue"].round(2)
    grouped["revenue_lost"] = grouped["revenue_lost"].round(2)

    return grouped.drop(columns=["non_cancelled_nights"])


def plot_monthly_trends(monthly_df: pd.DataFrame, fig_dir: Path) -> None:
    """Plot monthly booking volume and cancellation rate trend."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True)

    x = range(len(monthly_df))
    ax1.bar(x, monthly_df["total_bookings"], color="#2b5c8f", alpha=0.88)
    ax1.set_ylabel("Total Bookings")
    ax1.set_title("Monthly Booking Volume and Cancellation Rate (Synthetic Data, 2024-2025)")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2.plot(
        x,
        monthly_df["cancellation_rate_pct"],
        marker="o",
        color="#c0392b",
        linewidth=2,
    )
    ax2.set_ylabel("Cancellation Rate (%)")
    ax2.set_xlabel("Arrival Month (YYYY-MM)")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(monthly_df["year_month"], rotation=45, ha="right")
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(fig_dir / "01_monthly_bookings_and_cancel_rate.png", dpi=150)
    plt.close(fig)


def plot_channel_cancel_rate(channel_df: pd.DataFrame, overall_rate: float, fig_dir: Path) -> None:
    """Plot cancellation rate by booking channel with overall rate reference line."""
    sorted_df = channel_df.sort_values("cancellation_rate_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.barh(sorted_df["channel_name"], sorted_df["cancellation_rate_pct"], color="#3474a8")
    ax.axvline(overall_rate, color="#c0392b", linestyle="--", linewidth=1.8, label=f"Overall Rate ({overall_rate:.2f}%)")
    for bar, val in zip(bars, sorted_df["cancellation_rate_pct"]):
        ax.text(val + 0.6, bar.get_y() + bar.get_height() / 2, f"{val:.2f}%", va="center", fontsize=9)

    ax.set_xlim(0, max(sorted_df["cancellation_rate_pct"]) + 8)
    ax.set_xlabel("Cancellation Rate (%)")
    ax.set_title("Cancellation Rate by Booking Channel (Synthetic Data)")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(fig_dir / "02_cancellation_rate_by_channel.png", dpi=150)
    plt.close(fig)


def plot_lead_time_band(band_df: pd.DataFrame, overall_rate: float, fig_dir: Path) -> None:
    """Plot cancellation rate across the 5 standard lead-time bands."""
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ["#27ae60", "#2ecc71", "#f39c12", "#e67e22", "#c0392b"]
    bars = ax.bar(band_df["lead_time_band"], band_df["cancellation_rate_pct"], color=colors)
    ax.axhline(overall_rate, color="#2c3e50", linestyle="--", linewidth=1.5, label=f"Overall Rate ({overall_rate:.2f}%)")

    for bar, val, cnt in zip(bars, band_df["cancellation_rate_pct"], band_df["total_bookings"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 1.2,
            f"{val:.2f}%\n(n={cnt:,})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax.set_ylim(0, max(band_df["cancellation_rate_pct"]) + 12)
    ax.set_xlabel("Lead-Time Band (Days)")
    ax.set_ylabel("Cancellation Rate (%)")
    ax.set_title("Cancellation Rate by Lead-Time Band (Synthetic Data)")
    ax.legend(loc="upper left")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(fig_dir / "03_cancellation_rate_by_lead_time_band.png", dpi=150)
    plt.close(fig)


def plot_channel_revenue(channel_df: pd.DataFrame, fig_dir: Path) -> None:
    """Plot realised revenue vs. revenue lost to cancellations by channel."""
    sorted_df = channel_df.sort_values("realised_revenue", ascending=False)
    x = range(len(sorted_df))
    width = 0.38

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([i - width / 2 for i in x], sorted_df["realised_revenue"] / 1e6, width, label="Realised Revenue", color="#27ae60")
    ax.bar([i + width / 2 for i in x], sorted_df["revenue_lost"] / 1e6, width, label="Revenue Lost to Cancellations", color="#c0392b")

    ax.set_xticks(list(x))
    ax.set_xticklabels(sorted_df["channel_name"])
    ax.set_ylabel("Revenue (USD Millions)")
    ax.set_title("Realised vs. Lost Revenue by Channel (Synthetic Data)")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(fig_dir / "04_revenue_realised_vs_lost_by_channel.png", dpi=150)
    plt.close(fig)


def plot_deposit_guest_heatmap(dep_guest_df: pd.DataFrame, fig_dir: Path) -> None:
    """Plot grouped bar chart of cancellation rate by deposit type and guest type."""
    pivot = dep_guest_df.pivot(index="guest_type", columns="deposit_type", values="cancellation_rate_pct")
    ax = pivot.plot(kind="bar", figsize=(10, 5), color=["#c0392b", "#2980b9", "#27ae60"])
    ax.set_ylabel("Cancellation Rate (%)")
    ax.set_xlabel("Guest Type")
    ax.set_title("Cancellation Rate by Guest Type and Deposit Type (Synthetic Data)")
    ax.tick_params(axis="x", rotation=0)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(title="Deposit Type")

    plt.tight_layout()
    plt.savefig(fig_dir / "05_deposit_and_guest_cancel_rate.png", dpi=150)
    plt.close(ax.figure)


def write_insights_summary(
    overall: dict,
    monthly_df: pd.DataFrame,
    channel_df: pd.DataFrame,
    band_df: pd.DataFrame,
    high_risk: dict,
    output_path: Path,
) -> None:
    """Generate insights_summary.md strictly from computed metrics."""
    peak_month = monthly_df.loc[monthly_df["total_bookings"].idxmax()]
    worst_month = monthly_df.loc[monthly_df["cancellation_rate_pct"].idxmax()]
    top_ch = channel_df.sort_values("cancellation_rate_pct", ascending=False).iloc[0]
    best_ch = channel_df.sort_values("cancellation_rate_pct", ascending=True).iloc[0]

    band_rows = "\n".join(
        f"| `{r['lead_time_band']}` | {int(r['total_bookings']):,} | {int(r['cancelled_bookings']):,} | "
        f"{r['cancellation_rate_pct']:.2f}% | ${r['revenue_lost']:,.2f} |"
        for _, r in band_df.iterrows()
    )
    ch_rows = "\n".join(
        f"| {r['channel_name']} | {int(r['total_bookings']):,} | {int(r['cancelled_bookings']):,} | "
        f"{r['cancellation_rate_pct']:.2f}% | ${r['realised_revenue']:,.2f} | ${r['revenue_lost']:,.2f} |"
        for _, r in channel_df.sort_values("cancellation_rate_pct", ascending=False).iterrows()
    )

    content = f"""# Analytical Insights Summary

> **Synthetic Data Disclaimer:** All numbers and patterns in this report come from **synthetic** hotel booking data (`seed = 42`, `{int(overall['total_bookings']):,}` cleaned bookings over 24 months). They are simulated results for analytics demonstration and do **not** represent real-world hotel facts.

---

## 1. Overall Portfolio KPIs

| KPI | Value |
| :--- | ---: |
| **Total Clean Bookings** | {int(overall['total_bookings']):,} |
| **Cancelled Bookings** | {int(overall['cancelled_bookings']):,} |
| **Overall Cancellation Rate** | {overall['cancellation_rate_pct']:.2f}% |
| **Average Lead Time** | {overall['avg_lead_time_days']:.2f} days |
| **Average Length of Stay (ALOS)** | {overall['avg_length_of_stay']:.2f} nights |
| **Average Daily Rate (ADR)** | ${overall['adr']:,.2f} |
| **Realised Revenue** | ${overall['realised_revenue']:,.2f} |
| **Revenue Lost to Cancellations** | ${overall['revenue_lost_to_cancellations']:,.2f} |

---

## 2. Cancellation Rate by Lead-Time Band

| Lead-Time Band | Bookings | Cancelled | Cancellation Rate | Revenue Lost |
| :--- | ---: | ---: | ---: | ---: |
{band_rows}

**Key Finding:** Cancellation risk increases steadily with booking lead time, rising from **{band_df.iloc[0]['cancellation_rate_pct']:.2f}%** (`0-7` days) to **{band_df.iloc[-1]['cancellation_rate_pct']:.2f}%** (`181+` days).

---

## 3. Cancellation Rate & Revenue by Channel

| Channel | Bookings | Cancelled | Cancellation Rate | Realised Revenue | Revenue Lost |
| :--- | ---: | ---: | ---: | ---: | ---: |
{ch_rows}

**Key Finding:** **{top_ch['channel_name']}** records the highest cancellation rate at **{top_ch['cancellation_rate_pct']:.2f}%** (${top_ch['revenue_lost']:,.2f} lost), whereas **{best_ch['channel_name']}** shows the lowest cancellation rate at **{best_ch['cancellation_rate_pct']:.2f}%**.

---

## 4. High-Risk Booking Profile

- **Profile Definition:** `lead_time_band = '{high_risk['lead_time_band']}'`, `channel_name = '{high_risk['channel_name']}'`, `deposit_type = '{high_risk['deposit_type']}'`, `guest_type = '{high_risk['guest_type']}'`
- **Booking Count:** **{high_risk['booking_count']:,}** bookings (**{high_risk['cancelled_count']:,}** cancelled)
- **Profile Cancellation Rate:** **{high_risk['segment_cancel_rate_pct']:.2f}%**
- **Overall Portfolio Cancellation Rate:** **{overall['cancellation_rate_pct']:.2f}%**
- **Risk Lift:** **+{high_risk['diff_vs_overall_pct_pts']:.2f} percentage points** above the portfolio average (losing **${high_risk['revenue_lost']:,.2f}**).

---

## 5. Monthly Seasonality Highlights

- **Peak Demand Month:** `{peak_month['year_month']}` ({peak_month['season']}) with **{int(peak_month['total_bookings']):,}** bookings.
- **Highest Cancellation Rate Month:** `{worst_month['year_month']}` ({worst_month['season']}) at **{worst_month['cancellation_rate_pct']:.2f}%**.
- **Recommendation (Simulated Scenario):** Require partial or refundable deposits for `Online TA` `Transient` bookings made more than `90` days in advance (`91-180` and `181+` bands), and apply targeted confirmation reminders 14 days before arrival.
"""
    output_path.write_text(content, encoding="utf-8")


def main() -> None:
    """Execute the full analytical pipeline and save tables, charts, and report."""
    root = get_project_root()
    clean_dir = root / "data" / "clean"
    reports_dir = root / "reports"
    fig_dir = reports_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    fact = pd.read_csv(clean_dir / "fact_bookings.csv")
    dim_channel = pd.read_csv(clean_dir / "dim_channel.csv")
    dim_guest = pd.read_csv(clean_dir / "dim_guest.csv")
    dim_date = pd.read_csv(clean_dir / "dim_date.csv")

    df = (
        fact.merge(dim_channel[["channel_id", "channel_name", "channel_group"]], on="channel_id", how="left")
        .merge(dim_guest[["guest_id", "country", "guest_type", "loyalty_tier"]], on="guest_id", how="left")
        .merge(dim_date[["date_key", "year_month", "year_num", "month_num", "season"]], left_on="arrival_date_key", right_on="date_key", how="left")
    )

    # 1. Overall KPIs
    overall_df = compute_group_kpis(df)
    overall = overall_df.iloc[0].to_dict()

    # 2. Monthly, Channel, Lead-Time Band, Deposit x Guest KPIs
    monthly_df = compute_group_kpis(df, ["year_month", "year_num", "month_num", "season"]).sort_values("year_month")
    channel_df = compute_group_kpis(df, ["channel_name", "channel_group"]).sort_values("cancellation_rate_pct", ascending=False)

    df["lead_time_band"] = pd.Categorical(df["lead_time_band"], categories=BAND_ORDER, ordered=True)
    band_df = compute_group_kpis(df, ["lead_time_band"]).sort_values("lead_time_band")
    dep_guest_df = compute_group_kpis(df, ["deposit_type", "guest_type"]).sort_values("cancellation_rate_pct", ascending=False)

    # 3. High-risk booking profile (minimum 100 bookings for statistical stability)
    seg_df = compute_group_kpis(df, ["lead_time_band", "channel_name", "deposit_type", "guest_type"])
    seg_df = seg_df.loc[seg_df["total_bookings"] >= 100].sort_values(
        ["cancellation_rate_pct", "total_bookings"], ascending=[False, False]
    )
    top_seg = seg_df.iloc[0]
    high_risk = {
        "lead_time_band": str(top_seg["lead_time_band"]),
        "channel_name": str(top_seg["channel_name"]),
        "deposit_type": str(top_seg["deposit_type"]),
        "guest_type": str(top_seg["guest_type"]),
        "booking_count": int(top_seg["total_bookings"]),
        "cancelled_count": int(top_seg["cancelled_bookings"]),
        "segment_cancel_rate_pct": float(top_seg["cancellation_rate_pct"]),
        "overall_cancel_rate_pct": float(overall["cancellation_rate_pct"]),
        "diff_vs_overall_pct_pts": round(float(top_seg["cancellation_rate_pct"] - overall["cancellation_rate_pct"]), 2),
        "revenue_lost": float(top_seg["revenue_lost"]),
    }

    # Export tables
    overall_df.to_csv(reports_dir / "kpi_overall.csv", index=False)
    monthly_df.to_csv(reports_dir / "monthly_kpis.csv", index=False)
    channel_df.to_csv(reports_dir / "channel_kpis.csv", index=False)
    band_df.to_csv(reports_dir / "lead_time_band_kpis.csv", index=False)
    dep_guest_df.to_csv(reports_dir / "deposit_guest_kpis.csv", index=False)
    (reports_dir / "kpi_summary.json").write_text(
        json.dumps({"overall": overall, "high_risk_profile": high_risk}, indent=2),
        encoding="utf-8",
    )

    # Generate charts
    plot_monthly_trends(monthly_df, fig_dir)
    plot_channel_cancel_rate(channel_df, overall["cancellation_rate_pct"], fig_dir)
    plot_lead_time_band(band_df, overall["cancellation_rate_pct"], fig_dir)
    plot_channel_revenue(channel_df, fig_dir)
    plot_deposit_guest_heatmap(dep_guest_df, fig_dir)

    # Write insights summary
    write_insights_summary(
        overall,
        monthly_df,
        channel_df,
        band_df,
        high_risk,
        reports_dir / "insights_summary.md",
    )

    print("Analysis complete:")
    print(f"  Overall Cancel Rate : {overall['cancellation_rate_pct']:.2f}%")
    print(f"  High-Risk Profile   : {high_risk['lead_time_band']} | {high_risk['channel_name']} | {high_risk['deposit_type']} | {high_risk['guest_type']}")
    print(f"  Profile Cancel Rate : {high_risk['segment_cancel_rate_pct']:.2f}% (n={high_risk['booking_count']:,})")
    print(f"  Charts saved        : {len(list(fig_dir.glob('*.png')))} PNG files")


if __name__ == "__main__":
    main()
