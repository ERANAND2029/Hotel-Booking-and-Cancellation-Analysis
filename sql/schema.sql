-- ============================================================================
-- File        : sql/schema.sql
-- Dialect     : SQLite 3 (local analytical warehouse)
-- Project     : Hotel Booking and Cancellation Analysis
-- Purpose     : Create Star Schema tables with PKs, FKs, CHECK constraints,
--               and indexes in SQLite for local reproducible execution.
--
-- KEY DIFFERENCES VS ORACLE SQL (sql/01_create_tables.sql):
--   1. Foreign Key Enforcement:
--        - Oracle enforces FOREIGN KEY constraints by default.
--        - SQLite requires `PRAGMA foreign_keys = ON;` per connection.
--   2. Data Types:
--        - Oracle uses `NUMBER(p,s)`, `VARCHAR2(n)`, and native `DATE`.
--        - SQLite uses `INTEGER`, `REAL`, and `TEXT` (ISO-8601 'YYYY-MM-DD' for dates).
--   3. Safe Table Drop:
--        - Oracle requires PL/SQL `EXECUTE IMMEDIATE 'DROP TABLE ... CASCADE CONSTRAINTS'`.
--        - SQLite supports `DROP TABLE IF EXISTS ...;` directly.
--   4. Null & Math Functions (in queries):
--        - Oracle uses `NVL(a, b)` / `TRUNC(date)` / `TO_DATE(...)`.
--        - SQLite uses `COALESCE(a, b)` / `IFNULL(a, b)` / `DATE(...)`.
--        - Standard ANSI `CASE`, `NULLIF`, `ROUND`, `JOIN`, `GROUP BY`, and
--          `LAG(...) OVER (...)` work identically in both Oracle and SQLite 3.25+.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_bookings;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_channel;
DROP TABLE IF EXISTS dim_room_type;
DROP TABLE IF EXISTS dim_guest;
DROP TABLE IF EXISTS dim_hotel;

-- ----------------------------------------------------------------------------
-- 1. Dimension Table: dim_hotel
-- ----------------------------------------------------------------------------
CREATE TABLE dim_hotel (
    hotel_id       INTEGER PRIMARY KEY,
    hotel_name     TEXT    NOT NULL,
    hotel_type     TEXT    NOT NULL CHECK (hotel_type IN ('City Hotel', 'Resort Hotel')),
    city           TEXT    NOT NULL,
    hotel_country  TEXT    NOT NULL,
    star_rating    INTEGER NOT NULL CHECK (star_rating BETWEEN 1 AND 5),
    total_rooms    INTEGER NOT NULL CHECK (total_rooms > 0)
);

-- ----------------------------------------------------------------------------
-- 2. Dimension Table: dim_guest
-- ----------------------------------------------------------------------------
CREATE TABLE dim_guest (
    guest_id           INTEGER PRIMARY KEY,
    country            TEXT    NOT NULL CHECK (LENGTH(TRIM(country)) > 0),
    guest_type         TEXT    NOT NULL CHECK (guest_type IN ('Transient', 'Transient-Party', 'Contract', 'Group')),
    loyalty_tier       TEXT    NOT NULL CHECK (loyalty_tier IN ('None', 'Silver', 'Gold', 'Platinum')),
    is_repeated_guest  INTEGER NOT NULL CHECK (is_repeated_guest IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- 3. Dimension Table: dim_room_type
-- ----------------------------------------------------------------------------
CREATE TABLE dim_room_type (
    room_type_id   INTEGER PRIMARY KEY,
    room_code      TEXT    NOT NULL UNIQUE,
    room_name      TEXT    NOT NULL,
    max_occupancy  INTEGER NOT NULL CHECK (max_occupancy > 0),
    base_rate      REAL    NOT NULL CHECK (base_rate > 0)
);

-- ----------------------------------------------------------------------------
-- 4. Dimension Table: dim_channel
-- ----------------------------------------------------------------------------
CREATE TABLE dim_channel (
    channel_id      INTEGER PRIMARY KEY,
    channel_name    TEXT    NOT NULL UNIQUE,
    channel_group   TEXT    NOT NULL CHECK (channel_group IN ('OTA', 'Direct', 'B2B')),
    commission_pct  REAL    NOT NULL CHECK (commission_pct BETWEEN 0 AND 100)
);

-- ----------------------------------------------------------------------------
-- 5. Dimension Table: dim_date
-- ----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,
    full_date    TEXT    NOT NULL UNIQUE,
    year_num     INTEGER NOT NULL,
    quarter_num  INTEGER NOT NULL CHECK (quarter_num BETWEEN 1 AND 4),
    month_num    INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name   TEXT    NOT NULL,
    year_month   TEXT    NOT NULL,
    day_of_week  TEXT    NOT NULL,
    is_weekend   INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    season       TEXT    NOT NULL CHECK (season IN ('Winter', 'Spring', 'Summer', 'Autumn'))
);

-- ----------------------------------------------------------------------------
-- 6. Fact Table: fact_bookings
-- ----------------------------------------------------------------------------
CREATE TABLE fact_bookings (
    booking_id         TEXT    PRIMARY KEY,
    hotel_id           INTEGER NOT NULL,
    guest_id           INTEGER NOT NULL,
    room_type_id       INTEGER NOT NULL,
    channel_id         INTEGER NOT NULL,
    arrival_date_key   INTEGER NOT NULL,
    booking_date       TEXT    NOT NULL,
    arrival_date       TEXT    NOT NULL,
    lead_time_days     INTEGER NOT NULL CHECK (lead_time_days >= 0),
    lead_time_band     TEXT    NOT NULL CHECK (lead_time_band IN ('0-7', '8-30', '31-90', '91-180', '181+')),
    nights             INTEGER NOT NULL CHECK (nights >= 1),
    adults             INTEGER NOT NULL CHECK (adults >= 1),
    children           INTEGER NOT NULL CHECK (children >= 0),
    deposit_type       TEXT    NOT NULL CHECK (deposit_type IN ('No Deposit', 'Non Refund', 'Refundable')),
    daily_rate         REAL    NOT NULL CHECK (daily_rate > 0),
    booking_status     TEXT    NOT NULL CHECK (booking_status IN ('Checked-Out', 'Confirmed', 'Cancelled')),
    cancellation_date  TEXT    NULL,
    FOREIGN KEY (hotel_id)         REFERENCES dim_hotel (hotel_id),
    FOREIGN KEY (guest_id)         REFERENCES dim_guest (guest_id),
    FOREIGN KEY (room_type_id)     REFERENCES dim_room_type (room_type_id),
    FOREIGN KEY (channel_id)       REFERENCES dim_channel (channel_id),
    FOREIGN KEY (arrival_date_key) REFERENCES dim_date (date_key)
);

CREATE INDEX idx_sqlite_fact_hotel   ON fact_bookings (hotel_id);
CREATE INDEX idx_sqlite_fact_guest   ON fact_bookings (guest_id);
CREATE INDEX idx_sqlite_fact_room    ON fact_bookings (room_type_id);
CREATE INDEX idx_sqlite_fact_channel ON fact_bookings (channel_id);
CREATE INDEX idx_sqlite_fact_date    ON fact_bookings (arrival_date_key);
CREATE INDEX idx_sqlite_fact_status  ON fact_bookings (booking_status);
CREATE INDEX idx_sqlite_fact_ltband  ON fact_bookings (lead_time_band);
