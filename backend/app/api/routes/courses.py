"""Courses catalog, filtering, and student learning progress tracking endpoints."""

from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user, get_optional_user
from app.db.session import get_db
from app.models.learning import Course, CourseSkill, StudentLearningProgress
from app.models.user import Skill, User


router = APIRouter(prefix="/api/courses", tags=["Courses"])


class CourseProgressUpdate(BaseModel):
    course_id: uuid.UUID
    status: str = Field(..., pattern="^(not_started|in_progress|completed)$")
    progress_percent: int = Field(..., ge=0, le=100)
    hours_logged: float = Field(default=0.0, ge=0.0, le=500.0)
    notes: Optional[str] = None


@router.get("")
def list_courses(
    search: Optional[str] = Query(default=None),
    provider: Optional[str] = Query(default=None),
    level: Optional[str] = Query(default=None),
    is_free: Optional[bool] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    query = db.query(Course)
    if provider:
        query = query.filter(Course.provider == provider)
    if level:
        query = query.filter(Course.level == level.lower())
    if is_free is not None:
        query = query.filter(Course.is_free == is_free)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(Course.title.ilike(term) | Course.description.ilike(term) | Course.category.ilike(term))

    courses = query.order_by(Course.rating.desc(), Course.title.asc()).all()

    progress_map = {}
    if current_user:
        profile = _ensure_student_profile(db, current_user)
        progs = (
            db.query(StudentLearningProgress)
            .filter(StudentLearningProgress.student_id == profile.id)
            .all()
        )
        progress_map = {p.course_id: p for p in progs}

    skill_links = (
        db.query(CourseSkill, Skill)
        .join(Skill, CourseSkill.skill_id == Skill.id)
        .all()
    )
    course_skills: dict = {}
    for cs, sk in skill_links:
        course_skills.setdefault(cs.course_id, []).append(sk.name)

    return [
        {
            "id": str(c.id),
            "title": c.title,
            "slug": c.slug,
            "provider": c.provider,
            "instructor_or_org": c.instructor_or_org,
            "description": c.description,
            "level": c.level,
            "is_free": c.is_free,
            "duration_hours": c.duration_hours,
            "topics": c.topics,
            "url": c.url,
            "certificate_available": c.certificate_available,
            "rating": c.rating,
            "category": c.category,
            "skills": course_skills.get(c.id, []),
            "progress": {
                "status": progress_map[c.id].status,
                "progress_percent": progress_map[c.id].progress_percent,
                "hours_logged": progress_map[c.id].hours_logged,
            }
            if c.id in progress_map
            else None,
            "provenance": {
                "source_name": c.source_name,
                "last_verified_date": c.last_verified_date,
                "data_status": c.data_status,
            },
        }
        for c in courses
    ]


@router.post("/progress")
def upsert_course_progress(
    payload: CourseProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    course = db.query(Course).filter(Course.id == payload.course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")

    prog = (
        db.query(StudentLearningProgress)
        .filter(
            StudentLearningProgress.student_id == profile.id,
            StudentLearningProgress.course_id == payload.course_id,
        )
        .first()
    )
    if not prog:
        prog = StudentLearningProgress(
            student_id=profile.id,
            course_id=payload.course_id,
        )
        db.add(prog)

    prog.status = payload.status
    prog.progress_percent = 100 if payload.status == "completed" else payload.progress_percent
    prog.hours_logged = payload.hours_logged
    prog.notes = payload.notes
    if payload.status in {"in_progress", "completed"}:
        profile.learning_streak_days = max(profile.learning_streak_days, 1) + (1 if payload.status == "completed" else 0)
    db.commit()
    return {
        "course_id": str(prog.course_id),
        "status": prog.status,
        "progress_percent": prog.progress_percent,
        "hours_logged": prog.hours_logged,
    }
