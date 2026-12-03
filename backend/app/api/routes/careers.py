"""Career Explorer, Categories, Career Details, and Career Change Simulator endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.career import (
    BranchCareer,
    CareerCategory,
    CareerRole,
    CareerSkill,
)
from app.models.user import Branch, Skill


router = APIRouter(prefix="/api/careers", tags=["Careers"])


def _serialize_career(db: Session, role: CareerRole) -> dict:
    category = (
        db.query(CareerCategory).filter(CareerCategory.id == role.category_id).first()
        if role.category_id
        else None
    )
    branch_links = (
        db.query(BranchCareer, Branch)
        .join(Branch, BranchCareer.branch_id == Branch.id)
        .filter(BranchCareer.career_id == role.id)
        .order_by(BranchCareer.relevance_score.desc())
        .all()
    )
    skill_links = (
        db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .filter(CareerSkill.career_id == role.id)
        .order_by(CareerSkill.importance_weight.desc())
        .all()
    )
    return {
        "id": str(role.id),
        "title": role.title,
        "slug": role.slug,
        "category": category.name if category else "General Engineering",
        "category_slug": category.slug if category else "general",
        "summary": role.summary,
        "responsibilities": role.responsibilities,
        "soft_skills": role.soft_skills,
        "programming_languages": role.programming_languages,
        "tools_technologies": role.tools_technologies,
        "educational_qualifications": role.educational_qualifications,
        "recommended_certifications": role.recommended_certifications,
        "experience_level": role.experience_level,
        "salary_min_lpa": role.salary_min_lpa,
        "salary_max_lpa": role.salary_max_lpa,
        "salary_location_context": role.salary_location_context,
        "growth_outlook": role.growth_outlook,
        "domain_tags": role.domain_tags,
        "branches": [
            {
                "code": b.code,
                "name": b.short_name,
                "relevance_score": bc.relevance_score,
                "is_primary": bc.is_primary,
            }
            for bc, b in branch_links
        ],
        "required_skills": [
            {
                "skill_id": str(s.id),
                "name": s.name,
                "category": s.category,
                "required_level": cs.required_level,
                "importance_weight": cs.importance_weight,
                "is_mandatory": cs.is_mandatory,
            }
            for cs, s in skill_links
        ],
        "provenance": {
            "source_name": role.source_name,
            "source_url": role.source_url,
            "collection_date": role.collection_date,
            "last_verified_date": role.last_verified_date,
            "data_status": role.data_status,
            "licensing_notes": role.licensing_notes,
        },
    }


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(CareerCategory).order_by(CareerCategory.name.asc()).all()
    return [
        {
            "id": str(c.id),
            "name": c.name,
            "slug": c.slug,
            "description": c.description,
            "icon": c.icon,
        }
        for c in cats
    ]


@router.get("/simulate-change")
def simulate_career_change(
    from_slug: str = Query(...),
    to_slug: str = Query(...),
    db: Session = Depends(get_db),
):
    """Compare two career paths: shared skills, new skills needed, and salary/outlook delta."""
    source = db.query(CareerRole).filter(CareerRole.slug == from_slug).first()
    target = db.query(CareerRole).filter(CareerRole.slug == to_slug).first()
    if not source or not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career role not found.")

    src_data = _serialize_career(db, source)
    tgt_data = _serialize_career(db, target)

    src_skills = {s["name"]: s for s in src_data["required_skills"]}
    tgt_skills = {s["name"]: s for s in tgt_data["required_skills"]}

    transferable = [name for name in tgt_skills if name in src_skills]
    new_skills_needed = [tgt_skills[name] for name in tgt_skills if name not in src_skills]
    overlap_pct = round((len(transferable) / max(len(tgt_skills), 1)) * 100, 1)

    return {
        "from_career": src_data["title"],
        "to_career": tgt_data["title"],
        "skill_overlap_pct": overlap_pct,
        "transferable_skills": transferable,
        "new_skills_needed": new_skills_needed,
        "estimated_transition_weeks": max(4, len(new_skills_needed) * 3),
        "salary_delta_max_lpa": round(tgt_data["salary_max_lpa"] - src_data["salary_max_lpa"], 1),
        "source_summary": src_data,
        "target_summary": tgt_data,
    }


@router.get("")
def list_careers(
    branch: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(CareerRole).filter(CareerRole.is_active == True)  # noqa: E712

    if branch:
        b = db.query(Branch).filter(Branch.code == branch.upper()).first()
        if b:
            career_ids = [
                bc.career_id
                for bc in db.query(BranchCareer).filter(BranchCareer.branch_id == b.id).all()
            ]
            query = query.filter(CareerRole.id.in_(career_ids))

    if category:
        cat = db.query(CareerCategory).filter(CareerCategory.slug == category).first()
        if cat:
            query = query.filter(CareerRole.category_id == cat.id)

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(CareerRole.title.ilike(term) | CareerRole.summary.ilike(term))

    total = query.count()
    roles = (
        query.order_by(CareerRole.title.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [_serialize_career(db, r) for r in roles],
    }


@router.get("/{slug}")
def get_career_detail(slug: str, db: Session = Depends(get_db)):
    role = db.query(CareerRole).filter(CareerRole.slug == slug).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career role not found.")
    return _serialize_career(db, role)
