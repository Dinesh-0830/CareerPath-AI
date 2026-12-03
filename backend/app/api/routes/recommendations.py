"""Hybrid AI + ML Career Recommendation endpoints and offline evaluation metrics."""

from typing import Dict, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ai_engine.evaluation import evaluate_recommender_at_k
from ai_engine.recommender import CareerCandidate, generate_hybrid_recommendations
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import (
    Assessment,
    BranchCareer,
    CareerCategory,
    CareerRecommendation,
    CareerRole,
    CareerSkill,
)
from app.models.learning import Course, CourseSkill
from app.models.projects import Project, ProjectCareer
from app.models.user import Branch, Skill, StudentInterest, StudentProfile, StudentSkill, User


router = APIRouter(prefix="/api/recommendations", tags=["AI Recommendations"])


def _build_candidates_for_branch(db: Session, branch_id) -> List[CareerCandidate]:
    roles = db.query(CareerRole).filter(CareerRole.is_active == True).all()  # noqa: E712
    cats = {c.id: c.name for c in db.query(CareerCategory).all()}
    branch_rels = {
        bc.career_id: bc.relevance_score
        for bc in db.query(BranchCareer).filter(BranchCareer.branch_id == branch_id).all()
    } if branch_id else {}

    skill_rows = (
        db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .all()
    )
    skills_by_career: Dict = {}
    for cs, sk in skill_rows:
        skills_by_career.setdefault(cs.career_id, []).append(
            {
                "skill_id": str(sk.id),
                "name": sk.name,
                "required_level": cs.required_level,
                "importance_weight": cs.importance_weight,
                "is_mandatory": cs.is_mandatory,
            }
        )

    candidates = []
    for r in roles:
        candidates.append(
            CareerCandidate(
                career_id=str(r.id),
                title=r.title,
                slug=r.slug,
                category=cats.get(r.category_id, "Engineering"),
                summary=r.summary,
                responsibilities=r.responsibilities or [],
                tools=r.tools_technologies or [],
                languages=r.programming_languages or [],
                domain_tags=r.domain_tags or [],
                branch_relevance=branch_rels.get(r.id, 0.35),
                required_skills=skills_by_career.get(r.id, []),
                salary_min_lpa=r.salary_min_lpa,
                salary_max_lpa=r.salary_max_lpa,
            )
        )
    return candidates


def _generate_for_profile(
    db: Session,
    user: User,
    profile: StudentProfile,
    language: str,
    top_k: int,
    persist: bool = True,
) -> dict:
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    branch_code = branch.code if branch else "CSE"

    student_skills_rows = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )
    student_skills = [
        {"name": sk.name, "proficiency_level": ss.proficiency_level, "proficiency_score": ss.proficiency_score}
        for ss, sk in student_skills_rows
    ]
    interests = [
        i.interest_name
        for i in db.query(StudentInterest).filter(StudentInterest.student_id == profile.id).all()
    ]
    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.student_id == profile.id)
        .order_by(Assessment.attempt_number.desc())
        .first()
    )
    assess_scores = latest_assessment.dimension_scores if latest_assessment else {}

    candidates = _build_candidates_for_branch(db, profile.branch_id)
    output = generate_hybrid_recommendations(
        branch_code=branch_code,
        current_year=profile.current_year,
        student_skills=student_skills,
        programming_languages=profile.programming_languages or [],
        interests=interests,
        preferred_roles=profile.preferred_job_roles or [],
        career_goals=profile.career_goals or "",
        projects_summary=profile.projects_summary or [],
        assessment_scores=assess_scores,
        candidates=candidates,
        language=language,
        top_k=top_k,
    )

    # Enrich recommendations with related courses & projects from DB
    for rec in output["recommendations"]:
        c_id = rec["career_id"]
        proj_links = (
            db.query(Project)
            .join(ProjectCareer, ProjectCareer.project_id == Project.id)
            .filter(ProjectCareer.career_id == c_id)
            .limit(3)
            .all()
        )
        rec["suggested_projects"] = [
            {"id": str(p.id), "slug": p.slug, "title": p.title, "difficulty": p.difficulty}
            for p in proj_links
        ]
        # Match courses via CareerSkill -> CourseSkill
        career_skill_ids = [
            cs.skill_id for cs in db.query(CareerSkill).filter(CareerSkill.career_id == c_id).all()
        ]
        if career_skill_ids:
            courses = (
                db.query(Course)
                .join(CourseSkill, CourseSkill.course_id == Course.id)
                .filter(CourseSkill.skill_id.in_(career_skill_ids))
                .distinct()
                .limit(3)
                .all()
            )
            rec["required_courses"] = [
                {"id": str(co.id), "title": co.title, "provider": co.provider, "is_free": co.is_free, "url": co.url}
                for co in courses
            ]
        else:
            rec["required_courses"] = []

    if persist and output["recommendations"]:
        db.query(CareerRecommendation).filter(CareerRecommendation.student_id == profile.id).delete()
        for rec in output["recommendations"]:
            db.add(
                CareerRecommendation(
                    student_id=profile.id,
                    career_id=rec["career_id"],
                    match_score=rec["match_score"],
                    rule_score=rec["rule_score"],
                    ml_score=rec["ml_score"],
                    rag_explanation=rec["rag_explanation"],
                    reasons=rec["reasons"],
                    missing_skills=rec["missing_skills"],
                    score_breakdown=rec["score_breakdown"],
                    engine_version=output["engine_version"],
                )
            )
        db.commit()

    return output


@router.get("")
def get_recommendations(
    top_k: int = Query(default=10, ge=3, le=20),
    language: str = Query(default="en", pattern="^(en|te)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    return _generate_for_profile(db, current_user, profile, language=language, top_k=top_k, persist=True)


@router.post("/generate")
def regenerate_recommendations(
    top_k: int = Query(default=10, ge=3, le=20),
    language: str = Query(default="en", pattern="^(en|te)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    return _generate_for_profile(db, current_user, profile, language=language, top_k=top_k, persist=True)


@router.get("/evaluation-metrics")
def get_evaluation_metrics(k: int = Query(default=5, ge=3, le=10), db: Session = Depends(get_db)):
    branches = db.query(Branch).all()
    candidates_by_branch = {b.code: _build_candidates_for_branch(db, b.id) for b in branches}
    return evaluate_recommender_at_k(candidates_by_branch, k=k)
