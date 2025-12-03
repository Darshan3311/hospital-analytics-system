#!/usr/bin/env python3
"""
Dataset generator for NeuralBits Technologies Hospital Analytics Challenge
Generates CSV files for: hospitals, patients, diagnoses, treatments, billing.
Requirements:
- Minimum 100,000 patients
- At least 5 hospitals
- Each patient: 5 medicines, 2 diagnoses
"""
import argparse
import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Diagnosis names as per medical practice
DIAGNOSIS_NAMES = [
    "Essential Hypertension",
    "Type 2 Diabetes Mellitus",
    "Pneumonia",
    "Urinary Tract Infection",
    "Acute Bronchitis",
    "Anxiety Disorder",
    "Angina Pectoris",
    "Asthma",
    "Gastroesophageal Reflux Disease",
    "Osteoarthritis",
    "Migraine",
    "Depression",
    "Chronic Kidney Disease",
    "Coronary Artery Disease",
    "Congestive Heart Failure",
]

# Common medicine names
MEDICINE_NAMES = [
    "Paracetamol",
    "Amoxicillin",
    "Atorvastatin",
    "Metformin",
    "Salbutamol",
    "Omeprazole",
    "Aspirin",
    "Lisinopril",
    "Albuterol",
    "Ceftriaxone",
    "Morphine",
    "Insulin",
    "Ibuprofen",
    "Clopidogrel",
    "Amlodipine",
]

PAYMENT_MODES = ["cash", "credit"]


def random_dates(n, start_year=2018, end_year=2024, seed=None):
    """Generate random datetime values"""
    rng = np.random.default_rng(seed)
    start = np.datetime64(f"{start_year}-01-01T00:00:00")
    end = np.datetime64(f"{end_year}-12-31T23:59:59")
    seconds_range = (end - start).astype("timedelta64[s]").astype(int)
    random_seconds = rng.integers(0, seconds_range + 1, size=n)
    return start + random_seconds.astype("timedelta64[s]")


def build_hospitals(n):
    """Build hospitals dataframe"""
    names = [
        "Apollo Hospital",
        "Fortis Healthcare",
        "Max Super Speciality Hospital",
        "Medanta - The Medicity",
        "Lilavati Hospital",
        "Kokilaben Dhirubhai Ambani Hospital",
        "Jaslok Hospital",
        "Breach Candy Hospital",
    ]
    df = pd.DataFrame({
        "hospital_id": np.arange(1, n+1),
        "hospital_name": [names[i % len(names)] + f" #{i+1}" if i >= len(names) else names[i] for i in range(n)],
    })
    return df


def generate_patients(n, hospitals, start_year=2018, end_year=2024, seed=None):
    """Generate patients with proper naming"""
    rng = np.random.default_rng(seed)
    patient_ids = np.arange(1, n+1)
    hospital_ids = rng.integers(1, hospitals + 1, size=n)

    # Generate realistic Indian names
    first_names = ["Amit", "Priya", "Raj", "Sita", "Vijay", "Anjali", "Rahul", "Kavita", 
                   "Suresh", "Meera", "Anil", "Deepa", "Ravi", "Pooja", "Manoj"]
    last_names = ["Sharma", "Patel", "Singh", "Kumar", "Reddy", "Gupta", "Chopra", 
                  "Mehta", "Nair", "Iyer", "Khan", "Desai", "Joshi", "Rao"]
    
    patient_names = [
        f"{rng.choice(first_names)} {rng.choice(last_names)}" 
        for _ in range(n)
    ]

    # Generate DOB (ages between 0-100)
    ages = rng.integers(0, 100, size=n)
    current_year = datetime.now().year
    dob_years = current_year - ages
    dob_dates = []
    for year in dob_years:
        month = rng.integers(1, 13)
        day = rng.integers(1, 29)  # Safe day for all months
        dob_dates.append(f"{year:04d}-{month:02d}-{day:02d}")

    # Admission and discharge dates
    admission_dates = random_dates(n, start_year=start_year, end_year=end_year, seed=rng.integers(0, 2**31))
    los_seconds = rng.integers(1, 30*24*3600, size=n)  # 1-30 days stay
    discharge_dates = admission_dates + los_seconds.astype('timedelta64[s]')

    df = pd.DataFrame({
        "patient_id": patient_ids,
        "hospital_id": hospital_ids,
        "patient_name": patient_names,
        "dob": dob_dates,
        "admission_datetime": admission_dates.astype('datetime64[s]'),
        "discharge_datetime": discharge_dates.astype('datetime64[s]'),
    })
    return df


