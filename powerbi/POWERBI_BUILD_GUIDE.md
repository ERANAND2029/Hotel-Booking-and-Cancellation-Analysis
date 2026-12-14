# Power BI Dashboard Build Guide (`.pbix`)

> **Synthetic Data Note:** Connect Power BI Desktop to the cleaned CSVs in `data/clean/` (`49,100` synthetic bookings, `seed = 42`). Include a subtle footer disclaimer on Page 1 stating the dashboard uses synthetic data.

---

## 1. Load Cleaned Star-Schema Tables

In **Power BI Desktop** -> **Home** -> **Get Data** -> **Text/CSV**, load all 6 cleaned tables from `data/clean/`:
1. `fact_bookings.csv`
2. `dim_hotel.csv`
3. `dim_guest.csv`
4. `dim_room_type.csv`
5. `dim_channel.csv`
6. `dim_date.csv`

*(Do **not** load `fact_bookings_quarantine.csv` into the dashboard model; it is strictly for data-quality audit.)*

---

## 2. Configure Star Schema Relationships (Model View)

Create **1-to-Many (`1:*`) single-direction** relationships from each dimension to `fact_bookings`:

| Dimension Table (1 Side) | Column | Fact Table (`*` Side) | Column | Cross-Filter |
| :--- | :--- | :--- | :--- | :--- |
| `dim_hotel` | `hotel_id` | `fact_bookings` | `hotel_id` | Single |
| `dim_guest` | `guest_id` | `fact_bookings` | `guest_id` | Single |
| `dim_room_type` | `room_type_id` | `fact_bookings` | `room_type_id` | Single |
| `dim_channel` | `channel_id` | `fact_bookings` | `channel_id` | Single |
| `dim_date` | `date_key` | `fact_bookings` | `arrival_date_key` | Single |

- Right-click `dim_date` -> **Mark as date table** -> Select `full_date`.
- Sort `fact_bookings[lead_time_band]` cleanly by creating a calculated sort column:
  ```dax
  Lead Time Band Order =
  SWITCH(
      fact_bookings[lead_time_band],
      "0-7", 1,
      "8-30", 2,
      "31-90", 3,
      "91-180", 4,
      "181+", 5,
      6
  )
  ```
  Select `lead_time_band` -> **Column tools** -> **Sort by column** -> `Lead Time Band Order`.

---

## 3. Add DAX Measures

Copy all measures from [dax_measures.dax](dax_measures.dax) into a `_Measures` table (**Home -> Enter Data** -> name `_Measures` -> create measures -> hide `Column1`).

---

## 4. Dashboard Pages, Slicers & Drill-Down

### Slicers (Top or Left Panel — Sync across pages)
- `dim_date[year_num]` (Year)
- `dim_hotel[hotel_type]` (City Hotel / Resort Hotel)
- `dim_channel[channel_name]` (Booking Channel)
- `fact_bookings[deposit_type]` (Deposit Type)
- `dim_guest[guest_type]` (Guest Type)

### Page 1: Executive Overview
- **6 KPI Cards:** `Total Bookings` (`49,100`), `Cancellation Rate (%)` (`34.97%`), `Average Lead Time (Days)` (`73.29`), `Average Daily Rate (ADR)` (`$195.43`), `Realised Revenue` (`$19.68M`), `Revenue Lost to Cancellations` (`$10.55M`).
- **Line & Clustered Column Chart (Drill-Down Enabled):**
  - X-axis hierarchy: `dim_date[year_num]` -> `dim_date[quarter_num]` -> `dim_date[month_name]` (allows users to drill down from Year to Quarter to Month!).
  - Column Y-axis: `Total Bookings`
  - Line Y-axis: `Cancellation Rate (%)`
- **Clustered Bar Chart:** `Cancellation Rate (%)` by `dim_channel[channel_name]`.
- **Clustered Column Chart:** `Cancellation Rate (%)` by `fact_bookings[lead_time_band]` (`0-7`, `8-30`, `31-90`, `91-180`, `181+`).

### Page 2: Risk & Revenue Deep Dive
- **Hotel Drill-Down Bar Chart:** Hierarchy `dim_hotel[hotel_type]` -> `dim_hotel[city]` -> `dim_hotel[hotel_name]`, showing `Realised Revenue` and `Revenue Lost to Cancellations`.
- **Matrix Visual (High-Risk Segments):** Rows = `lead_time_band`, `channel_name`, `deposit_type`, `guest_type`; Values = `Total Bookings`, `Cancellation Rate (%)`, `Risk Lift vs Overall (pp)`, `Revenue Lost to Cancellations`. Filter `Total Bookings >= 100` to highlight the `181+ | Online TA | No Deposit | Transient` profile (`1,275` bookings, `81.57%` cancel rate).

---

## 5. Verification Before Saving `.pbix`

Compare unfiltered Power BI KPI card values against `reports/kpi_overall.csv`, `reports/channel_kpis.csv`, and `reports/lead_time_band_kpis.csv`, then save as `powerbi/hotel_booking_dashboard.pbix`.
