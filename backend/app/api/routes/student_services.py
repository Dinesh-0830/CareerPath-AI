"""Step 5 Expansion Routes: Smart Daily Planner, Mentor Booking System,
Digital Achievement Passport, and Parent / Faculty Progress Sharing.
"""

from datetime import date, datetime, timedelta, timezone
import secrets
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.community import Mentor, Notification
from app.models.expansion import AchievementPassport, DailyTask, MentorBooking, ProgressShare
from app.models.learning import LearningRoadmap, RoadmapStep, StudentLearningProgress
from app.models.projects import Project, StudentProject
from app.models.user import Branch, Skill, StudentSkill, User


router = APIRouter(prefix="/api/student-services", tags=["Planner, Bookings, Passport & Sharing"])


# ---------- 19. Smart Daily Planner ----------
class DailyTaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=220)
    category: str = Field(default="Skill Study", max_length=60)
    scheduled_date: str = Field(default_factory=lambda: date.today().isoformat())
    deadline: Optional[str] = None
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")
    estimated_minutes: int = Field(default=45, ge=10, le=480)
    notes: Optional[str] = None


@router.get("/planner/tasks")
def list_daily_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    tasks = (
        db.query(DailyTask)
        .filter(DailyTask.student_id == profile.id)
        .order_by(DailyTask.scheduled_date.asc(), DailyTask.is_completed.asc())
        .all()
    )
    today_str = date.today().isoformat()
    overdue_count = sum(1 for t in tasks if not t.is_completed and t.scheduled_date < today_str)
    completed_count = sum(1 for t in tasks if t.is_completed)
    return {
        "today": today_str,
        "overdue_count": overdue_count,
        "completed_count": completed_count,
        "total_count": len(tasks),
        "tasks": [
            {
                "id": str(t.id),
                "title": t.title,
                "category": t.category,
                "scheduled_date": t.scheduled_date,
                "deadline": t.deadline,
                "priority": t.priority,
                "estimated_minutes": t.estimated_minutes,
                "is_completed": t.is_completed,
                "rescheduled_count": t.rescheduled_count,
                "notes": t.notes,
            }
            for t in tasks
        ],
    }


