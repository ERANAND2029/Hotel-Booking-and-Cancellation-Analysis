# Data Dictionary, Star Schema & Synthetic Data Assumptions

> **Disclaimer:** All data described here is **synthetic** (generated with Python `seed = 42`). Every pattern and anomaly is explicitly engineered for learning and testing.

---

## 1. Star Schema ER Diagram

```mermaid
erDiagram
    FACT_BOOKINGS }o--|| DIM_HOTEL : "hotel_id"
    FACT_BOOKINGS }o--|| DIM_GUEST : "guest_id"
    FACT_BOOKINGS }o--|| DIM_ROOM_TYPE : "room_type_id"
    FACT_BOOKINGS }o--|| DIM_CHANNEL : "channel_id"
    FACT_BOOKINGS }o--|| DIM_DATE : "arrival_date_key"

    DIM_HOTEL {
        int hotel_id PK
        varchar hotel_name
        varchar hotel_type
        varchar city
        varchar hotel_country
        int star_rating
        int total_rooms
    }

    DIM_GUEST {
        int guest_id PK
        varchar country
        varchar guest_type
        varchar loyalty_tier
        int is_repeated_guest
    }

    DIM_ROOM_TYPE {
        int room_type_id PK
        varchar room_code
        varchar room_name
        int max_occupancy
        decimal base_rate
    }

    DIM_CHANNEL {
        int channel_id PK
        varchar channel_name
        varchar channel_group
        decimal commission_pct
    }

    DIM_DATE {
        int date_key PK
        date full_date
        int year_num
        int quarter_num
        int month_num
        varchar month_name
        varchar year_month
        varchar day_of_week
        int is_weekend
        varchar season
    }

    FACT_BOOKINGS {
        varchar booking_id PK
        int hotel_id FK
        int guest_id FK
        int room_type_id FK
        int channel_id FK
        int arrival_date_key FK
        date booking_date
        date arrival_date
        int lead_time_days
        varchar lead_time_band
        int nights
        int adults
        int children
        varchar deposit_type
        decimal daily_rate
        varchar booking_status
        date cancellation_date
    }
```

---

## 2. Data Dictionary

### 2.1 `dim_hotel`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `hotel_id` | `INT` | PK | No | Unique hotel identifier (`1` to `6`) |
| `hotel_name` | `VARCHAR(100)` | | No | Synthetic hotel name |
| `hotel_type` | `VARCHAR(30)` | | No | `'City Hotel'` or `'Resort Hotel'` |
| `city` | `VARCHAR(50)` | | No | Hotel city |
| `hotel_country` | `VARCHAR(50)` | | No | Hotel country |
| `star_rating` | `INT` | | No | Star category (`3`, `4`, or `5`) |
| `total_rooms` | `INT` | | No | Total available rooms |

### 2.2 `dim_guest`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `guest_id` | `INT` | PK | No | Unique guest profile identifier |
| `country` | `VARCHAR(60)` | | No (clean) | Guest country of origin (`'Unknown'` when missing in raw) |
| `guest_type` | `VARCHAR(30)` | | No | `'Transient'`, `'Transient-Party'`, `'Contract'`, `'Group'` |
| `loyalty_tier` | `VARCHAR(20)` | | No | `'None'`, `'Silver'`, `'Gold'`, `'Platinum'` |
| `is_repeated_guest` | `INT` | | No | `1` if repeat customer, `0` otherwise |

### 2.3 `dim_room_type`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `room_type_id` | `INT` | PK | No | Unique room category identifier (`1` to `5`) |
| `room_code` | `VARCHAR(10)` | | No | Short code (`'STD'`, `'DLX'`, `'SUP'`, `'STE'`, `'FAM'`) |
| `room_name` | `VARCHAR(50)` | | No | Room description (`'Standard'`, `'Deluxe'`, `'Superior'`, `'Suite'`, `'Family'`) |
| `max_occupancy` | `INT` | | No | Maximum guests allowed |
| `base_rate` | `DECIMAL(10,2)` | | No | Standard base nightly rate in USD (`$`) |

### 2.4 `dim_channel`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `channel_id` | `INT` | PK | No | Unique booking channel identifier (`1` to `5`) |
| `channel_name` | `VARCHAR(50)` | | No | `'Online TA'`, `'Direct'`, `'Corporate'`, `'Offline TA/TO'`, `'GDS'` |
| `channel_group` | `VARCHAR(30)` | | No | `'OTA'`, `'Direct'`, or `'B2B'` |
| `commission_pct` | `DECIMAL(5,2)` | | No | Channel commission percentage (`0.00` to `18.00`) |

### 2.5 `dim_date`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `date_key` | `INT` | PK | No | Surrogate key in `YYYYMMDD` format (`20240101`–`20251231`) |
| `full_date` | `DATE` | | No | Calendar date |
| `year_num` | `INT` | | No | Calendar year (`2024` or `2025`) |
| `quarter_num` | `INT` | | No | Calendar quarter (`1`–`4`) |
| `month_num` | `INT` | | No | Month number (`1`–`12`) |
| `month_name` | `VARCHAR(15)` | | No | Month name (`January`–`December`) |
| `year_month` | `VARCHAR(7)` | | No | Year-month label (`YYYY-MM`) |
| `day_of_week` | `VARCHAR(15)` | | No | Weekday name (`Monday`–`Sunday`) |
| `is_weekend` | `INT` | | No | `1` for Saturday/Sunday, `0` otherwise |
| `season` | `VARCHAR(20)` | | No | `'Winter'`, `'Spring'`, `'Summer'`, `'Autumn'` |

