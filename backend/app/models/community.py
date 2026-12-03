"""Notifications, Bookmarks, Mentors, Community Forum, Teams, Placements, News, Audit Logs."""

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


class Notification(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(50), default="info", nullable=False)
    action_url: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)


class Bookmark(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "bookmarks"
    __table_args__ = (
        UniqueConstraint("user_id", "entity_type", "entity_id", name="uq_user_bookmark"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entity_type: Mapped[str] = mapped_column(
        String(40), nullable=False, index=True
    )  # career | course | company | job | project | scholarship
    entity_id: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String(220), nullable=True)


class Mentor(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "mentors"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    headline: Mapped[str] = mapped_column(String(200), nullable=False)
    company: Mapped[str] = mapped_column(String(150), nullable=False)
    years_experience: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    expertise_areas: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    bio: Mapped[str] = mapped_column(Text, nullable=False)
    availability: Mapped[str] = mapped_column(String(120), default="Weekends (IST)", nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_sample: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class ForumPost(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "forum_posts"

    author_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_name: Mapped[str] = mapped_column(String(150), nullable=False)
    branch_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    category: Mapped[str] = mapped_column(String(60), default="Career Advice", nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    upvotes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class ForumComment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "forum_comments"

    post_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("forum_posts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    author_name: Mapped[str] = mapped_column(String(150), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)


class Team(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "teams"

    creator_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    project_topic: Mapped[str] = mapped_column(String(220), nullable=False)
    branch_preference: Mapped[str] = mapped_column(String(100), default="Any Branch", nullable=False)
    needed_skills: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    max_members: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_open: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class TeamMember(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "team_members"
    __table_args__ = (UniqueConstraint("team_id", "user_id", name="uq_team_member"),)

    team_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    member_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_in_team: Mapped[str] = mapped_column(String(80), default="Contributor", nullable=False)


class PlacementStatistic(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "placement_statistics"

    branch_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    academic_year: Mapped[str] = mapped_column(String(20), nullable=False)
    placement_rate_pct: Mapped[float] = mapped_column(Float, nullable=False)
    median_lpa: Mapped[float] = mapped_column(Float, nullable=False)
    highest_lpa: Mapped[float] = mapped_column(Float, nullable=False)
    top_recruiters: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)
    higher_studies_pct: Mapped[float] = mapped_column(Float, default=15.0, nullable=False)


class CareerNews(Base, UUIDPrimaryKeyMixin, TimestampMixin, ProvenanceMixin):
    __tablename__ = "career_news"

    title: Mapped[str] = mapped_column(String(240), nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="Industry Update", nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    published_date: Mapped[str] = mapped_column(String(32), nullable=False)
    relevant_branches: Mapped[list] = mapped_column(JSONType, default=list, nullable=False)


class AuditLog(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_logs"

    actor_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    actor_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    details: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
