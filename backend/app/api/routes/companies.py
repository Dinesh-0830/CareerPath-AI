"""Company Explorer endpoints with branch, role, industry, location, and experience filters."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.opportunities import Company


router = APIRouter(prefix="/api/companies", tags=["Companies"])


def _serialize_company(c: Company) -> dict:
    return {
        "id": str(c.id),
        "name": c.name,
        "slug": c.slug,
        "industry": c.industry,
        "overview": c.overview,
        "website_url": c.website_url,
        "careers_url": c.careers_url,
        "locations": c.locations,
        "suitable_branches": c.suitable_branches,
        "hiring_roles": c.hiring_roles,
        "required_skills": c.required_skills,
        "eligibility_criteria": c.eligibility_criteria,
        "experience_requirements": c.experience_requirements,
        "internship_opportunities": c.internship_opportunities,
        "hiring_process": c.hiring_process,
        "interview_prep_resources": c.interview_prep_resources,
        "provenance": {
            "source_name": c.source_name,
            "source_url": c.source_url,
            "last_verified_date": c.last_verified_date,
            "data_status": c.data_status,
            "licensing_notes": c.licensing_notes,
        },
    }


@router.get("")
def list_companies(
    branch: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    industry: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    experience: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    companies = db.query(Company).order_by(Company.name.asc()).all()
    filtered = []
    for c in companies:
        if branch and branch.upper() not in [b.upper() for b in (c.suitable_branches or [])]:
            continue
        if role and not any(role.lower() in r.lower() for r in (c.hiring_roles or [])):
            continue
        if industry and industry.lower() not in c.industry.lower():
            continue
        if location and not any(location.lower() in loc.lower() for loc in (c.locations or [])):
            continue
        if experience and experience.lower() not in c.experience_requirements.lower():
            continue
        if search:
            term = search.lower().strip()
            haystack = f"{c.name} {c.industry} {c.overview} {' '.join(c.hiring_roles or [])}".lower()
            if term not in haystack:
                continue
        filtered.append(_serialize_company(c))
    return filtered


@router.get("/{slug}")
def get_company(slug: str, db: Session = Depends(get_db)):
    c = db.query(Company).filter(Company.slug == slug).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found.")
    return _serialize_company(c)
