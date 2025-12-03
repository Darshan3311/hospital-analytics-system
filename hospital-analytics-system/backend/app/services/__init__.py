from .loader import load_csvs
from .analytics import get_average_admissions, hospital_occupancy, get_age_categories, most_consumed_medicine, most_consumed_medicine_per_diagnosis, avg_hospital_days, billing_income_summary

__all__ = [
    'load_csvs',
    'get_average_admissions', 'hospital_occupancy', 'get_age_categories', 'most_consumed_medicine', 'most_consumed_medicine_per_diagnosis', 'avg_hospital_days', 'billing_income_summary'
]
