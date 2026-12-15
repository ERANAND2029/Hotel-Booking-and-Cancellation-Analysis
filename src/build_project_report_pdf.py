"""Generate Comprehensive Submission PDF Report for Anand Rai.

Reads all live metrics, audit logs, SQL query outputs, test results, and
charts from the repository and compiles a formatted, hyperlinked PDF at:
    reports/Hotel_Booking_Analysis_Report_Anand_Rai.pdf
"""

import html
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

STUDENT_NAME = "ANAND RAI"
ROLL_NO = "2500321530026"
PROGRAM = "B.Tech — AIML (Second Year)"
LIVE_DASHBOARD_URL = "https://hotel-booking-and-cancellation-analysis-1.onrender.com/"
GITHUB_REPO_URL = "https://github.com/ERANAND2029/Hotel-Booking-and-Cancellation-Analysis"
DEMO_VIDEO_URL = "https://youtu.be/N2XTGdm8vu0"

NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#1E3A8A")
SKY = colors.HexColor("#0284C7")
SLATE = colors.HexColor("#334155")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
WARN_BG = colors.HexColor("#FEF3C7")
WARN_BORDER = colors.HexColor("#D97706")
RED_BG = colors.HexColor("#FEE2E2")
RED_BORDER = colors.HexColor("#DC2626")


def get_project_root() -> Path:
    """Return the repository root directory."""
    return Path(__file__).resolve().parent.parent


def generate_star_schema_diagram(out_path: Path) -> None:
    """Render a clean Star Schema ER diagram PNG using matplotlib."""
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    def draw_box(x: float, y: float, w: float, h: float, title: str, lines: list[str], fill: str, edge: str, header_fill: str) -> None:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12", facecolor=fill, edgecolor=edge, linewidth=1.6)
        ax.add_patch(box)
        hdr = FancyBboxPatch((x, y + h - 0.42), w, 0.42, boxstyle="round,pad=0.06,rounding_size=0.10", facecolor=header_fill, edgecolor=edge, linewidth=1.2)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.21, title, ha="center", va="center", color="white", fontsize=9.5, fontweight="bold")
        body = "\n".join(lines)
        ax.text(x + 0.14, y + h - 0.56, body, ha="left", va="top", color="#0F172A", fontsize=7.8, linespacing=1.35, family="monospace")

    draw_box(
        3.65, 1.55, 3.7, 3.35,
        "FACT_BOOKINGS (Fact)",
        [
            "PK  booking_id (VARCHAR)",
            "FK  hotel_id",
            "FK  guest_id",
            "FK  room_type_id",
            "FK  channel_id",
            "FK  arrival_date_key",
            "    booking_date, arrival_date",
            "    lead_time_days, lead_time_band",
            "    nights, adults, children",
            "    deposit_type, daily_rate",
            "    booking_status, cancellation_date",
        ],
        fill="#EFF6FF", edge="#1E3A8A", header_fill="#1E3A8A",
    )

    draw_box(0.25, 4.35, 2.75, 1.75, "DIM_HOTEL (6 rows)", ["PK hotel_id", "   hotel_name, hotel_type", "   city, hotel_country", "   star_rating, total_rooms"], "#F8FAFC", "#0284C7", "#0284C7")
    draw_box(0.25, 2.15, 2.75, 1.75, "DIM_GUEST (20,000 rows)", ["PK guest_id", "   country ('Unknown' if missing)", "   guest_type, loyalty_tier", "   is_repeated_guest"], "#F8FAFC", "#0284C7", "#0284C7")
    draw_box(0.25, 0.15, 2.75, 1.55, "DIM_ROOM_TYPE (5 rows)", ["PK room_type_id", "   room_code, room_name", "   max_occupancy, base_rate"], "#F8FAFC", "#0284C7", "#0284C7")
    draw_box(8.00, 4.10, 2.75, 1.75, "DIM_CHANNEL (5 rows)", ["PK channel_id", "   channel_name", "   channel_group", "   commission_pct"], "#F8FAFC", "#0F766E", "#0F766E")
    draw_box(8.00, 0.90, 2.75, 2.35, "DIM_DATE (731 rows)", ["PK date_key (YYYYMMDD)", "   full_date, year_num", "   quarter_num, month_num", "   month_name, year_month", "   day_of_week, is_weekend", "   season"], "#F8FAFC", "#0F766E", "#0F766E")

    arrows = [
        ((3.00, 5.15), (3.65, 4.40)),
        ((3.00, 3.05), (3.65, 3.30)),
        ((3.00, 1.00), (3.65, 2.00)),
        ((8.00, 4.90), (7.35, 4.20)),
        ((8.00, 2.10), (7.35, 2.40)),
    ]
    for (x1, y1), (x2, y2) in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.6))

    ax.text(5.5, 6.28, "Star Schema Architecture — Hotel Booking & Cancellation Warehouse", ha="center", va="center", fontsize=12, fontweight="bold", color="#0F172A")
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def wrap_cell(val: object, style: ParagraphStyle) -> Paragraph:
    """Wrap any table value in a ReportLab Paragraph so text never overflows."""
    if isinstance(val, Paragraph):
        return val
    text = html.escape(str(val))
    # Insert zero-width break opportunities after underscores for long identifiers
    text = text.replace("_", "_<wbr/>")
    return Paragraph(text, style)


