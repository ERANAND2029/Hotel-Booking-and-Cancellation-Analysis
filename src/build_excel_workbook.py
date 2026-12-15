"""Build Formatted Excel Cross-Check Workbook (reports/hotel_booking_crosscheck.xlsx).

Creates a multi-sheet Excel workbook with formatted headers, currency/percent
styles, and live Excel formulas (=SUM, =AVERAGE, =C2/B2) so anyone opening
the file in Microsoft Excel can inspect and cross-check Python & SQL KPIs.
"""

from pathlib import Path
import pandas as pd


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def write_sheet_with_format(
    writer: pd.ExcelWriter,
    df: pd.DataFrame,
    sheet_name: str,
    header_fmt,
    currency_cols: set[str],
    pct_cols: set[str],
    int_cols: set[str],
    currency_fmt,
    pct_fmt,
    int_fmt,
) -> None:
    """Write a DataFrame to an Excel sheet with auto-fit columns and formats."""
    df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1, header=False)
    ws = writer.sheets[sheet_name]

    for col_idx, col_name in enumerate(df.columns):
        ws.write(0, col_idx, col_name, header_fmt)
        max_len = max([len(str(col_name))] + [len(str(v)) for v in df[col_name].head(50)]) + 4
        col_fmt = None
        if col_name in currency_cols:
            col_fmt = currency_fmt
        elif col_name in pct_cols:
            col_fmt = pct_fmt
        elif col_name in int_cols:
            col_fmt = int_fmt
        ws.set_column(col_idx, col_idx, min(max_len, 42), col_fmt)


def main() -> None:
    """Generate reports/hotel_booking_crosscheck.xlsx from computed KPI tables."""
    root = get_project_root()
    reports_dir = root / "reports"
    sql_dir = reports_dir / "sql_results"

    overall_df = pd.read_csv(reports_dir / "kpi_overall.csv")
    monthly_df = pd.read_csv(reports_dir / "monthly_kpis.csv")
    channel_df = pd.read_csv(reports_dir / "channel_kpis.csv")
    band_df = pd.read_csv(reports_dir / "lead_time_band_kpis.csv")
    high_risk_df = pd.read_csv(sql_dir / "q07_high_risk_profile.csv").head(20)
    rec_df = pd.read_csv(reports_dir / "excel_crosscheck_reconciliation.csv")

    out_xlsx = reports_dir / "hotel_booking_crosscheck.xlsx"
    with pd.ExcelWriter(out_xlsx, engine="xlsxwriter") as writer:
        wb = writer.book
        header_fmt = wb.add_format(
            {"bold": True, "bg_color": "#1E3A8A", "font_color": "#FFFFFF", "border": 1}
        )
        title_fmt = wb.add_format({"bold": True, "font_size": 13, "font_color": "#0F172A"})
        currency_fmt = wb.add_format({"num_format": "$#,##0.00"})
        pct_fmt = wb.add_format({"num_format": "0.00"})
        int_fmt = wb.add_format({"num_format": "#,##0"})

        currency_cols = {
            "adr",
            "realised_revenue",
            "revenue_lost",
            "revenue_lost_to_cancellations",
        }
        pct_cols = {
            "cancellation_rate_pct",
            "segment_cancel_rate_pct",
            "overall_cancel_rate_pct",
            "diff_vs_overall_pct_pts",
            "avg_lead_time_days",
            "avg_length_of_stay",
        }
        int_cols = {"total_bookings", "cancelled_bookings", "booking_count", "cancelled_count"}

        write_sheet_with_format(
            writer, overall_df, "Overall_KPIs", header_fmt, currency_cols, pct_cols, int_cols, currency_fmt, pct_fmt, int_fmt
        )
        write_sheet_with_format(
            writer, monthly_df, "Monthly_Trends", header_fmt, currency_cols, pct_cols, int_cols, currency_fmt, pct_fmt, int_fmt
        )
        write_sheet_with_format(
            writer, channel_df, "Channel_KPIs", header_fmt, currency_cols, pct_cols, int_cols, currency_fmt, pct_fmt, int_fmt
        )
        write_sheet_with_format(
            writer, band_df, "Lead_Time_Bands", header_fmt, currency_cols, pct_cols, int_cols, currency_fmt, pct_fmt, int_fmt
        )
        write_sheet_with_format(
            writer, high_risk_df, "High_Risk_Segments", header_fmt, currency_cols, pct_cols, int_cols, currency_fmt, pct_fmt, int_fmt
        )
        write_sheet_with_format(
            writer, rec_df, "Python_SQL_Reconciliation", header_fmt, set(), set(), set(), currency_fmt, pct_fmt, int_fmt
        )

        # Add live Excel formula summary block on Overall_KPIs sheet
        ws_ov = writer.sheets["Overall_KPIs"]
        ws_ov.write(4, 0, "Excel Live Formula Cross-Check (Computed from Channel_KPIs / Monthly_Trends)", title_fmt)
        ws_ov.write(5, 0, "Check Metric", header_fmt)
        ws_ov.write(5, 1, "Excel Formula Result", header_fmt)

        ws_ov.write(6, 0, "Total Bookings (SUM of Channel_KPIs)")
        ws_ov.write_formula(6, 1, "=SUM(Channel_KPIs!C2:C6)", int_fmt)

        ws_ov.write(7, 0, "Cancelled Bookings (SUM of Channel_KPIs)")
        ws_ov.write_formula(7, 1, "=SUM(Channel_KPIs!D2:D6)", int_fmt)

        ws_ov.write(8, 0, "Cancellation Rate % (Cancelled / Total * 100)")
        ws_ov.write_formula(8, 1, "=B8/B7*100", pct_fmt)

        ws_ov.write(9, 0, "Realised Revenue (SUM of Channel_KPIs)")
        ws_ov.write_formula(9, 1, "=SUM(Channel_KPIs!H2:H6)", currency_fmt)

        ws_ov.write(10, 0, "Revenue Lost (SUM of Channel_KPIs)")
        ws_ov.write_formula(10, 1, "=SUM(Channel_KPIs!I2:I6)", currency_fmt)

        ws_ov.write(11, 0, "Synthetic Data Note: All values are simulated (seed = 42)")
        ws_ov.set_column(0, 0, 44)
        ws_ov.set_column(1, 1, 22)

    print("Excel workbook created:", out_xlsx)


if __name__ == "__main__":
    main()
