from sqlalchemy import text
from datetime import datetime, timedelta


# Query 1: Average patients per month, week, and year
def get_average_admissions(db, period='monthly'):
    """
    Calculate average number of patients admitted per month/week/year.
    Efficient query using date grouping functions.
    """
    if period == 'monthly':
        sql = text("""
            SELECT DATE_FORMAT(admission_datetime, '%Y-%m') as period, 
                   COUNT(*) as admissions 
            FROM patients 
            GROUP BY period 
            ORDER BY period
        """)
    elif period == 'weekly':
        sql = text("""
            SELECT CONCAT(YEAR(admission_datetime), '-W', LPAD(WEEK(admission_datetime,1),2,'0')) as period, 
                   COUNT(*) as admissions 
            FROM patients 
            GROUP BY period 
            ORDER BY period
        """)
    elif period == 'yearly':
        sql = text("""
            SELECT YEAR(admission_datetime) as period, 
                   COUNT(*) as admissions 
            FROM patients 
            GROUP BY period 
            ORDER BY period
        """)
    else:
        raise ValueError('Unknown period')
    res = db.execute(sql).fetchall()
    return [dict(row._mapping) for row in res]


# Query 2: Hospital occupancy on daily, weekly, monthly, yearly basis
def hospital_occupancy(db, start_date=None, end_date=None, span='daily', hospital_id=None, max_days=30):
    """
    Calculate hospital occupancy (admission/discharge rates).
    Shows number of patients present in hospital for each time period.
    Optimized for large datasets using indexed date range queries.
    """
    if start_date is None:
        end_dt = datetime.utcnow().date()
        start_dt = end_dt - timedelta(days=max_days-1)
    else:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_dt = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else start_dt + timedelta(days=max_days-1)
    
    curr = start_dt
    results = []
    while curr <= end_dt:
        if hospital_id:
            sql = text("""
                SELECT COUNT(*) AS occupied 
                FROM patients 
                WHERE hospital_id=:hid 
                  AND admission_datetime <= :date 
                  AND discharge_datetime >= :date
            """)
            cnt = db.execute(sql, {'hid': hospital_id, 'date': curr.strftime('%Y-%m-%d')}).scalar()
        else:
            sql = text("""
                SELECT COUNT(*) AS occupied 
                FROM patients 
                WHERE admission_datetime <= :date 
                  AND discharge_datetime >= :date
            """)
            cnt = db.execute(sql, {'date': curr.strftime('%Y-%m-%d')}).scalar()
        results.append({'date': curr.strftime('%Y-%m-%d'), 'occupied': int(cnt or 0)})
        curr = curr + timedelta(days=1)
    
    # Aggregate by requested span
    if span == 'daily':
        return results
    elif span == 'weekly':
        from collections import defaultdict
        weekly = defaultdict(list)
        for r in results:
            dt = datetime.strptime(r['date'], '%Y-%m-%d')
            wk = dt.isocalendar()[0:2]
            key = f"{wk[0]}-W{wk[1]:02d}"
            weekly[key].append(r['occupied'])
        return [{'week': k, 'avg_occupied': sum(v)/len(v)} for k, v in sorted(weekly.items())]
    elif span == 'monthly':
        from collections import defaultdict
        monthly = defaultdict(list)
        for r in results:
            dt = datetime.strptime(r['date'], '%Y-%m-%d')
            key = f"{dt.year}-{dt.month:02d}"
            monthly[key].append(r['occupied'])
        return [{'month': k, 'avg_occupied': sum(v)/len(v)} for k, v in sorted(monthly.items())]
    elif span == 'yearly':
        from collections import defaultdict
        yearly = defaultdict(list)
        for r in results:
            dt = datetime.strptime(r['date'], '%Y-%m-%d')
            key = f"{dt.year}"
            yearly[key].append(r['occupied'])
        return [{'year': k, 'avg_occupied': sum(v)/len(v)} for k, v in sorted(yearly.items())]
    else:
        return results


