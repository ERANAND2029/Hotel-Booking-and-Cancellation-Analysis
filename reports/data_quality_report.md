# Data Quality & Cleaning Audit Report

> **Note:** All counts below are produced directly by `src/clean_data.py` on the **synthetic** dataset (`seed = 42`). No row was dropped silently.

---

## 1. Row Reconciliation Summary

| Metric | Row Count | Share of Raw `fact_bookings` |
| :--- | ---: | ---: |
| **Raw `fact_bookings` Rows** | 51,000 | 100.00% |
| **Duplicate `booking_id` Rows Removed** | 1,000 | 1.96% |
| **Quarantined Invalid / Zero-Night Rows** | 900 | 1.76% |
| **Final Clean `fact_bookings` Rows** | 49,100 | 96.27% |
| **Reconciliation Check (`clean + dup + quar == raw`)** | **PASS** | Exact match |

---

## 2. Dimension Table Cleaning (`dim_guest`)

| Check / Transformation | Rows Affected | Action Taken |
| :--- | ---: | :--- |
| **Missing `country` in `dim_guest`** | 600 | Imputed as `'Unknown'` |
| **Bookings linked to missing `country` (raw)** | 1,529 | Resolved via `dim_guest` imputation (0 missing in clean) |
| **Inconsistent `country` casing/whitespace** | 891 | Trimmed and normalized to canonical country names |
| **Inconsistent `guest_type` casing/whitespace** | 800 | Normalized to `Transient`, `Transient-Party`, `Contract`, `Group` |

---

## 3. Fact Table Standardization & Quarantine Breakdown

### 3.1 Text Standardization (In-Place)
| Column | Rows Standardized | Canonical Values |
| :--- | ---: | :--- |
| `deposit_type` | 1,276 | `No Deposit`, `Non Refund`, `Refundable` |
| `booking_status` | 1,273 | `Checked-Out`, `Confirmed`, `Cancelled` |

### 3.2 Quarantined Rows (`data/clean/fact_bookings_quarantine.csv`)
| Quarantine Reason | Rows Quarantined | Rule Applied |
| :--- | ---: | :--- |
| `zero_night_stay` | 500 | `nights <= 0` quarantined to prevent division-by-zero in ADR |
| `negative_lead_time` | 120 | `lead_time_days < 0` violates booking <= arrival date |
| `invalid_daily_rate` | 120 | `daily_rate <= 0` violates positive room rate constraint |
| `zero_guests` | 80 | `adults <= 0` or `adults + children <= 0` |
| `invalid_cancellation_date` | 80 | Cancel date present on non-cancelled or outside `[booking_date, arrival_date]` |

---

## 4. Post-Cleaning Integrity Verification

| Integrity Check | Result | Count |
| :--- | :---: | ---: |
| Duplicate `booking_id` in clean `fact_bookings` | PASS | 0 |
| Orphan `hotel_id` keys | PASS | 0 |
| Orphan `guest_id` keys | PASS | 0 |
| Orphan `room_type_id` keys | PASS | 0 |
| Orphan `channel_id` keys | PASS | 0 |
| Orphan `arrival_date_key` keys | PASS | 0 |
| Missing `country` in clean `dim_guest` | PASS | 0 |
