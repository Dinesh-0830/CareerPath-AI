"""Community Forum, Project Team Finder, Bookmarks, Placement Analytics, News, and AI Feedback endpoints."""

from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.community import (
    Bookmark,
    CareerNews,
    ForumComment,
    ForumPost,
    PlacementStatistic,
    Team,
    TeamMember,
)
from app.models.intelligence import AIFeedback
from app.models.user import User


router = APIRouter(prefix="/api/community", tags=["Community & Ecosystem"])


class PostCreate(BaseModel):
    branch_code: Optional[str] = None
    category: str = Field(default="Career Advice", max_length=60)
    title: str = Field(..., min_length=4, max_length=220)
    content: str = Field(..., min_length=10, max_length=4000)
    tags: List[str] = Field(default_factory=list)


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=2, max_length=2000)


class TeamCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    project_topic: str = Field(..., min_length=4, max_length=220)
    branch_preference: str = Field(default="Any Branch", max_length=100)
    needed_skills: List[str] = Field(default_factory=list)
    max_members: int = Field(default=4, ge=2, le=8)
    description: str = Field(..., min_length=10, max_length=2000)


class BookmarkCreate(BaseModel):
    entity_type: str = Field(..., pattern="^(career|course|company|job|project|scholarship)$")
    entity_id: str = Field(..., min_length=1, max_length=80)
    title: str = Field(..., min_length=1, max_length=220)
    subtitle: Optional[str] = None


class AIFeedbackCreate(BaseModel):
    feature_area: str = Field(..., pattern="^(recommendation|chatbot|resume|interview|project)$")
    target_id: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    is_helpful: bool = True
    comment: Optional[str] = Field(default=None, max_length=1000)


