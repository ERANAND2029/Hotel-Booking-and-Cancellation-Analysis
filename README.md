# Hotel Booking and Cancellation Analysis

An industry-style end-to-end data analytics project built with **Python (`pandas`, `matplotlib`, `streamlit`)**, **SQLite / Oracle SQL**, **Power BI**, **Microsoft Excel**, and **Git/GitHub** using a **Star Schema** over 24 months of synthetic hospitality booking data.

> **Synthetic Data Disclaimer:** All booking records in this repository are **100% synthetic**, generated programmatically using a fixed random seed (`42`) in Python. Reported trends, KPIs, and insights reflect simulated patterns for learning and demonstration—they are **not** real-world hotel business facts.

---

## Project Progress

- [x] **Phase 1: Documents** — Folder structure, Problem Statement & KPIs, Synopsis, SRS (`FR`/`NFR`), Data Dictionary & Star Schema ER Diagram
- [x] **Phase 2: Data Generation** — Synthetic Star Schema CSVs (`50,000` base bookings + `1,000` duplicate rows, `seed = 42`)
- [x] **Phase 3: Data Cleaning** — Standardized & validated datasets (`49,100` clean rows, `900` quarantined, `0` silent drops), [Data Quality Log](reports/data_quality_log.csv), and [Data Quality Report](reports/data_quality_report.md)
- [x] **Phase 4: SQL (Oracle & SQLite)** — Oracle DDL/load/views/queries (`sql/01_*.sql`–`04_*.sql`), SQLite DDL ([sql/schema.sql](sql/schema.sql)), and 7 SQLite queries ([sql/queries.sql](sql/queries.sql)) executed to `reports/sql_results/`
- [x] **Phase 5: Analysis & Notebook** — KPI calculations, high-risk profile (`81.57%` vs `34.97%` overall), 5 charts, and executed [EDA Notebook](notebooks/01_hotel_booking_analysis.ipynb)
- [x] **Phase 6: Power BI, Streamlit & Cross-Checks** — [DAX Measures](powerbi/dax_measures.dax), [Power BI Build Guide](powerbi/POWERBI_BUILD_GUIDE.md), [Streamlit Dashboard](app/streamlit_app.py), 42/42 Python-vs-SQL cross-checks (`0.0` diff), and [Excel Cross-Check Guide](reports/excel_crosscheck_guide.md)
- [x] **Phase 7: Tests & Final Polish** — 8 automated `pytest` checks ([Test Results CSV](reports/test_results.csv)), `open_dashboard.bat`, and `requirements.txt`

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
├── app/              # Interactive Streamlit dashboard (streamlit_app.py)
├── data/
│   ├── raw/          # Raw synthetic star-schema CSVs (51,000 fact rows incl. injected defects)
│   └── clean/        # Cleaned star-schema CSVs (49,100 fact rows + 900 quarantine rows)
├── docs/             # Problem statement, KPIs, Synopsis, SRS, Data Dictionary
├── notebooks/        # Executed Jupyter Notebook (01_hotel_booking_analysis.ipynb)
├── powerbi/          # DAX measures (dax_measures.dax) & Power BI build guide
├── reports/          # Data quality log/report, SQL CSVs, Excel workbook, test_results.csv, 5 PNGs
├── sql/              # Oracle SQL scripts (01–04) + SQLite schema.sql & queries.sql
├── src/              # Python pipeline scripts (generate, clean, sqlite_pipeline, analyze, crosscheck, excel)
├── tests/            # Automated pytest verification suite (test_pipeline.py, conftest.py)
├── .streamlit/       # Streamlit server & dark theme configuration
├── open_dashboard.bat # Windows one-click launcher for Streamlit dashboard, notebook, and tests
├── Procfile          # Web process command for Render / PaaS deployment
├── render.yaml       # Render Blueprint specification for one-click GitHub deploy
├── requirements.txt  # Core & Render deployment dependencies
└── requirements-dev.txt # Optional Jupyter Notebook dependency
```

---

## How to Run End-to-End

```powershell
# 0. Install Python dependencies (use requirements-dev.txt if running Jupyter locally)
pip install -r requirements.txt

# 1. Generate synthetic raw dataset (seed = 42)
python src/generate_data.py

# 2. Clean data and produce Data Quality Log & Report
python src/clean_data.py

# 3. Build SQLite database (data/clean/hotel_bookings.db) & export 7 SQL query CSVs
python src/run_sqlite_pipeline.py

# 4. Compute KPIs, generate charts, and write Insights Summary
python src/analyze_bookings.py

# 5. Reconcile Python KPIs vs. SQL query outputs (42 checks) & build Excel workbook
python src/excel_crosscheck.py
python src/build_excel_workbook.py

# 6. Run automated pytest verification suite & generate reports/test_results.csv
pytest -v tests/test_pipeline.py

# 7. Launch interactive Streamlit dashboard (or double-click open_dashboard.bat)
streamlit run app/streamlit_app.py
```

---

## Deploy on Render (from GitHub)

This repository includes `render.yaml`, `Procfile`, and `.streamlit/config.toml`.
- **Option A (Recommended — Blueprint):** On Render, click **New + -> Blueprint**, connect this GitHub repo, and Render will automatically apply `render.yaml`.
- **Option B (Existing Web Service):** In Render Service **Settings -> Build & Deploy**, set:
  - **Build Command:** `pip install -r requirements.txt`
  - **Start Command:** `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`

---

### Manual Steps Required (Local GUI / Database Tools)
1. **Oracle SQL:** Run `sql/01_create_tables.sql`, import `data/clean/*.csv` per `sql/02_load_data.sql`, and execute `sql/03_create_views.sql` and `sql/04_business_queries.sql` in Oracle SQL*Plus / SQL Developer.
2. **Power BI Desktop:** Follow `powerbi/POWERBI_BUILD_GUIDE.md` using `data/clean/*.csv` and `powerbi/dax_measures.dax` to save `powerbi/hotel_booking_dashboard.pbix`.
3. **Excel Verification:** Open `reports/hotel_booking_crosscheck.xlsx` or follow `reports/excel_crosscheck_guide.md` in Microsoft Excel to manually inspect live formula totals.
