## Portfolio Context

This repository is Project 1 of a 9-project data engineering portfolio focused on psychiatric emergency department boarding analytics.

Subsequent projects transform this source data into an operational database, enterprise data warehouse, analytics layer, and cloud-based healthcare data platform.

# Project 1: Pediatric Psychiatric Emergency Department Source Data

## Overview

This project generates realistic synthetic data representing pediatric behavioral health patients presenting to an emergency department (ED) for psychiatric evaluation and placement. The dataset simulates the complete patient journey from triage through medical clearance, psychiatric placement decisions, and final disposition.

The primary focus is pediatric psychiatric boarding, a widespread healthcare operational challenge in which pediatric patients remain in emergency departments for extended periods while awaiting available inpatient psychiatric beds.

This dataset serves as the foundation for the remaining projects in the portfolio, supporting database design, ETL development, data warehousing, analytics engineering, business intelligence reporting, and cloud data platform implementation.

---

## Business Problem

Children experiencing psychiatric emergencies often require admission to specialized behavioral health facilities. Due to limited inpatient capacity, many remain boarded in emergency departments long after medical clearance.

Extended boarding creates challenges including:

- Increased emergency department overcrowding
- Delayed access to definitive psychiatric care
- Increased transfer distances to available facilities
- Higher rates of patient and family dissatisfaction
- Greater likelihood of patients leaving before placement

This project simulates these real-world operational challenges using synthetic healthcare data.

---

## Central Question

**How many children who needed inpatient care were sent home instead?**

A child who met criteria for admission but was sent home with a safety plan can carry the same "Discharged Home" label as a child who never needed admission. In this dataset, the difference is only visible by comparing the final disposition with the admission decision time. Some of these discharges may be appropriate, such as when a child stabilizes while waiting. The data shows that it happened, not whether it was the right decision.

## Why Outcome Labels Matter

Some emergency department data groups patients who leave against medical advice with those discharged home. This can hide children who met criteria for inpatient care but never received it. This project records enough detail to tell these groups apart so they can be measured.

---

## Dataset Description

The generated dataset contains **10,000 pediatric psychiatric emergency department encounters** covering approximately one year of activity.

Each record represents a unique emergency department encounter and tracks the patient's progression through key clinical and operational milestones.

### Sample Workflow

```text
ED Arrival
    ↓
Triage Assessment
    ↓
Medical Clearance
    ↓
Psychiatric Admission Decision
    ↓
Bed Search / Boarding Period
    ↓
Final Disposition
```

---

## Data Model

### Patient Demographics

| Column | Description |
|----------|-------------|
| patient_id | Unique patient identifier |
| date_of_birth | Synthetic date of birth. Age at each visit (5-17 years) is calculated from it |
| gender | Male, Female, or Non-Binary |
| payer_type | Insurance coverage type |

### Encounter Information

| Column | Description |
|----------|-------------|
| encounter_id | Unique encounter identifier |
| arrival_mode | Walk-In, Ambulance, School Transport, or Police Escort |
| emergency_severity_index | Emergency Severity Index (ESI) score |

### Clinical Timeline

| Column | Description |
|----------|-------------|
| triage_start_datetime | Initial ED triage timestamp |
| medical_clearance_datetime | Medical clearance completion timestamp |
| admit_decision_datetime | Psychiatric admission decision timestamp |
| discharge_datetime | Final disposition timestamp |

### Outcome Fields

| Column | Description |
|----------|-------------|
| final_disposition | Encounter outcome |
| destination_facility_distance_miles | Distance to receiving psychiatric facility |

---

## Simulated Operational Logic

The data generator introduces realistic healthcare workflow behavior and operational bottlenecks.

### Medical Clearance

Critical patients arriving by ambulance or assigned higher acuity scores generally move through the medical clearance process more quickly than lower-acuity patients.

### Psychiatric Boarding

After medical clearance and admission decision, patients enter a simulated boarding period while awaiting psychiatric placement.

Two operational scenarios are modeled:

#### Standard Capacity Environment

Patients experience moderate waits for placement.

#### Behavioral Health Capacity Crisis

About 1 in 4 patients who need admission wait 2 to 5 days for a bed because of severe inpatient bed shortages.

### Family Attrition Model

Some families leave the waiting room before an evaluation. Among patients who need admission, the probability of leaving before placement increases with the wait for a bed.

Possible outcomes include:

- Left Without Being Seen (LWBS): triaged, but left before a provider evaluation
- Left Against Medical Advice (AMA): met criteria for admission, but left before a bed was available

This mirrors real-world emergency department behavior where prolonged wait times significantly impact patient retention.

### Placement Outcomes

Most patients are evaluated and discharged home. Some patients who meet criteria for admission are sent home with a safety plan before a bed is available. Those who stay until placement are either:

- Admitted to an internal psychiatric unit
- Transferred to an external behavioral health facility

Transfer distances are simulated using a skewed distribution to reflect regional shortages of pediatric psychiatric beds.

---

## Sources and Assumptions

All records are synthetic. Rates and wait times were chosen using published research. Where no published figure was found, the value is marked as an assumption.

