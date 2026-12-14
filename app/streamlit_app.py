"""Interactive Streamlit Dashboard for Hotel Booking and Cancellation Analysis.

Features:
    - Sidebar filters: Arrival Month, Booking Channel, Lead-Time Band
    - 4 KPI tiles: Total Bookings, Cancellation Rate (%), ADR (Non-Cancelled),
      and Realised Revenue
    - 3 charts: Monthly Trend, Channel Cancellation Rate, Lead-Time Band Risk
    - Synthetic data disclaimer caption
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

BAND_ORDER = ["0-7", "8-30", "31-90", "91-180", "181+"]

st.set_page_config(
    page_title="Hotel Booking & Cancellation Dashboard",
    layout="wide",
)


@st.cache_data
def load_clean_data() -> pd.DataFrame:
    """Load and join cleaned star-schema CSVs from data/clean/."""
    root = Path(__file__).resolve().parent.parent
    clean_dir = root / "data" / "clean"

    fact = pd.read_csv(clean_dir / "fact_bookings.csv")
    dim_channel = pd.read_csv(clean_dir / "dim_channel.csv")
    dim_date = pd.read_csv(clean_dir / "dim_date.csv")
    dim_guest = pd.read_csv(clean_dir / "dim_guest.csv")

    df = (
        fact.merge(dim_channel[["channel_id", "channel_name"]], on="channel_id", how="left")
        .merge(dim_date[["date_key", "year_month"]], left_on="arrival_date_key", right_on="date_key", how="left")
        .merge(dim_guest[["guest_id", "guest_type", "country"]], on="guest_id", how="left")
    )
    df["is_cancelled"] = (df["booking_status"] == "Cancelled").astype(int)
    df["booking_revenue"] = df["daily_rate"] * df["nights"]
    df["realised_revenue"] = df["booking_revenue"].where(df["booking_status"] != "Cancelled", 0.0)
    df["non_cancelled_nights"] = df["nights"].where(df["booking_status"] != "Cancelled", 0)
    df["lead_time_band"] = pd.Categorical(df["lead_time_band"], categories=BAND_ORDER, ordered=True)
    return df


def main() -> None:
    """Render the Streamlit dashboard."""
    st.title("Hotel Booking and Cancellation Analysis")
    st.caption(
        "Note: All figures are computed from synthetic hotel booking data (seed = 42) "
        "and do not represent real-world hospitality performance."
    )

    df = load_clean_data()

    # Sidebar filters
    st.sidebar.header("Filters")
    months = sorted(df["year_month"].unique().tolist())
    channels = sorted(df["channel_name"].unique().tolist())
    bands = [b for b in BAND_ORDER if b in df["lead_time_band"].astype(str).unique()]

    selected_months = st.sidebar.multiselect("Arrival Month", options=months, default=months)
    selected_channels = st.sidebar.multiselect("Booking Channel", options=channels, default=channels)
    selected_bands = st.sidebar.multiselect("Lead-Time Band", options=bands, default=bands)

    filtered = df[
        df["year_month"].isin(selected_months)
        & df["channel_name"].isin(selected_channels)
        & df["lead_time_band"].astype(str).isin(selected_bands)
    ]

    if filtered.empty:
        st.warning("No bookings match the selected filters. Please select at least one option per filter.")
        return

    # 4 KPI tiles
    total_bookings = len(filtered)
    cancelled_bookings = int(filtered["is_cancelled"].sum())
    cancel_rate = (cancelled_bookings * 100.0 / total_bookings) if total_bookings else 0.0
    realised_rev = float(filtered["realised_revenue"].sum())
    non_cancel_nights = float(filtered["non_cancelled_nights"].sum())
    adr = (realised_rev / non_cancel_nights) if non_cancel_nights > 0 else 0.0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Bookings", f"{total_bookings:,}")
    col2.metric("Cancellation Rate", f"{cancel_rate:.2f}%")
    col3.metric("ADR (Non-Cancelled)", f"${adr:,.2f}")
    col4.metric("Realised Revenue", f"${realised_rev:,.0f}")

    st.divider()

    # Chart 1: Monthly Cancellation Rate Trend
    monthly = (
        filtered.groupby("year_month", as_index=False)
        .agg(total_bookings=("booking_id", "count"), cancelled=("is_cancelled", "sum"))
        .sort_values("year_month")
    )
    monthly["cancel_rate"] = monthly["cancelled"] * 100.0 / monthly["total_bookings"]

    st.subheader("1. Monthly Cancellation Rate Trend")
    fig1, ax1 = plt.subplots(figsize=(10, 3.6))
    ax1.plot(monthly["year_month"], monthly["cancel_rate"], marker="o", color="#c0392b", linewidth=2)
    ax1.set_ylabel("Cancellation Rate (%)")
    ax1.set_xlabel("Arrival Month")
    ax1.tick_params(axis="x", rotation=45)
    ax1.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

    # Charts 2 and 3 side by side
    left, right = st.columns(2)

    with left:
        st.subheader("2. Cancellation Rate by Channel")
        ch_df = (
            filtered.groupby("channel_name", as_index=False)
            .agg(total_bookings=("booking_id", "count"), cancelled=("is_cancelled", "sum"))
        )
        ch_df["cancel_rate"] = ch_df["cancelled"] * 100.0 / ch_df["total_bookings"]
        ch_df = ch_df.sort_values("cancel_rate", ascending=True)

        fig2, ax2 = plt.subplots(figsize=(6, 4))
        ax2.barh(ch_df["channel_name"], ch_df["cancel_rate"], color="#3474a8")
        ax2.set_xlabel("Cancellation Rate (%)")
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    with right:
        st.subheader("3. Cancellation Rate by Lead-Time Band")
        band_df = (
            filtered.groupby("lead_time_band", as_index=False, observed=True)
            .agg(total_bookings=("booking_id", "count"), cancelled=("is_cancelled", "sum"))
        )
        band_df["cancel_rate"] = band_df["cancelled"] * 100.0 / band_df["total_bookings"]

        fig3, ax3 = plt.subplots(figsize=(6, 4))
        ax3.bar(band_df["lead_time_band"].astype(str), band_df["cancel_rate"], color="#e67e22")
        ax3.set_ylabel("Cancellation Rate (%)")
        ax3.set_xlabel("Lead-Time Band (Days)")
        ax3.grid(axis="y", linestyle="--", alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)


if __name__ == "__main__":
    main()
