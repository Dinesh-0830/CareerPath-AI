"""Resume analyzer, interview prep, AI career assistant chatbot, and AI feedback models."""

import uuid
from typing import Optional

from sqlalchemy import (
    Boolean,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import (
    Base,
    GUID,
    JSONType,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Resume(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resumes"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(80), default="application/pdf", nullable=False)
    extracted_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ResumeAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resume_analyses"

    resume_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_career_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="SET NULL"), nullable=True
    )
    target_role_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    completeness_score: Mapped[float] = mapped_column(Float, nullable=False)
    ats_score: Mapped[float] = mapped_column(Float, nullable=False)
    scoring_criteria: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    parsed_info: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    detected_sections: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    missing_sections: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    missing_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    grammar_suggestions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    improvement_suggestions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    suggested_projects: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class ResumeSkill(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resume_skills"

    resume_analysis_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("resume_analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    matched_skill_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("skills.id", ondelete="SET NULL"), nullable=True
    )
    confidence: Mapped[float] = mapped_column(Float, default=0.9, nullable=False)


class InterviewQuestion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "interview_questions"

    career_role: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    category: Mapped[str] = mapped_column(
        String(60), index=True, nullable=False
    )  # Technical | HR | Coding | Aptitude | SQL | Data Science | ML | Core Engineering
    difficulty: Mapped[str] = mapped_column(String(32), default="medium", nullable=False, index=True)
    company_tag: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_key_points: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    sample_answer: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[Optional[list]] = mapped_column(JSONType, nullable=True)  # for quiz mode
    correct_option_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class InterviewAttempt(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "interview_attempts"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("interview_questions.id", ondelete="CASCADE"), nullable=False
    )
    student_answer: Mapped[str] = mapped_column(Text, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    rubric_breakdown: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    improved_answer_suggestion: Mapped[str] = mapped_column(Text, nullable=False)


class ChatbotConversation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "chatbot_conversations"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), default="Career Guidance Session", nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)


class ChatbotMessage(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "chatbot_messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("chatbot_conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sender: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sources: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AIFeedback(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "ai_feedback"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    feature_area: Mapped[str] = mapped_column(
        String(80), nullable=False, index=True
    )  # recommendation | chatbot | resume | interview | project
    target_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1..5
    is_helpful: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
