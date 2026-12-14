# Excel Cross-Check Guide

Use Microsoft Excel to independently verify the Python and Oracle SQL KPIs on `data/clean/fact_bookings.csv`.

---

## 1. Automated Python-vs-SQL Reconciliation Table
Open [excel_crosscheck_reconciliation.csv](excel_crosscheck_reconciliation.csv) in Excel to see **42 reconciled metrics** (Overall KPIs, 24 Months, 5 Channels, and 5 Lead-Time Bands) comparing Python and SQL side-by-side (`status = MATCH` across all rows). Note that manual Excel verification still needs to be run locally using the steps below.

---

## 2. Manual Excel PivotTable Verification Steps

1. Open `data/clean/fact_bookings.csv` in Microsoft Excel.
2. Add three helper columns to the right of `cancellation_date` (Columns `R`, `S`, `T`):
   - **Column R (`is_cancelled`):** `=IF(P2="Cancelled",1,0)`
   - **Column S (`realised_rev`):** `=IF(P2<>"Cancelled",O2*K2,0)`
   - **Column T (`lost_rev`):** `=IF(P2="Cancelled",O2*K2,0)`
   *(Where `K` = `nights`, `O` = `daily_rate`, `P` = `booking_status`)*
3. Verify the overall totals using standard Excel summary formulas:
   - Total Bookings: `=COUNTA(A2:A49101)` -> Expected: **`49,100`**
   - Cancelled Bookings: `=SUM(R2:R49101)` -> Expected: **`17,171`**
   - Cancellation Rate (%): `=SUM(R2:R49101)/COUNTA(A2:A49101)*100` -> Expected: **`34.97%`**
   - Average Lead Time: `=AVERAGE(I2:I49101)` -> Expected: **`73.29`**
   - Average Length of Stay: `=AVERAGE(K2:K49101)` -> Expected: **`3.15`**
   - Realised Revenue: `=SUM(S2:S49101)` -> Expected: **`$19,676,262.97`**
   - Lost Revenue: `=SUM(T2:T49101)` -> Expected: **`$10,551,344.59`**
4. Insert a **PivotTable** (`Insert -> PivotTable`):
   - **Rows:** `lead_time_band`
   - **Values:** `Count of booking_id`, `Sum of is_cancelled`, `Sum of lost_rev`
   - Add a **Calculated Field** (`Cancel Rate % = is_cancelled / 'booking_id'` or divide manually) and confirm it matches `reports/lead_time_band_kpis.csv`.
