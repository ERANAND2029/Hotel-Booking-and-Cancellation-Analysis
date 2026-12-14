-- ============================================================================
-- File        : sql/01_create_tables.sql
-- Project     : Hotel Booking and Cancellation Analysis
-- Purpose     : Create Star Schema tables, constraints, and indexes in Oracle SQL
-- Notes       : Synthetic dataset; clean tables enforce strict integrity checks
-- ============================================================================

-- Drop child fact table first, then dimensions (safe re-run)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FACT_BOOKINGS CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_CHANNEL CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_ROOM_TYPE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_GUEST CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_HOTEL CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

-- ----------------------------------------------------------------------------
-- 1. Dimension Table: DIM_HOTEL
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_HOTEL (
    hotel_id       NUMBER(5)      NOT NULL,
    hotel_name     VARCHAR2(100)  NOT NULL,
    hotel_type     VARCHAR2(30)   NOT NULL,
    city           VARCHAR2(50)   NOT NULL,
    hotel_country  VARCHAR2(50)   NOT NULL,
    star_rating    NUMBER(1)      NOT NULL,
    total_rooms    NUMBER(5)      NOT NULL,
    CONSTRAINT pk_dim_hotel PRIMARY KEY (hotel_id),
    CONSTRAINT chk_hotel_type CHECK (hotel_type IN ('City Hotel', 'Resort Hotel')),
    CONSTRAINT chk_star_rating CHECK (star_rating BETWEEN 1 AND 5),
    CONSTRAINT chk_total_rooms CHECK (total_rooms > 0)
);

