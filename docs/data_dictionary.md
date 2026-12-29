# Data Dictionary

| Field | Data Type | Description |
|---------|----------|-------------|
| encounter_id | Integer | Unique encounter identifier |
| patient_id | Integer | Unique patient identifier |
| date_of_birth | Date | Patient date of birth (synthetic). Age at each visit is calculated from this and `triage_start_datetime` |
| gender | String | Gender identity |
| payer_type | String | Insurance coverage |
| arrival_mode | String | Method of arrival |
| emergency_severity_index | Integer | ESI triage score |
| triage_start_datetime | Timestamp | Start of ED encounter |
| medical_clearance_datetime | Timestamp | Medical clearance timestamp (blank if the patient left without being seen) |
| admit_decision_datetime | Timestamp | Time the patient was found to need inpatient admission (blank if admission was not needed or the patient left without being seen) |
| discharge_datetime | Timestamp | Encounter completion timestamp |
| final_disposition | String | Outcome of encounter |
| destination_facility_distance_miles | Decimal | Transfer distance |

## Label Definitions

### final_disposition

| Label | Meaning |
|---|---|
| Admitted Internally (Psych Unit) | Admitted to the evaluating hospital's own psychiatric unit |
| Transferred to External Facility | Sent to a psychiatric facility elsewhere |
| Discharged Home | Evaluated by a provider and sent home. If `admit_decision_datetime` is blank, admission was not needed. If it is filled in, the patient met criteria for admission but was sent home with a safety plan before a bed was available |
| Left Against Medical Advice | Evaluated and approved for admission, but left before a bed was available |
| Left Without Being Seen | Triaged by a nurse in the waiting room, but left before being evaluated by a provider |

### emergency_severity_index

| Value | Meaning |
|---|---|
| 1 | Needs immediate, life-saving care |
| 2 | High risk, should be seen quickly |
| 3 | Stable, likely needs several resources |
| 4 | Stable, likely needs one resource |

The full scale goes to 5 (least urgent), but this dataset does not include any 5s.

### destination_facility_distance_miles

| Value | Meaning |
|---|---|
| Greater than 0 | Miles to the receiving facility |
| 0.0 | Admitted internally, so no transfer |
| Blank | No placement: discharged home, left without being seen, or left against medical advice |
