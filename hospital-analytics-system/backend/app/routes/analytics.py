from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..db.session import get_session
from ..services import analytics

router = APIRouter()

@router.get('/patients/average-admissions')
def average_admissions(period: str = Query('monthly', enum=['monthly', 'weekly', 'yearly']), db: Session = Depends(get_session)):
    try:
        data = analytics.get_average_admissions(db, period)
        return {'period': period, 'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/hospital/occupancy')
def hospital_occupancy(hospital_id: int = None, start_date: str = None, end_date: str = None, span: str = 'daily', days: int = 30, db: Session = Depends(get_session)):
    try:
        data = analytics.hospital_occupancy(db, start_date=start_date, end_date=end_date, span=span, hospital_id=hospital_id, max_days=days)
        return {'span': span, 'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/patients/age-categories')
def age_categories(db: Session = Depends(get_session)):
    try:
        data = analytics.get_age_categories(db)
        return {'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/medicines/most-consumed')
def medicines_most_consumed(top: int = 10, db: Session = Depends(get_session)):
    try:
        data = analytics.most_consumed_medicine(db, top=top)
        return {'top': top, 'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/diagnosis/most-consumed-medicine')
def diagnosis_most_consumed(limit: int = 100, db: Session = Depends(get_session)):
    try:
        data = analytics.most_consumed_medicine_per_diagnosis(db, limit=limit)
        return {'limit': limit, 'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/patients/avg-hospital-days')
def avg_hospital_days(db: Session = Depends(get_session)):
    try:
        data = analytics.avg_hospital_days(db)
        return {'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/billing/income-summary')
def billing_income_summary(period: str = Query('monthly', enum=['monthly', 'yearly']), db: Session = Depends(get_session)):
    try:
        data = analytics.billing_income_summary(db, period=period)
        return {'period': period, 'data': data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
