import csv
import random
import math
from datetime import datetime, timedelta

# Set random seed for reproducibility
random.seed(42)
num_rows = 10000

# Outcome settings (sources and assumptions are listed in README.md)
LWBS_RATE = 0.02               # share of all visits: left before a provider evaluation (assumption)
NO_ADMISSION_NEEDED_RATE = 0.65  # share of all visits: evaluated, did not need admission
# The remaining 33% of visits meet criteria for inpatient admission.
LEFT_BEFORE_BED_RATE = 0.07    # share of those admission-qualified visits that leave AMA (assumption)
SENT_HOME_BEFORE_BED_RATE = 0.17  # share of those same visits sent home with a safety plan (assumption)
SEVERE_BACKLOG_RATE = 0.27     # share of those same visits facing a 2 to 5 day bed wait
MODERATE_BACKLOG_RATE = 0.15   # share of those same visits facing a bed wait of about 1 to 2 days
AVERAGE_BED_WAIT_HOURS = 32    # average of the simulated bed waits below

# Base pools for generating attributes
genders = ["Male", "Female", "Non-Binary"]
gender_probs = [0.49, 0.49, 0.02]

payers = ["Medicaid", "Commercial BlueCross", "Commercial United", "Self-Pay/Uninsured"]
payer_probs = [0.55, 0.25, 0.15, 0.05]

arrival_modes = ["Walk-In", "Ambulance", "School Transport", "Police Escort"]
arrival_probs = [0.40, 0.35, 0.15, 0.10]

acuity_scores = [1, 2, 3, 4]
acuity_probs = [0.05, 0.65, 0.25, 0.05]

# Helper function for weighted random choice without numpy
def weighted_choice(choices, weights):
    return random.choices(choices, weights=weights, k=1)[0]

# Helper function to simulate a skewed distribution (gamma/exponential approximation)
def get_skewed_hours(base_scale, shift=0):
    # Using log-normal simulation with random math to create a realistic hospital bottleneck curve
    return math.exp(random.normalvariate(0.5, 0.7)) * base_scale + shift

# Create the children first, so the same patient_id always means the same child.
# Birth dates keep every child between 5 and 17 for the whole year of data.
NUM_PATIENTS = 24000
START_DATE = datetime(2025, 11, 1)
earliest_birth = datetime(2008, 11, 3)
latest_birth = datetime(2020, 11, 1)

patients = []
for patient_id in random.sample(range(50000, 100000), NUM_PATIENTS):
    patients.append({
        "patient_id": patient_id,
        "birth_date": earliest_birth + timedelta(days=random.randint(0, (latest_birth - earliest_birth).days)),
        "gender": weighted_choice(genders, gender_probs),
        "payer": weighted_choice(payers, payer_probs),
        "visits": [],
    })

def random_triage_time(arrival_mode):
    """Pick an arrival time. School transport only happens on school days, 8 AM to 3 PM."""
    while True:
        day = START_DATE + timedelta(days=random.randint(0, 365))
        if arrival_mode != "School Transport":
            return day + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
        is_weekday = day.weekday() < 5
        is_summer = (6, 15) <= (day.month, day.day) <= (8, 31)
        if is_weekday and not is_summer:
            return day + timedelta(hours=random.randint(8, 14), minutes=random.randint(0, 59))

