"""Interview Preparation & Transparent AI Interview Simulator endpoints."""

import re
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.intelligence import InterviewAttempt, InterviewQuestion
from app.models.user import User


router = APIRouter(prefix="/api/interviews", tags=["Interview Prep"])


class InterviewSubmitRequest(BaseModel):
    question_id: uuid.UUID
    student_answer: str = Field(..., min_length=1, max_length=4000)


@router.get("/questions")
def list_interview_questions(
    category: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(InterviewQuestion)
    if category:
        query = query.filter(InterviewQuestion.category == category)
    if difficulty:
        query = query.filter(InterviewQuestion.difficulty == difficulty.lower())
    if role:
        query = query.filter(InterviewQuestion.career_role.ilike(f"%{role.strip()}%"))

    qs = query.order_by(InterviewQuestion.category.asc(), InterviewQuestion.difficulty.asc()).all()
    return [
        {
            "id": str(q.id),
            "career_role": q.career_role,
            "category": q.category,
            "difficulty": q.difficulty,
            "company_tag": q.company_tag,
            "question_text": q.question_text,
            "options": q.options,
            "correct_option_index": q.correct_option_index,
            "sample_answer": q.sample_answer,
            "expected_key_points": q.expected_key_points,
        }
        for q in qs
    ]


@router.post("/evaluate")
def evaluate_interview_answer(
    payload: InterviewSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    q = db.query(InterviewQuestion).filter(InterviewQuestion.id == payload.question_id).first()
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")

    answer_text = payload.student_answer.strip()
    lower = answer_text.lower()
    words = re.findall(r"\b\w+\b", answer_text)

    key_points = q.expected_key_points or []
    matched_points = [kp for kp in key_points if kp.lower() in lower]
    missed_points = [kp for kp in key_points if kp.lower() not in lower]

    coverage_score = round((len(matched_points) / max(len(key_points), 1)) * 60, 1)
    depth_score = min(25.0, round((len(words) / 45.0) * 25.0, 1))
    structure_score = 15.0 if len(words) >= 18 and ("," in answer_text or "." in answer_text) else 8.0

    total_score = round(min(100.0, coverage_score + depth_score + structure_score), 1)
    rubric = {
        "key_concept_coverage_max_60": coverage_score,
        "technical_depth_max_25": depth_score,
        "clarity_structure_max_15": structure_score,
        "matched_concepts": matched_points,
        "missed_concepts": missed_points,
    }

    if total_score >= 80:
        feedback = "Strong response! You covered the core engineering concepts clearly."
    elif total_score >= 55:
        feedback = f"Good foundation, but strengthen your answer by explicitly addressing: {', '.join(missed_points[:3])}."
    else:
        feedback = f"Needs deeper technical detail. Key concepts to include: {', '.join(missed_points[:4])}."

    attempt = InterviewAttempt(
        student_id=profile.id,
        question_id=q.id,
        student_answer=answer_text,
        score=total_score,
        rubric_breakdown=rubric,
        feedback=feedback,
        improved_answer_suggestion=q.sample_answer,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return {
        "attempt_id": str(attempt.id),
        "score": attempt.score,
        "rubric_breakdown": attempt.rubric_breakdown,
        "feedback": attempt.feedback,
        "improved_answer_suggestion": attempt.improved_answer_suggestion,
        "created_at": attempt.created_at.isoformat(),
    }


@router.get("/history")
def get_interview_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rows = (
        db.query(InterviewAttempt, InterviewQuestion)
        .join(InterviewQuestion, InterviewAttempt.question_id == InterviewQuestion.id)
        .filter(InterviewAttempt.student_id == profile.id)
        .order_by(InterviewAttempt.created_at.desc())
        .all()
    )
    scores = [a.score for a, _ in rows]
    return {
        "total_attempts": len(rows),
        "average_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "attempts": [
            {
                "id": str(a.id),
                "question_text": q.question_text,
                "category": q.category,
                "score": a.score,
                "feedback": a.feedback,
                "created_at": a.created_at.isoformat(),
            }
            for a, q in rows
        ],
    }