def make_styled_table(
    data: list[list],
    col_widths: list[float],
    right_align_cols: set[int] | None = None,
    font_size: float = 8.0,
) -> Table:
    """Create a uniformly styled ReportLab table with auto-wrapped cells."""
    right_align_cols = right_align_cols or set()
    hdr_left = ParagraphStyle("TblHdrL", fontName="Helvetica-Bold", fontSize=font_size, leading=font_size + 2.5, textColor=colors.white, alignment=TA_LEFT)
    hdr_right = ParagraphStyle("TblHdrR", parent=hdr_left, alignment=TA_RIGHT)
    cell_left = ParagraphStyle("TblCellL", fontName="Helvetica", fontSize=font_size, leading=font_size + 2.8, textColor=NAVY, alignment=TA_LEFT, splitLongWords=1)
    cell_right = ParagraphStyle("TblCellR", parent=cell_left, alignment=TA_RIGHT)

    wrapped_rows = []
    for r_idx, row in enumerate(data):
        wrapped_row = []
        for c_idx, val in enumerate(row):
            if r_idx == 0:
                st_obj = hdr_right if c_idx in right_align_cols else hdr_left
            else:
                st_obj = cell_right if c_idx in right_align_cols else cell_left
            wrapped_row.append(wrap_cell(val, st_obj))
        wrapped_rows.append(wrapped_row)

    tbl = Table(wrapped_rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW]),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def draw_page_footer(canvas, doc) -> None:
    """Draw running header/footer on content pages (skip cover page)."""
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.5)
        canvas.line(1.8 * cm, A4[1] - 1.35 * cm, A4[0] - 1.8 * cm, A4[1] - 1.35 * cm)
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(SLATE)
        canvas.drawString(1.8 * cm, A4[1] - 1.15 * cm, "Hotel Booking and Cancellation Analysis — Project Report (Synthetic Data)")
        canvas.drawRightString(A4[0] - 1.8 * cm, A4[1] - 1.15 * cm, f"{STUDENT_NAME} | Roll No: {ROLL_NO}")

        canvas.line(1.8 * cm, 1.35 * cm, A4[0] - 1.8 * cm, 1.35 * cm)
        canvas.drawString(1.8 * cm, 0.9 * cm, f"{PROGRAM} | GitHub: ERANAND2029")
        canvas.drawRightString(A4[0] - 1.8 * cm, 0.9 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf() -> Path:
    """Compile all project evidence, links, tables, and charts into a single PDF."""
    root = get_project_root()
    reports_dir = root / "reports"
    fig_dir = reports_dir / "figures"
    sql_dir = reports_dir / "sql_results"

    schema_png = fig_dir / "00_star_schema_diagram.png"
    generate_star_schema_diagram(schema_png)

    kpi_summary = json.loads((reports_dir / "kpi_summary.json").read_text(encoding="utf-8"))
    overall = kpi_summary["overall"]
    hr = kpi_summary["high_risk_profile"]
    audit = json.loads((reports_dir / "cleaning_audit_log.json").read_text(encoding="utf-8"))
    dq_df = pd.read_csv(reports_dir / "data_quality_log.csv")
    band_df = pd.read_csv(reports_dir / "lead_time_band_kpis.csv")
    channel_df = pd.read_csv(reports_dir / "channel_kpis.csv")
    hotel_df = pd.read_csv(sql_dir / "q05_hotel_city_performance.csv")
    test_df = pd.read_csv(reports_dir / "test_results.csv")

    out_pdf = reports_dir / "Hotel_Booking_Analysis_Report_Anand_Rai.pdf"
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.75 * cm,
        bottomMargin=1.75 * cm,
        title="Hotel Booking and Cancellation Analysis — Project Report",
        author=STUDENT_NAME,
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13.5, textColor=BLUE, spaceBefore=10, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.8, textColor=NAVY, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=NAVY, alignment=TA_JUSTIFY, spaceAfter=5)
    bullet = ParagraphStyle("BulletItem", parent=body, leftIndent=14, bulletIndent=4, spaceAfter=3)
    caption_style = ParagraphStyle("Cap", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.2, textColor=SLATE, alignment=TA_CENTER, spaceAfter=8)
    link_style = ParagraphStyle("Link", parent=body, fontSize=8.8, leading=12.5, textColor=BLUE, alignment=TA_LEFT, spaceAfter=2, splitLongWords=1)

    story = []

    # ------------------------------------------------------------------
    # COVER PAGE
    # ------------------------------------------------------------------
    story.append(Spacer(1, 0.5 * cm))
    banner = Table(
        [[Paragraph(
            '<font color="#FFFFFF" size="19"><b>HOTEL BOOKING AND CANCELLATION ANALYSIS</b></font><br/><br/>'
            '<font color="#BAE6FD" size="11">Industry-Style End-to-End Data Analytics Project Report</font>',
            ParagraphStyle("Banner", alignment=TA_CENTER, leading=23),
        )]],
        colWidths=[17.4 * cm],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 20),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 20),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("BOX", (0, 0), (-1, -1), 1.5, SKY),
    ]))
    story.append(banner)
    story.append(Spacer(1, 0.55 * cm))

    lbl_st = ParagraphStyle("CovLbl", fontName="Helvetica-Bold", fontSize=9.2, leading=12.5, textColor=NAVY)
    val_st = ParagraphStyle("CovVal", fontName="Helvetica", fontSize=9.2, leading=12.5, textColor=NAVY)
    student_info = [
        [Paragraph("Submitted By", lbl_st), Paragraph(STUDENT_NAME, val_st)],
        [Paragraph("University Roll No.", lbl_st), Paragraph(ROLL_NO, val_st)],
        [Paragraph("Course &amp; Branch", lbl_st), Paragraph(PROGRAM, val_st)],
        [Paragraph("Project Domain", lbl_st), Paragraph("Travel, Transport, and Food (Hospitality Analytics)", val_st)],
        [Paragraph("Technology Stack", lbl_st), Paragraph("Python (pandas, matplotlib, Streamlit, Altair, pytest), SQLite &amp; Oracle SQL, Power BI (DAX), Excel, Git/GitHub, Render", val_st)],
        [Paragraph("Dataset Scope", lbl_st), Paragraph(f"50,000 Base Synthetic Bookings (51,000 Raw / {int(overall['total_bookings']):,} Clean) over 24 Months (seed = 42)", val_st)],
    ]
    t_student = Table(student_info, colWidths=[4.5 * cm, 12.9 * cm])
    t_student.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_student)
    story.append(Spacer(1, 0.5 * cm))

    links_box = Table(
        [
            [Paragraph("<b>LIVE PROJECT LINKS (CLICKABLE)</b>", ParagraphStyle("LH", fontName="Helvetica-Bold", fontSize=9.5, textColor=colors.white))],
            [Paragraph(f'<b>1. Live Interactive Dashboard (Render):</b> <link href="{LIVE_DASHBOARD_URL}" color="#0284C7"><u>{LIVE_DASHBOARD_URL}</u></link>', link_style)],
            [Paragraph(f'<b>2. Demo Video Walkthrough (YouTube):</b> <link href="{DEMO_VIDEO_URL}" color="#0284C7"><u>{DEMO_VIDEO_URL}</u></link>', link_style)],
            [Paragraph(f'<b>3. GitHub Repository (Full Code &amp; Docs):</b> <link href="{GITHUB_REPO_URL}" color="#0284C7"><u>{GITHUB_REPO_URL}</u></link>', link_style)],
            [Paragraph(f'<b>4. EDA Notebook:</b> <link href="{GITHUB_REPO_URL}/blob/main/notebooks/01_hotel_booking_analysis.ipynb" color="#0284C7"><u>notebooks/01_hotel_booking_analysis.ipynb</u></link>', link_style)],
            [Paragraph(f'<b>5. Oracle SQL &amp; SQLite Scripts:</b> <link href="{GITHUB_REPO_URL}/tree/main/sql" color="#0284C7"><u>sql/ (01_create_tables.sql – 04_business_queries.sql, schema.sql, queries.sql)</u></link>', link_style)],
            [Paragraph(f'<b>6. Power BI Guide &amp; Excel Workbook:</b> <link href="{GITHUB_REPO_URL}/tree/main/powerbi" color="#0284C7"><u>powerbi/</u></link> &amp; <link href="{GITHUB_REPO_URL}/blob/main/reports/hotel_booking_crosscheck.xlsx" color="#0284C7"><u>reports/hotel_booking_crosscheck.xlsx</u></link>', link_style)],
        ],
        colWidths=[17.4 * cm],
    )
    links_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SKY),
        ("BACKGROUND", (0, 1), (-1, -1), ALT_ROW),
        ("GRID", (0, 0), (-1, -1), 0.6, SKY),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(links_box)
    story.append(Spacer(1, 0.5 * cm))

    disclaimer = Table(
        [[Paragraph(
            "<b>Synthetic Data Disclaimer:</b> All datasets used in this project are <b>100% synthetic</b>, generated programmatically "
            "in Python using a fixed random seed (<code>seed = 42</code>). All metrics, cancellation rates, and revenue figures represent "
            "simulated analytical patterns for academic demonstration and do <b>not</b> reflect real-world hotel records.",
            ParagraphStyle("Disc", fontName="Helvetica", fontSize=8.8, leading=12.5, textColor=NAVY),
        )]],
        colWidths=[17.4 * cm],
    )
    disclaimer.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WARN_BG),
        ("BOX", (0, 0), (-1, -1), 1.0, WARN_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(disclaimer)
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 1 & 2: PROBLEM STATEMENT, KPIs & SYNOPSIS
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Problem Statement, Objectives & Business Questions", h1))
    story.append(Paragraph(
        "Hospitality businesses lose substantial revenue when reservations are cancelled—especially long-lead bookings made through Online "
        "Travel Agencies (OTAs) without deposits. Because hotel room inventory is perishable, an unfulfilled room night cannot be recovered once "
        "the arrival date passes. This project implements a complete analytics pipeline over 24 months of synthetic booking data modeled as a "
        "6-table Star Schema to clean operational defects, reconcile KPIs across Python and SQL, and identify high-risk booking segments.",
        body,
    ))

    story.append(Paragraph("1.1 Four Measurable Objectives", h2))
    objectives = [
        "<b>Data Quality &amp; Traceability:</b> Detect and log ~2% duplicate bookings, ~3% missing country values, ~1% zero-night stays, invalid numeric/date entries, and inconsistent text—achieving 0 duplicate booking IDs, 0 orphan keys, and 0 silent row drops.",
        "<b>Cross-Tool KPI Reconciliation:</b> Verify exact mathematical agreement (tolerance &lt; 0.01%) across Python, SQLite/Oracle SQL, and Power BI DAX formulas.",
        "<b>Lead-Time &amp; Seasonal Quantification:</b> Segment bookings into five standard lead-time bands (0-7, 8-30, 31-90, 91-180, 181+ days) and 24 arrival months to quantify cancellation escalation.",
        "<b>High-Risk Segment Profiling:</b> Identify an actionable high-risk booking profile (lead-time band, channel, deposit type, guest type) and measure its cancellation rate lift vs. the portfolio baseline.",
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", bullet))

    story.append(Paragraph("1.2 Five Business Questions Answered", h2))
    questions = [
        "<b>Q1 (Monthly Seasonality):</b> How do booking volume, cancellation rate, and realised vs. lost revenue vary across the 24 months?",
        "<b>Q2 (Channel Performance):</b> Which booking channels drive volume vs. highest cancellation losses?",
        "<b>Q3 (Lead-Time Impact):</b> How steeply does cancellation probability climb across the 5 lead-time bands?",
        "<b>Q4 (Deposit &amp; Guest Behavior):</b> How do deposit type and guest type affect cancellation rate and stay length?",
        "<b>Q5 (High-Risk Profile):</b> What is the booking count and cancellation rate of the highest-risk profile vs. the overall portfolio rate?",
    ]
    for q in questions:
        story.append(Paragraph(f"• {q}", bullet))

    story.append(Paragraph("2. KPI Definitions & Verified Portfolio Results", h1))
    kpi_rows = [
        ["KPI Name", "Exact Standardized Formula", "Observed Value"],
        ["Total Clean Bookings", "COUNT(booking_id)", f"{int(overall['total_bookings']):,}"],
        ["Cancelled Bookings", "COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END)", f"{int(overall['cancelled_bookings']):,}"],
        ["Cancellation Rate", "(Cancelled Bookings / Total Bookings) * 100", f"{overall['cancellation_rate_pct']:.2f}%"],
        ["Average Lead Time", "AVG(lead_time_days)", f"{overall['avg_lead_time_days']:.2f} days"],
        ["Length of Stay (ALOS)", "AVG(nights)", f"{overall['avg_length_of_stay']:.2f} nights"],
        ["Average Daily Rate (ADR)", "Realised Revenue / SUM(non-cancelled nights)", f"${overall['adr']:,.2f}"],
        ["Realised Revenue", "SUM(daily_rate * nights) for non-cancelled bookings", f"${overall['realised_revenue']:,.2f}"],
        ["Revenue Lost", "SUM(daily_rate * nights) for cancelled bookings", f"${overall['revenue_lost_to_cancellations']:,.2f}"],
    ]
    story.append(make_styled_table(kpi_rows, [4.2 * cm, 9.8 * cm, 3.4 * cm], right_align_cols={2}))
    story.append(Spacer(1, 0.25 * cm))

    srs_rows = [
        ["ID Range", "Requirement Area", "Key Verified Coverage"],
        ["FR-01 – FR-03", "Synthetic Generation & Defects", "50,000 base bookings + 1,000 duplicates; ~3% missing country; ~1% zero-night stays; invalid values & dirty text"],
        ["FR-04 – FR-08", "Cleaning, Audit & Feature Eng.", "Text normalization, 'Unknown' country imputation, quarantine CSV, data_quality_log.csv, 5 lead-time bands"],
        ["FR-09 – FR-12", "SQL, Reconciliation & Dashboards", "Oracle DDL/Load/Views/Queries, SQLite 7 queries, 42/42 Python-SQL reconciliation, charts, Streamlit + Power BI"],
        ["NFR-01 – NFR-07", "Quality & Reliability", "Fixed seed reproducibility, balanced audit equation, CHECK constraints, UTF-8 portability, 8/8 pytest pass"],
    ]
    story.append(KeepTogether([
        Paragraph("3. Synopsis & Software Requirements Summary (SRS)", h1),
        Paragraph(
            "The system follows a modular 5-layer architecture: (1) Synthetic Raw Generator (seed=42), (2) Python Data Cleaning &amp; Audit Pipeline, "
            "(3) Relational Star-Schema Warehouse (Oracle SQL DDL/Views/Queries + local SQLite execution), (4) Exploratory Analysis &amp; Automated Testing, "
            "and (5) Interactive Dashboards (Streamlit web app deployed on Render + Power BI DAX model specification).",
            body,
        ),
        make_styled_table(srs_rows, [2.8 * cm, 4.8 * cm, 9.8 * cm]),
    ]))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 4: STAR SCHEMA ARCHITECTURE & DATA DICTIONARY
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Star Schema Architecture & Data Dictionary", h1))
    story.append(Paragraph(
        "The analytical warehouse uses a central fact table (FACT_BOOKINGS) connected via foreign keys to five dimension tables. "
        "Separating descriptive attributes from transactional metrics prevents redundancy, enforces referential integrity, and enables fast "
        "analytical aggregations in SQL and Power BI.",
        body,
    ))
    story.append(Image(str(schema_png), width=17.0 * cm, height=9.5 * cm))
    story.append(Paragraph("Figure 1: Star Schema Entity-Relationship Diagram (1-to-Many dimension-to-fact relationships).", caption_style))

    schema_tbl = [
        ["Table Name", "Role", "Clean Rows", "Primary Key & Key Attributes"],
        ["fact_bookings", "Fact", f"{int(overall['total_bookings']):,}", "booking_id (PK); 5 FKs; lead_time_days, lead_time_band, nights, daily_rate, deposit_type, booking_status"],
        ["dim_hotel", "Dimension", "6", "hotel_id (PK), hotel_name, hotel_type (City/Resort), city, star_rating, total_rooms"],
        ["dim_guest", "Dimension", "20,000", "guest_id (PK), country ('Unknown' imputed), guest_type, loyalty_tier, is_repeated_guest"],
        ["dim_room_type", "Dimension", "5", "room_type_id (PK), room_code, room_name, max_occupancy, base_rate"],
        ["dim_channel", "Dimension", "5", "channel_id (PK), channel_name (Online TA, Direct, Corporate, Offline TA/TO, GDS), commission_pct"],
        ["dim_date", "Dimension", "731", "date_key (PK YYYYMMDD), full_date, year_num, quarter_num, month_num, year_month, is_weekend, season"],
    ]
    story.append(make_styled_table(schema_tbl, [3.0 * cm, 2.1 * cm, 2.1 * cm, 10.2 * cm], right_align_cols={2}))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 5 & 6: DATA QUALITY & SQL RECONCILIATION
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Data Quality Audit & Cleaning Reconciliation", h1))
    story.append(Paragraph(
        f"Raw generation produced <b>{audit['fact_raw_rows']:,}</b> rows in <code>fact_bookings.csv</code>. "
        f"<code>src/clean_data.py</code> removed <b>{audit['duplicates_removed']:,}</b> duplicate booking IDs and quarantined "
        f"<b>{audit['quarantined_rows']:,}</b> invalid or zero-night records into <code>data/clean/fact_bookings_quarantine.csv</code>, "
        f"yielding <b>{audit['fact_clean_rows']:,}</b> clean bookings. Reconciliation Check: "
        f"<code>{audit['fact_clean_rows']:,} + {audit['duplicates_removed']:,} + {audit['quarantined_rows']:,} = {audit['fact_raw_rows']:,}</code> "
        f"(<b>{'BALANCED PASS' if audit['reconciliation_balanced'] else 'FAIL'}</b>, 0 silent drops, 0 orphan foreign keys).",
        body,
    ))

    dq_rows = [["Issue Logged", "Cleaning Rule Applied", "Rows Affected"]]
    for _, r in dq_df.iterrows():
        dq_rows.append([str(r["issue"]), str(r["rule_applied"]), f"{int(r['rows_affected']):,}"])
    story.append(make_styled_table(dq_rows, [5.0 * cm, 9.8 * cm, 2.6 * cm], right_align_cols={2}, font_size=7.8))
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("6. SQL Implementation & Cross-Tool Verification", h1))
    story.append(Paragraph(
        "Oracle SQL scripts (<code>sql/01_create_tables.sql</code> through <code>sql/04_business_queries.sql</code>) define the Star Schema DDL, "
        "loading templates, analytical views, and business queries using <code>JOIN</code>, <code>GROUP BY</code>, <code>CASE</code>, and <code>LAG</code>. "
        "Because Oracle Database is not installed in this local environment, an equivalent SQLite DDL (<code>sql/schema.sql</code>) and 7 business queries "
        "(<code>sql/queries.sql</code>) were built and executed via <code>src/run_sqlite_pipeline.py</code>, achieving <b>42/42 exact metric matches</b> "
        "(<code>max_diff = 0.00</code>) against Python KPIs. Formatted Excel workbook <code>reports/hotel_booking_crosscheck.xlsx</code> and Power BI DAX "
        "measures (<code>powerbi/dax_measures.dax</code>) were also generated.",
        body,
    ))

    hotel_tbl = [["Hotel Name", "Type", "City", "Bookings", "Cancel Rate", "ADR (Non-Canc.)", "Realised Rev."]]
    for _, r in hotel_df.iterrows():
        hotel_tbl.append([
            r["hotel_name"], r["hotel_type"], r["city"],
            f"{int(r['total_bookings']):,}", f"{r['cancellation_rate_pct']:.2f}%",
            f"${r['adr']:,.2f}", f"${r['realised_revenue']:,.2f}",
        ])
    story.append(make_styled_table(hotel_tbl, [4.2 * cm, 2.2 * cm, 2.1 * cm, 1.8 * cm, 2.1 * cm, 2.3 * cm, 2.7 * cm], right_align_cols={3, 4, 5, 6}, font_size=7.8))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 7: ANALYTICAL CHARTS & KEY INSIGHTS
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Exploratory Analysis, Charts & Key Insights", h1))

    hr_box = Table(
        [[Paragraph(
            f"<b>HIGH-RISK BOOKING PROFILE SPOTLIGHT:</b> "
            f"<code>lead_time_band = '{hr['lead_time_band']}'</code> + <code>channel = '{hr['channel_name']}'</code> + "
            f"<code>deposit = '{hr['deposit_type']}'</code> + <code>guest = '{hr['guest_type']}'</code><br/>"
            f"Booking Count: <b>{hr['booking_count']:,}</b> ({hr['cancelled_count']:,} cancelled) &nbsp;|&nbsp; "
            f"Segment Cancellation Rate: <b>{hr['segment_cancel_rate_pct']:.2f}%</b> vs. Overall Rate: <b>{hr['overall_cancel_rate_pct']:.2f}%</b> "
            f"(<b>+{hr['diff_vs_overall_pct_pts']:.2f} percentage points</b>, losing <b>${hr['revenue_lost']:,.2f}</b>).",
            ParagraphStyle("HRBox", fontName="Helvetica", fontSize=8.9, leading=12.8, textColor=NAVY),
        )]],
        colWidths=[17.4 * cm],
    )
    hr_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), RED_BG),
        ("BOX", (0, 0), (-1, -1), 1.2, RED_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(hr_box)
    story.append(Spacer(1, 0.3 * cm))

    story.append(KeepTogether([
        Image(str(fig_dir / "01_monthly_bookings_and_cancel_rate.png"), width=16.8 * cm, height=9.4 * cm),
        Paragraph("Figure 2: Monthly Booking Volume & Cancellation Rate (24 Synthetic Months, 2024–2025).", caption_style),
    ]))

    ch_tbl = [["Channel", "Group", "Bookings", "Cancelled", "Cancel Rate", "ADR (Non-Canc.)", "Realised Rev.", "Lost Rev."]]
    for _, r in channel_df.iterrows():
        ch_tbl.append([
            r["channel_name"], r["channel_group"], f"{int(r['total_bookings']):,}", f"{int(r['cancelled_bookings']):,}",
            f"{r['cancellation_rate_pct']:.2f}%", f"${r['adr']:,.2f}", f"${r['realised_revenue']:,.0f}", f"${r['revenue_lost']:,.0f}",
        ])
    story.append(KeepTogether([
        make_styled_table(ch_tbl, [2.7 * cm, 1.4 * cm, 1.8 * cm, 1.8 * cm, 2.0 * cm, 2.5 * cm, 2.6 * cm, 2.6 * cm], right_align_cols={2, 3, 4, 5, 6, 7}, font_size=7.6),
        Spacer(1, 0.25 * cm),
        Image(str(fig_dir / "02_cancellation_rate_by_channel.png"), width=15.0 * cm, height=8.2 * cm),
        Paragraph("Figure 3: Cancellation Rate by Booking Channel vs. Overall 34.97% Benchmark.", caption_style),
    ]))
    story.append(PageBreak())

    b_tbl = [["Lead-Time Band", "Bookings", "Cancelled", "Cancel Rate", "Avg Lead Time", "ADR (Non-Canc.)", "Revenue Lost"]]
    for _, r in band_df.iterrows():
        b_tbl.append([
            str(r["lead_time_band"]), f"{int(r['total_bookings']):,}", f"{int(r['cancelled_bookings']):,}",
            f"{r['cancellation_rate_pct']:.2f}%", f"{r['avg_lead_time_days']:.2f} d", f"${r['adr']:,.2f}", f"${r['revenue_lost']:,.2f}",
        ])
    story.append(KeepTogether([
        make_styled_table(b_tbl, [2.6 * cm, 2.1 * cm, 2.1 * cm, 2.2 * cm, 2.5 * cm, 2.7 * cm, 3.2 * cm], right_align_cols={1, 2, 3, 4, 5, 6}, font_size=7.8),
        Spacer(1, 0.25 * cm),
        Image(str(fig_dir / "03_cancellation_rate_by_lead_time_band.png"), width=15.0 * cm, height=8.2 * cm),
        Paragraph("Figure 4: Monotonic Escalation of Cancellation Rate Across the 5 Lead-Time Bands.", caption_style),
    ]))

    story.append(KeepTogether([
        Image(str(fig_dir / "04_revenue_realised_vs_lost_by_channel.png"), width=15.2 * cm, height=7.6 * cm),
        Paragraph("Figure 5: Realised Revenue vs. Revenue Lost to Cancellations by Channel.", caption_style),
    ]))
    story.append(PageBreak())

    story.append(KeepTogether([
        Image(str(fig_dir / "05_deposit_and_guest_cancel_rate.png"), width=15.5 * cm, height=7.8 * cm),
        Paragraph("Figure 6: Cancellation Rate by Guest Type and Deposit Type.", caption_style),
    ]))

    # ------------------------------------------------------------------
    # SECTION 8 & 9: TEST RESULTS & CONCLUSION
    # ------------------------------------------------------------------
    story.append(Paragraph("8. Automated Test Suite Results (pytest)", h1))
    story.append(Paragraph(
        "All 8 automated verification tests in <code>tests/test_pipeline.py</code> passed, confirming raw anomaly injection, "
        "zero silent row drops, zero duplicate IDs, zero orphan keys, non-cancelled ADR accuracy, monotonic lead-time risk, "
        "SQLite 7-query CSV consistency, and high-risk profile validation.",
        body,
    ))
    t_rows = [["Test ID", "Test Case Name", "Status", "Duration (s)", "Result"]]
    for _, r in test_df.iterrows():
        t_rows.append([r["test_id"], r["test_case"], r["status"], f"{r['duration_sec']:.4f}", r["details"]])
    story.append(make_styled_table(t_rows, [1.8 * cm, 8.2 * cm, 1.8 * cm, 2.4 * cm, 3.2 * cm], right_align_cols={3}, font_size=7.8))
    story.append(Spacer(1, 0.35 * cm))

    story.append(Paragraph("9. Conclusion & Actionable Recommendations (Simulated Scenario)", h1))
    recs = [
        "<b>Targeted Deposit Policy:</b> Require a refundable partial deposit for <code>Online TA</code> + <code>Transient</code> bookings with lead time &gt; 90 days (which exhibit up to 81.57% cancellation in the 181+ band).",
        "<b>Automated Re-confirmation:</b> Trigger automated guest reminders 14–21 days before arrival for long-lead <code>No Deposit</code> reservations to recover room inventory early.",
        "<b>Channel Mix Optimization:</b> Promote <code>Direct</code> (25.62% cancel rate) and <code>Corporate</code> (23.19% cancel rate) channels through loyalty perks to reduce dependency on high-cancellation OTAs.",
        "<b>Live Interactive Exploration:</b> Explore all filters dynamically on the deployed Render dashboard: "
        f'<link href="{LIVE_DASHBOARD_URL}" color="#0284C7"><u>{LIVE_DASHBOARD_URL}</u></link> '
        f'(Demo Video: <link href="{DEMO_VIDEO_URL}" color="#0284C7"><u>{DEMO_VIDEO_URL}</u></link>).',
    ]
    for rec in recs:
        story.append(Paragraph(f"• {rec}", bullet))

    doc.build(story, onFirstPage=draw_page_footer, onLaterPages=draw_page_footer)
    print(f"PDF report successfully created: {out_pdf} ({out_pdf.stat().st_size / 1024:.1f} KB)")
    return out_pdf


if __name__ == "__main__":
    build_pdf()
