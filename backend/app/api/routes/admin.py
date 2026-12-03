"""Admin Console API: User/Role RBAC management, Content CRUD, Analytics, AI Feedback, Notifications, Audit Logs."""

from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import require_roles
from app.db.session import get_db
from app.models.career import Assessment, CareerRecommendation, CareerRole
from app.models.community import AuditLog, Mentor, Notification
from app.models.intelligence import AIFeedback, ChatbotMessage, Resume
from app.models.learning import Course
from app.models.opportunities import Company, JobListing, SalaryRecord, Scholarship
from app.models.projects import Project
from app.models.user import Branch, Skill, StudentProfile, User
from app.services.audit import record_audit


router = APIRouter(prefix="/api/admin", tags=["Admin Console"])
admin_only = require_roles("admin")


class UserRoleUpdate(BaseModel):
    role: Optional[str] = Field(default=None, pattern="^(student|mentor|admin)$")
    is_active: Optional[bool] = None


class BranchCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=32)
    name: str = Field(..., min_length=3, max_length=150)
    short_name: str = Field(..., min_length=2, max_length=50)
    description: str = Field(..., min_length=5)
    core_focus: str = Field(..., min_length=5, max_length=300)


class CareerCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    slug: str = Field(..., min_length=3, max_length=150)
    summary: str = Field(..., min_length=10)
    salary_min_lpa: float = Field(default=4.0, ge=0)
    salary_max_lpa: float = Field(default=14.0, ge=0)
    growth_outlook: str = Field(default="Strong industry demand.")


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    slug: str = Field(..., min_length=3, max_length=200)
    branch_code: str = Field(..., min_length=2, max_length=32)
    domain: str = Field(default="AI/ML", max_length=80)
    project_type: str = Field(default="mini", pattern="^(mini|final_year)$")
    difficulty: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")
    problem_statement: str = Field(..., min_length=10)
    technologies: List[str] = Field(default_factory=lambda: ["Python", "FastAPI"])


