# Data Dictionary

| Table | Grain | Primary key | Purpose |
|---|---|---|---|
| patients | one de-identified person | patient_id | demographics and risk context |
| admissions | one inpatient encounter | admission_id | demand, outcomes, cost, LOS |
| appointments | one scheduled visit | appointment_id | access and attendance |
| daily_operations | one calendar day | admission_date | demand and occupancy forecasting |

Targets are `readmitted_30d`, `no_show`, `mortality`, and `treatment_success`. Identifier
columns are excluded from model features. Synthetic generation is deterministic by seed.