@router.post("/planner/tasks")
def create_daily_task(
    payload: DailyTaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    task = DailyTask(student_id=profile.id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": str(task.id), "title": task.title}


@router.patch("/planner/tasks/{task_id}/toggle")
def toggle_daily_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    task = db.query(DailyTask).filter(DailyTask.id == task_id, DailyTask.student_id == profile.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    task.is_completed = not task.is_completed
    db.commit()
    return {"id": str(task.id), "is_completed": task.is_completed}


@router.post("/planner/reschedule-missed")
def reschedule_missed_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    today = date.today()
    today_str = today.isoformat()
    missed = (
        db.query(DailyTask)
        .filter(
            DailyTask.student_id == profile.id,
            DailyTask.is_completed == False,  # noqa: E712
            DailyTask.scheduled_date < today_str,
        )
        .all()
    )
    for idx, task in enumerate(missed):
        task.scheduled_date = (today + timedelta(days=idx % 2)).isoformat()
        task.rescheduled_count += 1
        task.priority = "high"
    db.commit()
    return {"rescheduled_count": len(missed), "message": f"Rescheduled {len(missed)} missed tasks to today/tomorrow."}


@router.post("/planner/auto-generate")
def auto_generate_daily_priorities(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    today = date.today()
    roles = profile.preferred_job_roles or ["B.Tech Core Engineering"]
    candidates = [
        (f"Solve 2 coding/aptitude problems for {roles[0]}", "Coding Practice", "high", 45, 0),
        ("Work 45 mins on active project milestone & README", "Project Build", "high", 45, 0),
        ("Practice 2 AI Mock Interview chat questions", "Interview Prep", "medium", 30, 1),
        ("Complete 1 learning roadmap module & log notes", "Skill Study", "medium", 50, 2),
    ]
    created = 0
    for title, cat, prio, mins, offset in candidates:
        sched = (today + timedelta(days=offset)).isoformat()
        exists = db.query(DailyTask).filter(
            DailyTask.student_id == profile.id, DailyTask.title == title, DailyTask.scheduled_date == sched
        ).first()
        if not exists:
            db.add(
                DailyTask(
                    student_id=profile.id,
                    title=title,
                    category=cat,
                    scheduled_date=sched,
                    deadline=(today + timedelta(days=offset + 2)).isoformat(),
                    priority=prio,
                    estimated_minutes=mins,
                )
            )
            created += 1
    db.commit()
    return {"created_tasks": created}


# ---------- 20. Mentor Booking System ----------
class MentorBookingCreate(BaseModel):
    mentor_id: uuid.UUID
    session_date: str = Field(..., min_length=8, max_length=20)
    time_slot: str = Field(..., min_length=3, max_length=60)
    topic: str = Field(..., min_length=4, max_length=240)


class MentorFeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    student_feedback: str = Field(..., min_length=3, max_length=1000)


@router.get("/mentor-bookings")
def list_my_mentor_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rows = (
        db.query(MentorBooking, Mentor)
        .join(Mentor, MentorBooking.mentor_id == Mentor.id)
        .filter(MentorBooking.student_id == profile.id)
        .order_by(MentorBooking.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(b.id),
            "mentor_id": str(m.id),
            "mentor_name": m.full_name,
            "mentor_headline": m.headline,
            "session_date": b.session_date,
            "time_slot": b.time_slot,
            "topic": b.topic,
            "status": b.status,
            "rating": b.rating,
            "student_feedback": b.student_feedback,
        }
        for b, m in rows
    ]


@router.post("/mentor-bookings")
def book_mentor_session(
    payload: MentorBookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    mentor = db.query(Mentor).filter(Mentor.id == payload.mentor_id).first()
    if not mentor or not mentor.is_available:
        raise HTTPException(status_code=404, detail="Mentor not found or unavailable.")

    booking = MentorBooking(
        student_id=profile.id,
        mentor_id=mentor.id,
        session_date=payload.session_date,
        time_slot=payload.time_slot,
        topic=payload.topic,
        status="confirmed",
    )
    db.add(booking)
    db.add(
        Notification(
            user_id=current_user.id,
            title=f"Mentor Session Confirmed: {mentor.full_name}",
            message=f"Scheduled for {payload.session_date} ({payload.time_slot}) on '{payload.topic}'.",
            notification_type="appointment",
            action_url="/community",
        )
    )
    db.commit()
    db.refresh(booking)
    return {"id": str(booking.id), "status": booking.status, "mentor_name": mentor.full_name}


@router.patch("/mentor-bookings/{booking_id}/feedback")
def submit_mentor_feedback(
    booking_id: uuid.UUID,
    payload: MentorFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    booking = db.query(MentorBooking).filter(
        MentorBooking.id == booking_id, MentorBooking.student_id == profile.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")
    booking.rating = payload.rating
    booking.student_feedback = payload.student_feedback
    booking.status = "completed"
    db.commit()
    return {"id": str(booking.id), "status": booking.status, "rating": booking.rating}


@router.patch("/mentor-bookings/{booking_id}/cancel")
def cancel_mentor_booking(
    booking_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    booking = db.query(MentorBooking).filter(
        MentorBooking.id == booking_id, MentorBooking.student_id == profile.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")
    booking.status = "cancelled"
    db.commit()
    return {"id": str(booking.id), "status": booking.status}


# ---------- 21. Digital Achievement Passport ----------
class PassportUpdate(BaseModel):
    is_public: bool = False
    public_slug: Optional[str] = Field(default=None, min_length=3, max_length=120, pattern="^[a-z0-9-]+$")
    headline: str = Field(default="B.Tech Engineering Portfolio", max_length=220)
    show_academics: bool = True
    show_projects: bool = True
    show_certifications: bool = True
    show_internships: bool = True
    competitions: List[str] = Field(default_factory=list)
    milestones: List[str] = Field(default_factory=list)


def _ensure_passport(db: Session, user: User, profile) -> AchievementPassport:
    passport = db.query(AchievementPassport).filter(AchievementPassport.student_id == profile.id).first()
    if not passport:
        base_slug = re.sub(r"[^a-z0-9]+", "-", user.full_name.lower()).strip("-") or "student"
        slug = f"{base_slug}-{str(profile.id)[:6]}"
        passport = AchievementPassport(
            student_id=profile.id,
            public_slug=slug,
            is_public=False,
            headline=f"{user.full_name} — B.Tech Portfolio",
            competitions=[],
            milestones=[],
        )
        db.add(passport)
        db.commit()
        db.refresh(passport)
    return passport


def _build_passport_payload(db: Session, user: User, profile, passport: AchievementPassport) -> dict:
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    skills = [
        {"name": sk.name, "level": ss.proficiency_level}
        for ss, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    ]
    completed_projects = [
        p.title
        for _, p in db.query(StudentProject, Project)
        .join(Project, StudentProject.project_id == Project.id)
        .filter(StudentProject.student_id == profile.id, StudentProject.status == "completed")
        .all()
    ]
    all_projects = list(dict.fromkeys(completed_projects + (profile.projects_summary or [])))

    return {
        "public_slug": passport.public_slug,
        "is_public": passport.is_public,
        "full_name": user.full_name,
        "headline": passport.headline,
        "branch": branch.name if branch else "Engineering",
        "show_academics": passport.show_academics,
        "show_projects": passport.show_projects,
        "show_certifications": passport.show_certifications,
        "show_internships": passport.show_internships,
        "academics": {
            "college": profile.college_name,
            "degree": profile.degree,
            "current_year": profile.current_year,
            "graduation_year": profile.graduation_year,
            "cgpa": profile.cgpa_or_percentage,
        }
        if passport.show_academics
        else None,
        "skills": skills,
        "projects": all_projects if passport.show_projects else [],
        "certifications": (profile.certifications or []) if passport.show_certifications else [],
        "internships": (profile.internship_experience or []) if passport.show_internships else [],
        "achievements": profile.achievements or [],
        "competitions": passport.competitions or [],
        "milestones": passport.milestones or [],
    }


@router.get("/passport")
def get_my_passport(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    passport = _ensure_passport(db, current_user, profile)
    return _build_passport_payload(db, current_user, profile, passport)


@router.put("/passport")
def update_my_passport(
    payload: PassportUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    passport = _ensure_passport(db, current_user, profile)

    if payload.public_slug and payload.public_slug != passport.public_slug:
        conflict = db.query(AchievementPassport).filter(
            AchievementPassport.public_slug == payload.public_slug
        ).first()
        if conflict:
            raise HTTPException(status_code=409, detail="That public portfolio slug is already taken.")
        passport.public_slug = payload.public_slug

    passport.is_public = payload.is_public
    passport.headline = payload.headline
    passport.show_academics = payload.show_academics
    passport.show_projects = payload.show_projects
    passport.show_certifications = payload.show_certifications
    passport.show_internships = payload.show_internships
    passport.competitions = payload.competitions
    passport.milestones = payload.milestones
    db.commit()
    db.refresh(passport)
    return _build_passport_payload(db, current_user, profile, passport)


@router.get("/passport/public/{public_slug}")
def view_public_passport(public_slug: str, db: Session = Depends(get_db)):
    passport = db.query(AchievementPassport).filter(AchievementPassport.public_slug == public_slug).first()
    if not passport or not passport.is_public:
        raise HTTPException(status_code=404, detail="Portfolio not found or set to private.")
    profile = db.query(User).join(
        __import__("app.models.user", fromlist=["StudentProfile"]).StudentProfile,
        User.id == __import__("app.models.user", fromlist=["StudentProfile"]).StudentProfile.user_id,
    ).filter(
        __import__("app.models.user", fromlist=["StudentProfile"]).StudentProfile.id == passport.student_id
    ).first()
    from app.models.user import StudentProfile as SP
    sp = db.query(SP).filter(SP.id == passport.student_id).first()
    user = db.query(User).filter(User.id == sp.user_id).first()
    return _build_passport_payload(db, user, sp, passport)


# ---------- 23. Parent / Faculty Progress View ----------
class ProgressShareCreate(BaseModel):
    viewer_label: str = Field(..., min_length=2, max_length=150)
    viewer_role: str = Field(default="faculty", pattern="^(parent|faculty)$")
    permissions: List[str] = Field(
        default_factory=lambda: ["learning_progress", "projects", "roadmap", "skills", "reports"]
    )


@router.get("/progress-shares")
def list_progress_shares(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rows = (
        db.query(ProgressShare)
        .filter(ProgressShare.student_id == profile.id)
        .order_by(ProgressShare.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(s.id),
            "share_token": s.share_token,
            "viewer_label": s.viewer_label,
            "viewer_role": s.viewer_role,
            "permissions": s.permissions,
            "is_active": s.is_active,
            "created_at": s.created_at.isoformat(),
            "revoked_at": s.revoked_at.isoformat() if s.revoked_at else None,
        }
        for s in rows
    ]


@router.post("/progress-shares")
def create_progress_share(
    payload: ProgressShareCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    token = secrets.token_urlsafe(16)
    share = ProgressShare(
        student_id=profile.id,
        share_token=token,
        viewer_label=payload.viewer_label,
        viewer_role=payload.viewer_role,
        permissions=payload.permissions,
        is_active=True,
    )
    db.add(share)
    db.commit()
    db.refresh(share)
    return {
        "id": str(share.id),
        "share_token": share.share_token,
        "viewer_label": share.viewer_label,
        "viewer_role": share.viewer_role,
        "permissions": share.permissions,
        "is_active": share.is_active,
    }


@router.delete("/progress-shares/{share_id}")
def revoke_progress_share(
    share_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    share = db.query(ProgressShare).filter(
        ProgressShare.id == share_id, ProgressShare.student_id == profile.id
    ).first()
    if not share:
        raise HTTPException(status_code=404, detail="Share record not found.")
    share.is_active = False
    share.revoked_at = datetime.now(timezone.utc)
    db.commit()
    return {"id": str(share.id), "is_active": False, "message": "Access revoked."}


@router.get("/progress-shares/view/{share_token}")
def view_shared_progress(share_token: str, db: Session = Depends(get_db)):
    share = db.query(ProgressShare).filter(ProgressShare.share_token == share_token).first()
    if not share or not share.is_active:
        raise HTTPException(status_code=403, detail="This progress share link is invalid or has been revoked by the student.")

    from app.models.user import StudentProfile as SP
    profile = db.query(SP).filter(SP.id == share.student_id).first()
    user = db.query(User).filter(User.id == profile.user_id).first()
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    perms = set(share.permissions or [])

    data: dict = {
        "student_name": user.full_name,
        "branch": branch.name if branch else "B.Tech",
        "academic_year": profile.current_year,
        "viewer_label": share.viewer_label,
        "viewer_role": share.viewer_role,
        "permissions": list(perms),
    }

    if "learning_progress" in perms:
        courses = db.query(StudentLearningProgress).filter(StudentLearningProgress.student_id == profile.id).all()
        data["learning_progress"] = {
            "courses_tracked": len(courses),
            "courses_completed": sum(1 for c in courses if c.status == "completed"),
            "weekly_learning_hours": profile.weekly_learning_hours,
        }
    if "skills" in perms:
        data["skills"] = [
            {"name": sk.name, "level": ss.proficiency_level}
            for ss, sk in db.query(StudentSkill, Skill)
            .join(Skill, StudentSkill.skill_id == Skill.id)
            .filter(StudentSkill.student_id == profile.id)
            .all()
        ]
    if "projects" in perms:
        projs = (
            db.query(StudentProject, Project)
            .join(Project, StudentProject.project_id == Project.id)
            .filter(StudentProject.student_id == profile.id)
            .all()
        )
        data["projects"] = [{"title": p.title, "status": sp.status} for sp, p in projs] + [
            {"title": t, "status": "summary"} for t in (profile.projects_summary or [])
        ]
    if "roadmap" in perms:
        rm = db.query(LearningRoadmap).filter(LearningRoadmap.student_id == profile.id).order_by(LearningRoadmap.created_at.desc()).first()
        if rm:
            steps = db.query(RoadmapStep).filter(RoadmapStep.roadmap_id == rm.id).all()
            done = sum(1 for s in steps if s.is_completed)
            data["roadmap"] = {"title": rm.title, "completed_steps": done, "total_steps": len(steps)}
        else:
            data["roadmap"] = None
    if "reports" in perms:
        data["preparation_summary"] = {
            "profile_completion": profile.profile_completion,
            "cgpa": profile.cgpa_or_percentage,
            "certifications_count": len(profile.certifications or []),
        }

    return data
