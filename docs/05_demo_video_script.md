# Demo Video Script (4-Minute Project Walkthrough)

> **Presenter Note:** Mention clearly at the beginning and end that all data is **synthetic** (`seed = 42`), so insights demonstrate analytical engineering rather than real-world hotel facts.

---

## Segment 1: Introduction & Problem Statement (0:00 – 0:40)
- **Screen:** Show GitHub repo & `docs/01_problem_statement_and_kpis.md`.
- **Script:**
  > "Hello, I am a 2nd-year B.Tech Data Analytics student presenting my end-to-end project: **Hotel Booking and Cancellation Analysis**. In hospitality, cancelled rooms directly translate to lost revenue. To study this safely, I built a reproducible **synthetic dataset** of 50,000 base bookings across 24 months using Python (`seed = 42`), structured as a 6-table **Star Schema**, and analyzed it across **Python**, **Oracle SQL**, **Excel**, and **Power BI**."

---

## Segment 2: Star Schema & Data Quality Pipeline (0:40 – 1:40)
- **Screen:** Show ER diagram in `docs/04_data_dictionary_and_schema.md`, `src/clean_data.py`, and `reports/data_quality_report.md`.
- **Script:**
  > "Our Star Schema has one central fact table (`fact_bookings`) and five dimension tables (`dim_hotel`, `dim_guest`, `dim_room_type`, `dim_channel`, `dim_date`). Before cleaning, the raw data intentionally contained 1,000 duplicate `booking_id` rows (~2%), 1,529 bookings linked to missing guest countries (~3%), 500 zero-night stays (~1%), 400 invalid numeric/date rows, and inconsistent text casing.
  > Instead of dropping bad records silently, `src/clean_data.py` deduplicates `booking_id`s, imputes missing countries as `'Unknown'`, standardizes text, and quarantines 900 invalid/zero-night rows into `fact_bookings_quarantine.csv`. Every row balances: `51,000 raw = 49,100 clean + 1,000 duplicates + 900 quarantined`, with **zero duplicate IDs** and **zero orphan foreign keys**."

---

## Segment 3: Oracle SQL & Python EDA Findings (1:40 – 2:50)
- **Screen:** Show `sql/03_create_views.sql`, `sql/04_business_queries.sql`, `notebooks/01_hotel_booking_analysis.ipynb`, and `reports/figures/*.png`.
- **Script:**
  > "In Oracle SQL, I built star-schema DDL, analytical views, and business queries using `JOIN`, `GROUP BY`, `CASE`, and `LAG` for month-over-month comparisons. Across all `49,100` clean synthetic bookings, the overall cancellation rate is **34.97%** (`17,171` cancelled), resulting in **\$19.68M** realised revenue and **\$10.55M** lost to cancellations, at a non-cancelled ADR of **\$195.29** and an average length of stay of **3.15 nights**.
  > As shown in our chart, cancellation rate climbs steeply with lead time—from **15.75%** for `0-7` days up to **65.18%** for `181+` days. By channel, **Online TA** has the highest cancellation rate (**43.36%**) compared to **Corporate** (**23.19%**).
  > Combining these dimensions reveals our highest-risk profile: `181+` days lead time + `Online TA` + `No Deposit` + `Transient` guests, which has **1,275** bookings and an **81.57%** cancellation rate—**46.60 percentage points** above the overall rate."

---

## Segment 4: Cross-Checks, Automated Tests & Power BI (2:50 – 4:00)
- **Screen:** Show `reports/excel_crosscheck_reconciliation.csv`, `pytest` terminal output, and Power BI dashboard (`.pbix`).
- **Script:**
  > "To guarantee accuracy, I verified all 42 KPI comparisons between Python and SQL with **0.00 difference**, prepared an Excel PivotTable cross-check guide for manual verification, and wrote automated `pytest` checks that all pass. Finally, the Power BI star-schema dashboard uses DAX measures and slicers for Year, Hotel Type, Channel, Deposit Type, and Guest Type, with drill-down from Year to Quarter to Month. Remember, because this dataset is synthetic, these numbers illustrate the analytical pipeline rather than real-world hotel performance. Thank you!"
