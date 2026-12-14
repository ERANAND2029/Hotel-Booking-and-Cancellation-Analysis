-- ============================================================================
-- File        : sql/02_load_data.sql
-- Project     : Hotel Booking and Cancellation Analysis
-- Purpose     : Load cleaned star-schema CSVs into Oracle & verify row counts
-- Load Order  : Load all 5 DIM_* tables BEFORE FACT_BOOKINGS (FK constraints)
-- ============================================================================

-- ============================================================================
-- METHOD 1 (Recommended in Oracle XE / SQL*Plus): External Tables via Directory
-- ============================================================================
-- Step 1: Grant directory access (run once as SYS or privileged user):
--   CREATE OR REPLACE DIRECTORY HOTEL_CLEAN_DIR AS 'D:\HCL PROJECT\Hotel-Booking-and-Cancellation-Analysis\data\clean';
--   GRANT READ, WRITE ON DIRECTORY HOTEL_CLEAN_DIR TO your_oracle_user;
--
-- METHOD 2 (GUI - Easiest for College Lab / Viva): Oracle SQL Developer
--   Right-click each table -> Import Data -> Select CSV from data/clean/
--   Load in exact order:
--     1. DIM_HOTEL      (data/clean/dim_hotel.csv)      -> Expected:      6 rows
--     2. DIM_ROOM_TYPE  (data/clean/dim_room_type.csv)  -> Expected:      5 rows
--     3. DIM_CHANNEL    (data/clean/dim_channel.csv)    -> Expected:      5 rows
--     4. DIM_DATE       (data/clean/dim_date.csv)       -> Expected:    731 rows
--     5. DIM_GUEST      (data/clean/dim_guest.csv)      -> Expected: 20,000 rows
--     6. FACT_BOOKINGS  (data/clean/fact_bookings.csv)  -> Expected: 49,100 rows
--
--   Date format mask when importing DIM_DATE and FACT_BOOKINGS: YYYY-MM-DD
--
-- METHOD 3 (CLI): SQL*Loader (sqlldr) control file template for FACT_BOOKINGS
--   Save as fact_bookings.ctl and run:
--   sqlldr userid=user/pass@XE control=fact_bookings.ctl log=fact_load.log
--
--   OPTIONS (SKIP=1, DIRECT=TRUE)
--   LOAD DATA
--   INFILE 'D:\HCL PROJECT\Hotel-Booking-and-Cancellation-Analysis\data\clean\fact_bookings.csv'
--   INTO TABLE FACT_BOOKINGS
--   APPEND
--   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
--   TRAILING NULLCOLS
--   (
--     booking_id, hotel_id, guest_id, room_type_id, channel_id,
--     arrival_date_key,
--     booking_date      DATE "YYYY-MM-DD",
--     arrival_date      DATE "YYYY-MM-DD",
--     lead_time_days, lead_time_band, nights, adults, children,
--     deposit_type, daily_rate, booking_status,
--     cancellation_date DATE "YYYY-MM-DD" NULLIF cancellation_date=BLANKS
--   )
-- ============================================================================

-- Truncate tables in safe child-to-parent order before a full reload (optional)
-- TRUNCATE TABLE FACT_BOOKINGS;
-- DELETE FROM DIM_DATE;
-- DELETE FROM DIM_CHANNEL;
-- DELETE FROM DIM_ROOM_TYPE;
-- DELETE FROM DIM_GUEST;
-- DELETE FROM DIM_HOTEL;
-- COMMIT;

-- ============================================================================
-- POST-LOAD VERIFICATION QUERIES (Run immediately after loading all 6 tables)
-- ============================================================================

-- 1. Verify exact row counts match data/clean/*.csv
SELECT 'DIM_HOTEL'     AS table_name, COUNT(*) AS row_count,     6 AS expected_rows FROM DIM_HOTEL
UNION ALL
SELECT 'DIM_ROOM_TYPE' AS table_name, COUNT(*) AS row_count,     5 AS expected_rows FROM DIM_ROOM_TYPE
UNION ALL
SELECT 'DIM_CHANNEL'   AS table_name, COUNT(*) AS row_count,     5 AS expected_rows FROM DIM_CHANNEL
UNION ALL
SELECT 'DIM_DATE'      AS table_name, COUNT(*) AS row_count,   731 AS expected_rows FROM DIM_DATE
UNION ALL
SELECT 'DIM_GUEST'     AS table_name, COUNT(*) AS row_count, 20000 AS expected_rows FROM DIM_GUEST
UNION ALL
SELECT 'FACT_BOOKINGS' AS table_name, COUNT(*) AS row_count, 49100 AS expected_rows FROM FACT_BOOKINGS;

-- 2. Verify zero duplicate booking_id records
SELECT COUNT(*) AS duplicate_booking_ids
FROM (
    SELECT booking_id
    FROM FACT_BOOKINGS
    GROUP BY booking_id
    HAVING COUNT(*) > 1
);

-- 3. Verify zero orphan foreign keys
SELECT
    SUM(CASE WHEN h.hotel_id IS NULL THEN 1 ELSE 0 END)     AS orphan_hotel_keys,
    SUM(CASE WHEN g.guest_id IS NULL THEN 1 ELSE 0 END)     AS orphan_guest_keys,
    SUM(CASE WHEN r.room_type_id IS NULL THEN 1 ELSE 0 END) AS orphan_room_keys,
    SUM(CASE WHEN c.channel_id IS NULL THEN 1 ELSE 0 END)   AS orphan_channel_keys,
    SUM(CASE WHEN d.date_key IS NULL THEN 1 ELSE 0 END)     AS orphan_date_keys
FROM FACT_BOOKINGS f
LEFT JOIN DIM_HOTEL     h ON f.hotel_id         = h.hotel_id
LEFT JOIN DIM_GUEST     g ON f.guest_id         = g.guest_id
LEFT JOIN DIM_ROOM_TYPE r ON f.room_type_id     = r.room_type_id
LEFT JOIN DIM_CHANNEL   c ON f.channel_id       = c.channel_id
LEFT JOIN DIM_DATE      d ON f.arrival_date_key = d.date_key;