# Generate rows
data_rows = []
for i in range(num_rows):
    encounter_id = 100001 + i
    patient = random.choice(patients)

    # Decide which path this visit follows
    path = weighted_choice(
        ["left_without_being_seen", "no_admission_needed", "needs_admission"],
        [LWBS_RATE, NO_ADMISSION_NEEDED_RATE, 1 - LWBS_RATE - NO_ADMISSION_NEEDED_RATE],
    )

    if path == "left_without_being_seen":
        # Less urgent patients, mostly walk-ins, who tire of the waiting room
        arrival_mode = weighted_choice(["Walk-In", "Ambulance", "School Transport"], [0.70, 0.15, 0.15])
        esi = weighted_choice([3, 4], [0.80, 0.20])
    else:
        arrival_mode = weighted_choice(arrival_modes, arrival_probs)
        esi = weighted_choice(acuity_scores, acuity_probs)
    
    # Pick an arrival time at least 14 days from this child's other visits, so visits never overlap
    triage_start = random_triage_time(arrival_mode)
    while any(abs(triage_start - visit) < timedelta(days=14) for visit in patient["visits"]):
        triage_start = random_triage_time(arrival_mode)
    patient["visits"].append(triage_start)
    
    # Time to medical clearance logic
    clearance_delay = get_skewed_hours(1.5)
    if arrival_mode == "Ambulance" or esi == 1:
        clearance_delay *= 0.7 # Faster clearance for critical cases
    med_cleared = triage_start + timedelta(hours=clearance_delay)
    
    # Blank values load as NULL in a database
    admit_decision = None
    distance = ""

    if path == "left_without_being_seen":
        # Triaged by a nurse, but left before a provider evaluation
        disposition = "Left Without Being Seen"
        med_cleared = None
        discharge = triage_start + timedelta(hours=random.uniform(1, 8))

    elif path == "no_admission_needed":
        # Evaluated and did not meet criteria for admission
        disposition = "Discharged Home"
        discharge = med_cleared + timedelta(hours=math.exp(random.normalvariate(-0.5, 0.7)))

    else:
        # Met criteria for inpatient admission, so the wait for a bed begins
        admit_decision = med_cleared + timedelta(hours=random.uniform(0.1, 1.0))

        backlog = random.random()
        if backlog < SEVERE_BACKLOG_RATE:
            bed_wait_hours = random.triangular(48, 120, 60) # Severe backlog: 2 to 5 days, most often about 2.5
        elif backlog < SEVERE_BACKLOG_RATE + MODERATE_BACKLOG_RATE:
            bed_wait_hours = random.uniform(20, 50) # Moderate backlog
        else:
            bed_wait_hours = get_skewed_hours(4, shift=2) # Standard backlog simulation

        # The longer the wait for a bed, the more likely the child goes home without one
        home_rate = LEFT_BEFORE_BED_RATE + SENT_HOME_BEFORE_BED_RATE
        home_prob = min(0.95, home_rate * (0.65 + 0.35 * bed_wait_hours / AVERAGE_BED_WAIT_HOURS))

        if random.random() < home_prob:
            # "Discharged Home" here looks the same as a child who never needed admission.
            # The only clue is that admit_decision_datetime is filled in.
            disposition = weighted_choice(
                ["Left Against Medical Advice", "Discharged Home"],
                [LEFT_BEFORE_BED_RATE, SENT_HOME_BEFORE_BED_RATE],
            )
            discharge = admit_decision + timedelta(hours=bed_wait_hours * random.uniform(0.6, 1.0)) # Went home partway through the wait
        else:
            disposition = weighted_choice(["Admitted Internally (Psych Unit)", "Transferred to External Facility"], [0.50, 0.50])
            discharge = admit_decision + timedelta(hours=bed_wait_hours)
            distance = round(math.exp(random.normalvariate(2.5, 0.8)), 1) if disposition == "Transferred to External Facility" else 0.0

    # Format datetimes cleanly for SQL parsers
    data_rows.append([
        encounter_id, patient["patient_id"], patient["birth_date"].strftime('%Y-%m-%d'), patient["gender"], patient["payer"], arrival_mode, esi,
        triage_start.strftime('%Y-%m-%d %H:%M:%S'),
        med_cleared.strftime('%Y-%m-%d %H:%M:%S') if med_cleared else "",
        admit_decision.strftime('%Y-%m-%d %H:%M:%S') if admit_decision else "",
        discharge.strftime('%Y-%m-%d %H:%M:%S'),
        disposition, distance
    ])

# Write output file straight to the data/ folder you already have created
output_filepath = "./data/pediatric_psych_boarding_raw.csv"

headers = [
    'encounter_id', 'patient_id', 'date_of_birth', 'gender', 'payer_type', 'arrival_mode', 
    'emergency_severity_index', 'triage_start_datetime', 'medical_clearance_datetime', 
    'admit_decision_datetime', 'discharge_datetime', 'final_disposition', 'destination_facility_distance_miles'
]

with open(output_filepath, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(data_rows)

print(f"Bypass script ran successfully! Generated mock data file at: {output_filepath}")
