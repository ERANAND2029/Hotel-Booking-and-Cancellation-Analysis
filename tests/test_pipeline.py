"""Automated Verification Tests for the Hotel Booking & Cancellation Pipeline."""

import json
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
REPORTS_DIR = ROOT / "reports"
SQL_DIR = ROOT / "sql"

EXPECTED_BANDS = {"0-7", "8-30", "31-90", "91-180", "181+"}


def test_raw_defects_injected() -> None:
    """TC-01: Raw dataset contains documented duplicates, missing country, and zero-night stays."""
    raw_fact = pd.read_csv(RAW_DIR / "fact_bookings.csv", keep_default_na=False)
    raw_guest = pd.read_csv(RAW_DIR / "dim_guest.csv", keep_default_na=False)

    assert len(raw_fact) == 51_000
    assert raw_fact["booking_id"].duplicated().sum() == 1_000
    assert (pd.to_numeric(raw_fact["nights"], errors="coerce") == 0).sum() >= 450
    assert raw_guest["country"].isin(["", "   ", "N/A"]).sum() == 600


def test_cleaning_audit_and_data_quality_log() -> None:
    """TC-02: No silent drops and reports/data_quality_log.csv has exact required schema."""
    audit = json.loads((REPORTS_DIR / "cleaning_audit_log.json").read_text(encoding="utf-8"))
    assert audit["reconciliation_balanced"] is True
    assert (
        audit["fact_clean_rows"] + audit["duplicates_removed"] + audit["quarantined_rows"]
        == audit["fact_raw_rows"]
    )

    quarantine = pd.read_csv(CLEAN_DIR / "fact_bookings_quarantine.csv")
    assert len(quarantine) == audit["quarantined_rows"]
    assert "quarantine_reason" in quarantine.columns
    assert quarantine["quarantine_reason"].isna().sum() == 0

    dq_log = pd.read_csv(REPORTS_DIR / "data_quality_log.csv")
    assert list(dq_log.columns) == ["issue", "rule_applied", "rows_affected"]
    assert {"zero_night_stay", "duplicate_booking_id", "missing_country_dim_guest"}.issubset(
        set(dq_log["issue"])
    )


def test_clean_uniqueness_and_constraints() -> None:
    """TC-03: Clean tables have 0 duplicate booking IDs and satisfy domain CHECK ranges."""
    fact = pd.read_csv(CLEAN_DIR / "fact_bookings.csv")
    guest = pd.read_csv(CLEAN_DIR / "dim_guest.csv", keep_default_na=False)

    assert fact["booking_id"].duplicated().sum() == 0
    assert (fact["nights"] >= 1).all()
    assert (fact["daily_rate"] > 0).all()
    assert (fact["lead_time_days"] >= 0).all()
    assert (fact["adults"] >= 1).all()
    assert set(fact["lead_time_band"].unique()) == EXPECTED_BANDS
    assert set(fact["booking_status"].unique()).issubset({"Checked-Out", "Confirmed", "Cancelled"})
    assert set(fact["deposit_type"].unique()).issubset({"No Deposit", "Non Refund", "Refundable"})
    assert (guest["country"].str.strip() == "").sum() == 0


def test_zero_orphan_foreign_keys() -> None:
    """TC-04: Zero orphan foreign keys across all 5 dimension relationships."""
    fact = pd.read_csv(CLEAN_DIR / "fact_bookings.csv")
    dim_hotel = pd.read_csv(CLEAN_DIR / "dim_hotel.csv")
    dim_guest = pd.read_csv(CLEAN_DIR / "dim_guest.csv")
    dim_room = pd.read_csv(CLEAN_DIR / "dim_room_type.csv")
    dim_channel = pd.read_csv(CLEAN_DIR / "dim_channel.csv")
    dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv")

    assert fact["hotel_id"].isin(dim_hotel["hotel_id"]).all()
    assert fact["guest_id"].isin(dim_guest["guest_id"]).all()
    assert fact["room_type_id"].isin(dim_room["room_type_id"]).all()
    assert fact["channel_id"].isin(dim_channel["channel_id"]).all()
    assert fact["arrival_date_key"].isin(dim_date["date_key"]).all()


def test_adr_from_non_cancelled_only() -> None:
    """TC-05: Overall ADR matches realised revenue divided by non-cancelled nights."""
    fact = pd.read_csv(CLEAN_DIR / "fact_bookings.csv")
    non_cancel = fact.loc[fact["booking_status"] != "Cancelled"]
    expected_adr = round(
        float((non_cancel["daily_rate"] * non_cancel["nights"]).sum() / non_cancel["nights"].sum()),
        2,
    )
    py_overall = pd.read_csv(REPORTS_DIR / "kpi_overall.csv").iloc[0]
    sql_overall = pd.read_csv(REPORTS_DIR / "sql_results" / "q01_overall_kpis.csv").iloc[0]

    assert abs(float(py_overall["adr"]) - expected_adr) < 0.01
    assert abs(float(sql_overall["adr"]) - expected_adr) < 0.01


def test_lead_time_band_monotonic_risk() -> None:
    """TC-06: Cancellation rate increases across 0-7, 8-30, 31-90, 91-180, 181+."""
    band_kpis = pd.read_csv(REPORTS_DIR / "lead_time_band_kpis.csv")
    assert list(band_kpis["lead_time_band"]) == ["0-7", "8-30", "31-90", "91-180", "181+"]
    rates = list(band_kpis["cancellation_rate_pct"])
    assert rates == sorted(rates), f"Expected increasing cancellation rates, got {rates}"


def test_sqlite_schema_and_7_query_outputs() -> None:
    """TC-07: SQLite schema.sql constraints hold and all 7 SQL result CSVs match Python."""
    schema_txt = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.executescript(schema_txt)
    tables = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    assert {"dim_hotel", "dim_guest", "dim_room_type", "dim_channel", "dim_date", "fact_bookings"}.issubset(tables)

    sql_dir = REPORTS_DIR / "sql_results"
    expected_files = [
        "q01_overall_kpis.csv",
        "q02_monthly_trends_lag.csv",
        "q03_channel_performance.csv",
        "q04_lead_time_bands.csv",
        "q05_hotel_city_performance.csv",
        "q06_deposit_guest_matrix.csv",
        "q07_high_risk_profile.csv",
    ]
    for fname in expected_files:
        assert (sql_dir / fname).exists(), f"Missing {fname}"

    rec = pd.read_csv(REPORTS_DIR / "excel_crosscheck_reconciliation.csv")
    assert len(rec) == 42
    assert (rec["status"] == "MATCH").all()
    assert rec["abs_diff"].max() < 0.01


def test_high_risk_profile_and_charts_exist() -> None:
    """TC-08: High-risk booking profile and all 5 PNG charts exist and are valid."""
    summary = json.loads((REPORTS_DIR / "kpi_summary.json").read_text(encoding="utf-8"))
    hr = summary["high_risk_profile"]
    assert hr["booking_count"] >= 100
    assert hr["segment_cancel_rate_pct"] > hr["overall_cancel_rate_pct"] + 20.0

    fig_dir = REPORTS_DIR / "figures"
    pngs = list(fig_dir.glob("*.png"))
    assert len(pngs) == 5
    for p in pngs:
        assert p.stat().st_size > 10_000
