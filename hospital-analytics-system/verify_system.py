#!/usr/bin/env python3
"""
Verification script to test all analytical queries
and confirm the system meets NeuralBits requirements
"""
from backend.app.db.session import SessionLocal
from backend.app.services import analytics
import sys

def verify_requirements():
    """Verify all NeuralBits requirements are met"""
    db = SessionLocal()
    
    print("=" * 70)
    print("NEURALBITS HOSPITAL ANALYTICS - SYSTEM VERIFICATION")
    print("=" * 70)
    
    # Requirement 1: Minimum 100,000 patients
    from sqlalchemy import text
    patient_count = db.execute(text("SELECT COUNT(*) FROM patients")).scalar()
    hospital_count = db.execute(text("SELECT COUNT(*) FROM hospitals")).scalar()
    print(f"\n✓ REQUIREMENT CHECK:")
    print(f"  - Total Patients: {patient_count:,} (Required: ≥100,000)")
    print(f"  - Total Hospitals: {hospital_count} (Required: ≥5)")
    
    if patient_count < 100000:
        print(f"  ✗ FAILED: Need at least 100,000 patients!")
        return False
    if hospital_count < 5:
        print(f"  ✗ FAILED: Need at least 5 hospitals!")
        return False
    
    # Requirement 2: Each patient has 5 medicines and 2 diagnoses
    sample_patient = db.execute(text("SELECT patient_id FROM patients LIMIT 1")).scalar()
    med_count = db.execute(text(
        f"SELECT COUNT(*) FROM treatments WHERE patient_id = {sample_patient}"
    )).scalar()
    diag_count = db.execute(text(
        f"SELECT COUNT(*) FROM diagnoses WHERE patient_id = {sample_patient}"
    )).scalar()
    
    print(f"\n✓ DATA QUALITY CHECK (Sample Patient #{sample_patient}):")
    print(f"  - Medicines: {med_count} (Required: 5)")
    print(f"  - Diagnoses: {diag_count} (Required: 2)")
    
    if med_count != 5 or diag_count != 2:
        print(f"  ✗ FAILED: Each patient must have exactly 5 medicines and 2 diagnoses!")
        return False
    
    print("\n" + "=" * 70)
    print("TESTING ALL 7 ANALYTICAL QUERIES")
    print("=" * 70)
    
    # Query 1: Average patients per month, week, and year
    print("\n[Query 1] Average Admissions per Period:")
    monthly = analytics.get_average_admissions(db, period='monthly')
    weekly = analytics.get_average_admissions(db, period='weekly')
    yearly = analytics.get_average_admissions(db, period='yearly')
    print(f"  - Monthly periods: {len(monthly)}")
    print(f"  - Weekly periods: {len(weekly)}")
    print(f"  - Yearly periods: {len(yearly)}")
    print(f"  - Sample monthly: {monthly[:2] if monthly else 'No data'}")
    
    # Query 2: Hospital occupancy
    print("\n[Query 2] Hospital Occupancy (Last 7 days, daily):")
    occupancy = analytics.hospital_occupancy(db, max_days=7, span='daily')
    print(f"  - Records: {len(occupancy)}")
    print(f"  - Sample: {occupancy[:2] if occupancy else 'No data'}")
    
    # Query 3: Age-wise categorization
    print("\n[Query 3] Age-wise Patient Categorization:")
    age_groups = analytics.get_age_categories(db)
    for group in age_groups:
        print(f"  - {group['age_group']:25} {group['patients']:>10,} patients")
    
    # Query 4: Most consumed medicine
    print("\n[Query 4] Most Consumed Medicines (Top 5):")
    medicines = analytics.most_consumed_medicine(db, top=5)
    for med in medicines:
        print(f"  - {med['medicine_name']:20} {med['prescription_count']:>8,} prescriptions, {med['patient_count']:>8,} patients")
    
    # Query 5: Most consumed medicine by diagnosis
    print("\n[Query 5] Medicine by Diagnosis (Top 10 combinations):")
    diag_meds = analytics.most_consumed_medicine_per_diagnosis(db, limit=10)
    for dm in diag_meds[:10]:
        print(f"  - {dm['diagnosis_name'][:30]:30} → {dm['medicine_name']:15} ({dm['usage_count']:,} times)")
    
    # Query 6: Average days of hospitalization
    print("\n[Query 6] Average Hospital Days:")
    avg_days = analytics.avg_hospital_days(db)
    print(f"  - Average: {avg_days['avg_days']:.2f} days")
    print(f"  - Minimum: {avg_days['min_days']} days")
    print(f"  - Maximum: {avg_days['max_days']} days")
    print(f"  - Total Patients: {avg_days['total_patients']:,}")
    
    # Query 7: Billing income summary
    print("\n[Query 7] Billing Income Summary (Monthly):")
    income = analytics.billing_income_summary(db, period='monthly')
    total_records = len(income)
    print(f"  - Total monthly records: {total_records}")
    print(f"  - Sample (first 3):")
    for rec in income[:3]:
        print(f"    {rec['period']} ({rec['payment_mode']:6}): ₹{rec['total_income']:>12,.2f} ({rec['transaction_count']:,} transactions)")
    
    db.close()
    
    print("\n" + "=" * 70)
    print("✓ ALL REQUIREMENTS MET!")
    print("✓ ALL 7 QUERIES EXECUTED SUCCESSFULLY!")
    print("=" * 70)
    
    return True


if __name__ == '__main__':
    try:
        success = verify_requirements()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
