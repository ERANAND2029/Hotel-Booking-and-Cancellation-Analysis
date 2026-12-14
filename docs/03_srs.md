# Software Requirements Specification (SRS)

**Project:** Hotel Booking and Cancellation Analysis  
**Version:** 1.0  

> **Note:** All datasets processed by this system are **synthetic** and generated with a fixed random seed for reproducible academic and analytical testing.

---

## 1. Purpose & Scope

This Software Requirements Specification (SRS) defines the functional (`FR`) and non-functional (`NFR`) requirements for the **Hotel Booking and Cancellation Analysis** pipeline, covering synthetic data generation, Python data cleaning and quality auditing, Oracle SQL warehousing, analytical visualization, Power BI reporting, and automated testing.

---

## 2. Functional Requirements (FR)

| ID | Category | Requirement Description |
| :--- | :--- | :--- |
| **FR-01** | Data Generation | The system shall generate **50,000 unique base hotel bookings** over a **24-month period** using a fixed random seed (`42`) in Python, structured across 6 star-schema CSV files (`fact_bookings`, `dim_hotel`, `dim_guest`, `dim_room_type`, `dim_channel`, `dim_date`). |
| **FR-02** | Pattern Injection | The synthetic generator shall embed realistic seasonality (higher volume in summer/holiday months) and lead-time risk (higher cancellation probability for longer lead times and `No Deposit` OTA bookings). |
| **FR-03** | Anomaly Injection | The raw dataset shall intentionally include documented data defects: ~2% duplicate `booking_id` rows, ~3% missing `country` values, ~1% zero-night stays (`nights = 0`), invalid values (e.g., negative `lead_time_days`, invalid `daily_rate <= 0`, cancellation dates outside valid bounds), and inconsistent text casing/formatting. |
| **FR-04** | Text Standardization | The Python cleaning module shall normalize inconsistent text fields (trim whitespace and standardize casing/labels for `booking_status`, `deposit_type`, `channel_name`, `guest_type`, and `country`). |
| **FR-05** | Missing & Invalid Value Handling | The cleaning module shall replace missing `country` values with `'Unknown'`, repair or quarantine invalid values (`daily_rate <= 0`, `lead_time_days < 0`, `adults + children <= 0`, invalid `cancellation_date`), and handle zero-night stays according to an explicit documented rule. |
| **FR-06** | Deduplication & Referential Integrity | The cleaning module shall remove duplicate `booking_id` records (keeping one canonical record) and verify that every foreign key in `fact_bookings` exists in its corresponding dimension table (**0 orphan keys**). |
| **FR-07** | Cleaning Audit Log | The cleaning module shall log every transformation and record action (rows inspected, modified, quarantined, or removed) to a structured audit file (`reports/cleaning_audit_log.json` and `reports/data_quality_report.md`) so **no row is dropped silently**. |
| **FR-08** | Feature Engineering | The system shall derive standardized `lead_time_band` categories (`0-7`, `8-30`, `31-90`, `91-180`, `181+` days) and booking revenue fields (`booking_revenue = daily_rate * nights`). |
| **FR-09** | Oracle SQL Warehouse | Oracle SQL scripts shall create the star schema (`DDL`), provide data load templates, define analytical views, and execute business queries using `JOIN`, `GROUP BY`, `CASE`, and `LAG` window functions. |
| **FR-10** | KPI & Cross-Tool Reconciliation | Python, Oracle SQL, and Power BI DAX shall compute identical values for Cancellation Rate (by month, channel, and lead-time band), Average Lead Time, ADR, Length of Stay, Realised Revenue, and Revenue Lost to Cancellations. |
| **FR-11** | High-Risk Profile Analysis | The analytical layer shall identify and quantify a high-risk booking profile (by `lead_time_band`, `channel_name`, `deposit_type`, and `guest_type`) including its booking count and cancellation rate vs. the overall cancellation rate. |
| **FR-12** | Visualization & BI Reporting | The system shall generate matplotlib charts (`reports/figures/`) and provide a Power BI dashboard specification (`.pbix` build guide + DAX measures) supporting slicers and drill-downs. |

---

## 3. Non-Functional Requirements (NFR)

| ID | Quality Attribute | Requirement Description |
| :--- | :--- | :--- |
| **NFR-01** | Reproducibility | Re-running the generator and cleaning scripts with seed `42` shall produce byte-for-byte consistent outputs and identical KPI totals. |
| **NFR-02** | Auditability & Traceability | Every row count change between `data/raw/` and `data/clean/` must balance mathematically (`raw_rows = clean_rows + duplicates_removed + quarantined_rows`) and be recorded in the data-quality report. |
| **NFR-03** | Performance | Generating, cleaning, and analyzing ~51,000 raw booking rows in Python (`pandas`/`numpy`) shall complete in under **30 seconds** on standard student laptop hardware. |
| **NFR-04** | Cross-Platform Compatibility | Python scripts and SQL files shall use UTF-8 encoding and relative paths (`pathlib`) so they run reliably on Windows and Linux environments. |
| **NFR-05** | Data Integrity & Constraints | Oracle SQL DDL shall enforce `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, and `CHECK` constraints (`nights >= 1`, `daily_rate > 0`, `lead_time_days >= 0` on clean tables). |
| **NFR-06** | Maintainability & Code Readability | Code shall be modular (separate scripts for generation, cleaning, analysis, and tests) with clear functions, docstrings, and plain-English comments suitable for B.Tech viva explanations. |
| **NFR-07** | Automated Verification | Automated `pytest` tests shall validate schema integrity, uniqueness, referential integrity, audit reconciliation, and KPI consistency with 100% pass rate before release. |
