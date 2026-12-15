"""Interactive Executive Dashboard for Hotel Booking and Cancellation Analysis.

Features:
    - Custom CSS styling (hero banner, styled KPI cards, pill badges, clean layout)
    - Sidebar filters: Arrival Month, Booking Channel, Lead-Time Band
    - 4 styled KPI tiles (Total Bookings, Cancellation Rate, ADR Non-Cancelled, Realised Revenue)
    - Interactive Altair charts with rich tooltips + 3 analytical tabs
    - Synthetic data disclaimer caption
"""

from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

BAND_ORDER = ["0-7", "8-30", "31-90", "91-180", "181+"]

st.set_page_config(
    page_title="Hotel Booking & Cancellation Analytics",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    /* Global background and typography */
    .stApp {
        background: linear-gradient(180deg, #0b1120 0%, #0f172a 100%);
        color: #e2e8f0;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #1e293b 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }
    /* Hero Banner */
    .hero-card {
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 55%, #134e4a 100%);
        border: 1px solid rgba(96, 165, 250, 0.28);
        border-radius: 16px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.1rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.96rem;
        color: #cbd5e1;
        margin: 0 0 0.75rem 0;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .pill-badge {
        display: inline-block;
        padding: 0.22rem 0.7rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(56, 189, 248, 0.15);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.32);
    }
    .pill-warn {
        background: rgba(251, 191, 36, 0.14);
        color: #fde68a;
        border: 1px solid rgba(251, 191, 36, 0.35);
    }
    /* Styled KPI metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.92), rgba(15, 23, 42, 0.96));
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-top: 3px solid #38bdf8;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
        transition: transform 0.18s ease, border-color 0.18s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.65);
    }
    div[data-testid="stMetricLabel"] p {
        color: #94a3b8 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: 1.75rem !important;
        font-weight: 700 !important;
    }
    /* Spotlight Risk Card */
    .risk-spotlight {
        background: linear-gradient(135deg, rgba(127, 29, 29, 0.42), rgba(30, 41, 59, 0.92));
        border: 1px solid rgba(248, 113, 113, 0.4);
        border-left: 5px solid #ef4444;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin: 0.5rem 0 1rem 0;
    }
    .risk-title {
        color: #fecaca;
        font-weight: 700;
        font-size: 1.02rem;
        margin-bottom: 0.25rem;
    }
    .risk-body {
        color: #e2e8f0;
        font-size: 0.92rem;
        margin: 0;
    }
    /* Secondary stat strip */
    .sub-stat-box {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 10px;
        padding: 0.65rem 1rem;
        text-align: center;
    }
    .sub-stat-label {
        color: #94a3b8;
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .sub-stat-val {
        color: #f1f5f9;
        font-size: 1.1rem;
        font-weight: 700;
    }
    /* Tabs styling */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        color: #cbd5e1 !important;
    }
</style>
"""


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


@st.cache_data
def load_clean_data() -> pd.DataFrame:
    """Load and join cleaned star-schema CSVs from data/clean/."""
    clean_dir = get_project_root() / "data" / "clean"

    fact = pd.read_csv(clean_dir / "fact_bookings.csv")
    dim_hotel = pd.read_csv(clean_dir / "dim_hotel.csv")
    dim_channel = pd.read_csv(clean_dir / "dim_channel.csv")
    dim_date = pd.read_csv(clean_dir / "dim_date.csv")
    dim_guest = pd.read_csv(clean_dir / "dim_guest.csv")
    dim_room = pd.read_csv(clean_dir / "dim_room_type.csv")

    df = (
        fact.merge(dim_hotel[["hotel_id", "hotel_name", "hotel_type", "city"]], on="hotel_id", how="left")
        .merge(dim_channel[["channel_id", "channel_name", "channel_group"]], on="channel_id", how="left")
        .merge(dim_date[["date_key", "year_month", "year_num", "season"]], left_on="arrival_date_key", right_on="date_key", how="left")
        .merge(dim_guest[["guest_id", "guest_type", "country", "loyalty_tier"]], on="guest_id", how="left")
        .merge(dim_room[["room_type_id", "room_name"]], on="room_type_id", how="left")
    )
    df["is_cancelled"] = (df["booking_status"] == "Cancelled").astype(int)
    df["booking_revenue"] = df["daily_rate"] * df["nights"]
    df["realised_revenue"] = df["booking_revenue"].where(df["booking_status"] != "Cancelled", 0.0)
    df["lost_revenue"] = df["booking_revenue"].where(df["booking_status"] == "Cancelled", 0.0)
    df["non_cancelled_nights"] = df["nights"].where(df["booking_status"] != "Cancelled", 0)
    df["lead_time_band"] = pd.Categorical(df["lead_time_band"], categories=BAND_ORDER, ordered=True)
    return df


@st.cache_data
def load_audit_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load data quality log and test results CSVs if available."""
    reports_dir = get_project_root() / "reports"
    dq_path = reports_dir / "data_quality_log.csv"
    tr_path = reports_dir / "test_results.csv"
    dq_df = pd.read_csv(dq_path) if dq_path.exists() else pd.DataFrame()
    tr_df = pd.read_csv(tr_path) if tr_path.exists() else pd.DataFrame()
    return dq_df, tr_df


def render_hero() -> None:
    """Render styled header card with project metadata badges."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">🏨 Hotel Booking &amp; Cancellation Analytics</div>
            <p class="hero-subtitle">
                Interactive Star-Schema Executive Dashboard &bull; 24-Month Hospitality Risk, Revenue &amp; Lead-Time Explorer
            </p>
            <div class="badge-row">
                <span class="pill-badge">Star Schema (6 Tables)</span>
                <span class="pill-badge">49,100 Clean Bookings</span>
                <span class="pill-badge">Python + SQLite + Oracle SQL</span>
                <span class="pill-badge pill-warn">Synthetic Dataset (seed=42)</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Disclaimer: All booking records shown in this dashboard are 100% synthetic (generated with Python seed = 42) "
        "and do not represent real-world hotel performance."
    )


def main() -> None:
    """Render the interactive Streamlit dashboard."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    render_hero()

    df = load_clean_data()

    # Sidebar filters (3 core filters: Month, Channel, Lead-Time Band)
    st.sidebar.markdown("## 🎛️ Dashboard Filters")
    months = sorted(df["year_month"].unique().tolist())
    channels = sorted(df["channel_name"].unique().tolist())
    bands = [b for b in BAND_ORDER if b in df["lead_time_band"].astype(str).unique()]

    selected_months = st.sidebar.multiselect("Arrival Month", options=months, default=months)
    selected_channels = st.sidebar.multiselect("Booking Channel", options=channels, default=channels)
    selected_bands = st.sidebar.multiselect("Lead-Time Band (Days)", options=bands, default=bands)

    st.sidebar.markdown("---")
    st.sidebar.info(
        "**Tip:** Hover over any chart bar or point for exact booking counts, cancellation rates, ADR, and revenue."
    )

    filtered = df[
        df["year_month"].isin(selected_months)
        & df["channel_name"].isin(selected_channels)
        & df["lead_time_band"].astype(str).isin(selected_bands)
    ]

    if filtered.empty:
        st.warning("No bookings match the selected filters. Please select at least one option in each sidebar filter.")
        return

    # 4 Primary KPI Tiles
    total_bookings = len(filtered)
    cancelled_bookings = int(filtered["is_cancelled"].sum())
    cancel_rate = (cancelled_bookings * 100.0 / total_bookings) if total_bookings else 0.0
    realised_rev = float(filtered["realised_revenue"].sum())
    lost_rev = float(filtered["lost_revenue"].sum())
    non_cancel_nights = float(filtered["non_cancelled_nights"].sum())
    adr = (realised_rev / non_cancel_nights) if non_cancel_nights > 0 else 0.0
    avg_lt = float(filtered["lead_time_days"].mean())
    alos = float(filtered["nights"].mean())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Bookings", f"{total_bookings:,}")
    c2.metric("Cancellation Rate", f"{cancel_rate:.2f}%", delta=f"{cancelled_bookings:,} cancelled", delta_color="inverse")
    c3.metric("ADR (Non-Cancelled)", f"${adr:,.2f}")
    c4.metric("Realised Revenue", f"${realised_rev:,.0f}")

    # Secondary compact metrics strip
    s1, s2, s3 = st.columns(3)
    s1.markdown(
        f'<div class="sub-stat-box"><div class="sub-stat-label">Revenue Lost to Cancellations</div>'
        f'<div class="sub-stat-val" style="color:#fca5a5;">${lost_rev:,.0f}</div></div>',
        unsafe_allow_html=True,
    )
    s2.markdown(
        f'<div class="sub-stat-box"><div class="sub-stat-label">Average Lead Time</div>'
        f'<div class="sub-stat-val">{avg_lt:.1f} days</div></div>',
        unsafe_allow_html=True,
    )
    s3.markdown(
        f'<div class="sub-stat-box"><div class="sub-stat-label">Average Length of Stay</div>'
        f'<div class="sub-stat-val">{alos:.2f} nights</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(
        ["📈 Overview & Trends", "🎯 Risk & Segment Drill-Down", "🛡️ Data Quality & Test Audit"]
    )

    with tab1:
        # Chart 1: Interactive Monthly Trend (Bookings Bars + Cancellation Rate Line)
        monthly = (
            filtered.groupby("year_month", as_index=False)
            .agg(
                total_bookings=("booking_id", "count"),
                cancelled_bookings=("is_cancelled", "sum"),
                realised_revenue=("realised_revenue", "sum"),
                lost_revenue=("lost_revenue", "sum"),
            )
            .sort_values("year_month")
        )
        monthly["cancellation_rate_pct"] = (monthly["cancelled_bookings"] * 100.0 / monthly["total_bookings"]).round(2)

        st.subheader("1. Monthly Booking Volume & Cancellation Rate Trend")
        base_m = alt.Chart(monthly).encode(
            x=alt.X("year_month:O", title="Arrival Month (YYYY-MM)", axis=alt.Axis(labelAngle=-45))
        )
        bars_m = base_m.mark_bar(color="#3b82f6", opacity=0.45, cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            y=alt.Y("total_bookings:Q", title="Total Bookings"),
            tooltip=[
                alt.Tooltip("year_month:O", title="Month"),
                alt.Tooltip("total_bookings:Q", title="Total Bookings", format=","),
                alt.Tooltip("cancelled_bookings:Q", title="Cancelled", format=","),
                alt.Tooltip("cancellation_rate_pct:Q", title="Cancel Rate (%)", format=".2f"),
                alt.Tooltip("realised_revenue:Q", title="Realised Rev ($)", format=",.0f"),
                alt.Tooltip("lost_revenue:Q", title="Lost Rev ($)", format=",.0f"),
            ],
        )
        line_m = base_m.mark_line(color="#f87171", strokeWidth=3, point=alt.OverlayMarkDef(color="#ef4444", size=65)).encode(
            y=alt.Y("cancellation_rate_pct:Q", title="Cancellation Rate (%)", scale=alt.Scale(zero=False)),
            tooltip=[
                alt.Tooltip("year_month:O", title="Month"),
                alt.Tooltip("cancellation_rate_pct:Q", title="Cancel Rate (%)", format=".2f"),
            ],
        )
        chart_monthly = alt.layer(bars_m, line_m).resolve_scale(y="independent").properties(height=340)
        st.altair_chart(chart_monthly, width="stretch")

        left, right = st.columns(2)

        with left:
            # Chart 2: Interactive Channel Cancellation Rate
            st.subheader("2. Cancellation Rate by Booking Channel")
            ch_df = (
                filtered.groupby("channel_name", as_index=False)
                .agg(
                    total_bookings=("booking_id", "count"),
                    cancelled_bookings=("is_cancelled", "sum"),
                    realised_revenue=("realised_revenue", "sum"),
                    lost_revenue=("lost_revenue", "sum"),
                )
            )
            ch_df["cancellation_rate_pct"] = (ch_df["cancelled_bookings"] * 100.0 / ch_df["total_bookings"]).round(2)

            chart_ch = (
                alt.Chart(ch_df)
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
                .encode(
                    x=alt.X("cancellation_rate_pct:Q", title="Cancellation Rate (%)"),
                    y=alt.Y("channel_name:N", sort="-x", title="Booking Channel"),
                    color=alt.Color("cancellation_rate_pct:Q", scale=alt.Scale(scheme="orangered"), legend=None),
                    tooltip=[
                        alt.Tooltip("channel_name:N", title="Channel"),
                        alt.Tooltip("total_bookings:Q", title="Bookings", format=","),
                        alt.Tooltip("cancelled_bookings:Q", title="Cancelled", format=","),
                        alt.Tooltip("cancellation_rate_pct:Q", title="Cancel Rate (%)", format=".2f"),
                        alt.Tooltip("lost_revenue:Q", title="Revenue Lost ($)", format=",.0f"),
                    ],
                )
                .properties(height=310)
            )
            st.altair_chart(chart_ch, width="stretch")

        with right:
            # Chart 3: Interactive Lead-Time Band Escalation
            st.subheader("3. Cancellation Rate by Lead-Time Band")
            band_df = (
                filtered.groupby("lead_time_band", as_index=False, observed=True)
                .agg(
                    total_bookings=("booking_id", "count"),
                    cancelled_bookings=("is_cancelled", "sum"),
                    lost_revenue=("lost_revenue", "sum"),
                )
            )
            band_df["lead_time_band"] = band_df["lead_time_band"].astype(str)
            band_df["cancellation_rate_pct"] = (band_df["cancelled_bookings"] * 100.0 / band_df["total_bookings"]).round(2)

            chart_band = (
                alt.Chart(band_df)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    x=alt.X("lead_time_band:N", sort=BAND_ORDER, title="Lead-Time Band (Days)"),
                    y=alt.Y("cancellation_rate_pct:Q", title="Cancellation Rate (%)"),
                    color=alt.Color(
                        "lead_time_band:N",
                        sort=BAND_ORDER,
                        scale=alt.Scale(
                            domain=BAND_ORDER,
                            range=["#10b981", "#34d399", "#f59e0b", "#f97316", "#ef4444"],
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("lead_time_band:N", title="Lead-Time Band"),
                        alt.Tooltip("total_bookings:Q", title="Bookings", format=","),
                        alt.Tooltip("cancelled_bookings:Q", title="Cancelled", format=","),
                        alt.Tooltip("cancellation_rate_pct:Q", title="Cancel Rate (%)", format=".2f"),
                        alt.Tooltip("lost_revenue:Q", title="Revenue Lost ($)", format=",.0f"),
                    ],
                )
                .properties(height=310)
            )
            st.altair_chart(chart_band, width="stretch")

    with tab2:
        st.subheader("High-Risk Booking Profile Spotlight")
        seg_df = (
            filtered.groupby(["lead_time_band", "channel_name", "deposit_type", "guest_type"], as_index=False, observed=True)
            .agg(
                booking_count=("booking_id", "count"),
                cancelled_count=("is_cancelled", "sum"),
                lost_revenue=("lost_revenue", "sum"),
            )
        )
        seg_df["cancellation_rate_pct"] = (seg_df["cancelled_count"] * 100.0 / seg_df["booking_count"]).round(2)
        seg_df["risk_lift_pp"] = (seg_df["cancellation_rate_pct"] - cancel_rate).round(2)
        high_segs = seg_df[seg_df["booking_count"] >= 50].sort_values(
            ["cancellation_rate_pct", "booking_count"], ascending=[False, False]
        )

        if not high_segs.empty:
            top = high_segs.iloc[0]
            st.markdown(
                f"""
                <div class="risk-spotlight">
                    <div class="risk-title">⚠️ Highest-Risk Filtered Segment:
                        {top['lead_time_band']} Days &bull; {top['channel_name']} &bull; {top['deposit_type']} &bull; {top['guest_type']}
                    </div>
                    <p class="risk-body">
                        <strong>{int(top['booking_count']):,}</strong> bookings (<strong>{int(top['cancelled_count']):,}</strong> cancelled) &mdash;
                        <strong>{top['cancellation_rate_pct']:.2f}%</strong> cancellation rate vs.
                        <strong>{cancel_rate:.2f}%</strong> filtered overall rate
                        (<strong>+{top['risk_lift_pp']:.2f} pp</strong> risk lift, <strong>${top['lost_revenue']:,.0f}</strong> lost revenue).
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Hotel & City Performance**")
            hotel_df = (
                filtered.groupby(["hotel_name", "hotel_type", "city"], as_index=False)
                .agg(
                    bookings=("booking_id", "count"),
                    cancelled=("is_cancelled", "sum"),
                    realised_revenue=("realised_revenue", "sum"),
                )
            )
            hotel_df["cancel_rate_pct"] = (hotel_df["cancelled"] * 100.0 / hotel_df["bookings"]).round(2)
            st.dataframe(hotel_df.sort_values("cancel_rate_pct", ascending=False), width="stretch", hide_index=True)

        with col_b:
            st.markdown("**Deposit Type x Guest Type Heatmap**")
            dep_df = (
                filtered.groupby(["deposit_type", "guest_type"], as_index=False)
                .agg(bookings=("booking_id", "count"), cancelled=("is_cancelled", "sum"))
            )
            dep_df["cancel_rate_pct"] = (dep_df["cancelled"] * 100.0 / dep_df["bookings"]).round(2)
            heatmap = (
                alt.Chart(dep_df)
                .mark_rect(cornerRadius=4)
                .encode(
                    x=alt.X("deposit_type:N", title="Deposit Type"),
                    y=alt.Y("guest_type:N", title="Guest Type"),
                    color=alt.Color("cancel_rate_pct:Q", title="Cancel %", scale=alt.Scale(scheme="reds")),
                    tooltip=[
                        alt.Tooltip("deposit_type:N", title="Deposit"),
                        alt.Tooltip("guest_type:N", title="Guest"),
                        alt.Tooltip("bookings:Q", title="Bookings", format=","),
                        alt.Tooltip("cancel_rate_pct:Q", title="Cancel Rate (%)", format=".2f"),
                    ],
                )
                .properties(height=250)
            )
            st.altair_chart(heatmap, width="stretch")

        st.markdown("**Top Risk Segments (min. 50 bookings in current filter)**")
        st.dataframe(high_segs.head(15), width="stretch", hide_index=True)
        st.download_button(
            "⬇️ Download Filtered Segment Summary (CSV)",
            data=high_segs.to_csv(index=False).encode("utf-8"),
            file_name="filtered_risk_segments.csv",
            mime="text/csv",
        )

    with tab3:
        dq_df, tr_df = load_audit_tables()
        q1, q2 = st.columns(2)
        with q1:
            st.subheader("Data Quality Audit Log")
            if not dq_df.empty:
                st.dataframe(dq_df, width="stretch", hide_index=True)
            else:
                st.info("Run `python src/clean_data.py` to generate reports/data_quality_log.csv.")
        with q2:
            st.subheader("Automated Test Results")
            if not tr_df.empty:
                st.dataframe(tr_df, width="stretch", hide_index=True)
            else:
                st.info("Run `pytest -v tests/test_pipeline.py` to generate reports/test_results.csv.")


if __name__ == "__main__":
    main()
