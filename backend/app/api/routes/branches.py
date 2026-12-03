"""Branch directory and college listing endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import Branch, College


router = APIRouter(prefix="/api/branches", tags=["Branches"])


@router.get("")
def list_branches(include_inactive: bool = False, db: Session = Depends(get_db)):
    query = db.query(Branch)
    if not include_inactive:
        query = query.filter(Branch.is_active == True)  # noqa: E712
    branches = query.order_by(Branch.code.asc()).all()
    return [
        {
            "id": str(b.id),
            "code": b.code,
            "name": b.name,
            "short_name": b.short_name,
            "description": b.description,
            "core_focus": b.core_focus,
            "is_active": b.is_active,
        }
        for b in branches
    ]


@router.get("/colleges")
def list_colleges(db: Session = Depends(get_db)):
    colleges = db.query(College).order_by(College.name.asc()).all()
    return [
        {
            "id": str(c.id),
            "name": c.name,
            "city": c.city,
            "state": c.state,
            "tier": c.tier,
            "website": c.website,
        }
        for c in colleges
    ]


@router.get("/{code}")
def get_branch(code: str, db: Session = Depends(get_db)):
    branch = db.query(Branch).filter(Branch.code == code.upper()).first()
    if not branch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found.")
    return {
        "id": str(branch.id),
        "code": branch.code,
        "name": branch.name,
        "short_name": branch.short_name,
        "description": branch.description,
        "core_focus": branch.core_focus,
        "is_active": branch.is_active,
    }
