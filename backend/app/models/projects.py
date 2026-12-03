"""AI Project Idea Explorer models and student project progress tracking."""

import uuid
from typing import Optional

from sqlalchemy import (
    Boolean,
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


class Project(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "projects"

    title: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(200), unique=True, index=True, nullable=False)
    branch_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    domain: Mapped[str] = mapped_column(
        String(80), index=True, nullable=False
    )  # AI/ML | Data Science | Web Development | Cybersecurity | Cloud | IoT | Core Engineering
    project_type: Mapped[str] = mapped_column(String(40), default="mini", nullable=False)  # mini | final_year
    team_mode: Mapped[str] = mapped_column(String(40), default="Individual or Team", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), default="intermediate", nullable=False, index=True)
    estimated_duration: Mapped[str] = mapped_column(String(60), default="4-6 weeks", nullable=False)
    thumbnail_url: Mapped[str] = mapped_column(String(500), nullable=False)
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False)
    abstract: Mapped[str] = mapped_column(Text, nullable=False)
    real_world_use_case: Mapped[str] = mapped_column(Text, nullable=False)
    objectives: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    technologies: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    software_hardware_requirements: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    prerequisites: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    system_architecture: Mapped[str] = mapped_column(Text, nullable=False)
    database_design: Mapped[str] = mapped_column(Text, nullable=False)
    module_breakdown: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    implementation_steps: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    future_enhancements: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ProjectSkill(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "project_skills"
    __table_args__ = (UniqueConstraint("project_id", "skill_id", name="uq_project_skill"),)

    project_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )


class ProjectCareer(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "project_careers"
    __table_args__ = (UniqueConstraint("project_id", "career_id", name="uq_project_career"),)

    project_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    career_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )


class ProjectResource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "project_resources"

    project_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)  # documentation | github | tutorial | dataset
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class StudentProject(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_projects"
    __table_args__ = (UniqueConstraint("student_id", "project_id", name="uq_student_project"),)

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(32), default="saved", nullable=False
    )  # saved | in_progress | completed
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    github_repo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    presentation_outline: Mapped[Optional[dict]] = mapped_column(JSONType, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
