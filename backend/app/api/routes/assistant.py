"""CareerPath AI Assistant (Hybrid RAG + LLM Chatbot) endpoints supporting English, Telugu & Mixed Tenglish."""

from typing import Any, Dict, List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from ai_engine.rag_assistant import generate_rag_chat_response
from app.api.routes.students import _ensure_student_profile
from app.core.config import get_settings
from app.core.security import get_current_user
from app.db.base import utcnow
from app.db.session import get_db
from app.models.career import Assessment, BranchCareer, CareerRole
from app.models.intelligence import ChatbotConversation, ChatbotMessage
from app.models.learning import Course, LearningRoadmap
from app.models.opportunities import Company, Exam, JobListing, SalaryRecord, Scholarship
from app.models.projects import Project
from app.models.user import Branch, Skill, StudentInterest, StudentSkill, User


router = APIRouter(prefix="/api/assistant", tags=["AI Career Assistant"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[uuid.UUID] = None
    language: str = Field(default="en", pattern="^(en|te|auto)$")

    @field_validator("message")
    @classmethod
    def reject_blank_message(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace.")
        return stripped


class NewConversationRequest(BaseModel):
    title: Optional[str] = Field(default="New Career Chat", max_length=180)
    language: str = Field(default="en", pattern="^(en|te|auto)$")


class PreviewMessage(BaseModel):
    sender: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=2000)


class PreviewChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field(default="auto", pattern="^(en|te|auto)$")
    history: List[PreviewMessage] = Field(default_factory=list, max_length=8)

    @field_validator("message")
    @classmethod
    def reject_blank_preview_message(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace.")
        return stripped


SUGGESTED_QUESTIONS = {
    "en": [
        "I am a 3rd-year ECE student. I know C and Python. What career is suitable for me?",
        "What career options and roadmaps are available for CSE Data Science?",
        "Which projects should I build for my target role?",
        "Compare GATE / PSU options vs private placements for Mechanical Engineering",
        "How can I improve my resume and prepare for technical interviews?",
        "What salary package and companies can I expect as a fresher?",
    ],
    "te": [
        "నా బ్రాంచ్‌కు ఏ కెరీర్ అవకాశాలు ఉన్నాయి?",
        "నేను ఏ ప్రోగ్రామింగ్ లాంగ్వేజ్‌తో ప్రారంభించాలి?",
        "ఈ వారం నేను ఏమి నేర్చుకోవాలి?",
        "నేను ఏ ప్రాజెక్ట్ నిర్మించాలి?",
        "నా రెజ్యూమ్ మరియు ఇంటర్వ్యూ తయారీని ఎలా మెరుగుపరచాలి?",
        "GATE లేదా ప్రభుత్వ ఉద్యోగాలకు ఎలా సిద్ధం కావాలి?",
    ],
}


def _build_knowledge_docs(db: Session) -> List[Dict[str, Any]]:
    """Aggregate grounded career, course, project, company, job, salary, and exam knowledge from DB."""
    docs: List[Dict[str, Any]] = []

    branches = db.query(Branch).filter(Branch.is_active == True).all()  # noqa: E712
    branch_code_by_id = {b.id: b.code for b in branches}
    for b in branches:
        docs.append(
            {
                "title": f"{b.name} ({b.code})",
                "category": "B.Tech Branch",
                "branches": [b.code],
                "content": f"{b.description} Core focus: {b.core_focus}.",
                "reference": f"Career Explorer ({b.code})",
            }
        )

    career_branch_map: Dict[uuid.UUID, List[str]] = {}
    for bc in db.query(BranchCareer).all():
        code = branch_code_by_id.get(bc.branch_id)
        if code:
            career_branch_map.setdefault(bc.career_id, []).append(code)

    roles = db.query(CareerRole).filter(CareerRole.is_active == True).all()  # noqa: E712
    role_title_by_id = {r.id: r.title for r in roles}
    for c in roles:
        langs = ", ".join(c.programming_languages or [])
        tools = ", ".join(c.tools_technologies or [])
        certs = ", ".join(c.recommended_certifications or [])
        linked_branches = career_branch_map.get(c.id, ["ALL"])
        docs.append(
            {
                "title": c.title,
                "category": "Career Role",
                "branches": linked_branches,
                "content": (
                    f"{c.summary} Suitable branches: {', '.join(linked_branches)}. "
                    f"Languages: {langs or 'Role-specific'}. Tools: {tools}. "
                    f"Certifications: {certs or 'Optional'}. "
                    f"Fresher Salary: {c.salary_min_lpa}-{c.salary_max_lpa} LPA ({c.salary_location_context}). "
                    f"Growth: {c.growth_outlook}"
                ),
                "reference": f"Career Explorer / {c.slug}",
            }
        )

    for rmap in db.query(LearningRoadmap).filter(LearningRoadmap.is_template == True).limit(30).all():  # noqa: E712
        role_name = role_title_by_id.get(rmap.career_id, rmap.title)
        docs.append(
            {
                "title": rmap.title,
                "category": "Learning Roadmap",
                "branches": career_branch_map.get(rmap.career_id, ["ALL"]),
                "content": f"Roadmap for {role_name} ({rmap.estimated_weeks} weeks): {rmap.description}",
                "reference": "Learning Navigator",
            }
        )

    for course in db.query(Course).limit(30).all():
        docs.append(
            {
                "title": course.title,
                "category": f"Course ({course.provider})",
                "branches": ["ALL"],
                "content": (
                    f"{course.description} Level: {course.level}, Duration: {course.duration_hours} hrs, "
                    f"{'Free' if course.is_free else 'Paid'}. Topics: {', '.join(course.topics or [])}."
                ),
                "reference": course.url,
            }
        )

    for comp in db.query(Company).limit(25).all():
        docs.append(
            {
                "title": comp.name,
                "category": "Company",
                "branches": comp.suitable_branches or ["ALL"],
                "content": (
                    f"{comp.industry}. {comp.overview[:160]} Branches: {', '.join(comp.suitable_branches or [])}. "
                    f"Roles: {', '.join(comp.hiring_roles or [])}. Skills: {', '.join(comp.required_skills or [])}. "
                    f"Hiring process: {' -> '.join(comp.hiring_process or [])}."
                ),
                "reference": comp.careers_url,
            }
        )

    for job in db.query(JobListing).filter(JobListing.is_active == True).limit(20).all():  # noqa: E712
        docs.append(
            {
                "title": f"{job.title} at {job.company_name}",
                "category": f"Job / {job.listing_type.title()}",
                "branches": job.eligible_branches or ["ALL"],
                "content": (
                    f"Type: {job.listing_type}, Location: {job.location} ({job.work_mode}), "
                    f"Compensation: {job.compensation_display}. Skills: {', '.join(job.required_skills or [])}. "
                    f"Eligibility: {job.eligibility}"
                ),
                "reference": job.apply_url,
            }
        )

    for proj in db.query(Project).limit(45).all():
        docs.append(
            {
                "title": proj.title,
                "category": f"Project ({proj.branch_code})",
                "branches": [proj.branch_code],
                "content": (
                    f"{proj.project_type.replace('_', ' ').title()} project ({proj.difficulty}, {proj.estimated_duration}) "
                    f"in {proj.domain}. {proj.problem_statement} Tech: {', '.join(proj.technologies or [])}."
                ),
                "reference": f"Project Explorer / {proj.slug}",
            }
        )

    for sal in db.query(SalaryRecord).limit(25).all():
        docs.append(
            {
                "title": f"{sal.career_role} Salary ({sal.experience_band})",
                "category": "Salary",
                "branches": [sal.branch_code],
                "content": (
                    f"{sal.career_role} ({sal.branch_code}) in {sal.location}: "
                    f"{sal.min_amount}-{sal.max_amount} (median {sal.median_amount}) {sal.currency} ({sal.salary_period})."
                ),
                "reference": "Salary Intelligence",
            }
        )

    for ex in db.query(Exam).limit(15).all():
        docs.append(
            {
                "title": ex.name,
                "category": f"Exam / {ex.category.replace('_', ' ').title()}",
                "branches": ex.eligible_branches or ["ALL"],
                "content": (
                    f"Conducted by {ex.conducting_body} ({ex.sub_category}). Eligibility: {ex.eligibility} "
                    f"Pattern: {ex.exam_pattern[:160]} Timeline: {ex.application_timeline}."
                ),
                "reference": ex.official_url,
            }
        )

    for sch in db.query(Scholarship).limit(10).all():
        docs.append(
            {
                "title": sch.name,
                "category": "Scholarship",
                "branches": sch.eligible_branches or ["ALL"],
                "content": f"Provider: {sch.provider}. Benefit: {sch.benefit_amount}. {sch.eligibility_summary}",
                "reference": sch.official_url,
            }
        )

    return docs


def _build_student_context(db: Session, current_user: User, profile: Any) -> Dict[str, Any]:
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    skills = [
        f"{sk.name} ({ss.proficiency_level})"
        for ss, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    ]
    interests = [
        row.interest_name
        for row in db.query(StudentInterest).filter(StudentInterest.student_id == profile.id).all()
    ]
    latest_assessment = (
        db.query(Assessment)
        .filter(Assessment.student_id == profile.id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    return {
        "name": current_user.full_name,
        "branch_code": branch.code if branch else "CSE",
        "branch_name": branch.name if branch else "Computer Science & Engineering",
        "current_year": profile.current_year,
        "graduation_year": profile.graduation_year,
        "cgpa": profile.cgpa_or_percentage,
        "skills": skills,
        "programming_languages": profile.programming_languages or [],
        "interests": interests,
        "preferred_roles": profile.preferred_job_roles or [],
        "preferred_locations": profile.preferred_locations or [],
        "career_goals": profile.career_goals or "",
        "certifications": profile.certifications or [],
        "projects_summary": profile.projects_summary or [],
        "internship_experience": profile.internship_experience or [],
        "assessment_strengths": latest_assessment.strengths if latest_assessment else [],
        "assessment_gaps": latest_assessment.improvement_areas if latest_assessment else [],
    }


def _serialize_conversation(db: Session, conv: ChatbotConversation) -> Dict[str, Any]:
    msgs = (
        db.query(ChatbotMessage)
        .filter(ChatbotMessage.conversation_id == conv.id)
        .order_by(ChatbotMessage.created_at.asc())
        .all()
    )
    return {
        "id": str(conv.id),
        "title": conv.title,
        "language": conv.language,
        "updated_at": conv.updated_at.isoformat() if conv.updated_at else conv.created_at.isoformat(),
        "messages": [
            {
                "id": str(m.id),
                "sender": m.sender,
                "content": m.content,
                "sources": m.sources or [],
                "is_ai_generated": m.is_ai_generated,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
    }


@router.get("/status")
def assistant_status(db: Session = Depends(get_db)):
    settings = get_settings()
    has_openai = bool((settings.OPENAI_API_KEY or "").strip())
    has_gemini = bool((settings.GEMINI_API_KEY or "").strip())
    ai_mode = (
        f"openai:{settings.OPENAI_MODEL}"
        if has_openai
        else (f"gemini:{settings.GEMINI_MODEL}" if has_gemini else "local_hybrid_rag_fallback")
    )
    return {
        "ai_mode": ai_mode,
        "external_llm_configured": has_openai or has_gemini,
        "languages_supported": ["en", "te", "mixed"],
        "knowledge_counts": {
            "branches": db.query(Branch).count(),
            "careers": db.query(CareerRole).count(),
            "courses": db.query(Course).count(),
            "projects": db.query(Project).count(),
            "companies": db.query(Company).count(),
            "exams": db.query(Exam).count(),
        },
    }


@router.get("/suggestions")
def get_suggestions(language: str = "en"):
    return {"questions": SUGGESTED_QUESTIONS.get(language, SUGGESTED_QUESTIONS["en"])}


@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    convs = (
        db.query(ChatbotConversation)
        .filter(ChatbotConversation.student_id == profile.id)
        .order_by(ChatbotConversation.updated_at.desc())
        .all()
    )
    return [_serialize_conversation(db, conv) for conv in convs]


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: NewConversationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    conv = ChatbotConversation(
        student_id=profile.id,
        title=(payload.title or "New Career Chat").strip() or "New Career Chat",
        language=payload.language,
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return _serialize_conversation(db, conv)


@router.post("/conversations/{conversation_id}/clear")
def clear_conversation_messages(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    conv = (
        db.query(ChatbotConversation)
        .filter(ChatbotConversation.id == conversation_id, ChatbotConversation.student_id == profile.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.query(ChatbotMessage).filter(ChatbotMessage.conversation_id == conv.id).delete()
    conv.title = "New Career Chat"
    conv.updated_at = utcnow()
    db.commit()
    db.refresh(conv)
    return _serialize_conversation(db, conv)


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    conv = (
        db.query(ChatbotConversation)
        .filter(ChatbotConversation.id == conversation_id, ChatbotConversation.student_id == profile.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"deleted": True, "conversation_id": str(conversation_id)}


@router.delete("/conversations")
def clear_all_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    convs = db.query(ChatbotConversation).filter(ChatbotConversation.student_id == profile.id).all()
    count = len(convs)
    for conv in convs:
        db.delete(conv)
    db.commit()
    return {"deleted_count": count}


@router.post("/chat")
def chat_with_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    student_context = _build_student_context(db, current_user, profile)

    conv = None
    if payload.conversation_id:
        conv = (
            db.query(ChatbotConversation)
            .filter(ChatbotConversation.id == payload.conversation_id, ChatbotConversation.student_id == profile.id)
            .first()
        )
    if not conv:
        conv = ChatbotConversation(
            student_id=profile.id,
            title=payload.message[:65],
            language=payload.language,
        )
        db.add(conv)
        db.flush()
    elif conv.title in ("New Career Chat", "Career Guidance Session", ""):
        conv.title = payload.message[:65]

    prior_msgs = (
        db.query(ChatbotMessage)
        .filter(ChatbotMessage.conversation_id == conv.id)
        .order_by(ChatbotMessage.created_at.asc())
        .all()
    )
    history = [{"sender": m.sender, "content": m.content} for m in prior_msgs[-10:]]

    user_msg = ChatbotMessage(
        conversation_id=conv.id,
        sender="user",
        content=payload.message,
        sources=[],
        is_ai_generated=False,
    )
    db.add(user_msg)

    knowledge_docs = _build_knowledge_docs(db)
    rag = generate_rag_chat_response(
        user_message=payload.message,
        student_context=student_context,
        knowledge_docs=knowledge_docs,
        language=payload.language,
        conversation_history=history,
    )

    ai_msg = ChatbotMessage(
        conversation_id=conv.id,
        sender="assistant",
        content=rag["answer"],
        sources=rag["sources"],
        is_ai_generated=True,
    )
    db.add(ai_msg)
    conv.updated_at = utcnow()
    if rag.get("detected_language") in ("en", "te"):
        conv.language = rag["detected_language"]
    db.commit()
    db.refresh(ai_msg)

    return {
        "conversation_id": str(conv.id),
        "title": conv.title,
        "reply": {
            "id": str(ai_msg.id),
            "sender": "assistant",
            "content": ai_msg.content,
            "sources": ai_msg.sources,
            "is_ai_generated": True,
            "created_at": ai_msg.created_at.isoformat(),
            "detected_language": rag.get("detected_language", "en"),
            "topic_intent": rag.get("topic_intent", []),
            "ai_mode": rag.get("ai_mode", "local_hybrid_rag_fallback"),
            "used_fallback": rag.get("used_fallback", True),
            "next_steps": rag.get("next_steps", []),
        },
    }


@router.post("/preview-chat")
def preview_chat_assistant(
    payload: PreviewChatRequest,
    db: Session = Depends(get_db),
):
    """Public demo chat endpoint for the Landing Page interactive AI Assistant preview."""
    knowledge_docs = _build_knowledge_docs(db)
    history = [{"sender": m.sender, "content": m.content} for m in payload.history[-6:]]
    rag = generate_rag_chat_response(
        user_message=payload.message,
        student_context={
            "branch_code": "CSE",
            "current_year": 3,
            "skills": [],
            "career_goals": "",
            "preferred_roles": [],
        },
        knowledge_docs=knowledge_docs,
        language=payload.language,
        conversation_history=history,
    )
    return {
        "reply": {
            "id": str(uuid.uuid4()),
            "sender": "assistant",
            "content": rag["answer"],
            "sources": rag["sources"],
            "is_ai_generated": True,
            "detected_language": rag.get("detected_language", "en"),
            "ai_mode": rag.get("ai_mode", "local_hybrid_rag_fallback"),
            "used_fallback": rag.get("used_fallback", True),
            "next_steps": rag.get("next_steps", []),
        }
    }
