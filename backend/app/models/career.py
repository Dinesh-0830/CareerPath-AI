"""Career categories, roles, branch mappings, skills, recommendations, and assessments."""

import uuid
from typing import Optional

from sqlalchemy import (
    Boolean,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    Base,
    GUID,
    JSONType,
    ProvenanceMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class CareerCategory(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "career_categories"

    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    icon: Mapped[str] = mapped_column(String(50), default="Briefcase", nullable=False)


class CareerRole(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "career_roles"

    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("career_categories.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    responsibilities: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    soft_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    programming_languages: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    tools_technologies: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    educational_qualifications: Mapped[str] = mapped_column(String(300), nullable=False)
    recommended_certifications: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    experience_level: Mapped[str] = mapped_column(String(80), default="Entry-Level / Fresher", nullable=False)
    salary_min_lpa: Mapped[float] = mapped_column(Float, default=4.0, nullable=False)
    salary_max_lpa: Mapped[float] = mapped_column(Float, default=14.0, nullable=False)
    salary_location_context: Mapped[str] = mapped_column(String(150), default="India (Major Tech Hubs)", nullable=False)
    growth_outlook: Mapped[str] = mapped_column(Text, nullable=False)
    domain_tags: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    category: Mapped[Optional["CareerCategory"]] = relationship()


class BranchCareer(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "branch_careers"
    __table_args__ = (UniqueConstraint("branch_id", "career_id", name="uq_branch_career"),)

    branch_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("branches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    career_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    relevance_score: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CareerSkill(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "career_skills"
    __table_args__ = (UniqueConstraint("career_id", "skill_id", name="uq_career_skill"),)

    career_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    required_level: Mapped[str] = mapped_column(
        String(32), default="intermediate", nullable=False
    )  # beginner | intermediate | advanced
    importance_weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CareerRecommendation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "career_recommendations"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    career_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    rule_score: Mapped[float] = mapped_column(Float, nullable=False)
    ml_score: Mapped[float] = mapped_column(Float, nullable=False)
    rag_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    reasons: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    missing_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    score_breakdown: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    engine_version: Mapped[str] = mapped_column(String(50), default="hybrid-v1.0", nullable=False)


class AssessmentQuestion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessment_questions"

    dimension: Mapped[str] = mapped_column(
        String(60), nullable=False, index=True
    )  # technical_interest | problem_solving | analytical | coding_preference | communication | work_environment | aptitude
    question_type: Mapped[str] = mapped_column(String(40), default="mcq", nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    prompt_te: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    options: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    correct_option_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    weight_map: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Assessment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessments"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    dimension_scores: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    strengths: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    improvement_areas: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    preferred_work_environment: Mapped[str] = mapped_column(String(120), default="Hybrid / Collaborative", nullable=False)
    suggested_career_slugs: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class AssessmentAnswer(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessment_answers"

    assessment_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("assessment_questions.id", ondelete="CASCADE"), nullable=False
    )
    selected_option_index: Mapped[int] = mapped_column(Integer, nullable=False)
    score_earned: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
