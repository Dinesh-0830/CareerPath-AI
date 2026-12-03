"""Career Assessment endpoints: questions, submit/score, retake history & comparison."""

from collections import defaultdict
from typing import Dict, List
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import Assessment, AssessmentAnswer, AssessmentQuestion, CareerRole
from app.models.user import StudentProfile, User
from app.api.routes.students import _ensure_student_profile


router = APIRouter(prefix="/api/assessments", tags=["Assessments"])


class AnswerItem(BaseModel):
    question_id: uuid.UUID
    selected_option_index: int


class AssessmentSubmitRequest(BaseModel):
    answers: List[AnswerItem]


@router.get("/questions")
def list_questions(db: Session = Depends(get_db)):
    questions = (
        db.query(AssessmentQuestion)
        .filter(AssessmentQuestion.is_active == True)  # noqa: E712
        .order_by(AssessmentQuestion.order_index.asc())
        .all()
    )
    return [
        {
            "id": str(q.id),
            "dimension": q.dimension,
            "question_type": q.question_type,
            "prompt": q.prompt,
            "prompt_te": q.prompt_te,
            "options": q.options,
            "order_index": q.order_index,
        }
        for q in questions
    ]


@router.post("/submit")
def submit_assessment(
    payload: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile: StudentProfile = _ensure_student_profile(db, current_user)
    if not payload.answers:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Answers are required.")

    questions_by_id = {
        q.id: q for q in db.query(AssessmentQuestion).filter(AssessmentQuestion.is_active == True).all()  # noqa: E712
    }

    dim_totals: Dict[str, List[float]] = defaultdict(list)
    tag_affinity: Dict[str, float] = defaultdict(float)
    work_env = "Hybrid / Collaborative"
    answer_rows = []

    for ans in payload.answers:
        q = questions_by_id.get(ans.question_id)
        if not q:
            continue
        idx = ans.selected_option_index
        if idx < 0 or idx >= len(q.options):
            continue

        weights = q.weight_map.get(str(idx), {})
        if "work_env" in weights:
            work_env = str(weights["work_env"])

        earned = 75.0
        if q.correct_option_index is not None:
            earned = 100.0 if idx == q.correct_option_index else float(weights.get(q.dimension, 25))
        elif q.dimension in weights:
            earned = float(weights[q.dimension])
        else:
            earned = 80.0

        dim_totals[q.dimension].append(earned)
        for k, v in weights.items():
            if isinstance(v, (int, float)) and k not in {"problem_solving", "analytical", "communication", "coding_preference"}:
                tag_affinity[k] += float(v)

        answer_rows.append((q.id, idx, earned))

    if not answer_rows:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No valid answers provided.")

    dimension_scores = {
        dim: round(sum(vals) / len(vals), 1) for dim, vals in dim_totals.items()
    }
    overall_score = round(
        sum(dimension_scores.values()) / max(len(dimension_scores), 1), 1
    )

    sorted_dims = sorted(dimension_scores.items(), key=lambda x: x[1], reverse=True)
    strengths = [d.replace("_", " ").title() for d, s in sorted_dims if s >= 70][:3]
    improvement_areas = [d.replace("_", " ").title() for d, s in sorted_dims if s < 70][:3]
    if not strengths and sorted_dims:
        strengths = [sorted_dims[0][0].replace("_", " ").title()]

    # Match top careers by tag affinity
    all_careers = db.query(CareerRole).filter(CareerRole.is_active == True).all()  # noqa: E712
    scored_careers = []
    for c in all_careers:
        affinity = sum(tag_affinity.get(tag, 0.0) for tag in (c.domain_tags or []))
        scored_careers.append((c.slug, affinity))
    scored_careers.sort(key=lambda x: x[1], reverse=True)
    suggested_slugs = [slug for slug, _ in scored_careers[:5]]

    prev_count = db.query(Assessment).filter(Assessment.student_id == profile.id).count()
    assessment = Assessment(
        student_id=profile.id,
        attempt_number=prev_count + 1,
        overall_score=overall_score,
        dimension_scores=dimension_scores,
        strengths=strengths,
        improvement_areas=improvement_areas,
        preferred_work_environment=work_env,
        suggested_career_slugs=suggested_slugs,
    )
    db.add(assessment)
    db.flush()

    for q_id, idx, earned in answer_rows:
        db.add(
            AssessmentAnswer(
                assessment_id=assessment.id,
                question_id=q_id,
                selected_option_index=idx,
                score_earned=earned,
            )
        )

    db.commit()
    db.refresh(assessment)
    return _serialize_assessment(db, assessment)


def _serialize_assessment(db: Session, a: Assessment) -> dict:
    careers = (
        db.query(CareerRole)
        .filter(CareerRole.slug.in_(a.suggested_career_slugs or []))
        .all()
    )
    career_map = {c.slug: c.title for c in careers}
    return {
        "id": str(a.id),
        "attempt_number": a.attempt_number,
        "overall_score": a.overall_score,
        "dimension_scores": a.dimension_scores,
        "strengths": a.strengths,
        "improvement_areas": a.improvement_areas,
        "preferred_work_environment": a.preferred_work_environment,
        "suggested_careers": [
            {"slug": slug, "title": career_map.get(slug, slug)}
            for slug in (a.suggested_career_slugs or [])
        ],
        "created_at": a.created_at.isoformat(),
    }


@router.get("/history")
def get_assessment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    attempts = (
        db.query(Assessment)
        .filter(Assessment.student_id == profile.id)
        .order_by(Assessment.attempt_number.desc())
        .all()
    )
    return [_serialize_assessment(db, a) for a in attempts]
