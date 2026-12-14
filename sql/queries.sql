-- ============================================================================
-- File        : sql/queries.sql
-- Dialect     : SQLite 3 (executed by src/run_sqlite_pipeline.py)
-- Purpose     : 7 analytical business queries using JOIN, GROUP BY, CASE, LAG
-- Note        : ADR is computed strictly from non-cancelled bookings only.
-- ============================================================================

-- QUERY_NAME: q01_overall_kpis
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
FROM fact_bookings f;

-- QUERY_NAME: q02_monthly_trends_lag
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
            SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END)
            / NULLIF(SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.nights ELSE 0 END), 0),
            2
        )                                                                   AS adr,
        ROUND(
            SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
            2
        )                                                                   AS realised_revenue,
        ROUND(
            SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
            2
        )                                                                   AS revenue_lost
    FROM fact_bookings f
    INNER JOIN dim_date d ON f.arrival_date_key = d.date_key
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
    )                                                                       AS mom_cancel_rate_diff_pct,
    adr,
    realised_revenue,
    revenue_lost
FROM monthly_metrics
ORDER BY year_month;

-- QUERY_NAME: q03_channel_performance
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
FROM fact_bookings f
INNER JOIN dim_channel c ON f.channel_id = c.channel_id
GROUP BY c.channel_name, c.channel_group
ORDER BY cancellation_rate_pct DESC;

-- QUERY_NAME: q04_lead_time_bands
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
        SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.booking_status <> 'Cancelled' THEN f.nights ELSE 0 END), 0),
        2
    )                                                                       AS adr,
    ROUND(
        SUM(CASE WHEN f.booking_status = 'Cancelled' THEN f.daily_rate * f.nights ELSE 0 END),
        2
    )                                                                       AS revenue_lost
FROM fact_bookings f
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

-- QUERY_NAME: q05_hotel_city_performance
SELECT
    h.hotel_name,
    h.hotel_type,
    h.city,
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
    )                                                                       AS realised_revenue
FROM fact_bookings f
INNER JOIN dim_hotel h ON f.hotel_id = h.hotel_id
GROUP BY h.hotel_name, h.hotel_type, h.city
ORDER BY cancellation_rate_pct DESC;

-- QUERY_NAME: q06_deposit_guest_matrix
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
FROM fact_bookings f
INNER JOIN dim_guest g ON f.guest_id = g.guest_id
GROUP BY f.deposit_type, g.guest_type
ORDER BY cancellation_rate_pct DESC;

-- QUERY_NAME: q07_high_risk_profile
WITH overall_rate AS (
    SELECT
        ROUND(
            SUM(CASE WHEN booking_status = 'Cancelled' THEN 1 ELSE 0 END)
            * 100.0 / NULLIF(COUNT(booking_id), 0),
            2
        ) AS overall_cancel_rate_pct
    FROM fact_bookings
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
    FROM fact_bookings f
    INNER JOIN dim_channel c ON f.channel_id = c.channel_id
    INNER JOIN dim_guest   g ON f.guest_id   = g.guest_id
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
