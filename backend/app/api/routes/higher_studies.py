"""Higher Studies & Government Jobs Exam Explorer endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.opportunities import Exam


router = APIRouter(prefix="/api/higher-studies", tags=["Higher Studies & Govt Jobs"])


@router.get("")
def list_exams(
    category: Optional[str] = Query(default=None, description="higher_studies | government_jobs"),
    sub_category: Optional[str] = Query(default=None),
    branch: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Exam)
    if category:
        query = query.filter(Exam.category == category)
    if sub_category:
        query = query.filter(Exam.sub_category.ilike(f"%{sub_category.strip()}%"))

    exams = query.order_by(Exam.category.asc(), Exam.name.asc()).all()
    out = []
    for e in exams:
        if branch and branch.upper() not in [b.upper() for b in (e.eligible_branches or [])]:
            continue
        out.append(
            {
                "id": str(e.id),
                "name": e.name,
                "category": e.category,
                "sub_category": e.sub_category,
                "conducting_body": e.conducting_body,
                "eligible_branches": e.eligible_branches,
                "eligibility": e.eligibility,
                "exam_pattern": e.exam_pattern,
                "application_timeline": e.application_timeline,
                "preparation_resources": e.preparation_resources,
                "official_url": e.official_url,
                "provenance": {
                    "source_name": e.source_name,
                    "last_verified_date": e.last_verified_date,
                    "data_status": e.data_status,
                    "licensing_notes": e.licensing_notes,
                },
            }
        )
    return out
