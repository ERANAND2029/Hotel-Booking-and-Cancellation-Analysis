"""Cross-Check Reconciliation: Python KPIs vs. SQL Queries & Excel Reference.

Executes the exact queries from sql/04_business_queries.sql in SQLite on
data/clean/*.csv and compares every metric (overall, monthly, channel,
lead-time band) against Python's reports/*.csv outputs.

Outputs:
    - reports/excel_crosscheck_reconciliation.csv
"""

from pathlib import Path
import sqlite3
import pandas as pd


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def load_sql_statements(sql_path: Path) -> list[str]:
    """Parse semicolon-separated SQL queries from sql_path."""
    sql_txt = sql_path.read_text(encoding="utf-8")
    stmts = []
    for raw in sql_txt.split(";"):
        lines = [ln for ln in raw.splitlines() if not ln.strip().startswith("--")]
        cleaned = "\n".join(lines).strip()
        if cleaned:
            stmts.append(cleaned)
    return stmts


def main() -> None:
    """Run SQL vs Python reconciliation and export Excel cross-check CSV."""
    root = get_project_root()
    clean_dir = root / "data" / "clean"
    reports_dir = root / "reports"

    conn = sqlite3.connect(":memory:")
    for tbl in ["dim_hotel", "dim_guest", "dim_room_type", "dim_channel", "dim_date", "fact_bookings"]:
        pd.read_csv(clean_dir / f"{tbl}.csv").to_sql(tbl.upper(), conn, index=False)

    stmts = load_sql_statements(root / "sql" / "04_business_queries.sql")
    sql_overall = pd.read_sql_query(stmts[0], conn)
    sql_monthly = pd.read_sql_query(stmts[1], conn)
    sql_channel = pd.read_sql_query(stmts[2], conn)
    sql_band = pd.read_sql_query(stmts[3], conn)

    py_overall = pd.read_csv(reports_dir / "kpi_overall.csv")
    py_monthly = pd.read_csv(reports_dir / "monthly_kpis.csv")
    py_channel = pd.read_csv(reports_dir / "channel_kpis.csv")
    py_band = pd.read_csv(reports_dir / "lead_time_band_kpis.csv")

    checks = []

    # 1. Overall comparison
    for metric in ["total_bookings", "cancelled_bookings", "cancellation_rate_pct", "avg_lead_time_days", "avg_length_of_stay", "adr", "realised_revenue", "revenue_lost_to_cancellations"]:
        py_val = float(py_overall[metric].iloc[0])
        sql_val = float(sql_overall[metric].iloc[0])
        checks.append({
            "scope": "Overall",
            "segment": "All",
            "metric": metric,
            "python_value": py_val,
            "sql_value": sql_val,
            "abs_diff": round(abs(py_val - sql_val), 4),
            "status": "MATCH" if abs(py_val - sql_val) < 0.01 else "MISMATCH",
        })

    # 2. Monthly cancellation rate comparison (24 months)
    m_join = py_monthly.merge(sql_monthly, on="year_month", suffixes=("_py", "_sql"))
    for _, r in m_join.iterrows():
        diff = round(abs(float(r["cancellation_rate_pct_py"]) - float(r["cancellation_rate_pct_sql"])), 4)
        checks.append({
            "scope": "Monthly",
            "segment": r["year_month"],
            "metric": "cancellation_rate_pct",
            "python_value": float(r["cancellation_rate_pct_py"]),
            "sql_value": float(r["cancellation_rate_pct_sql"]),
            "abs_diff": diff,
            "status": "MATCH" if diff < 0.01 else "MISMATCH",
        })

    # 3. Channel cancellation rate comparison (5 channels)
    c_join = py_channel.merge(sql_channel, on="channel_name", suffixes=("_py", "_sql"))
    for _, r in c_join.iterrows():
        diff = round(abs(float(r["cancellation_rate_pct_py"]) - float(r["cancellation_rate_pct_sql"])), 4)
        checks.append({
            "scope": "Channel",
            "segment": r["channel_name"],
            "metric": "cancellation_rate_pct",
            "python_value": float(r["cancellation_rate_pct_py"]),
            "sql_value": float(r["cancellation_rate_pct_sql"]),
            "abs_diff": diff,
            "status": "MATCH" if diff < 0.01 else "MISMATCH",
        })

    # 4. Lead-time band cancellation rate comparison (5 bands)
    b_join = py_band.merge(sql_band, on="lead_time_band", suffixes=("_py", "_sql"))
    for _, r in b_join.iterrows():
        diff = round(abs(float(r["cancellation_rate_pct_py"]) - float(r["cancellation_rate_pct_sql"])), 4)
        checks.append({
            "scope": "LeadTimeBand",
            "segment": r["lead_time_band"],
            "metric": "cancellation_rate_pct",
            "python_value": float(r["cancellation_rate_pct_py"]),
            "sql_value": float(r["cancellation_rate_pct_sql"]),
            "abs_diff": diff,
            "status": "MATCH" if diff < 0.01 else "MISMATCH",
        })

    rec_df = pd.DataFrame(checks)
    out_csv = reports_dir / "excel_crosscheck_reconciliation.csv"
    rec_df.to_csv(out_csv, index=False)

    mismatches = int((rec_df["status"] != "MATCH").sum())
    print(f"Cross-check completed: {len(rec_df)} checks, mismatches = {mismatches}, max_diff = {rec_df['abs_diff'].max()}")
    if mismatches > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