@router.get("/posts")
def list_forum_posts(
    branch: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(ForumPost)
    if branch:
        query = query.filter(ForumPost.branch_code == branch.upper())
    posts = query.order_by(ForumPost.created_at.desc()).all()
    out = []
    for p in posts:
        comments = (
            db.query(ForumComment)
            .filter(ForumComment.post_id == p.id)
            .order_by(ForumComment.created_at.asc())
            .all()
        )
        out.append(
            {
                "id": str(p.id),
                "author_name": p.author_name,
                "branch_code": p.branch_code,
                "category": p.category,
                "title": p.title,
                "content": p.content,
                "tags": p.tags,
                "upvotes": p.upvotes,
                "created_at": p.created_at.isoformat(),
                "comments": [
                    {
                        "id": str(c.id),
                        "author_name": c.author_name,
                        "content": c.content,
                        "created_at": c.created_at.isoformat(),
                    }
                    for c in comments
                ],
            }
        )
    return out


@router.post("/posts", status_code=status.HTTP_201_CREATED)
def create_forum_post(
    payload: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = ForumPost(
        author_id=current_user.id,
        author_name=current_user.full_name,
        branch_code=payload.branch_code.upper() if payload.branch_code else None,
        category=payload.category,
        title=payload.title,
        content=payload.content,
        tags=payload.tags,
        upvotes=1,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return {"id": str(post.id), "title": post.title}


@router.post("/posts/{post_id}/upvote")
def upvote_post(post_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    post.upvotes += 1
    db.commit()
    return {"id": str(post.id), "upvotes": post.upvotes}


@router.post("/posts/{post_id}/comments", status_code=status.HTTP_201_CREATED)
def add_comment(
    post_id: uuid.UUID,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    comment = ForumComment(
        post_id=post.id,
        author_id=current_user.id,
        author_name=current_user.full_name,
        content=payload.content,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return {"id": str(comment.id), "author_name": comment.author_name, "content": comment.content}


@router.get("/teams")
def list_teams(db: Session = Depends(get_db)):
    teams = db.query(Team).order_by(Team.created_at.desc()).all()
    out = []
    for t in teams:
        members = db.query(TeamMember).filter(TeamMember.team_id == t.id).all()
        out.append(
            {
                "id": str(t.id),
                "name": t.name,
                "project_topic": t.project_topic,
                "branch_preference": t.branch_preference,
                "needed_skills": t.needed_skills,
                "max_members": t.max_members,
                "current_members": len(members) + 1,
                "members": [m.member_name for m in members],
                "description": t.description,
                "is_open": t.is_open,
            }
        )
    return out


@router.post("/teams", status_code=status.HTTP_201_CREATED)
def create_team(
    payload: TeamCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    team = Team(
        creator_id=current_user.id,
        name=payload.name,
        project_topic=payload.project_topic,
        branch_preference=payload.branch_preference,
        needed_skills=payload.needed_skills,
        max_members=payload.max_members,
        description=payload.description,
        is_open=True,
    )
    db.add(team)
    db.commit()
    db.refresh(team)
    return {"id": str(team.id), "name": team.name}


@router.post("/teams/{team_id}/join")
def join_team(
    team_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team or not team.is_open:
        raise HTTPException(status_code=404, detail="Team not found or closed.")
    existing = (
        db.query(TeamMember)
        .filter(TeamMember.team_id == team.id, TeamMember.user_id == current_user.id)
        .first()
    )
    if existing:
        return {"message": "Already a member of this team."}
    count = db.query(TeamMember).filter(TeamMember.team_id == team.id).count()
    if count + 1 >= team.max_members:
        raise HTTPException(status_code=400, detail="Team is already full.")
    db.add(
        TeamMember(
            team_id=team.id,
            user_id=current_user.id,
            member_name=current_user.full_name,
            role_in_team="Contributor",
        )
    )
    db.commit()
    return {"message": f"Joined team {team.name}!"}


@router.get("/bookmarks")
def list_bookmarks(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bms = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.id)
        .order_by(Bookmark.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(b.id),
            "entity_type": b.entity_type,
            "entity_id": b.entity_id,
            "title": b.title,
            "subtitle": b.subtitle,
        }
        for b in bms
    ]


@router.post("/bookmarks")
def create_bookmark(
    payload: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Bookmark)
        .filter(
            Bookmark.user_id == current_user.id,
            Bookmark.entity_type == payload.entity_type,
            Bookmark.entity_id == payload.entity_id,
        )
        .first()
    )
    if existing:
        return {"id": str(existing.id), "title": existing.title}
    bm = Bookmark(user_id=current_user.id, **payload.model_dump())
    db.add(bm)
    db.commit()
    db.refresh(bm)
    return {"id": str(bm.id), "title": bm.title}


@router.delete("/bookmarks/{bookmark_id}")
def delete_bookmark(
    bookmark_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bm = db.query(Bookmark).filter(Bookmark.id == bookmark_id, Bookmark.user_id == current_user.id).first()
    if not bm:
        raise HTTPException(status_code=404, detail="Bookmark not found.")
    db.delete(bm)
    db.commit()
    return {"message": "Bookmark removed."}


@router.get("/placements")
def list_placement_stats(db: Session = Depends(get_db)):
    rows = db.query(PlacementStatistic).order_by(PlacementStatistic.median_lpa.desc()).all()
    return [
        {
            "id": str(r.id),
            "branch_code": r.branch_code,
            "academic_year": r.academic_year,
            "placement_rate_pct": r.placement_rate_pct,
            "median_lpa": r.median_lpa,
            "highest_lpa": r.highest_lpa,
            "top_recruiters": r.top_recruiters,
            "higher_studies_pct": r.higher_studies_pct,
            "data_status": r.data_status,
            "source_name": r.source_name,
        }
        for r in rows
    ]


@router.get("/news")
def list_career_news(db: Session = Depends(get_db)):
    rows = db.query(CareerNews).order_by(CareerNews.published_date.desc()).all()
    return [
        {
            "id": str(r.id),
            "title": r.title,
            "category": r.category,
            "summary": r.summary,
            "published_date": r.published_date,
            "relevant_branches": r.relevant_branches,
            "data_status": r.data_status,
        }
        for r in rows
    ]


@router.post("/ai-feedback")
def submit_ai_feedback(
    payload: AIFeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fb = AIFeedback(user_id=current_user.id, **payload.model_dump())
    db.add(fb)
    db.commit()
    return {"message": "Feedback recorded."}