def generate_diagnoses(patients_df, diagnoses_per_patient=2, seed=None):
    """Generate exactly 2 diagnoses per patient as per requirements"""
    rng = np.random.default_rng(seed)
    rows = []
    diag_id = 1
    
    for pid in patients_df['patient_id']:
        # Each patient gets exactly diagnoses_per_patient diagnoses
        chosen_diagnoses = rng.choice(DIAGNOSIS_NAMES, size=diagnoses_per_patient, replace=False)
        for diag_name in chosen_diagnoses:
            rows.append((diag_id, pid, diag_name))
            diag_id += 1
            
    df = pd.DataFrame(rows, columns=['diagnosis_id', 'patient_id', 'diagnosis_name'])
    return df


def generate_treatments(patients_df, medicines_per_patient=5, seed=None):
    """Generate exactly 5 medicines per patient as per requirements"""
    rng = np.random.default_rng(seed)
    rows = []
    treat_id = 1
    
    for idx, row in patients_df.iterrows():
        pid = row['patient_id']
        admission = pd.Timestamp(row['admission_datetime'])
        discharge = pd.Timestamp(row['discharge_datetime'])
        los_days = (discharge - admission).days
        
        # Each patient gets exactly medicines_per_patient medicines
        chosen_medicines = rng.choice(MEDICINE_NAMES, size=medicines_per_patient, replace=False)
        
        for medicine in chosen_medicines:
            # Dose time is during hospital stay
            dose_offset_seconds = rng.integers(0, max(los_days * 24 * 3600, 3600))
            dose_time = admission + pd.Timedelta(seconds=int(dose_offset_seconds))
            
            # Duration in days (1 to length of stay)
            duration = rng.integers(1, max(los_days + 1, 2))
            
            rows.append((treat_id, pid, medicine, dose_time, duration))
            treat_id += 1
            
    df = pd.DataFrame(rows, columns=['treatment_id', 'patient_id', 'medicine_name', 'dose_time', 'duration'])
    return df


def generate_billing(patients_df, seed=None):
    """Generate billing records - one bill per patient"""
    rng = np.random.default_rng(seed)
    rows = []
    bill_id = 1
    
    for pid in patients_df['patient_id']:
        # Bill amount between 5,000 to 2,00,000 INR
        amount = float(np.round(rng.uniform(5000.0, 200000.0), 2))
        # Payment mode: cash or credit
        mode = rng.choice(PAYMENT_MODES)
        rows.append((bill_id, pid, amount, mode))
        bill_id += 1
        
    df = pd.DataFrame(rows, columns=['bill_id', 'patient_id', 'bill_amount', 'payment_mode'])
    return df


def write_csv(df, outdir, name):
    """Write dataframe to CSV"""
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{name}.csv")
    df.to_csv(path, index=False)
    print(f"✓ Wrote {name}.csv ({len(df):,} rows)")
    return path


def main():
    parser = argparse.ArgumentParser(
        description='NeuralBits Hospital Analytics Dataset Generator'
    )
    parser.add_argument('--rows', type=int, default=100000, 
                       help='Number of patients (minimum 100,000)')
    parser.add_argument('--hospitals', type=int, default=5,
                       help='Number of hospitals (minimum 5)')
    parser.add_argument('--outdir', type=str, default='../data_output')
    parser.add_argument('--start-year', type=int, default=2018)
    parser.add_argument('--end-year', type=int, default=2024)
    parser.add_argument('--seed', type=int, default=12345)
    args = parser.parse_args()

    # Validate requirements
    if args.rows < 100000:
        print("⚠ Warning: rows should be minimum 100,000 as per requirements")
    if args.hospitals < 5:
        print("⚠ Warning: hospitals should be minimum 5 as per requirements")

    print("=" * 60)
    print("NeuralBits Hospital Analytics Dataset Generator")
    print("=" * 60)
    print(f"Patients: {args.rows:,}")
    print(f"Hospitals: {args.hospitals}")
    print(f"Diagnoses per patient: 2")
    print(f"Medicines per patient: 5")
    print("=" * 60)

    hospitals_df = build_hospitals(args.hospitals)
    patients_df = generate_patients(args.rows, args.hospitals, 
                                    start_year=args.start_year, 
                                    end_year=args.end_year, seed=args.seed)
    diagnoses_df = generate_diagnoses(patients_df, diagnoses_per_patient=2, seed=args.seed)
    treatments_df = generate_treatments(patients_df, medicines_per_patient=5, seed=args.seed)
    billing_df = generate_billing(patients_df, seed=args.seed)

    outdir = os.path.abspath(args.outdir)
    print(f"\nWriting CSV files to: {outdir}")
    print("-" * 60)
    
    write_csv(hospitals_df, outdir, "hospitals")
    write_csv(patients_df, outdir, "patients")
    write_csv(diagnoses_df, outdir, "diagnoses")
    write_csv(treatments_df, outdir, "treatments")
    write_csv(billing_df, outdir, "billing")
    
    print("-" * 60)
    print("✓ Dataset generation complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
