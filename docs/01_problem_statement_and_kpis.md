# Problem Statement, Objectives, Business Questions & KPI Definitions

> **Note on Data:** All datasets used in this project are **100% synthetic** (generated programmatically using a fixed random seed in Python). Insights and metrics derived from this data demonstrate analytical methodology and do not represent real-world hotel performance.

---

## 1. Problem Statement

Hotels and hospitality businesses face significant revenue uncertainty due to high booking cancellation rates. When guests cancel reservations—especially close to the arrival date or from specific booking channels—rooms often remain unsold, causing direct revenue loss and inefficient staff and inventory planning.

This project builds an end-to-end analytical pipeline over **24 months of synthetic hotel booking data (50,000 base bookings)** structured as a **Star Schema** (`fact_bookings` and 5 dimension tables). Using **Python**, **Oracle SQL**, **Power BI**, and **Excel cross-checks**, the project cleans raw operational anomalies, measures cancellation behavior across time, channels, and lead-time bands, quantifies realised vs. lost revenue, and identifies high-risk booking profiles to support data-driven overbooking and deposit policies.

---

## 2. Four Measurable Objectives

1. **Data Quality & Pipeline Integrity (100% Traceability):**
   Clean and validate the raw synthetic dataset by detecting, handling, and logging ~2% duplicate bookings, ~3% missing country values, ~1% zero-night stays, invalid numeric values, and inconsistent text—achieving **0 duplicate `booking_id`s**, **0 orphan foreign keys**, and **0 silently dropped rows**.
2. **Cross-Tool KPI Reconciliation (100% Match):**
   Compute core hospitality KPIs (especially cancellation rate by month, booking channel, and lead-time band) independently in **Python**, **Oracle SQL**, and **Power BI**, ensuring **exact numerical agreement (within rounding tolerance of 0.01%)** across all three tools.
3. **Lead-Time & Seasonal Risk Quantification:**
   Segment all clean bookings into five standard lead-time bands (`0-7`, `8-30`, `31-90`, `91-180`, `181+` days) and 24 arrival months to measure how booking lead time and seasonality drive cancellations and revenue loss.
4. **High-Risk Booking Profile Identification:**
   Identify at least one actionable high-risk booking profile (combining lead-time band, booking channel, deposit type, and guest type) and quantify its booking volume and cancellation rate compared against the overall portfolio cancellation rate.

---

## 3. Five Business Questions

1. **Monthly Trend & Seasonality:** How do total bookings, cancellation rate, and realised vs. lost revenue vary month over month across the 24-month period?
2. **Channel Performance:** Which booking channels bring the highest booking volume, and which channels suffer the highest cancellation rates and revenue loss?
3. **Lead-Time Impact:** How strongly does booking lead time (`0-7`, `8-30`, `31-90`, `91-180`, `181+` days) affect the probability of cancellation?
4. **Deposit & Guest Behavior:** How do deposit type (`No Deposit`, `Non Refund`, `Refundable`) and guest type (`Transient`, `Transient-Party`, `Contract`, `Group`) influence cancellation rates and length of stay?
5. **High-Risk Segment:** What is the exact booking count and cancellation rate of our highest-risk booking profile compared to the overall cancellation rate, and what business policy could reduce this risk?

---

## 4. KPI Definitions & Exact Formulas

To ensure identical outputs across **Python (`pandas`)**, **Oracle SQL**, **Power BI (DAX)**, and **Excel**, every KPI uses the exact formulas below on the cleaned `fact_bookings` table:

| KPI Name | Business Meaning | Exact Formula | Unit |
| :--- | :--- | :--- | :--- |
| **Total Bookings** | Count of unique valid bookings | `COUNT(booking_id)` | Count |
| **Cancelled Bookings** | Count of bookings with status `'Cancelled'` | `COUNT(CASE WHEN booking_status = 'Cancelled' THEN 1 END)` | Count |
| **Cancellation Rate** | Percentage of bookings that were cancelled | `(Cancelled Bookings / Total Bookings) * 100` | `%` |
| **Average Lead Time** | Mean days between booking date and arrival date | `SUM(lead_time_days) / Total Bookings` | Days |
| **Length of Stay (ALOS)** | Mean number of nights booked per reservation | `SUM(nights) / Total Bookings` | Nights |
| **Average Daily Rate (ADR)** | Weighted average nightly rate across non-cancelled (occupied) stays | `SUM(CASE WHEN booking_status <> 'Cancelled' THEN daily_rate * nights ELSE 0 END) / NULLIF(SUM(CASE WHEN booking_status <> 'Cancelled' THEN nights ELSE 0 END), 0)` | Currency (`$`) |
| **Realised Revenue** | Total room revenue from non-cancelled bookings (`Confirmed` / `Checked-Out`) | `SUM(CASE WHEN booking_status <> 'Cancelled' THEN daily_rate * nights ELSE 0 END)` | Currency (`$`) |
| **Revenue Lost to Cancellations** | Total potential room revenue lost due to cancelled bookings | `SUM(CASE WHEN booking_status = 'Cancelled' THEN daily_rate * nights ELSE 0 END)` | Currency (`$`) |

### Lead-Time Band Definition
Each booking is classified into one of five mutually exclusive bands based on `lead_time_days`:
- `0-7`: `0 <= lead_time_days <= 7`
- `8-30`: `8 <= lead_time_days <= 30`
- `31-90`: `31 <= lead_time_days <= 90`
- `91-180`: `91 <= lead_time_days <= 180`
- `181+`: `lead_time_days >= 181`
