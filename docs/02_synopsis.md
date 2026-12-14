# Project Synopsis: Hotel Booking and Cancellation Analysis

> **Disclaimer:** All booking records used in this project are **synthetic** (generated programmatically using a fixed random seed). The insights and metrics demonstrate end-to-end data analytics engineering rather than real-world hotel business facts.

---

## 1. Project Overview

| Attribute | Details |
| :--- | :--- |
| **Project Title** | Hotel Booking and Cancellation Analysis |
| **Domain** | Travel, Transport, and Food (Hospitality Analytics) |
| **Data Model** | Star Schema (`fact_bookings` + 5 dimension tables) |
| **Dataset Volume** | 50,000 base bookings over 24 months (plus ~2% injected duplicates in raw layer) |
| **Tools & Technologies** | Python (`pandas`, `numpy`, `matplotlib`), Oracle SQL, Power BI, Microsoft Excel, Git/GitHub |

---

## 2. Introduction & Motivation

In the hospitality industry, room inventory is perishable—an unsold hotel room on a given night represents permanently lost revenue. Online Travel Agencies (OTAs), flexible cancellation windows, and zero-deposit bookings make it easy for guests to reserve rooms months in advance and cancel shortly before arrival.

Without structured data cleaning and multi-dimensional analysis, hotel revenue managers struggle to answer basic operational questions:
- Which booking channels and guest segments cancel most frequently?
- How does lead time (days between booking and arrival) impact cancellation probability?
- How much potential revenue is lost to cancellations each month?

This project simulates an industry-grade analytics workflow from raw operational data generation through data quality auditing, relational warehousing in Oracle SQL, exploratory analysis in Python, and interactive executive reporting in Power BI.

---

## 3. Proposed Solution & Architecture

The solution implements a layered analytics pipeline:

1. **Synthetic Data Layer (`data/raw/`):**
   A reproducible Python generator (`seed = 42`) creates a 24-month hospitality dataset modeled as a Star Schema (`fact_bookings`, `dim_hotel`, `dim_guest`, `dim_room_type`, `dim_channel`, `dim_date`) with realistic seasonality, lead-time risk patterns, and controlled data-quality defects (~2% duplicates, ~3% missing countries, ~1% zero-night stays, invalid values, and inconsistent text).
2. **Data Cleaning & Quality Audit Layer (`data/clean/`, `reports/`):**
   A Python cleaning script standardizes text, resolves missing countries and invalid values, quarantines or repairs zero-night stays, deduplicates `booking_id`s, validates referential integrity, and logs every row affected so no record is dropped silently.
3. **Data Warehouse & Query Layer (`sql/`):**
   Oracle SQL DDL creates normalized dimension and fact tables with primary keys, foreign keys, and check constraints. Analytical views and business queries use `JOIN`, `GROUP BY`, `CASE`, and `LAG` window functions to compute monthly, channel, and lead-time KPIs.
4. **Exploratory Analysis & Verification (`src/`, `notebooks/`, `reports/`):**
   Python scripts and a Jupyter notebook compute all KPIs, plot key visual trends, identify high-risk booking profiles, and export cross-check tables for Excel reconciliation.
5. **BI Dashboard & Testing (`powerbi/`, `tests/`):**
   A Power BI star-schema dashboard model provides interactive slicers and drill-downs, while automated `pytest` checks verify data integrity and KPI consistency.

---

## 4. Expected Deliverables

- Complete project documentation (Problem Statement, Synopsis, SRS, Data Dictionary, ER/Star-Schema Diagram)
- Reproducible synthetic dataset generator and documented cleaning pipeline
- Oracle SQL scripts (DDL, data load guide, analytical views, business queries)
- Python exploratory notebook, visualization charts, and Excel cross-check tables
- Power BI DAX measures and interactive dashboard build guide (`.pbix`)
- Automated `pytest` suite, data-quality report, insights summary, demo video script, and `README.md`