class BroadcastNotification(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    message: str = Field(..., min_length=5, max_length=1000)
    notification_type: str = Field(default="announcement", max_length=50)


@router.get("/analytics")
def get_platform_analytics(
    _admin: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    branch_dist = (
        db.query(Branch.code, func.count(StudentProfile.id))
        .outerjoin(StudentProfile, StudentProfile.branch_id == Branch.id)
        .group_by(Branch.code)
        .all()
    )
    avg_rec_score = db.query(func.avg(CareerRecommendation.match_score)).scalar() or 0.0
    avg_feedback = db.query(func.avg(AIFeedback.rating)).scalar() or 0.0

    return {
        "totals": {
            "users": db.query(User).count(),
            "students": db.query(User).filter(User.role == "student").count(),
            "mentors": db.query(Mentor).count(),
            "branches": db.query(Branch).count(),
            "careers": db.query(CareerRole).count(),
            "skills": db.query(Skill).count(),
            "courses": db.query(Course).count(),
            "companies": db.query(Company).count(),
            "projects": db.query(Project).count(),
            "jobs": db.query(JobListing).count(),
            "salaries": db.query(SalaryRecord).count(),
            "scholarships": db.query(Scholarship).count(),
            "assessments_taken": db.query(Assessment).count(),
            "resumes_analyzed": db.query(Resume).filter(Resume.is_deleted == False).count(),  # noqa: E712
            "chatbot_messages": db.query(ChatbotMessage).count(),
        },
        "ai_monitoring": {
            "mean_recommendation_match_score": round(float(avg_rec_score), 1),
            "mean_user_feedback_rating": round(float(avg_feedback), 2),
            "feedback_count": db.query(AIFeedback).count(),
        },
        "students_by_branch": [{"branch": code, "students": count} for code, count in branch_dist],
    }


@router.get("/users")
def list_users(_admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "is_email_verified": u.is_email_verified,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.patch("/users/{user_id}")
def update_user_role_or_status(
    user_id: uuid.UUID,
    payload: UserRoleUpdate,
    request: Request,
    admin_user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found.")
    if payload.role is not None:
        u.role = payload.role
    if payload.is_active is not None:
        u.is_active = payload.is_active
    db.commit()
    record_audit(
        db,
        action="admin_updated_user",
        resource_type="user",
        resource_id=str(u.id),
        actor_user_id=admin_user.id,
        actor_email=admin_user.email,
        details=payload.model_dump(exclude_none=True),
        request=request,
    )
    return {"id": str(u.id), "role": u.role, "is_active": u.is_active}


@router.post("/branches", status_code=status.HTTP_201_CREATED)
def create_branch(
    payload: BranchCreate,
    request: Request,
    admin_user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    code = payload.code.upper()
    if db.query(Branch).filter(Branch.code == code).first():
        raise HTTPException(status_code=409, detail="Branch code already exists.")
    b = Branch(
        code=code,
        name=payload.name,
        short_name=payload.short_name,
        description=payload.description,
        core_focus=payload.core_focus,
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    record_audit(
        db,
        action="admin_created_branch",
        resource_type="branch",
        resource_id=str(b.id),
        actor_user_id=admin_user.id,
        actor_email=admin_user.email,
        details={"code": code},
        request=request,
    )
    return {"id": str(b.id), "code": b.code, "name": b.name}


@router.post("/careers", status_code=status.HTTP_201_CREATED)
def create_career(
    payload: CareerCreate,
    request: Request,
    admin_user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    if db.query(CareerRole).filter(CareerRole.slug == payload.slug).first():
        raise HTTPException(status_code=409, detail="Career slug already exists.")
    role = CareerRole(
        title=payload.title,
        slug=payload.slug,
        summary=payload.summary,
        educational_qualifications="B.Tech in relevant engineering branch",
        salary_min_lpa=payload.salary_min_lpa,
        salary_max_lpa=payload.salary_max_lpa,
        growth_outlook=payload.growth_outlook,
        source_name="Admin Console Entry",
        data_status="seeded_demo",
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    record_audit(
        db,
        action="admin_created_career",
        resource_type="career_role",
        resource_id=str(role.id),
        actor_user_id=admin_user.id,
        actor_email=admin_user.email,
        request=request,
    )
    return {"id": str(role.id), "title": role.title, "slug": role.slug}


@router.post("/projects", status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    request: Request,
    admin_user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    if db.query(Project).filter(Project.slug == payload.slug).first():
        raise HTTPException(status_code=409, detail="Project slug already exists.")
    proj = Project(
        title=payload.title,
        slug=payload.slug,
        branch_code=payload.branch_code.upper(),
        domain=payload.domain,
        project_type=payload.project_type,
        difficulty=payload.difficulty,
        thumbnail_url=f"/api/projects/illustration/{payload.slug}.svg",
        problem_statement=payload.problem_statement,
        abstract=payload.problem_statement,
        real_world_use_case="Admin-curated academic and portfolio project.",
        objectives=["Build working prototype", "Evaluate metrics", "Document architecture"],
        technologies=payload.technologies,
        software_hardware_requirements={"software": payload.technologies, "hardware": "Standard Laptop"},
        prerequisites=payload.technologies[:2],
        system_architecture="Modular Client -> API -> Database Architecture",
        database_design="Normalized relational tables",
        module_breakdown=["Ingestion", "Core Logic", "API & UI"],
        implementation_steps=["Setup", "Build Core", "Test & Present"],
        expected_output="Verified working prototype and report.",
        future_enhancements=["Cloud scaling"],
        source_name="Admin Console Entry",
        data_status="seeded_demo",
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)
    record_audit(
        db,
        action="admin_created_project",
        resource_type="project",
        resource_id=str(proj.id),
        actor_user_id=admin_user.id,
        actor_email=admin_user.email,
        request=request,
    )
    return {"id": str(proj.id), "title": proj.title, "slug": proj.slug}


@router.get("/feedback")
def list_ai_feedback(_admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    rows = db.query(AIFeedback).order_by(AIFeedback.created_at.desc()).limit(50).all()
    return [
        {
            "id": str(f.id),
            "feature_area": f.feature_area,
            "rating": f.rating,
            "is_helpful": f.is_helpful,
            "comment": f.comment,
            "created_at": f.created_at.isoformat(),
        }
        for f in rows
    ]


@router.post("/notifications")
def broadcast_notification(
    payload: BroadcastNotification,
    request: Request,
    admin_user: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    users = db.query(User).filter(User.is_active == True).all()  # noqa: E712
    for u in users:
        db.add(
            Notification(
                user_id=u.id,
                title=payload.title,
                message=payload.message,
                notification_type=payload.notification_type,
            )
        )
    db.commit()
    record_audit(
        db,
        action="admin_broadcast_notification",
        resource_type="notification",
        actor_user_id=admin_user.id,
        actor_email=admin_user.email,
        details={"recipient_count": len(users)},
        request=request,
    )
    return {"sent_count": len(users)}


@router.get("/audit-logs")
def list_audit_logs(_admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": str(l.id),
            "actor_email": l.actor_email,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "details": l.details,
            "ip_address": l.ip_address,
            "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]
