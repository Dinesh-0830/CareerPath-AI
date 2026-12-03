"""Advanced expansion SQLAlchemy models covering all 23 additional CareerPath AI features."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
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


class CareerTwin(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "career_twins"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    readiness_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    profile_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    strengths: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    missing_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    improvement_areas: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    pathway_simulations: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    snapshot_metrics: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)


class MockInterviewSession(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "mock_interview_sessions"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role_title: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False)  # Technical | HR | Aptitude | Coding
    difficulty: Mapped[str] = mapped_column(String(32), default="intermediate", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)  # active | completed
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    questions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class MockInterviewTurn(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "mock_interview_turns"

    session_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("mock_interview_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    turn_order: Mapped[int] = mapped_column(Integer, nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_points: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    student_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    strengths: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    suggested_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class GeneratedResume(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "generated_resumes"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    template_name: Mapped[str] = mapped_column(
        String(50), default="modern_navy", nullable=False
    )  # modern_navy | classic_ats | executive_minimal
    target_career_slug: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    sections_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    ats_suggestions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class CodingChallenge(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "coding_challenges"

    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, index=True)
    language: Mapped[str] = mapped_column(
        String(32), nullable=False, index=True
    )  # python | java | c | cpp | sql
    topic: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    difficulty: Mapped[str] = mapped_column(
        String(32), default="beginner", nullable=False, index=True
    )  # beginner | intermediate | advanced
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False)
    starter_code: Mapped[str] = mapped_column(Text, nullable=False)
    sample_input: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sample_output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    test_cases: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    sql_setup_script: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hints: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class CodingSubmission(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "coding_submissions"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    challenge_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("coding_challenges.id", ondelete="CASCADE"), nullable=False, index=True
    )
    language: Mapped[str] = mapped_column(String(32), nullable=False)
    code: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # passed | failed | error | simulated
    passed_tests: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_tests: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    execution_output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    execution_mode: Mapped[str] = mapped_column(String(64), default="sandbox", nullable=False)


class GitHubAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "github_analyses"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    github_username: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    profile_data: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    repo_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    languages_breakdown: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    readme_quality_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    portfolio_completeness_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    diversity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    career_relevance: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    suggestions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    source_status: Mapped[str] = mapped_column(String(40), default="github_api", nullable=False)


class Hackathon(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "hackathons"

    title: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    organizer: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(
        String(60), default="hackathon", nullable=False, index=True
    )  # hackathon | coding_competition | innovation_challenge | college_event
    mode: Mapped[str] = mapped_column(String(32), default="online", nullable=False)  # online | offline | hybrid
    location: Mapped[str] = mapped_column(String(150), default="Pan-India / Online", nullable=False)
    eligible_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    eligibility: Mapped[str] = mapped_column(String(300), nullable=False)
    team_size: Mapped[str] = mapped_column(String(60), default="1-4 Members", nullable=False)
    registration_deadline: Mapped[str] = mapped_column(String(40), nullable=False)
    official_url: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class HackathonBookmark(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "hackathon_bookmarks"
    __table_args__ = (UniqueConstraint("student_id", "hackathon_id", name="uq_student_hackathon_bm"),)

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    hackathon_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("hackathons.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reminder_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class TeamTask(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "team_tasks"

    team_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    assignee_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    deadline: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    priority: Mapped[str] = mapped_column(String(24), default="medium", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="todo", nullable=False)  # todo | in_progress | done


class TeamResource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "team_resources"

    team_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(40), default="link", nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    added_by: Mapped[str] = mapped_column(String(150), nullable=False)


class JobDescriptionAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "job_description_analyses"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    extracted_role: Mapped[str] = mapped_column(String(180), nullable=False)
    required_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    preferred_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    qualifications: Mapped[str] = mapped_column(Text, default="", nullable=False)
    experience_req: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    responsibilities: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    tools: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    missing_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    resume_suggestions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class ProjectEvaluation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "project_evaluations"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    documentation_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    github_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    repo_inspected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    overall_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    criteria_scores: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    strengths: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    improvements: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    future_enhancements: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class DailyTask(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "daily_tasks"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="Skill Study", nullable=False)
    scheduled_date: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    deadline: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    priority: Mapped[str] = mapped_column(String(24), default="medium", nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rescheduled_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class MentorBooking(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "mentor_bookings"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("mentors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_date: Mapped[str] = mapped_column(String(20), nullable=False)
    time_slot: Mapped[str] = mapped_column(String(60), nullable=False)
    topic: Mapped[str] = mapped_column(String(240), nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="confirmed", nullable=False
    )  # confirmed | completed | cancelled
    student_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class AchievementPassport(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "achievement_passports"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    public_slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    headline: Mapped[str] = mapped_column(String(220), default="B.Tech Engineering Portfolio", nullable=False)
    show_academics: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_projects: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_certifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_internships: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    competitions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    milestones: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class ProgressShare(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "progress_shares"

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    share_token: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    viewer_label: Mapped[str] = mapped_column(String(150), nullable=False)
    viewer_role: Mapped[str] = mapped_column(String(32), default="faculty", nullable=False)  # parent | faculty
    permissions: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class CareerDemandRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "career_demand_records"

    career_role: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    branch_code: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    demand_index: Mapped[int] = mapped_column(Integer, default=75, nullable=False)  # 1..100
    yoy_growth_pct: Mapped[float] = mapped_column(Float, default=12.0, nullable=False)
    top_locations: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    emerging_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    frequent_jd_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    industry_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
