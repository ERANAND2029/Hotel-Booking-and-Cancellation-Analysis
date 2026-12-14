# Hotel Booking and Cancellation Analysis

An industry-style end-to-end data analytics project built with **Python (`pandas`, `matplotlib`)**, **Oracle SQL**, **Power BI**, **Microsoft Excel**, and **Git/GitHub** using a **Star Schema** over 24 months of synthetic hospitality booking data.

> **Synthetic Data Disclaimer:** All booking records in this repository are **100% synthetic**, generated programmatically using a fixed random seed (`42`) in Python. Reported trends, KPIs, and insights reflect simulated patterns for learning and demonstration—they are **not** real-world hotel business facts.

---

## Project Progress

- [x] **Phase 1: Documents** — Folder structure, Problem Statement & KPIs, Synopsis, SRS (`FR`/`NFR`), Data Dictionary & Star Schema ER Diagram
- [x] **Phase 2: Data Generation** — Synthetic Star Schema CSVs (`50,000` base bookings + `1,000` duplicate rows, `seed = 42`)
- [x] **Phase 3: Data Cleaning** — Standardized & validated datasets (`49,100` clean rows, `900` quarantined, `0` silent drops) + [Data Quality Report](reports/data_quality_report.md)
- [x] **Phase 4: Oracle SQL** — Star schema DDL, load script, analytical views, and business queries (`JOIN`, `GROUP BY`, `CASE`, `LAG`)
- [x] **Phase 5: Analysis & Notebook** — KPI calculations, high-risk profile (`81.57%` vs `34.97%` overall), 5 charts, and executed [EDA Notebook](notebooks/01_hotel_booking_analysis.ipynb)
- [x] **Phase 6: Power BI & Excel Cross-Checks** — [DAX Measures](powerbi/dax_measures.dax), [Build Guide](powerbi/POWERBI_BUILD_GUIDE.md), 42/42 Python-vs-SQL cross-checks (`0.0` diff), and [Excel Cross-Check Guide](reports/excel_crosscheck_guide.md)
- [x] **Phase 7: Tests & Final Polish** — 7 automated `pytest` checks, [Demo Video Script](docs/05_demo_video_script.md), and final documentation

---

## Key Verified Results (Synthetic Data, `n = 49,100` Clean Bookings)

| Metric | Value |
| :--- | ---: |
| **Total Clean Bookings** | `49,100` |
| **Cancelled Bookings** | `17,171` |
| **Overall Cancellation Rate** | `34.97%` |
| **Average Lead Time** | `73.29 days` |
| **Average Length of Stay (ALOS)** | `3.15 nights` |
| **Average Daily Rate (ADR, non-cancelled)** | `$195.29` |
| **Realised Revenue** | `$19,676,262.97` |
| **Revenue Lost to Cancellations** | `$10,551,344.59` |

- **Lead-Time Risk:** Cancellation rate climbs monotonically across the 5 bands: `0-7` (`15.75%`), `8-30` (`25.60%`), `31-90` (`36.69%`), `91-180` (`51.02%`), and `181+` (`65.18%`).
- **Channel Risk:** `Online TA` has the highest cancellation rate (`43.36%`), while `Corporate` has the lowest (`23.19%`).
- **High-Risk Booking Profile:** `181+` days lead time + `Online TA` + `No Deposit` + `Transient` guest (`1,275` bookings, **`81.57%` cancellation rate**, `+46.60` percentage points above overall rate).

---

## Repository Structure

```text
Hotel-Booking-and-Cancellation-Analysis/
├── data/
│   ├── raw/          # Raw synthetic star-schema CSVs (51,000 fact rows incl. injected defects)
│   └── clean/        # Cleaned star-schema CSVs (49,100 fact rows + 900 quarantine rows)
├── docs/             # Problem statement, KPIs, Synopsis, SRS, Data Dictionary, Demo script
├── notebooks/        # Executed Jupyter Notebook (01_hotel_booking_analysis.ipynb)
├── powerbi/          # DAX measures (dax_measures.dax) & Power BI build guide
├── reports/          # Audit logs, data-quality report, KPI CSVs, Excel guide, 5 PNG figures
├── sql/              # Oracle SQL DDL, data load guide, analytical views, business queries
├── src/              # Python scripts: generate_data.py, clean_data.py, analyze_bookings.py, excel_crosscheck.py
└── tests/            # Automated pytest verification suite (test_pipeline.py)
```

---

## How to Run End-to-End

```powershell
# 1. Generate synthetic raw dataset (seed = 42)
python src/generate_data.py

# 2. Clean data and produce Data Quality Audit Report
python src/clean_data.py

# 3. Compute KPIs, generate charts, and write Insights Summary
python src/analyze_bookings.py

# 4. Run Python vs. SQL cross-check reconciliation
python src/excel_crosscheck.py

# 5. Run automated pytest verification suite
pytest -v tests/test_pipeline.py
```

### Manual Steps Required (Local GUI / Database Tools)
1. **Oracle SQL:** Run `sql/01_create_tables.sql`, import `data/clean/*.csv` per `sql/02_load_data.sql`, and execute `sql/03_create_views.sql` and `sql/04_business_queries.sql` in Oracle SQL*Plus / SQL Developer.
2. **Power BI Desktop:** Follow `powerbi/POWERBI_BUILD_GUIDE.md` using `data/clean/*.csv` and `powerbi/dax_measures.dax` to save `powerbi/hotel_booking_dashboard.pbix`.
