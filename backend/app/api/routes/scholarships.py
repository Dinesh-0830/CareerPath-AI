"""Scholarships and Certifications Finder endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.career import CareerRole
from app.models.opportunities import Scholarship


router = APIRouter(prefix="/api/scholarships", tags=["Scholarships & Certifications"])


@router.get("")
def list_scholarships(
    category: Optional[str] = Query(default=None),
    branch: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Scholarship)
    if category:
        query = query.filter(Scholarship.category.ilike(f"%{category.strip()}%"))
    items = query.order_by(Scholarship.name.asc()).all()
    out = []
    for s in items:
        if branch and branch.upper() not in [b.upper() for b in (s.eligible_branches or [])]:
            continue
        out.append(
            {
                "id": str(s.id),
                "name": s.name,
                "provider": s.provider,
                "category": s.category,
                "eligible_branches": s.eligible_branches,
                "eligibility_summary": s.eligibility_summary,
                "benefit_amount": s.benefit_amount,
                "deadline": s.deadline,
                "official_url": s.official_url,
                "provenance": {
                    "source_name": s.source_name,
                    "last_verified_date": s.last_verified_date,
                    "data_status": s.data_status,
                },
            }
        )
    return out


@router.get("/certifications")
def list_certifications(
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Aggregate curated certifications across all B.Tech career roles."""
    roles = db.query(CareerRole).filter(CareerRole.is_active == True).all()  # noqa: E712
    certs = []
    seen = set()
    for r in roles:
        for cert in r.recommended_certifications or []:
            key = cert.lower()
            if search and search.lower() not in key and search.lower() not in r.title.lower():
                continue
            if key not in seen:
                seen.add(key)
                certs.append(
                    {
                        "certification_name": cert,
                        "recommended_for_role": r.title,
                        "career_slug": r.slug,
                    }
                )
    return certs
