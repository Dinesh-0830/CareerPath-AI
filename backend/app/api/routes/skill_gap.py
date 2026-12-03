"""Skill Gap Analyzer endpoint comparing student competencies vs target career requirements."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ai_engine.recommender import LEVEL_VALUE
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import CareerRole, CareerSkill
from app.models.learning import Course, CourseSkill
from app.models.projects import Project, ProjectSkill
from app.models.user import Skill, StudentSkill, User


router = APIRouter(prefix="/api/skills", tags=["Skill Gap Analyzer"])


PRACTICE_EXERCISES = {
    "Python": "Solve 15 data manipulation & OOP problems and build a CLI automation script.",
    "SQL": "Practice JOINs, window functions, CTEs, and query indexing on a 5-table schema.",
    "React.js": "Build a filterable dashboard with custom hooks and API state management.",
    "Data Structures & Algorithms": "Complete 30 medium problems across Arrays, Trees, Graphs, and DP.",
    "Machine Learning": "Train and cross-validate a classifier with scikit-learn and inspect Precision/Recall.",
    "Docker": "Containerize a FastAPI + PostgreSQL app with a multi-stage Dockerfile and docker-compose.",
    "Embedded C": "Implement UART + I2C sensor polling with interrupt-driven timers.",
    "Verilog / VLSI": "Design and simulate a parameterized FIFO and FSM testbench in Verilog.",
    "SolidWorks / CAD": "Model a 5-part mechanical assembly with GD&T drawings and interference checks.",
    "Revit / BIM": "Create a 3-story structural/architectural BIM model with clash detection report.",
}


@router.get("/gap-analysis")
def analyze_skill_gap(
    career_slug: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)

    role = None
    if career_slug:
        role = db.query(CareerRole).filter(CareerRole.slug == career_slug).first()
    if not role:
        role = db.query(CareerRole).order_by(CareerRole.title.asc()).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No career roles available.")

    student_skill_rows = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )
    student_map = {
        sk.id: {
            "level": ss.proficiency_level,
            "score": ss.proficiency_score,
        }
        for ss, sk in student_skill_rows
    }

    req_rows = (
        db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .filter(CareerSkill.career_id == role.id)
        .order_by(CareerSkill.importance_weight.desc())
        .all()
    )

    comparisons = []
    completed_skills = []
    pending_skills = []
    total_target = 0.0
    total_current = 0.0

    for cs, sk in req_rows:
        target_score = LEVEL_VALUE.get(cs.required_level, 70)
        cur_info = student_map.get(sk.id)
        current_score = cur_info["score"] if cur_info else 0
        current_level = cur_info["level"] if cur_info else "none"

        capped_current = min(current_score, target_score)
        total_target += target_score
        total_current += capped_current

        gap_points = max(0, target_score - current_score)
        is_completed = gap_points <= 5
        priority = "Completed" if is_completed else ("High" if cs.is_mandatory and gap_points >= 40 else ("Medium" if gap_points >= 20 else "Low"))

        # Related courses for this skill
        courses = (
            db.query(Course)
            .join(CourseSkill, CourseSkill.course_id == Course.id)
            .filter(CourseSkill.skill_id == sk.id)
            .limit(2)
            .all()
        )
        projects = (
            db.query(Project)
            .join(ProjectSkill, ProjectSkill.project_id == Project.id)
            .filter(ProjectSkill.skill_id == sk.id)
            .limit(2)
            .all()
        )

        entry = {
            "skill_id": str(sk.id),
            "skill_name": sk.name,
            "category": sk.category,
            "required_level": cs.required_level,
            "target_score": target_score,
            "current_level": current_level,
            "current_score": current_score,
            "gap_points": gap_points,
            "priority": priority,
            "is_mandatory": cs.is_mandatory,
            "is_completed": is_completed,
            "practical_exercise": PRACTICE_EXERCISES.get(
                sk.name, f"Build a focused mini-lab applying {sk.name} to a {role.title} workflow."
            ),
            "recommended_courses": [
                {"id": str(c.id), "title": c.title, "provider": c.provider, "is_free": c.is_free, "url": c.url}
                for c in courses
            ],
            "suggested_projects": [
                {"id": str(p.id), "slug": p.slug, "title": p.title, "difficulty": p.difficulty}
                for p in projects
            ],
        }
        comparisons.append(entry)
        if is_completed:
            completed_skills.append(entry)
        else:
            pending_skills.append(entry)

    readiness_pct = round((total_current / total_target) * 100, 1) if total_target > 0 else 0.0
    skill_gap_pct = round(max(0.0, 100.0 - readiness_pct), 1)

    return {
        "career": {
            "id": str(role.id),
            "slug": role.slug,
            "title": role.title,
        },
        "readiness_pct": readiness_pct,
        "skill_gap_pct": skill_gap_pct,
        "completed_count": len(completed_skills),
        "pending_count": len(pending_skills),
        "comparisons": comparisons,
        "completed_skills": completed_skills,
        "pending_skills": sorted(pending_skills, key=lambda x: x["gap_points"], reverse=True),
        "radar_data": [
            {
                "skill": item["skill_name"],
                "current": item["current_score"],
                "target": item["target_score"],
            }
            for item in comparisons
        ],
    }