-- ----------------------------------------------------------------------------
-- 2. Dimension Table: DIM_GUEST
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_GUEST (
    guest_id           NUMBER(10)    NOT NULL,
    country            VARCHAR2(60)  NOT NULL,
    guest_type         VARCHAR2(30)  NOT NULL,
    loyalty_tier       VARCHAR2(20)  NOT NULL,
    is_repeated_guest  NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_guest PRIMARY KEY (guest_id),
    CONSTRAINT chk_guest_type CHECK (guest_type IN ('Transient', 'Transient-Party', 'Contract', 'Group')),
    CONSTRAINT chk_loyalty_tier CHECK (loyalty_tier IN ('None', 'Silver', 'Gold', 'Platinum')),
    CONSTRAINT chk_repeat_flag CHECK (is_repeated_guest IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- 3. Dimension Table: DIM_ROOM_TYPE
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_ROOM_TYPE (
    room_type_id   NUMBER(5)      NOT NULL,
    room_code      VARCHAR2(10)   NOT NULL,
    room_name      VARCHAR2(50)   NOT NULL,
    max_occupancy  NUMBER(2)      NOT NULL,
    base_rate      NUMBER(10, 2)  NOT NULL,
    CONSTRAINT pk_dim_room_type PRIMARY KEY (room_type_id),
    CONSTRAINT uq_room_code UNIQUE (room_code),
    CONSTRAINT chk_max_occ CHECK (max_occupancy > 0),
    CONSTRAINT chk_base_rate CHECK (base_rate > 0)
);

-- ----------------------------------------------------------------------------
-- 4. Dimension Table: DIM_CHANNEL
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_CHANNEL (
    channel_id      NUMBER(5)      NOT NULL,
    channel_name    VARCHAR2(50)   NOT NULL,
    channel_group   VARCHAR2(30)   NOT NULL,
    commission_pct  NUMBER(5, 2)   NOT NULL,
    CONSTRAINT pk_dim_channel PRIMARY KEY (channel_id),
    CONSTRAINT uq_channel_name UNIQUE (channel_name),
    CONSTRAINT chk_commission CHECK (commission_pct BETWEEN 0 AND 100)
);

-- ----------------------------------------------------------------------------
-- 5. Dimension Table: DIM_DATE
-- ----------------------------------------------------------------------------
CREATE TABLE DIM_DATE (
    date_key     NUMBER(8)     NOT NULL,
    full_date    DATE          NOT NULL,
    year_num     NUMBER(4)     NOT NULL,
    quarter_num  NUMBER(1)     NOT NULL,
    month_num    NUMBER(2)     NOT NULL,
    month_name   VARCHAR2(15)  NOT NULL,
    year_month   VARCHAR2(7)   NOT NULL,
    day_of_week  VARCHAR2(15)  NOT NULL,
    is_weekend   NUMBER(1)     NOT NULL,
    season       VARCHAR2(20)  NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT chk_quarter CHECK (quarter_num BETWEEN 1 AND 4),
    CONSTRAINT chk_month CHECK (month_num BETWEEN 1 AND 12),
    CONSTRAINT chk_weekend CHECK (is_weekend IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- 6. Fact Table: FACT_BOOKINGS
-- ----------------------------------------------------------------------------
CREATE TABLE FACT_BOOKINGS (
    booking_id         VARCHAR2(20)   NOT NULL,
    hotel_id           NUMBER(5)      NOT NULL,
    guest_id           NUMBER(10)     NOT NULL,
    room_type_id       NUMBER(5)      NOT NULL,
    channel_id         NUMBER(5)      NOT NULL,
    arrival_date_key   NUMBER(8)      NOT NULL,
    booking_date       DATE           NOT NULL,
    arrival_date       DATE           NOT NULL,
    lead_time_days     NUMBER(5)      NOT NULL,
    lead_time_band     VARCHAR2(10)   NOT NULL,
    nights             NUMBER(3)      NOT NULL,
    adults             NUMBER(2)      NOT NULL,
    children           NUMBER(2)      NOT NULL,
    deposit_type       VARCHAR2(20)   NOT NULL,
    daily_rate         NUMBER(10, 2)  NOT NULL,
    booking_status     VARCHAR2(20)   NOT NULL,
    cancellation_date  DATE           NULL,
    CONSTRAINT pk_fact_bookings PRIMARY KEY (booking_id),
    CONSTRAINT fk_fact_hotel     FOREIGN KEY (hotel_id)         REFERENCES DIM_HOTEL (hotel_id),
    CONSTRAINT fk_fact_guest     FOREIGN KEY (guest_id)         REFERENCES DIM_GUEST (guest_id),
    CONSTRAINT fk_fact_room      FOREIGN KEY (room_type_id)     REFERENCES DIM_ROOM_TYPE (room_type_id),
    CONSTRAINT fk_fact_channel   FOREIGN KEY (channel_id)       REFERENCES DIM_CHANNEL (channel_id),
    CONSTRAINT fk_fact_date      FOREIGN KEY (arrival_date_key) REFERENCES DIM_DATE (date_key),
    CONSTRAINT chk_lead_time     CHECK (lead_time_days >= 0),
    CONSTRAINT chk_lead_band     CHECK (lead_time_band IN ('0-7', '8-30', '31-90', '91-180', '181+')),
    CONSTRAINT chk_nights        CHECK (nights >= 1),
    CONSTRAINT chk_adults        CHECK (adults >= 1),
    CONSTRAINT chk_children      CHECK (children >= 0),
    CONSTRAINT chk_daily_rate    CHECK (daily_rate > 0),
    CONSTRAINT chk_deposit_type  CHECK (deposit_type IN ('No Deposit', 'Non Refund', 'Refundable')),
    CONSTRAINT chk_status        CHECK (booking_status IN ('Checked-Out', 'Confirmed', 'Cancelled'))
);

-- Indexes on foreign keys and common filter columns for analytical query speed
CREATE INDEX idx_fact_hotel   ON FACT_BOOKINGS (hotel_id);
CREATE INDEX idx_fact_guest   ON FACT_BOOKINGS (guest_id);
CREATE INDEX idx_fact_room    ON FACT_BOOKINGS (room_type_id);
CREATE INDEX idx_fact_channel ON FACT_BOOKINGS (channel_id);
CREATE INDEX idx_fact_date    ON FACT_BOOKINGS (arrival_date_key);
CREATE INDEX idx_fact_status  ON FACT_BOOKINGS (booking_status);
CREATE INDEX idx_fact_ltband  ON FACT_BOOKINGS (lead_time_band);
