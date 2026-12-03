"""Student profile management, skills, interests, avatar upload, and branch comparison."""

from pathlib import Path
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import BranchCareer, CareerRole
from app.models.user import (
    Branch,
    Skill,
    StudentInterest,
    StudentProfile,
    StudentSkill,
    User,
)


router = APIRouter(prefix="/api/students", tags=["Students"])
settings = get_settings()

ALLOWED_AVATAR_MIME = {"image/png", "image/jpeg", "image/webp"}


class SkillEntry(BaseModel):
    skill_id: uuid.UUID
    proficiency_level: str = Field(default="beginner", pattern="^(beginner|intermediate|advanced)$")
    proficiency_score: Optional[int] = Field(default=None, ge=1, le=100)


class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|te)$")
    branch_code: Optional[str] = None
    phone: Optional[str] = Field(default=None, max_length=30)
    college_name: Optional[str] = Field(default=None, max_length=255)
    degree: Optional[str] = Field(default="B.Tech", max_length=50)
    current_year: Optional[int] = Field(default=None, ge=1, le=4)
    graduation_year: Optional[int] = Field(default=None, ge=2024, le=2035)
    cgpa_or_percentage: Optional[float] = Field(default=None, ge=0, le=100)
    programming_languages: Optional[List[str]] = None
    preferred_job_roles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    career_goals: Optional[str] = None
    certifications: Optional[List[str]] = None
    projects_summary: Optional[List[str]] = None
    internship_experience: Optional[List[str]] = None
    achievements: Optional[List[str]] = None
    weekly_learning_hours: Optional[int] = Field(default=None, ge=1, le=80)
    interests: Optional[List[str]] = None
    skills: Optional[List[SkillEntry]] = None


def _compute_completion(profile: StudentProfile, skill_count: int, interest_count: int) -> int:
    checks = [
        bool(profile.branch_id),
        bool(profile.college_name),
        bool(profile.cgpa_or_percentage is not None),
        bool(profile.programming_languages),
        bool(profile.preferred_job_roles),
        bool(profile.preferred_locations),
        bool(profile.career_goals and len(profile.career_goals.strip()) > 10),
        skill_count >= 3,
        interest_count >= 2,
        bool(profile.projects_summary or profile.certifications),
    ]
    return int(round((sum(checks) / len(checks)) * 100))


def _ensure_student_profile(db: Session, user: User) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not profile:
        default_branch = db.query(Branch).filter(Branch.code == "CSE").first()
        profile = StudentProfile(
            user_id=user.id,
            branch_id=default_branch.id if default_branch else None,
            degree="B.Tech",
            current_year=1,
            graduation_year=2028,
            profile_completion=20,
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def serialize_profile(db: Session, user: User, profile: StudentProfile) -> dict:
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    student_skills = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )
    interests = (
        db.query(StudentInterest)
        .filter(StudentInterest.student_id == profile.id)
        .all()
    )
    return {
        "user_id": str(user.id),
        "profile_id": str(profile.id),
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "avatar_url": user.avatar_url,
        "preferred_language": user.preferred_language,
        "phone": profile.phone,
        "college_name": profile.college_name,
        "degree": profile.degree,
        "branch": {
            "id": str(branch.id),
            "code": branch.code,
            "name": branch.name,
            "short_name": branch.short_name,
        }
        if branch
        else None,
        "current_year": profile.current_year,
        "graduation_year": profile.graduation_year,
        "cgpa_or_percentage": profile.cgpa_or_percentage,
        "programming_languages": profile.programming_languages,
        "preferred_job_roles": profile.preferred_job_roles,
        "preferred_locations": profile.preferred_locations,
        "career_goals": profile.career_goals,
        "certifications": profile.certifications,
        "projects_summary": profile.projects_summary,
        "internship_experience": profile.internship_experience,
        "achievements": profile.achievements,
        "weekly_learning_hours": profile.weekly_learning_hours,
        "learning_streak_days": profile.learning_streak_days,
        "profile_completion": profile.profile_completion,
        "interests": [i.interest_name for i in interests],
        "skills": [
            {
                "skill_id": str(sk.id),
                "name": sk.name,
                "category": sk.category,
                "proficiency_level": ss.proficiency_level,
                "proficiency_score": ss.proficiency_score,
            }
            for ss, sk in student_skills
        ],
    }


