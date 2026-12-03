"""Salary Intelligence endpoints with domestic/international filtering and provenance transparency."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.opportunities import SalaryRecord


router = APIRouter(prefix="/api/salaries", tags=["Salary Intelligence"])


@router.get("")
def list_salaries(
    branch: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    region_scope: Optional[str] = Query(default=None),
    experience_band: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(SalaryRecord)
    if branch:
        query = query.filter(SalaryRecord.branch_code == branch.upper())
    if role:
        query = query.filter(SalaryRecord.career_role.ilike(f"%{role.strip()}%"))
    if location:
        query = query.filter(SalaryRecord.location.ilike(f"%{location.strip()}%"))
    if region_scope:
        query = query.filter(SalaryRecord.region_scope == region_scope.lower())
    if experience_band:
        query = query.filter(SalaryRecord.experience_band.ilike(f"%{experience_band.strip()}%"))

    records = query.order_by(SalaryRecord.median_amount.desc()).all()
    return [
        {
            "id": str(r.id),
            "career_role": r.career_role,
            "branch_code": r.branch_code,
            "company_name": r.company_name,
            "experience_band": r.experience_band,
            "location": r.location,
            "region_scope": r.region_scope,
            "currency": r.currency,
            "salary_period": r.salary_period,
            "min_amount": r.min_amount,
            "median_amount": r.median_amount,
            "max_amount": r.max_amount,
            "is_estimate": r.is_estimate,
            "provenance": {
                "source_name": r.source_name,
                "source_url": r.source_url,
                "last_verified_date": r.last_verified_date,
                "data_status": r.data_status,
                "licensing_notes": r.licensing_notes,
            },
        }
        for r in records
    ]
