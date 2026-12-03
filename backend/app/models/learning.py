"""Courses, Learning Roadmaps, Progress tracking, and AI Study Plans."""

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
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import (
    Base,
    GUID,
    JSONType,
    ProvenanceMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Course(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "courses"

    title: Mapped[str] = mapped_column(String(220), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(220), unique=True, index=True, nullable=False)
    provider: Mapped[str] = mapped_column(
        String(80), index=True, nullable=False
    )  # Coursera | edX | NPTEL | SWAYAM | YouTube | freeCodeCamp | Official Docs | NASSCOM FutureSkills
    instructor_or_org: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(String(32), default="beginner", nullable=False, index=True)
    is_free: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    duration_hours: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    topics: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    certificate_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.6, nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="General Engineering", nullable=False)


class CourseSkill(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "course_skills"
    __table_args__ = (UniqueConstraint("course_id", "skill_id", name="uq_course_skill"),)

    course_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )


class LearningRoadmap(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "learning_roadmaps"

    student_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=True, index=True
    )
    career_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_weeks: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    is_template: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class RoadmapStep(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "roadmap_steps"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True
    )
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    level: Mapped[str] = mapped_column(String(32), default="beginner", nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    topics: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    practice_exercises: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    mini_project_idea: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    estimated_hours: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    resource_links: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    skill_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("skills.id", ondelete="SET NULL"), nullable=True
    )
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class StudentLearningProgress(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_learning_progress"
    __table_args__ = (UniqueConstraint("student_id", "course_id", name="uq_student_course_progress"),)

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(32), default="not_started", nullable=False
    )  # not_started | in_progress | completed
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    hours_logged: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class StudyPlan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "study_plans"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    target_career: Mapped[str] = mapped_column(String(150), nullable=False)
    weekly_hours: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    schedule_blocks: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    weekly_goals: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
