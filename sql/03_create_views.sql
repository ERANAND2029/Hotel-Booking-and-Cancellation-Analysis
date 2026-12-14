-- ============================================================================
-- File        : sql/03_create_views.sql
-- Project     : Hotel Booking and Cancellation Analysis
-- Purpose     : Create reusable Oracle analytical views using JOIN, GROUP BY,
--               CASE, and LAG window functions for Power BI & reporting.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. VW_BOOKINGS_ENRICHED: Base denormalized analytical view (Star Join)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_BOOKINGS_ENRICHED AS
SELECT
    f.booking_id,
    f.booking_date,
    f.arrival_date,
    d.year_num,
    d.quarter_num,
    d.month_num,
    d.month_name,
    d.year_month,
    d.season,
    d.is_weekend,
    h.hotel_id,
    h.hotel_name,
    h.hotel_type,
    h.city                                          AS hotel_city,
    h.star_rating,
    g.guest_id,
    g.country                                       AS guest_country,
    g.guest_type,
    g.loyalty_tier,
    g.is_repeated_guest,
    r.room_type_id,
    r.room_code,
    r.room_name,
    c.channel_id,
    c.channel_name,
    c.channel_group,
    f.lead_time_days,
    f.lead_time_band,
    f.nights,
    f.adults,
    f.children,
    f.deposit_type,
    f.daily_rate,
    f.booking_status,
    f.cancellation_date,
    CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END AS is_cancelled,
    ROUND(f.daily_rate * f.nights, 2)                          AS potential_revenue,
    CASE
        WHEN f.booking_status <> 'Cancelled'
        THEN ROUND(f.daily_rate * f.nights, 2)
        ELSE 0
    END                                                        AS realised_revenue,
    CASE
        WHEN f.booking_status = 'Cancelled'
        THEN ROUND(f.daily_rate * f.nights, 2)
        ELSE 0
    END                                                        AS lost_revenue
FROM FACT_BOOKINGS f
INNER JOIN DIM_HOTEL     h ON f.hotel_id         = h.hotel_id
INNER JOIN DIM_GUEST     g ON f.guest_id         = g.guest_id
INNER JOIN DIM_ROOM_TYPE r ON f.room_type_id     = r.room_type_id
INNER JOIN DIM_CHANNEL   c ON f.channel_id       = c.channel_id
INNER JOIN DIM_DATE      d ON f.arrival_date_key = d.date_key;

-- ----------------------------------------------------------------------------
-- 2. VW_MONTHLY_KPI_TRENDS: Monthly KPIs with Month-over-Month LAG comparison
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_MONTHLY_KPI_TRENDS AS
WITH monthly_agg AS (
    SELECT
        d.year_month,
        d.year_num,
        d.month_num,
        d.season,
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
        )                                                                       AS revenue_lost
    FROM FACT_BOOKINGS f
    INNER JOIN DIM_DATE d ON f.arrival_date_key = d.date_key
    GROUP BY d.year_month, d.year_num, d.month_num, d.season
)
SELECT
    year_month,
    year_num,
    month_num,
    season,
    total_bookings,
    cancelled_bookings,
    cancellation_rate_pct,
    LAG(cancellation_rate_pct, 1) OVER (ORDER BY year_month)                    AS prev_month_cancel_rate_pct,
    ROUND(
        cancellation_rate_pct - LAG(cancellation_rate_pct, 1) OVER (ORDER BY year_month),
        2
    )                                                                           AS mom_cancel_rate_diff_pct,
    avg_lead_time_days,
    avg_length_of_stay,
    adr,
    realised_revenue,
    LAG(realised_revenue, 1) OVER (ORDER BY year_month)                         AS prev_month_realised_revenue,
    revenue_lost
FROM monthly_agg;

-- ----------------------------------------------------------------------------
-- 3. VW_CHANNEL_KPI_SUMMARY: Channel performance and cancellation losses
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_CHANNEL_KPI_SUMMARY AS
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
    )                                                                       AS revenue_lost
FROM FACT_BOOKINGS f
INNER JOIN DIM_CHANNEL c ON f.channel_id = c.channel_id
GROUP BY c.channel_name, c.channel_group;

-- ----------------------------------------------------------------------------
-- 4. VW_LEAD_TIME_BAND_KPI: Cancellation behavior across 5 lead-time bands
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_LEAD_TIME_BAND_KPI AS
SELECT
    f.lead_time_band,
    CASE f.lead_time_band
        WHEN '0-7'    THEN 1
        WHEN '8-30'   THEN 2
        WHEN '31-90'  THEN 3
        WHEN '91-180' THEN 4
        WHEN '181+'   THEN 5
        ELSE 6
    END                                                                     AS band_sort_order,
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
FROM FACT_BOOKINGS f
GROUP BY f.lead_time_band;
