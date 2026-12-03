"""Mentor Directory and Mentor Profile Management endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.community import Mentor
from app.models.user import User


router = APIRouter(prefix="/api/mentors", tags=["Mentors"])


class MentorProfileUpdate(BaseModel):
    headline: str = Field(..., min_length=3, max_length=200)
    company: str = Field(..., min_length=2, max_length=150)
    years_experience: int = Field(default=3, ge=0, le=50)
    branches: List[str] = Field(default_factory=list)
    expertise_areas: List[str] = Field(default_factory=list)
    bio: str = Field(..., min_length=10, max_length=2000)
    availability: str = Field(default="Weekends (IST)", max_length=120)
    is_available: bool = True


@router.get("")
def list_mentors(
    branch: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    mentors = db.query(Mentor).order_by(Mentor.years_experience.desc()).all()
    out = []
    for m in mentors:
        if branch and branch.upper() not in [b.upper() for b in (m.branches or [])]:
            continue
        if search:
            hay = f"{m.full_name} {m.headline} {m.company} {' '.join(m.expertise_areas or [])}".lower()
            if search.lower() not in hay:
                continue
        out.append(
            {
                "id": str(m.id),
                "full_name": m.full_name,
                "headline": m.headline,
                "company": m.company,
                "years_experience": m.years_experience,
                "branches": m.branches,
                "expertise_areas": m.expertise_areas,
                "bio": m.bio,
                "availability": m.availability,
                "is_available": m.is_available,
                "is_sample": m.is_sample,
            }
        )
    return out


@router.put("/me")
def update_my_mentor_profile(
    payload: MentorProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in {"mentor", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only mentor or admin accounts can manage mentor profiles.",
        )

    mentor = db.query(Mentor).filter(Mentor.user_id == current_user.id).first()
    if not mentor:
        mentor = Mentor(user_id=current_user.id, full_name=current_user.full_name, is_sample=False)
        db.add(mentor)

    mentor.headline = payload.headline
    mentor.company = payload.company
    mentor.years_experience = payload.years_experience
    mentor.branches = payload.branches
    mentor.expertise_areas = payload.expertise_areas
    mentor.bio = payload.bio
    mentor.availability = payload.availability
    mentor.is_available = payload.is_available
    db.commit()
    db.refresh(mentor)
    return {"id": str(mentor.id), "full_name": mentor.full_name, "headline": mentor.headline}