@router.get("/profile")
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    return serialize_profile(db, current_user, profile)


@router.put("/profile")
def update_my_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        current_user.preferred_language = payload.preferred_language
    if payload.branch_code is not None:
        branch = db.query(Branch).filter(Branch.code == payload.branch_code.upper()).first()
        if not branch:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected branch not found.")
        profile.branch_id = branch.id

    for field in [
        "phone",
        "college_name",
        "degree",
        "current_year",
        "graduation_year",
        "cgpa_or_percentage",
        "programming_languages",
        "preferred_job_roles",
        "preferred_locations",
        "career_goals",
        "certifications",
        "projects_summary",
        "internship_experience",
        "achievements",
        "weekly_learning_hours",
    ]:
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    if payload.interests is not None:
        db.query(StudentInterest).filter(StudentInterest.student_id == profile.id).delete()
        seen = set()
        for item in payload.interests:
            clean = item.strip()
            if clean and clean.lower() not in seen:
                seen.add(clean.lower())
                db.add(StudentInterest(student_id=profile.id, interest_name=clean, weight=1.0))

    if payload.skills is not None:
        db.query(StudentSkill).filter(StudentSkill.student_id == profile.id).delete()
        level_scores = {"beginner": 40, "intermediate": 70, "advanced": 92}
        seen_skills = set()
        for s in payload.skills:
            if s.skill_id in seen_skills:
                continue
            skill_obj = db.query(Skill).filter(Skill.id == s.skill_id).first()
            if skill_obj:
                seen_skills.add(s.skill_id)
                db.add(
                    StudentSkill(
                        student_id=profile.id,
                        skill_id=s.skill_id,
                        proficiency_level=s.proficiency_level,
                        proficiency_score=s.proficiency_score or level_scores.get(s.proficiency_level, 50),
                        verified_via="self_reported",
                    )
                )

    db.flush()
    sk_count = db.query(StudentSkill).filter(StudentSkill.student_id == profile.id).count()
    int_count = db.query(StudentInterest).filter(StudentInterest.student_id == profile.id).count()
    profile.profile_completion = _compute_completion(profile, sk_count, int_count)

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)

    # Refresh Career Twin & hybrid recommendations when profile updates
    from app.api.routes.recommendations import _generate_for_profile
    _generate_for_profile(db, current_user, profile, language=current_user.preferred_language, top_k=5, persist=True)

    return serialize_profile(db, current_user, profile)


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if file.content_type not in ALLOWED_AVATAR_MIME:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PNG, JPEG, or WEBP images are allowed.",
        )
    content = await file.read()
    max_bytes = settings.MAX_AVATAR_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Avatar exceeds {settings.MAX_AVATAR_SIZE_MB}MB limit.",
        )

    ext = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[file.content_type]
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
    avatar_dir = Path(settings.UPLOAD_DIR) / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    target_path = avatar_dir / filename
    target_path.write_bytes(content)

    current_user.avatar_url = f"/uploads/avatars/{filename}"
    db.commit()
    return {"avatar_url": current_user.avatar_url}


@router.get("/compare-branches")
def compare_branches(
    codes: str = Query(default="CSE,ECE,MECH", description="Comma-separated branch codes"),
    db: Session = Depends(get_db),
):
    code_list = [c.strip().upper() for c in codes.split(",") if c.strip()][:5]
    branches = db.query(Branch).filter(Branch.code.in_(code_list)).all()
    results = []
    for branch in branches:
        mappings = (
            db.query(BranchCareer, CareerRole)
            .join(CareerRole, BranchCareer.career_id == CareerRole.id)
            .filter(BranchCareer.branch_id == branch.id)
            .order_by(BranchCareer.relevance_score.desc())
            .all()
        )
        salaries = [r.salary_max_lpa for _, r in mappings] or [0]
        min_salaries = [r.salary_min_lpa for _, r in mappings] or [0]
        results.append(
            {
                "code": branch.code,
                "name": branch.name,
                "core_focus": branch.core_focus,
                "career_count": len(mappings),
                "avg_entry_min_lpa": round(sum(min_salaries) / len(min_salaries), 1),
                "avg_entry_max_lpa": round(sum(salaries) / len(salaries), 1),
                "top_roles": [r.title for _, r in mappings[:5]],
            }
        )
    return {"branches": results}
