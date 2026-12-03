"""Skills catalog API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import Skill


router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("")
def list_skills(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Skill)
    if category:
        query = query.filter(Skill.category == category)
    if search:
        query = query.filter(Skill.name.ilike(f"%{search.strip()}%"))
    skills = query.order_by(Skill.category.asc(), Skill.name.asc()).all()
    return [
        {
            "id": str(s.id),
            "name": s.name,
            "slug": s.slug,
            "category": s.category,
            "description": s.description,
            "is_programming_language": s.is_programming_language,
        }
        for s in skills
    ]
