-- ============================================================================
-- File        : sql/04_business_queries.sql
-- Project     : Hotel Booking and Cancellation Analysis
-- Purpose     : Answer the 5 Business Questions + Overall KPI Cross-Check
--               using JOIN, GROUP BY, CASE, and LAG in Oracle SQL.
-- Note        : Based on synthetic data (seed=42), clean tables only.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Q0: Overall Portfolio KPI Summary (Baseline Cross-Check)
-- ----------------------------------------------------------------------------
SELECT
    COUNT(f.booking_id)                                                     AS total_bookings,
    SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)         AS cancelled_bookings,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
        * 100.0 / NULLIF(COUNT(f.booking_id), 0),
        2
    )                                                                       AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time_days), 2)                                         AS avg_lead_time_days,
    ROUND(AVG(f.nights), 2)                                                 AS avg_length_of_stay,
    ROUND(
        SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.nights ELSE 0 END), 0),
        2
    )                                                                       AS adr,
    ROUND(
        SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS realised_revenue,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS revenue_lost_to_cancellations
FROM FACT_BOOKINGS f;

-- ----------------------------------------------------------------------------
-- Q1: Monthly Trend & Seasonality (with LAG for Month-over-Month change)
-- ----------------------------------------------------------------------------
WITH monthly_metrics AS (
    SELECT
        d.year_month,
        d.season,
        COUNT(f.booking_id)                                                 AS total_bookings,
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)     AS cancelled_bookings,
        ROUND(
            SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
            * 100.0 / NULLIF(COUNT(f.booking_id), 0),
            2
        )                                                                   AS cancellation_rate_pct,
        ROUND(
            SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
            2
        )                                                                   AS realised_revenue,
        ROUND(
            SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
            2
        )                                                                   AS revenue_lost
    FROM FACT_BOOKINGS f
    INNER JOIN DIM_DATE d ON f.arrival_date_key = d.date_key
    GROUP BY d.year_month, d.season
)
SELECT
    year_month,
    season,
    total_bookings,
    cancelled_bookings,
    cancellation_rate_pct,
    LAG(cancellation_rate_pct, 1) OVER (ORDER BY year_month)                AS prev_month_cancel_rate_pct,
    ROUND(
        cancellation_rate_pct - LAG(cancellation_rate_pct, 1) OVER (ORDER BY year_month),
        2
    )                                                                       AS mom_change_pct_pts,
    realised_revenue,
    revenue_lost
FROM monthly_metrics
ORDER BY year_month;

-- ----------------------------------------------------------------------------
-- Q2: Channel Performance & Cancellation Loss
-- ----------------------------------------------------------------------------
SELECT
    c.channel_name,
    c.channel_group,
    COUNT(f.booking_id)                                                     AS total_bookings,
    SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)         AS cancelled_bookings,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
        * 100.0 / NULLIF(COUNT(f.booking_id), 0),
        2
    )                                                                       AS cancellation_rate_pct,
    ROUND(
        SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.nights ELSE 0 END), 0),
        2
    )                                                                       AS adr,
    ROUND(
        SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS realised_revenue,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS revenue_lost
FROM FACT_BOOKINGS f
INNER JOIN DIM_CHANNEL c ON f.channel_id = c.channel_id
GROUP BY c.channel_name, c.channel_group
ORDER BY cancellation_rate_pct DESC;

-- ----------------------------------------------------------------------------
-- Q3: Lead-Time Band Impact (0-7, 8-30, 31-90, 91-180, 181+ days)
-- ----------------------------------------------------------------------------
SELECT
    f.lead_time_band,
    COUNT(f.booking_id)                                                     AS total_bookings,
    SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)         AS cancelled_bookings,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
        * 100.0 / NULLIF(COUNT(f.booking_id), 0),
        2
    )                                                                       AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time_days), 2)                                         AS avg_lead_time_days,
    ROUND(AVG(f.nights), 2)                                                 AS avg_length_of_stay,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS revenue_lost
FROM FACT_BOOKINGS f
GROUP BY f.lead_time_band
ORDER BY
    CASE f.lead_time_band
        WHEN '0-7'    THEN 1
        WHEN '8-30'   THEN 2
        WHEN '31-90'  THEN 3
        WHEN '91-180' THEN 4
        WHEN '181+'   THEN 5
        ELSE 6
    END;

-- ----------------------------------------------------------------------------
-- Q4: Deposit Type & Guest Type Cancellation Behavior
-- ----------------------------------------------------------------------------
SELECT
    f.deposit_type,
    g.guest_type,
    COUNT(f.booking_id)                                                     AS total_bookings,
    SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)         AS cancelled_bookings,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
        * 100.0 / NULLIF(COUNT(f.booking_id), 0),
        2
    )                                                                       AS cancellation_rate_pct,
    ROUND(AVG(f.nights), 2)                                                 AS avg_length_of_stay
FROM FACT_BOOKINGS f
INNER JOIN DIM_GUEST g ON f.guest_id = g.guest_id
GROUP BY f.deposit_type, g.guest_type
ORDER BY cancellation_rate_pct DESC;

-- ----------------------------------------------------------------------------
-- Q5: High-Risk Booking Profile vs. Overall Portfolio Cancellation Rate
--     (Profiles with >= 100 bookings ranked by cancellation rate)
-- ----------------------------------------------------------------------------
WITH overall_rate AS (
    SELECT
        ROUND(
            SUM(CASE WHEN booking_status = 'Cancelled' THEN 1 ELSE 0 END)
            * 100.0 / NULLIF(COUNT(booking_id), 0),
            2
        ) AS overall_cancel_rate_pct
    FROM FACT_BOOKINGS
),
segment_stats AS (
    SELECT
        f.lead_time_band,
        c.channel_name,
        f.deposit_type,
        g.guest_type,
        COUNT(f.booking_id)                                                 AS booking_count,
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)     AS cancelled_count,
        ROUND(
            SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)
            * 100.0 / NULLIF(COUNT(f.booking_id), 0),
            2
        )                                                                   AS segment_cancel_rate_pct,
        ROUND(
            SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
            2
        )                                                                   AS revenue_lost
    FROM FACT_BOOKINGS f
    INNER JOIN DIM_CHANNEL c ON f.channel_id = c.channel_id
    INNER JOIN DIM_GUEST   g ON f.guest_id   = g.guest_id
    GROUP BY f.lead_time_band, c.channel_name, f.deposit_type, g.guest_type
    HAVING COUNT(f.booking_id) >= 100
)
SELECT
    s.lead_time_band,
    s.channel_name,
    s.deposit_type,
    s.guest_type,
    s.booking_count,
    s.cancelled_count,
    s.segment_cancel_rate_pct,
    o.overall_cancel_rate_pct,
    ROUND(s.segment_cancel_rate_pct - o.overall_cancel_rate_pct, 2)         AS diff_vs_overall_pct_pts,
    s.revenue_lost
FROM segment_stats s
CROSS JOIN overall_rate o
ORDER BY s.segment_cancel_rate_pct DESC, s.booking_count DESC;