### 2.6 `fact_bookings`
| Column | Data Type | Key | Nullable | Description |
| :--- | :--- | :--- | :--- | :--- |
| `booking_id` | `VARCHAR(20)` | PK | No | Unique booking ID (e.g., `BK000001`) |
| `hotel_id` | `INT` | FK | No | References `dim_hotel(hotel_id)` |
| `guest_id` | `INT` | FK | No | References `dim_guest(guest_id)` |
| `room_type_id` | `INT` | FK | No | References `dim_room_type(room_type_id)` |
| `channel_id` | `INT` | FK | No | References `dim_channel(channel_id)` |
| `arrival_date_key` | `INT` | FK | No | References `dim_date(date_key)` |
| `booking_date` | `DATE` | | No | Date reservation was created |
| `arrival_date` | `DATE` | | No | Scheduled check-in date |
| `lead_time_days` | `INT` | | No | Days between `booking_date` and `arrival_date` (`>= 0` in clean) |
| `lead_time_band` | `VARCHAR(10)` | | No | `'0-7'`, `'8-30'`, `'31-90'`, `'91-180'`, `'181+'` |
| `nights` | `INT` | | No | Length of stay in nights (`>= 1` in clean) |
| `adults` | `INT` | | No | Number of adults (`>= 1` in clean) |
| `children` | `INT` | | No | Number of children (`>= 0` in clean) |
| `deposit_type` | `VARCHAR(20)` | | No | `'No Deposit'`, `'Non Refund'`, `'Refundable'` |
| `daily_rate` | `DECIMAL(10,2)` | | No | Nightly room rate in USD (`> 0` in clean) |
| `booking_status` | `VARCHAR(20)` | | No | `'Checked-Out'`, `'Confirmed'`, or `'Cancelled'` |
| `cancellation_date` | `DATE` | | Yes | Date cancelled (`NULL` when not cancelled) |

---

## 3. Synthetic Data Generation Assumptions

Every pattern below is built into `src/generate_data.py` with `random_seed = 42`:

1. **Time Window & Volume:** 50,000 unique base bookings across 24 months (`2024-01-01` to `2025-12-31`).
2. **Seasonality:** Monthly booking volume and `daily_rate` peak in summer (`Jun–Aug`) and festive winter (`Dec`), while off-peak months (`Jan–Feb`, `Nov`) have lower demand and lower seasonal rate multipliers.
3. **Channel Mix:** `Online TA` has the largest share (~45%), followed by `Direct` (~22%), `Offline TA/TO` (~16%), `Corporate` (~12%), and `GDS` (~5%).
4. **Lead-Time Risk:** Cancellation probability rises sharply with `lead_time_days`—very low for `0-7` days (~10% base), moderate for `8-30` and `31-90` days, and high for `91-180` and `181+` days.
5. **Deposit & Guest Risk:** `No Deposit` bookings cancel far more often than `Non Refund` or `Refundable` deposits; `Transient` guests and `Online TA` bookings carry higher cancellation propensity than `Corporate` or `Direct` guests.
6. **Cancellation Timing:** When a booking is cancelled, `cancellation_date` falls between `booking_date` and `arrival_date` (typically closer to arrival for last-minute drops or mid-window for long-lead bookings).
7. **Pricing (`daily_rate`):** Derived from `dim_room_type.base_rate`, multiplied by hotel star tier, seasonal multiplier, weekend surcharge, and small random noise.

---

## 4. Intentionally Injected Data-Quality Issues & Cleaning Rules

| Injected Defect | Approximate Target Share | How It Appears in `data/raw/` | Cleaning & Audit Rule (`data/clean/`) |
| :--- | :--- | :--- | :--- |
| **Duplicate Bookings** | ~2% of base bookings (~1,000 rows) | Duplicate `booking_id` rows appended to `fact_bookings.csv` | Deduplicate on `booking_id` (keep first canonical record); log exact duplicate count removed |
| **Missing Country** | ~3% of bookings | `NULL` / empty string / `'N/A'` in `dim_guest.country` | Impute `'Unknown'` in `dim_guest.country`; log both guest rows and booking rows affected |
| **Zero-Night Stays** | ~1% of bookings | `nights = 0` in `fact_bookings.csv` | Quarantine to `data/clean/fact_bookings_quarantine.csv` with reason `'zero_night_stay'` so ADR (`revenue / nights`) is never divided by zero and no row is dropped silently |
| **Invalid Values** | ~0.8% of bookings | Negative `lead_time_days`, `daily_rate <= 0`, `adults <= 0`, or invalid `cancellation_date` | Quarantine out-of-range numeric/date errors to `fact_bookings_quarantine.csv` with explicit reason codes; log exact counts |
| **Inconsistent Text** | ~5% of rows | Mixed case (`'cancelled'`, `'CANCELLED'`), typos (`'Canceled'`), extra spaces (`' no deposit '`, `' india '`) | Trim whitespace and map to canonical values (`'Cancelled'`, `'No Deposit'`, `'India'`, etc.); log rows standardized |
