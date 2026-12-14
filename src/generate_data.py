"""Synthetic Hotel Booking Star-Schema Data Generator.

Generates 24 months (2024-01-01 to 2025-12-31) of synthetic hospitality
booking records using a fixed random seed (42) for full reproducibility.

Outputs raw CSV files to data/raw/:
    - dim_hotel.csv
    - dim_guest.csv
    - dim_room_type.csv
    - dim_channel.csv
    - dim_date.csv
    - fact_bookings.csv (50,000 base bookings + 1,000 duplicate rows = 51,000 rows)

Note: All data is synthetic and intended solely for analytics education
and pipeline verification.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
BASE_BOOKINGS = 50_000
START_DATE = "2024-01-01"
END_DATE = "2025-12-31"


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def build_dim_hotel() -> pd.DataFrame:
    """Create the synthetic hotel dimension table (6 properties)."""
    hotels = [
        (1, "Grand Metro City Hotel", "City Hotel", "Mumbai", "India", 5, 320),
        (2, "Urban Crest Inn", "City Hotel", "Bengaluru", "India", 4, 240),
        (3, "Capital Business Suites", "City Hotel", "New Delhi", "India", 4, 210),
        (4, "Azure Bay Resort", "Resort Hotel", "Goa", "India", 5, 280),
        (5, "Emerald Hills Retreat", "Resort Hotel", "Jaipur", "India", 4, 190),
        (6, "Coral Cove Villas", "Resort Hotel", "Kochi", "India", 3, 150),
    ]
    return pd.DataFrame(
        hotels,
        columns=[
            "hotel_id",
            "hotel_name",
            "hotel_type",
            "city",
            "hotel_country",
            "star_rating",
            "total_rooms",
        ],
    )


def build_dim_room_type() -> pd.DataFrame:
    """Create the room type dimension table (5 room tiers)."""
    rooms = [
        (1, "STD", "Standard", 2, 95.00),
        (2, "DLX", "Deluxe", 3, 135.00),
        (3, "SUP", "Superior", 3, 170.00),
        (4, "STE", "Suite", 4, 260.00),
        (5, "FAM", "Family", 5, 210.00),
    ]
    return pd.DataFrame(
        rooms,
        columns=[
            "room_type_id",
            "room_code",
            "room_name",
            "max_occupancy",
            "base_rate",
        ],
    )


def build_dim_channel() -> pd.DataFrame:
    """Create the booking channel dimension table (5 channels)."""
    channels = [
        (1, "Online TA", "OTA", 18.00),
        (2, "Direct", "Direct", 0.00),
        (3, "Corporate", "B2B", 8.00),
        (4, "Offline TA/TO", "B2B", 12.00),
        (5, "GDS", "B2B", 10.00),
    ]
    return pd.DataFrame(
        channels,
        columns=["channel_id", "channel_name", "channel_group", "commission_pct"],
    )


def build_dim_date() -> pd.DataFrame:
    """Create the calendar date dimension covering 2024-01-01 to 2025-12-31."""
    dates = pd.date_range(start=START_DATE, end=END_DATE, freq="D")

    def map_season(month: int) -> str:
        if month in (12, 1, 2):
            return "Winter"
        if month in (3, 4, 5):
            return "Spring"
        if month in (6, 7, 8):
            return "Summer"
        return "Autumn"

    df_date = pd.DataFrame({"full_date": dates})
    df_date["date_key"] = df_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    df_date["year_num"] = df_date["full_date"].dt.year
    df_date["quarter_num"] = df_date["full_date"].dt.quarter
    df_date["month_num"] = df_date["full_date"].dt.month
    df_date["month_name"] = df_date["full_date"].dt.month_name()
    df_date["year_month"] = df_date["full_date"].dt.strftime("%Y-%m")
    df_date["day_of_week"] = df_date["full_date"].dt.day_name()
    df_date["is_weekend"] = (df_date["full_date"].dt.dayofweek >= 5).astype(int)
    df_date["season"] = df_date["month_num"].map(map_season)
    df_date["full_date"] = df_date["full_date"].dt.strftime("%Y-%m-%d")

    cols = [
        "date_key",
        "full_date",
        "year_num",
        "quarter_num",
        "month_num",
        "month_name",
        "year_month",
        "day_of_week",
        "is_weekend",
        "season",
    ]
    return df_date[cols]


def build_dim_guest(rng: np.random.Generator, n_guests: int = 20_000) -> pd.DataFrame:
    """Create synthetic guest profiles with ~3% missing country & inconsistent text."""
    countries = [
        "India",
        "USA",
        "UK",
        "Germany",
        "France",
        "UAE",
        "Singapore",
        "Australia",
        "Canada",
        "Japan",
    ]
    country_probs = [0.36, 0.14, 0.12, 0.08, 0.07, 0.07, 0.05, 0.04, 0.04, 0.03]
    guest_types = ["Transient", "Transient-Party", "Contract", "Group"]
    guest_probs = [0.68, 0.16, 0.10, 0.06]
    loyalty_tiers = ["None", "Silver", "Gold", "Platinum"]
    loyalty_probs = [0.58, 0.24, 0.13, 0.05]

    guest_countries = rng.choice(countries, size=n_guests, p=country_probs).astype(object)
    g_types = rng.choice(guest_types, size=n_guests, p=guest_probs).astype(object)
    l_tiers = rng.choice(loyalty_tiers, size=n_guests, p=loyalty_probs)
    is_repeat = (l_tiers != "None").astype(int)

    # Inject exactly 3% missing country values using mixed representations
    n_missing = int(round(0.03 * n_guests))
    missing_idx = rng.choice(n_guests, size=n_missing, replace=False)
    missing_tokens = [None, "", "   ", "N/A"]
    for pos, idx in enumerate(missing_idx):
        guest_countries[idx] = missing_tokens[pos % len(missing_tokens)]

    # Inject ~5% inconsistent text casing/whitespace on non-missing countries and guest_types
    non_missing = np.setdiff1d(np.arange(n_guests), missing_idx)
    dirty_country_idx = rng.choice(non_missing, size=int(0.05 * n_guests), replace=False)
    for idx in dirty_country_idx:
        val = str(guest_countries[idx])
        variant = idx % 3
        if variant == 0:
            guest_countries[idx] = f" {val.lower()} "
        elif variant == 1:
            guest_countries[idx] = val.upper()
        else:
            guest_countries[idx] = f"  {val}"

    dirty_gt_idx = rng.choice(n_guests, size=int(0.04 * n_guests), replace=False)
    for idx in dirty_gt_idx:
        val = str(g_types[idx])
        g_types[idx] = val.lower() if idx % 2 == 0 else f" {val.upper()} "

    return pd.DataFrame(
        {
            "guest_id": np.arange(1, n_guests + 1),
            "country": guest_countries,
            "guest_type": g_types,
            "loyalty_tier": l_tiers,
            "is_repeated_guest": is_repeat,
        }
    )


def build_fact_bookings(
    rng: np.random.Generator,
    dim_hotel: pd.DataFrame,
    dim_guest: pd.DataFrame,
    dim_room_type: pd.DataFrame,
    dim_channel: pd.DataFrame,
    dim_date: pd.DataFrame,
) -> pd.DataFrame:
    """Create 50,000 base bookings + ~2% duplicate rows + documented raw defects."""
    n = BASE_BOOKINGS

    # 1. Seasonal arrival date sampling across 24 months
    # Higher demand in Jun-Aug (summer) and Dec (festive winter)
    month_weights = {
        1: 0.72,
        2: 0.75,
        3: 0.90,
        4: 0.95,
        5: 1.05,
        6: 1.25,
        7: 1.32,
        8: 1.28,
        9: 0.98,
        10: 1.02,
        11: 0.80,
        12: 1.22,
    }
    date_weights = dim_date["month_num"].map(month_weights).to_numpy()
    date_weights = date_weights / date_weights.sum()

    date_indices = rng.choice(len(dim_date), size=n, p=date_weights)
    arrival_dates = pd.to_datetime(dim_date["full_date"].iloc[date_indices].to_numpy())
    arrival_date_keys = dim_date["date_key"].iloc[date_indices].to_numpy()
    arrival_months = dim_date["month_num"].iloc[date_indices].to_numpy()
    is_weekend = dim_date["is_weekend"].iloc[date_indices].to_numpy()

    # 2. Dimension foreign keys
    hotel_ids = rng.choice(
        dim_hotel["hotel_id"].to_numpy(),
        size=n,
        p=[0.24, 0.18, 0.15, 0.20, 0.13, 0.10],
    )
    room_type_ids = rng.choice(
        dim_room_type["room_type_id"].to_numpy(),
        size=n,
        p=[0.42, 0.28, 0.15, 0.08, 0.07],
    )
    channel_ids = rng.choice(
        dim_channel["channel_id"].to_numpy(),
        size=n,
        p=[0.45, 0.22, 0.12, 0.16, 0.05],
    )
    guest_ids = rng.integers(1, len(dim_guest) + 1, size=n)

    # Clean guest_type lookup for realistic cancellation propensity
    guest_type_clean = (
        dim_guest.set_index("guest_id")["guest_type"]
        .loc[guest_ids]
        .astype(str)
        .str.strip()
        .str.title()
        .to_numpy()
    )

    # 3. Lead time sampled across the 5 bands (0-7, 8-30, 31-90, 91-180, 181+)
    band_choices = rng.choice(
        [0, 1, 2, 3, 4],
        size=n,
        p=[0.20, 0.26, 0.27, 0.16, 0.11],
    )
    lead_time_days = np.empty(n, dtype=int)
    lead_ranges = [(0, 7), (8, 30), (31, 90), (91, 180), (181, 365)]
    for b_idx, (low, high) in enumerate(lead_ranges):
        mask = band_choices == b_idx
        lead_time_days[mask] = rng.integers(low, high + 1, size=mask.sum())

    booking_dates = arrival_dates - pd.to_timedelta(lead_time_days, unit="D")

    # 4. Stay length and guest counts
    nights = rng.choice(
        [1, 2, 3, 4, 5, 6, 7, 10, 14],
        size=n,
        p=[0.20, 0.26, 0.22, 0.13, 0.08, 0.04, 0.04, 0.02, 0.01],
    )
    adults = rng.choice([1, 2, 3, 4], size=n, p=[0.28, 0.56, 0.11, 0.05])
    children = rng.choice([0, 1, 2, 3], size=n, p=[0.74, 0.15, 0.09, 0.02])

    # 5. Deposit type (Non Refund more common on short/corporate or discounted deals)
    deposit_types = rng.choice(
        ["No Deposit", "Non Refund", "Refundable"],
        size=n,
        p=[0.76, 0.14, 0.10],
    ).astype(object)

    # 6. Daily rate calculation from room base rate + hotel tier + season + weekend + noise
    room_base_map = dim_room_type.set_index("room_type_id")["base_rate"].to_dict()
    hotel_star_map = dim_hotel.set_index("hotel_id")["star_rating"].to_dict()
    base_rates = np.array([room_base_map[r] for r in room_type_ids])
    star_mult = np.array([1.0 + (hotel_star_map[h] - 3) * 0.18 for h in hotel_ids])
    season_mult_map = {
        1: 0.88,
        2: 0.90,
        3: 0.98,
        4: 1.02,
        5: 1.08,
        6: 1.22,
        7: 1.28,
        8: 1.25,
        9: 1.04,
        10: 1.05,
        11: 0.92,
        12: 1.24,
    }
    season_mult = np.array([season_mult_map[m] for m in arrival_months])
    weekend_mult = np.where(is_weekend == 1, 1.12, 1.00)
    noise = rng.normal(loc=1.0, scale=0.08, size=n).clip(0.78, 1.30)
    daily_rate = np.round(base_rates * star_mult * season_mult * weekend_mult * noise, 2)

    # 7. Realistic cancellation probability
    # Lead-time base risk
    lt_prob = np.select(
        [
            lead_time_days <= 7,
            lead_time_days <= 30,
            lead_time_days <= 90,
            lead_time_days <= 180,
            lead_time_days > 180,
        ],
        [0.08, 0.18, 0.30, 0.44, 0.58],
    )
    # Channel adjustment: 1=Online TA (+0.10), 2=Direct (-0.08), 3=Corporate (-0.10)
    ch_adj = np.select(
        [channel_ids == 1, channel_ids == 2, channel_ids == 3, channel_ids == 4, channel_ids == 5],
        [0.10, -0.08, -0.10, 0.02, -0.03],
    )
    # Deposit adjustment: No Deposit (+0.07), Non Refund (-0.18), Refundable (-0.04)
    dep_adj = np.select(
        [deposit_types == "No Deposit", deposit_types == "Non Refund", deposit_types == "Refundable"],
        [0.07, -0.18, -0.04],
    )
    # Guest type adjustment: Transient (+0.05), Contract (-0.06)
    gt_adj = np.select(
        [
            guest_type_clean == "Transient",
            guest_type_clean == "Transient-Party",
            guest_type_clean == "Contract",
            guest_type_clean == "Group",
        ],
        [0.05, 0.00, -0.06, -0.03],
    )

    cancel_prob = np.clip(lt_prob + ch_adj + dep_adj + gt_adj, 0.03, 0.88)
    is_cancelled = rng.random(n) < cancel_prob

    # Assign status: Cancelled, Confirmed (late Dec 2025 non-cancelled), Checked-Out (rest)
    booking_status = np.where(
        is_cancelled,
        "Cancelled",
        np.where(arrival_dates >= pd.Timestamp("2025-12-15"), "Confirmed", "Checked-Out"),
    ).astype(object)

    # Cancellation date lies between booking_date and arrival_date for cancelled bookings
    cancel_offsets = np.where(
        lead_time_days > 0,
        (rng.uniform(0.15, 0.95, size=n) * lead_time_days).astype(int),
        0,
    )
    raw_cancel_dates = booking_dates + pd.to_timedelta(cancel_offsets, unit="D")
    cancellation_date = pd.Series(
        np.where(is_cancelled, raw_cancel_dates.strftime("%Y-%m-%d"), None),
        dtype=object,
    )

    df = pd.DataFrame(
        {
            "booking_id": [f"BK{i:06d}" for i in range(1, n + 1)],
            "hotel_id": hotel_ids,
            "guest_id": guest_ids,
            "room_type_id": room_type_ids,
            "channel_id": channel_ids,
            "arrival_date_key": arrival_date_keys,
            "booking_date": booking_dates.strftime("%Y-%m-%d"),
            "arrival_date": arrival_dates.strftime("%Y-%m-%d"),
            "lead_time_days": lead_time_days,
            "nights": nights,
            "adults": adults,
            "children": children,
            "deposit_type": deposit_types,
            "daily_rate": daily_rate,
            "booking_status": booking_status,
            "cancellation_date": cancellation_date,
        }
    )

    # ------------------------------------------------------------------
    # INTENTIONALLY INJECTED DATA QUALITY ISSUES (documented in docs/04)
    # ------------------------------------------------------------------

    # A. ~1% zero-night stays (500 rows)
    zero_night_idx = rng.choice(n, size=500, replace=False)
    df.loc[zero_night_idx, "nights"] = 0

    # B. Invalid values (~400 rows outside zero-night stays)
    remaining_idx = np.setdiff1d(np.arange(n), zero_night_idx)
    invalid_pool = rng.choice(remaining_idx, size=400, replace=False)

    neg_lt_idx = invalid_pool[:120]
    df.loc[neg_lt_idx, "lead_time_days"] = rng.integers(-10, 0, size=120)

    bad_rate_idx = invalid_pool[120:240]
    df.loc[bad_rate_idx, "daily_rate"] = rng.choice([0.0, -25.0, -80.5], size=120)

    zero_guest_idx = invalid_pool[240:320]
    df.loc[zero_guest_idx, "adults"] = 0
    df.loc[zero_guest_idx, "children"] = 0

    bad_cancel_idx = invalid_pool[320:400]
    # Force inconsistent cancellation_date on non-cancelled or out-of-order cancel dates
    for idx in bad_cancel_idx[:40]:
        df.loc[idx, "booking_status"] = "Checked-Out"
        df.loc[idx, "cancellation_date"] = df.loc[idx, "arrival_date"]
    for idx in bad_cancel_idx[40:]:
        df.loc[idx, "booking_status"] = "Cancelled"
        arr = pd.Timestamp(df.loc[idx, "arrival_date"]) + pd.Timedelta(days=5)
        df.loc[idx, "cancellation_date"] = arr.strftime("%Y-%m-%d")

    # C. Inconsistent text (~5% of rows in deposit_type and booking_status)
    text_pool = np.setdiff1d(np.arange(n), np.concatenate([zero_night_idx, invalid_pool]))
    dirty_dep_idx = rng.choice(text_pool, size=1250, replace=False)
    dep_variants = {
        "No Deposit": ["no deposit", " NO DEPOSIT ", "No-Deposit"],
        "Non Refund": ["non refund", "NON REFUND", "Non-Refund"],
        "Refundable": ["refundable", " REFUNDABLE ", "Refundable "],
    }
    for pos, idx in enumerate(dirty_dep_idx):
        cur = df.loc[idx, "deposit_type"]
        df.loc[idx, "deposit_type"] = dep_variants[cur][pos % 3]

    dirty_st_idx = rng.choice(text_pool, size=1250, replace=False)
    st_variants = {
        "Cancelled": ["cancelled", "CANCELLED", "Canceled"],
        "Checked-Out": ["checked-out", "Checked Out", " CHECKED-OUT "],
        "Confirmed": ["confirmed", "CONFIRMED", " Confirmed "],
    }
    for pos, idx in enumerate(dirty_st_idx):
        cur = df.loc[idx, "booking_status"]
        df.loc[idx, "booking_status"] = st_variants[cur][pos % 3]

    # D. ~2% duplicate booking rows (1,000 duplicate rows appended -> 51,000 raw rows)
    dup_idx = rng.choice(n, size=1000, replace=False)
    dup_rows = df.iloc[dup_idx].copy()
    df_raw = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle raw table deterministically so duplicates are distributed naturally
    df_raw = df_raw.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    return df_raw


def main() -> None:
    """Generate all star-schema raw CSV files into data/raw/."""
    rng = np.random.default_rng(SEED)
    root = get_project_root()
    raw_dir = root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    dim_hotel = build_dim_hotel()
    dim_room_type = build_dim_room_type()
    dim_channel = build_dim_channel()
    dim_date = build_dim_date()
    dim_guest = build_dim_guest(rng, n_guests=20_000)
    fact_bookings = build_fact_bookings(
        rng, dim_hotel, dim_guest, dim_room_type, dim_channel, dim_date
    )

    dim_hotel.to_csv(raw_dir / "dim_hotel.csv", index=False)
    dim_room_type.to_csv(raw_dir / "dim_room_type.csv", index=False)
    dim_channel.to_csv(raw_dir / "dim_channel.csv", index=False)
    dim_date.to_csv(raw_dir / "dim_date.csv", index=False)
    dim_guest.to_csv(raw_dir / "dim_guest.csv", index=False)
    fact_bookings.to_csv(raw_dir / "fact_bookings.csv", index=False)

    print("Synthetic raw data generated successfully (seed=42):")
    print(f"  dim_hotel.csv     : {len(dim_hotel):,} rows")
    print(f"  dim_room_type.csv : {len(dim_room_type):,} rows")
    print(f"  dim_channel.csv   : {len(dim_channel):,} rows")
    print(f"  dim_date.csv      : {len(dim_date):,} rows")
    print(f"  dim_guest.csv     : {len(dim_guest):,} rows")
    print(f"  fact_bookings.csv : {len(fact_bookings):,} rows (50,000 base + 1,000 duplicates)")


if __name__ == "__main__":
    main()
