"""Learning Roadmaps, Step completion, and AI Study Planner endpoints."""

from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import CareerRole, CareerSkill
from app.models.learning import LearningRoadmap, RoadmapStep, StudyPlan
from app.models.user import Skill, StudentSkill, User


router = APIRouter(prefix="/api/roadmaps", tags=["Learning Roadmaps & Study Planner"])


class GenerateRoadmapRequest(BaseModel):
    career_slug: str


class StudyPlanRequest(BaseModel):
    target_career: str = Field(..., min_length=2, max_length=150)
    weekly_hours: int = Field(default=12, ge=3, le=60)
    focus_skills: list[str] = Field(default_factory=list)


def _serialize_roadmap(db: Session, rm: LearningRoadmap) -> dict:
    steps = (
        db.query(RoadmapStep)
        .filter(RoadmapStep.roadmap_id == rm.id)
        .order_by(RoadmapStep.step_order.asc())
        .all()
    )
    completed = sum(1 for s in steps if s.is_completed)
    return {
        "id": str(rm.id),
        "career_id": str(rm.career_id) if rm.career_id else None,
        "title": rm.title,
        "description": rm.description,
        "estimated_weeks": rm.estimated_weeks,
        "is_template": rm.is_template,
        "completion_pct": round((completed / len(steps)) * 100, 1) if steps else 0.0,
        "steps": [
            {
                "id": str(s.id),
                "step_order": s.step_order,
                "level": s.level,
                "title": s.title,
                "description": s.description,
                "topics": s.topics,
                "practice_exercises": s.practice_exercises,
                "mini_project_idea": s.mini_project_idea,
                "estimated_hours": s.estimated_hours,
                "resource_links": s.resource_links,
                "is_completed": s.is_completed,
            }
            for s in steps
        ],
    }


@router.get("")
def get_my_roadmaps(
    career_slug: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    personal = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.student_id == profile.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    if career_slug:
        role = db.query(CareerRole).filter(CareerRole.slug == career_slug).first()
        if role:
            matching_personal = [rm for rm in personal if rm.career_id == role.id]
            if matching_personal:
                return [_serialize_roadmap(db, rm) for rm in matching_personal]
            template = (
                db.query(LearningRoadmap)
                .filter(LearningRoadmap.career_id == role.id, LearningRoadmap.is_template == True)  # noqa: E712
                .first()
            )
            if template:
                return [_serialize_roadmap(db, template)]

    if personal:
        return [_serialize_roadmap(db, rm) for rm in personal]

    templates = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.is_template == True)  # noqa: E712
        .limit(4)
        .all()
    )
    return [_serialize_roadmap(db, rm) for rm in templates]


@router.post("/generate")
def generate_personal_roadmap(
    payload: GenerateRoadmapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    role = db.query(CareerRole).filter(CareerRole.slug == payload.career_slug).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career role not found.")

    existing = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.student_id == profile.id, LearningRoadmap.career_id == role.id)
        .first()
    )
    if existing:
        return _serialize_roadmap(db, existing)

    template = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.career_id == role.id, LearningRoadmap.is_template == True)  # noqa: E712
        .first()
    )
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No roadmap template available.")

    # Check which required skills the student already covers
    owned_skill_ids = {
        ss.skill_id
        for ss in db.query(StudentSkill).filter(StudentSkill.student_id == profile.id).all()
        if ss.proficiency_score >= 65
    }
    req_skills = (
        db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .filter(CareerSkill.career_id == role.id)
        .all()
    )
    missing_names = [sk.name for cs, sk in req_skills if sk.id not in owned_skill_ids]

    personal = LearningRoadmap(
        student_id=profile.id,
        career_id=role.id,
        title=f"{role.title} — Personalized Plan",
        description=f"Tailored roadmap focusing on your gap areas: {', '.join(missing_names[:4]) or 'Capstone & Interview Readiness'}.",
        estimated_weeks=max(6, len(missing_names) * 2 + 4),
        is_template=False,
    )
    db.add(personal)
    db.flush()

    template_steps = (
        db.query(RoadmapStep)
        .filter(RoadmapStep.roadmap_id == template.id)
        .order_by(RoadmapStep.step_order.asc())
        .all()
    )
    for st in template_steps:
        db.add(
            RoadmapStep(
                roadmap_id=personal.id,
                step_order=st.step_order,
                level=st.level,
                title=st.title,
                description=st.description,
                topics=st.topics,
                practice_exercises=st.practice_exercises,
                mini_project_idea=st.mini_project_idea,
                estimated_hours=st.estimated_hours,
                resource_links=st.resource_links,
                skill_id=st.skill_id,
                is_completed=False,
            )
        )

    db.commit()
    db.refresh(personal)
    return _serialize_roadmap(db, personal)


