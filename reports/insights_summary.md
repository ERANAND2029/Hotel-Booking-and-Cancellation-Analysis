# Analytical Insights Summary

> **Synthetic Data Disclaimer:** All numbers and patterns in this report come from **synthetic** hotel booking data (`seed = 42`, `49,100` cleaned bookings over 24 months). They are simulated results for analytics demonstration and do **not** represent real-world hotel facts.

---

## 1. Overall Portfolio KPIs

| KPI | Value |
| :--- | ---: |
| **Total Clean Bookings** | 49,100 |
| **Cancelled Bookings** | 17,171 |
| **Overall Cancellation Rate** | 34.97% |
| **Average Lead Time** | 73.29 days |
| **Average Length of Stay (ALOS)** | 3.15 nights |
| **Average Daily Rate (ADR)** | $195.43 |
| **Realised Revenue** | $19,676,262.97 |
| **Revenue Lost to Cancellations** | $10,551,344.59 |

---

## 2. Cancellation Rate by Lead-Time Band

| Lead-Time Band | Bookings | Cancelled | Cancellation Rate | Revenue Lost |
| :--- | ---: | ---: | ---: | ---: |
| `0-7` | 9,809 | 1,545 | 15.75% | $923,485.69 |
| `8-30` | 12,897 | 3,301 | 25.60% | $2,053,661.99 |
| `31-90` | 13,246 | 4,860 | 36.69% | $2,970,675.62 |
| `91-180` | 7,803 | 3,981 | 51.02% | $2,438,544.12 |
| `181+` | 5,345 | 3,484 | 65.18% | $2,164,977.17 |

**Key Finding:** Cancellation risk increases steadily with booking lead time, rising from **15.75%** (`0-7` days) to **65.18%** (`181+` days).

---

## 3. Cancellation Rate & Revenue by Channel

| Channel | Bookings | Cancelled | Cancellation Rate | Realised Revenue | Revenue Lost |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Online TA | 22,079 | 9,574 | 43.36% | $7,691,381.67 | $5,896,811.79 |
| Offline TA/TO | 7,946 | 2,791 | 35.12% | $3,220,117.20 | $1,704,260.44 |
| GDS | 2,444 | 690 | 28.23% | $1,112,597.10 | $431,525.18 |
| Direct | 10,684 | 2,737 | 25.62% | $4,870,018.43 | $1,691,942.47 |
| Corporate | 5,947 | 1,379 | 23.19% | $2,782,148.57 | $826,804.71 |

**Key Finding:** **Online TA** records the highest cancellation rate at **43.36%** ($5,896,811.79 lost), whereas **Corporate** shows the lowest cancellation rate at **23.19%**.

---

## 4. High-Risk Booking Profile

- **Profile Definition:** `lead_time_band = '181+'`, `channel_name = 'Online TA'`, `deposit_type = 'No Deposit'`, `guest_type = 'Transient'`
- **Booking Count:** **1,275** bookings (**1,040** cancelled)
- **Profile Cancellation Rate:** **81.57%**
- **Overall Portfolio Cancellation Rate:** **34.97%**
- **Risk Lift:** **+46.60 percentage points** above the portfolio average (losing **$636,882.56**).

---

## 5. Monthly Seasonality Highlights

- **Peak Demand Month:** `2024-07` (Summer) with **2,706** bookings.
- **Highest Cancellation Rate Month:** `2025-02` (Winter) at **39.30%**.
- **Recommendation (Simulated Scenario):** Require partial or refundable deposits for `Online TA` `Transient` bookings made more than `90` days in advance (`91-180` and `181+` bands), and apply targeted confirmation reminders 14 days before arrival.
