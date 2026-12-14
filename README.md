# Hotel Booking and Cancellation Analysis

An industry-style end-to-end data analytics project built in **Python**, **Oracle SQL**, **Power BI**, and **Excel** using a **Star Schema** over 24 months of synthetic hospitality booking data.

> **Synthetic Data Disclaimer:** All booking records in this repository are **synthetic**, generated using a fixed random seed (`42`) in Python. Reported trends and insights demonstrate analytics methodology and are not real-world business facts.

---

## Project Progress

- [x] **Phase 1: Documents** — Folder structure, Problem Statement & KPIs, Synopsis, SRS (`FR`/`NFR`), Data Dictionary & Star Schema ER Diagram
- [x] **Phase 2: Data Generation** — Synthetic Star Schema CSVs (50,000 base bookings + 1,000 duplicate rows, seed=42)
- [x] **Phase 3: Data Cleaning** — Standardized & validated datasets (`49,100` clean rows) + [Data Quality Report](reports/data_quality_report.md)
- [x] **Phase 4: Oracle SQL** — Star schema DDL, load script, analytical views, and business queries (`JOIN`, `GROUP BY`, `CASE`, `LAG`)
- [x] **Phase 5: Analysis & Notebook** — KPI calculations, high-risk profile (`81.57%` vs `34.97%` overall), 5 charts, and executed [EDA Notebook](notebooks/01_hotel_booking_analysis.ipynb)
- [x] **Phase 6: Power BI & Excel Cross-Checks** — [DAX Measures](powerbi/dax_measures.dax), [Build Guide](powerbi/POWERBI_BUILD_GUIDE.md), and 42/42 Python-SQL-Excel cross-checks (`0.0` diff)
- [ ] **Phase 7: Tests & Final Polish** — Automated `pytest` suite, demo video script, and final `README.md`

---

## Documentation (`docs/`)
- [Problem Statement, Objectives, Business Questions & KPIs](docs/01_problem_statement_and_kpis.md)
- [Project Synopsis](docs/02_synopsis.md)
- [Software Requirements Specification (SRS)](docs/03_srs.md)
- [Data Dictionary, Star Schema ER Diagram & Assumptions](docs/04_data_dictionary_and_schema.md)