| Outcome | Target share of visits | Basis |
|---|---|---|
| Discharged Home (all) | 70% to 71% | Published range: 58% ([Chicago area](https://pmc.ncbi.nlm.nih.gov/articles/PMC9164513/)) to 71% ([North Carolina](https://pmc.ncbi.nlm.nih.gov/articles/PMC9869182)) |
| Admitted or transferred | 25% | 25% of pediatric mental health visits [nationally](https://hsrc.himmelfarb.gwu.edu/gwhpubs/7860); the even split between the two is a simplification |
| Left Without Being Seen | 2% | **Assumption** based on [all pediatric ED visits](https://research.childrenshospital.org/ftb/publications/left-without-being-seen-national-profile-children-who-leave-emergency-department); no rate specific to psychiatric visits was found |
| Left Against Medical Advice | 2% | **Assumption**; no separate published rate was found. Equal to about 7% of patients who met criteria for admission |

Within the visits that met criteria for admission, 17% are set to be sent home with a safety plan before a bed was available. No published rate was found for all admission-qualified patients, so this is an **assumption** that uses the figure from [a study of children who boarded more than 24 hours](https://clinician.nejm.org/nejm-jw.NA51062), in which 17% were discharged home.

Published bed wait times vary widely, so the distribution used here is also an **assumption**. A [survey of US hospitals](https://pmc.ncbi.nlm.nih.gov/articles/PMC8603225) reported a median boarding time of 48 hours, while [national visit data](https://hsrc.himmelfarb.gwu.edu/gwhpubs/7860) found that about a third of admitted or transferred children stayed 12 hours or more. This dataset uses shorter waits for most patients and multi-day waits for about 1 in 4.

Because these rates are inputs, the dataset cannot be used to draw conclusions about real patients.

---

## Data Quality Changes

After the first version of this project was published, a review of the data found records that did not make sense in a real emergency department. The problems were corrected in the generator script, and the dataset was regenerated.

| Problem found | Correction |
|---|---|
| 57 patient IDs were shared by children with different ages or genders | Each patient ID now belongs to one child with a fixed date of birth and gender |
| All 186 "Left Without Being Seen" visits had medical clearance and admission decision times | These visits now have blank times, because no provider evaluation took place |
| Every child met criteria for admission, and none were discharged home | A "Discharged Home" outcome was added, with rates based on published research |
| `age` could change between a patient's visits | Replaced with `date_of_birth`, so age can be calculated for any visit |
| School transport arrivals occurred overnight | School arrivals now occur on weekdays from 8 AM to 3 PM, outside summer |
| Very few children waited more than two days for a bed | About 1 in 4 children who need admission now wait 2 to 5 days |

The dataset also grew from 2,500 to 10,000 visits. SQL and Python checks confirmed that encounter IDs are unique, each patient ID belongs to one child, and timestamps are in order.

The [original version](https://github.com/Clear3472001/pediatric-psych-ed-source-data/tree/3b0864f) is still available in this repository's history.

---

## Key Metrics Supported

This dataset enables analysis of several healthcare operational metrics.

### Throughput Metrics

- Time to Medical Clearance
- Time to Admission Decision
- Boarding Hours
- Total Length of Stay

### Quality Metrics

- Left Without Being Seen Rate
- Left Against Medical Advice Rate
- Discharged Home Rate
- Admission-Qualified Patients Sent Home Rate
- Admission Rate
- Transfer Rate

### Capacity Metrics

- Average Boarding Duration
- Median Boarding Duration
- Psychiatric Placement Delays
- Facility Transfer Distances

### Population Metrics

- Boarding by Age Group
- Boarding by Payer Type
- Boarding by Arrival Mode
- Boarding by Acuity Level

---

## Technology Stack

- Python
- CSV
- Randomized Data Generation
- Healthcare Workflow Simulation

---

## Repository Structure

```text
pediatric-psych-ed-source-data/
│
├── data/
│   └── pediatric_psych_boarding_raw.csv
│
├── scripts/
│   └── generate_data.py
│
├── docs/
│   └── data_dictionary.md
│
└── README.md
```

---

## Portfolio Roadmap

This repository serves as the source system for the complete Pediatric Psychiatric Emergency Department Analytics Platform:

1. Pediatric Psych ED Source Data
2. Pediatric Psych ED Database Design
3. Pediatric Psych ED ETL Pipeline
4. Pediatric Psych ED Data Warehouse
5. Pediatric Psych ED Warehouse ETL
6. Pediatric Psych ED dbt Transformations
7. Pediatric Psych ED Analytics & BI
8. Pediatric Psych ED Cloud Lakehouse
9. Pediatric Psych ED Data Platform

---

## Learning Objectives

Through this project, I demonstrate how synthetic healthcare data can be generated to model realistic operational challenges and support downstream analytics initiatives. The resulting dataset provides a consistent foundation for showcasing database design, data engineering, analytics engineering, and cloud architecture skills within a healthcare-focused portfolio.

---

## Author

**Crystal Thomas**

Data Engineering Portfolio

Specialization Areas:

- Healthcare Analytics
- Data Engineering
- Data Warehousing
- Analytics Engineering
- Cloud Data Platforms
- Behavioral Health Operations
