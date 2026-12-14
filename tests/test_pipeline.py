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
    """Raw dataset must contain the documented synthetic anomalies."""
    raw_fact = pd.read_csv(RAW_DIR / "fact_bookings.csv", keep_default_na=False)
    raw_guest = pd.read_csv(RAW_DIR / "dim_guest.csv", keep_default_na=False)

    assert len(raw_fact) == 51_000
    assert raw_fact["booking_id"].duplicated().sum() == 1_000
    assert (pd.to_numeric(raw_fact["nights"], errors="coerce") == 0).sum() >= 450

    missing_guest = raw_guest["country"].isin(["", "   ", "N/A"]).sum()
    assert missing_guest == 600


def test_cleaning_audit_reconciliation() -> None:
    """No row may be dropped silently: clean + duplicates + quarantine == raw."""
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


def test_clean_uniqueness_and_constraints() -> None:
    """Clean tables must have 0 duplicate booking IDs and valid domain ranges."""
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
    """Every foreign key in clean fact_bookings must exist in its dimension table."""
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


def test_lead_time_band_monotonic_risk() -> None:
    """Cancellation rate must rise across the 5 ordered lead-time bands."""
    band_kpis = pd.read_csv(REPORTS_DIR / "lead_time_band_kpis.csv")
    assert list(band_kpis["lead_time_band"]) == ["0-7", "8-30", "31-90", "91-180", "181+"]
    rates = list(band_kpis["cancellation_rate_pct"])
    assert rates == sorted(rates), f"Expected increasing cancellation rates, got {rates}"


def test_python_and_sql_kpis_match() -> None:
    """SQL business queries must match Python KPI outputs across all segments."""
    rec = pd.read_csv(REPORTS_DIR / "excel_crosscheck_reconciliation.csv")
    assert len(rec) >= 40
    assert (rec["status"] == "MATCH").all()
    assert rec["abs_diff"].max() < 0.01

    # Also verify live SQL execution on clean CSVs for Q0 overall KPIs
    conn = sqlite3.connect(":memory:")
    pd.read_csv(CLEAN_DIR / "fact_bookings.csv").to_sql("FACT_BOOKINGS", conn, index=False)
    sql_txt = (SQL_DIR / "04_business_queries.sql").read_text(encoding="utf-8")
    q0 = [
        "\n".join(ln for ln in s.splitlines() if not ln.strip().startswith("--")).strip()
        for s in sql_txt.split(";")
        if s.strip()
    ][0]
    sql_row = pd.read_sql_query(q0, conn).iloc[0]
    py_row = pd.read_csv(REPORTS_DIR / "kpi_overall.csv").iloc[0]
    assert abs(float(sql_row["cancellation_rate_pct"]) - float(py_row["cancellation_rate_pct"])) < 0.01
    assert abs(float(sql_row["realised_revenue"]) - float(py_row["realised_revenue"])) < 0.01


def test_high_risk_profile_and_charts_exist() -> None:
    """High-risk profile and all 5 output charts must be present and valid."""
    summary = json.loads((REPORTS_DIR / "kpi_summary.json").read_text(encoding="utf-8"))
    hr = summary["high_risk_profile"]
    assert hr["booking_count"] >= 100
    assert hr["segment_cancel_rate_pct"] > hr["overall_cancel_rate_pct"] + 20.0

    fig_dir = REPORTS_DIR / "figures"
    pngs = list(fig_dir.glob("*.png"))
    assert len(pngs) == 5
    for p in pngs:
        assert p.stat().st_size > 10_000