# Query 3: Age-wise categorization of patients
def get_age_categories(db):
    """
    Group and count patients based on age categories.
    Uses CASE statement for efficient categorization.
    """
    sql = text("""
        SELECT 
            CASE 
                WHEN TIMESTAMPDIFF(YEAR, dob, CURDATE()) < 18 THEN 'Child (0-17)'
                WHEN TIMESTAMPDIFF(YEAR, dob, CURDATE()) BETWEEN 18 AND 35 THEN 'Adult (18-35)'
                WHEN TIMESTAMPDIFF(YEAR, dob, CURDATE()) BETWEEN 36 AND 60 THEN 'Middle Age (36-60)'
                ELSE 'Senior (60+)'
            END as age_group, 
            COUNT(*) as patients 
        FROM patients 
        GROUP BY age_group
        ORDER BY 
            CASE age_group
                WHEN 'Child (0-17)' THEN 1
                WHEN 'Adult (18-35)' THEN 2
                WHEN 'Middle Age (36-60)' THEN 3
                WHEN 'Senior (60+)' THEN 4
            END
    """)
    res = db.execute(sql).fetchall()
    return [dict(row._mapping) for row in res]


# Query 4: Most consumed medicine
def most_consumed_medicine(db, top=10):
    """
    Find which medicine is consumed the most by all patients.
    Counts total number of prescriptions for each medicine.
    Uses GROUP BY with ORDER BY for efficiency.
    """
    sql = text("""
        SELECT medicine_name, 
               COUNT(*) AS prescription_count,
               COUNT(DISTINCT patient_id) AS patient_count
        FROM treatments 
        GROUP BY medicine_name 
        ORDER BY prescription_count DESC 
        LIMIT :top
    """)
    res = db.execute(sql, {'top': top}).fetchall()
    return [dict(row._mapping) for row in res]


# Query 5: Most consumed medicine by diagnosis
def most_consumed_medicine_per_diagnosis(db, limit=100):
    """
    Find the most consumed medicine for each diagnosis type.
    Uses JOIN to correlate diagnosis with treatments.
    Efficient with proper indexes on patient_id.
    """
    sql = text("""
        SELECT d.diagnosis_name, 
               t.medicine_name, 
               COUNT(*) as usage_count
        FROM diagnoses d
        INNER JOIN treatments t ON d.patient_id = t.patient_id
        GROUP BY d.diagnosis_name, t.medicine_name
        ORDER BY d.diagnosis_name, usage_count DESC
        LIMIT :limit
    """)
    res = db.execute(sql, {'limit': limit}).fetchall()
    return [dict(row._mapping) for row in res]


# Query 6: Average days of hospitalization
def avg_hospital_days(db):
    """
    Calculate average number of days a patient is hospitalized.
    Uses TIMESTAMPDIFF for accurate day calculation.
    """
    sql = text("""
        SELECT 
            AVG(TIMESTAMPDIFF(DAY, admission_datetime, discharge_datetime)) AS avg_days,
            MIN(TIMESTAMPDIFF(DAY, admission_datetime, discharge_datetime)) AS min_days,
            MAX(TIMESTAMPDIFF(DAY, admission_datetime, discharge_datetime)) AS max_days,
            COUNT(*) AS total_patients
        FROM patients
    """)
    res = db.execute(sql).fetchone()
    return dict(res._mapping)


# Query 7: Monthly and yearly income with cash/credit split
def billing_income_summary(db, period='monthly'):
    """
    Display total income (monthly/yearly) with breakdown by payment mode.
    Efficient aggregation with proper grouping and rollup.
    """
    if period == 'monthly':
        sql = text("""
            SELECT 
                YEAR(p.discharge_datetime) AS year, 
                MONTH(p.discharge_datetime) AS month,
                DATE_FORMAT(p.discharge_datetime, '%Y-%m') AS period,
                b.payment_mode, 
                SUM(b.bill_amount) AS total_income, 
                COUNT(*) AS transaction_count,
                AVG(b.bill_amount) AS avg_bill
            FROM billing b
            INNER JOIN patients p ON b.patient_id = p.patient_id
            GROUP BY year, month, period, b.payment_mode
            ORDER BY year, month, b.payment_mode
        """)
    else:  # yearly
        sql = text("""
            SELECT 
                YEAR(p.discharge_datetime) AS year,
                b.payment_mode, 
                SUM(b.bill_amount) AS total_income, 
                COUNT(*) AS transaction_count,
                AVG(b.bill_amount) AS avg_bill
            FROM billing b
            INNER JOIN patients p ON b.patient_id = p.patient_id
            GROUP BY year, b.payment_mode
            ORDER BY year, b.payment_mode
        """)
    res = db.execute(sql).fetchall()
    return [dict(row._mapping) for row in res]