@router.patch("/steps/{step_id}/toggle")
def toggle_roadmap_step(
    step_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    step = db.query(RoadmapStep).filter(RoadmapStep.id == step_id).first()
    if not step:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap step not found.")

    rm = db.query(LearningRoadmap).filter(LearningRoadmap.id == step.roadmap_id).first()
    if not rm or rm.student_id != profile.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Generate a personal copy of this roadmap first to track progress.",
        )

    step.is_completed = not step.is_completed
    if step.is_completed:
        profile.learning_streak_days += 1
    db.commit()
    return _serialize_roadmap(db, rm)


@router.get("/study-plan")
def get_study_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    plan = (
        db.query(StudyPlan)
        .filter(StudyPlan.student_id == profile.id, StudyPlan.is_active == True)  # noqa: E712
        .order_by(StudyPlan.created_at.desc())
        .first()
    )
    if not plan:
        return None
    return {
        "id": str(plan.id),
        "title": plan.title,
        "target_career": plan.target_career,
        "weekly_hours": plan.weekly_hours,
        "schedule_blocks": plan.schedule_blocks,
        "weekly_goals": plan.weekly_goals,
    }


@router.post("/study-plan")
def create_study_plan(
    payload: StudyPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    db.query(StudyPlan).filter(StudyPlan.student_id == profile.id).update({"is_active": False})

    skills = payload.focus_skills or ["Core Fundamentals", "Hands-on Project", "Problem Solving", "Interview Prep"]
    daily_avg = round(payload.weekly_hours / 6.0, 1)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    blocks = []
    for i, day in enumerate(days):
        if day == "Sunday":
            blocks.append(
                {
                    "day": day,
                    "hours": 1.0,
                    "focus": "Weekly Review & Mock Quiz",
                    "activity": f"Review {payload.target_career} notes and track completed milestones",
                }
            )
        else:
            sk = skills[i % len(skills)]
            blocks.append(
                {
                    "day": day,
                    "hours": daily_avg,
                    "focus": sk,
                    "activity": f"Deep study + practical exercises on {sk} for {payload.target_career}",
                }
            )

    weekly_goals = [
        f"Complete {payload.weekly_hours} focused learning hours toward {payload.target_career}",
        f"Finish at least 2 practical exercises in {skills[0]}",
        "Push 1 documented project commit or mini-lab summary",
        "Complete 3 interview practice questions by Sunday",
    ]

    plan = StudyPlan(
        student_id=profile.id,
        title=f"{payload.target_career} Weekly Study Schedule",
        target_career=payload.target_career,
        weekly_hours=payload.weekly_hours,
        schedule_blocks=blocks,
        weekly_goals=weekly_goals,
        is_active=True,
    )
    db.add(plan)
    profile.weekly_learning_hours = payload.weekly_hours
    db.commit()
    db.refresh(plan)

    return {
        "id": str(plan.id),
        "title": plan.title,
        "target_career": plan.target_career,
        "weekly_hours": plan.weekly_hours,
        "schedule_blocks": plan.schedule_blocks,
        "weekly_goals": plan.weekly_goals,
    }
