"""Job and Internship Finder endpoints with personalized matching and application tracking."""

from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user, get_optional_user
from app.db.session import get_db
from app.models.opportunities import JobApplication, JobListing
from app.models.user import Branch, Skill, StudentSkill, User


router = APIRouter(prefix="/api/jobs", tags=["Jobs & Internships"])


class JobApplicationRequest(BaseModel):
    job_id: uuid.UUID
    status: str = Field(..., pattern="^(saved|applied|shortlisted|rejected|offer)$")
    notes: Optional[str] = None


@router.get("")
def list_jobs(
    listing_type: Optional[str] = Query(default=None),
    branch: Optional[str] = Query(default=None),
    work_mode: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    jobs = (
        db.query(JobListing)
        .filter(JobListing.is_active == True)  # noqa: E712
        .order_by(JobListing.application_deadline.asc())
        .all()
    )

    student_branch_code = None
    student_skill_names = set()
    app_map = {}

    if current_user:
        profile = _ensure_student_profile(db, current_user)
        if profile.branch_id:
            br = db.query(Branch).filter(Branch.id == profile.branch_id).first()
            student_branch_code = br.code if br else None
        student_skill_names = {
            sk.name.lower()
            for _, sk in db.query(StudentSkill, Skill)
            .join(Skill, StudentSkill.skill_id == Skill.id)
            .filter(StudentSkill.student_id == profile.id)
            .all()
        }
        apps = db.query(JobApplication).filter(JobApplication.student_id == profile.id).all()
        app_map = {a.job_id: a for a in apps}

    results = []
    for j in jobs:
        if listing_type and j.listing_type != listing_type.lower():
            continue
        if branch and branch.upper() not in [b.upper() for b in (j.eligible_branches or [])]:
            continue
        if work_mode and work_mode.lower() not in j.work_mode.lower():
            continue
        if location and location.lower() not in j.location.lower():
            continue
        if search:
            term = search.lower().strip()
            haystack = f"{j.title} {j.company_name} {j.description} {' '.join(j.required_skills or [])}".lower()
            if term not in haystack:
                continue

        req_skills = j.required_skills or []
        overlap = sum(1 for sk in req_skills if sk.lower() in student_skill_names)
        branch_bonus = 35 if (student_branch_code and student_branch_code in (j.eligible_branches or [])) else 10
        fit_score = min(98, branch_bonus + int((overlap / max(len(req_skills), 1)) * 60))

        app_rec = app_map.get(j.id)
        results.append(
            {
                "id": str(j.id),
                "title": j.title,
                "company_name": j.company_name,
                "listing_type": j.listing_type,
                "location": j.location,
                "work_mode": j.work_mode,
                "experience_level": j.experience_level,
                "eligible_branches": j.eligible_branches,
                "required_skills": j.required_skills,
                "eligibility": j.eligibility,
                "compensation_display": j.compensation_display,
                "application_deadline": j.application_deadline,
                "apply_url": j.apply_url,
                "description": j.description,
                "fit_score": fit_score if current_user else None,
                "application_status": app_rec.status if app_rec else None,
                "application_notes": app_rec.notes if app_rec else None,
                "provenance": {
                    "source_name": j.source_name,
                    "data_status": j.data_status,
                    "last_verified_date": j.last_verified_date,
                },
            }
        )

    if current_user:
        results.sort(key=lambda x: x["fit_score"] or 0, reverse=True)
    return results


@router.post("/applications")
def upsert_job_application(
    payload: JobApplicationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    job = db.query(JobListing).filter(JobListing.id == payload.job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job listing not found.")

    app_rec = (
        db.query(JobApplication)
        .filter(JobApplication.student_id == profile.id, JobApplication.job_id == payload.job_id)
        .first()
    )
    if not app_rec:
        app_rec = JobApplication(student_id=profile.id, job_id=payload.job_id, status=payload.status)
        db.add(app_rec)

    app_rec.status = payload.status
    app_rec.notes = payload.notes
    db.commit()
    return {"job_id": str(app_rec.job_id), "status": app_rec.status, "notes": app_rec.notes}
