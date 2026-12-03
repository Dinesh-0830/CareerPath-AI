"""Companies, Job Listings, Salary Records, Scholarships, and Higher Studies / Govt Exams."""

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


class Company(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    industry: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    overview: Mapped[str] = mapped_column(Text, nullable=False)
    website_url: Mapped[str] = mapped_column(String(400), nullable=False)
    careers_url: Mapped[str] = mapped_column(String(400), nullable=False)
    locations: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    suitable_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    hiring_roles: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    required_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    eligibility_criteria: Mapped[str] = mapped_column(String(300), nullable=False)
    experience_requirements: Mapped[str] = mapped_column(String(120), default="0-2 Years / Freshers", nullable=False)
    internship_opportunities: Mapped[str] = mapped_column(Text, nullable=False)
    hiring_process: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    interview_prep_resources: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class CompanyCareer(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "company_careers"
    __table_args__ = (UniqueConstraint("company_id", "career_id", name="uq_company_career"),)

    company_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    career_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False, index=True
    )


class JobListing(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "job_listings"

    company_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("companies.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    company_name: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    listing_type: Mapped[str] = mapped_column(String(32), default="job", nullable=False, index=True)  # job | internship
    location: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    work_mode: Mapped[str] = mapped_column(String(50), default="Hybrid", nullable=False)
    experience_level: Mapped[str] = mapped_column(String(80), default="Fresher (0-1 yrs)", nullable=False)
    eligible_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    required_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    eligibility: Mapped[str] = mapped_column(String(300), nullable=False)
    compensation_display: Mapped[str] = mapped_column(String(120), nullable=False)
    application_deadline: Mapped[str] = mapped_column(String(40), nullable=False)
    apply_url: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class JobApplication(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Tracks a student's application status for a job or internship listing."""

    __tablename__ = "job_applications"
    __table_args__ = (UniqueConstraint("student_id", "job_id", name="uq_student_job_app"),)

    student_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("job_listings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(32), default="applied", nullable=False
    )  # saved | applied | shortlisted | rejected | offer
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class SalaryRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "salary_records"

    career_role: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    branch_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    experience_band: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    location: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    region_scope: Mapped[str] = mapped_column(String(32), default="domestic", nullable=False)  # domestic | international
    currency: Mapped[str] = mapped_column(String(16), default="INR", nullable=False)
    salary_period: Mapped[str] = mapped_column(String(32), default="annual", nullable=False)
    min_amount: Mapped[float] = mapped_column(Float, nullable=False)
    median_amount: Mapped[float] = mapped_column(Float, nullable=False)
    max_amount: Mapped[float] = mapped_column(Float, nullable=False)
    is_estimate: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Scholarship(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "scholarships"

    name: Mapped[str] = mapped_column(String(220), index=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)  # Merit | Government | International | Need-based
    eligible_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    eligibility_summary: Mapped[str] = mapped_column(Text, nullable=False)
    benefit_amount: Mapped[str] = mapped_column(String(150), nullable=False)
    deadline: Mapped[str] = mapped_column(String(60), nullable=False)
    official_url: Mapped[str] = mapped_column(String(500), nullable=False)


class Exam(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "exams"

    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(60), index=True, nullable=False)  # higher_studies | government_jobs
    sub_category: Mapped[str] = mapped_column(String(80), nullable=False)  # M.Tech | MS | MBA | GATE | PSU | UPSC | SSC | Banking | State Engg
    conducting_body: Mapped[str] = mapped_column(String(180), nullable=False)
    eligible_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    eligibility: Mapped[str] = mapped_column(Text, nullable=False)
    exam_pattern: Mapped[str] = mapped_column(Text, nullable=False)
    application_timeline: Mapped[str] = mapped_column(String(200), nullable=False)
    preparation_resources: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    official_url: Mapped[str] = mapped_column(String(500), nullable=False)
