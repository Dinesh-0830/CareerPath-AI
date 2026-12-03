"""AI Project Idea Explorer endpoints: filters, slideshow, SVG illustrations, AI recommendations, tracking & PPT outline."""

import html
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user, get_optional_user
from app.db.session import get_db
from app.models.career import CareerRole
from app.models.learning import Course, CourseSkill
from app.models.projects import (
    Project,
    ProjectCareer,
    ProjectResource,
    ProjectSkill,
    StudentProject,
)
from app.models.user import Branch, Skill, StudentSkill, User


router = APIRouter(prefix="/api/projects", tags=["Projects"])


class ProjectProgressRequest(BaseModel):
    status: str = Field(..., pattern="^(saved|in_progress|completed)$")
    progress_percent: int = Field(default=0, ge=0, le=100)
    github_repo_url: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = None


def _serialize_project(
    db: Session,
    p: Project,
    student_skill_names: Optional[set] = None,
    student_prog: Optional[StudentProject] = None,
) -> dict:
    resources = db.query(ProjectResource).filter(ProjectResource.project_id == p.id).all()
    skill_links = (
        db.query(ProjectSkill, Skill)
        .join(Skill, ProjectSkill.skill_id == Skill.id)
        .filter(ProjectSkill.project_id == p.id)
        .all()
    )
    career_links = (
        db.query(ProjectCareer, CareerRole)
        .join(CareerRole, ProjectCareer.career_id == CareerRole.id)
        .filter(ProjectCareer.project_id == p.id)
        .all()
    )

    req_skills = [sk for _, sk in skill_links]
    missing_prereqs = []
    suggested_courses = []
    if student_skill_names is not None:
        missing_skill_ids = []
        for sk in req_skills:
            if sk.name.lower() not in student_skill_names:
                missing_prereqs.append(sk.name)
                missing_skill_ids.append(sk.id)
        if missing_skill_ids:
            courses = (
                db.query(Course)
                .join(CourseSkill, CourseSkill.course_id == Course.id)
                .filter(CourseSkill.skill_id.in_(missing_skill_ids))
                .distinct()
                .limit(3)
                .all()
            )
            suggested_courses = [
                {"id": str(c.id), "title": c.title, "provider": c.provider, "url": c.url}
                for c in courses
            ]

    return {
        "id": str(p.id),
        "title": p.title,
        "slug": p.slug,
        "branch_code": p.branch_code,
        "domain": p.domain,
        "project_type": p.project_type,
        "team_mode": p.team_mode,
        "difficulty": p.difficulty,
        "estimated_duration": p.estimated_duration,
        "thumbnail_url": p.thumbnail_url,
        "problem_statement": p.problem_statement,
        "abstract": p.abstract,
        "real_world_use_case": p.real_world_use_case,
        "objectives": p.objectives,
        "technologies": p.technologies,
        "software_hardware_requirements": p.software_hardware_requirements,
        "prerequisites": p.prerequisites,
        "system_architecture": p.system_architecture,
        "database_design": p.database_design,
        "module_breakdown": p.module_breakdown,
        "implementation_steps": p.implementation_steps,
        "expected_output": p.expected_output,
        "future_enhancements": p.future_enhancements,
        "is_featured": p.is_featured,
        "required_skills": [sk.name for sk in req_skills],
        "target_careers": [{"slug": c.slug, "title": c.title} for _, c in career_links],
        "resources": [
            {"title": r.title, "resource_type": r.resource_type, "url": r.url, "is_verified": r.is_verified}
            for r in resources
        ],
        "missing_prerequisites": missing_prereqs,
        "prerequisite_courses": suggested_courses,
        "student_progress": {
            "status": student_prog.status,
            "progress_percent": student_prog.progress_percent,
            "github_repo_url": student_prog.github_repo_url,
            "presentation_outline": student_prog.presentation_outline,
            "notes": student_prog.notes,
        }
        if student_prog
        else None,
        "provenance": {
            "source_name": p.source_name,
            "data_status": p.data_status,
            "last_verified_date": p.last_verified_date,
        },
    }


@router.get("/illustration/{slug}.svg")
def get_project_illustration(slug: str, db: Session = Depends(get_db)):
    """Serve a crisp deterministic SVG technical illustration for any project card/slideshow."""
    proj = db.query(Project).filter(Project.slug == slug).first()
    title = html.escape(proj.title if proj else slug.replace("-", " ").title())
    branch = html.escape(proj.branch_code if proj else "B.TECH")
    domain = html.escape(proj.domain if proj else "Engineering")
    techs = " · ".join(html.escape(t) for t in (proj.technologies[:3] if proj else ["Python", "AI", "Cloud"]))

    palette = {
        "AI/ML": ("#0A192F", "#2563EB", "#22D3EE"),
        "Data Science": ("#0F172A", "#0284C7", "#38BDF8"),
        "Web Development": ("#111827", "#1D4ED8", "#06B6D4"),
        "Cybersecurity": ("#090D16", "#DC2626", "#F59E0B"),
        "IoT": ("#061024", "#0D9488", "#22D3EE"),
        "Cloud": ("#0A192F", "#4F46E5", "#38BDF8"),
        "Core Engineering": ("#0F172A", "#D97706", "#38BDF8"),
    }
    bg, pri, acc = palette.get(proj.domain if proj else "AI/ML", ("#0A192F", "#2563EB", "#22D3EE"))

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="420" viewBox="0 0 800 420">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{pri}"/>
    </linearGradient>
  </defs>
  <rect width="800" height="420" rx="24" fill="url(#g)"/>
  <circle cx="710" cy="80" r="110" fill="{acc}" fill-opacity="0.14"/>
  <circle cx="90" cy="360" r="95" fill="{acc}" fill-opacity="0.10"/>
  <rect x="44" y="44" width="130" height="32" rx="16" fill="{acc}" fill-opacity="0.22"/>
  <text x="109" y="65" text-anchor="middle" fill="{acc}" font-family="Inter,Arial,sans-serif" font-size="14" font-weight="700">{branch}</text>
  <text x="195" y="65" fill="#CBD5E1" font-family="Inter,Arial,sans-serif" font-size="14" font-weight="600">{domain}</text>
  <text x="44" y="195" fill="#FFFFFF" font-family="Inter,Arial,sans-serif" font-size="30" font-weight="800">{title[:38]}</text>
  <text x="44" y="232" fill="#FFFFFF" font-family="Inter,Arial,sans-serif" font-size="30" font-weight="800">{title[38:76]}</text>
  <rect x="44" y="295" width="712" height="58" rx="14" fill="#061024" fill-opacity="0.55" stroke="#FFFFFF" stroke-opacity="0.15"/>
  <text x="66" y="330" fill="#E2E8F0" font-family="Inter,Arial,sans-serif" font-size="16" font-weight="500">{techs}</text>
</svg>"""
    return Response(content=svg, media_type="image/svg+xml")


@router.get("")
def list_projects(
    branch: Optional[str] = Query(default=None),
    domain: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    project_type: Optional[str] = Query(default=None),
    career_slug: Optional[str] = Query(default=None),
    technology: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    featured_only: bool = Query(default=False),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    projects = db.query(Project).order_by(Project.is_featured.desc(), Project.title.asc()).all()

    career_project_ids = None
    if career_slug:
        role = db.query(CareerRole).filter(CareerRole.slug == career_slug).first()
        if role:
            career_project_ids = {
                pc.project_id
                for pc in db.query(ProjectCareer).filter(ProjectCareer.career_id == role.id).all()
            }

    student_skill_names = None
    prog_map = {}
    if current_user:
        profile = _ensure_student_profile(db, current_user)
        student_skill_names = {
            sk.name.lower()
            for _, sk in db.query(StudentSkill, Skill)
            .join(Skill, StudentSkill.skill_id == Skill.id)
            .filter(StudentSkill.student_id == profile.id)
            .all()
        }
        progs = db.query(StudentProject).filter(StudentProject.student_id == profile.id).all()
        prog_map = {sp.project_id: sp for sp in progs}

    items = []
    for p in projects:
        if featured_only and not p.is_featured:
            continue
        if branch and p.branch_code.upper() != branch.upper():
            continue
        if domain and domain.lower() not in p.domain.lower():
            continue
        if difficulty and p.difficulty.lower() != difficulty.lower():
            continue
        if project_type and p.project_type.lower() != project_type.lower():
            continue
        if career_project_ids is not None and p.id not in career_project_ids:
            continue
        if technology and not any(technology.lower() in t.lower() for t in (p.technologies or [])):
            continue
        if search:
            term = search.lower().strip()
            haystack = f"{p.title} {p.abstract} {p.domain} {' '.join(p.technologies or [])}".lower()
            if term not in haystack:
                continue
        items.append(_serialize_project(db, p, student_skill_names, prog_map.get(p.id)))

    return items


@router.get("/recommended")
def recommended_projects(
    career_slug: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    branch_code = branch.code if branch else "CSE"

    student_skill_names = {
        sk.name.lower()
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    }
    progs = {
        sp.project_id: sp
        for sp in db.query(StudentProject).filter(StudentProject.student_id == profile.id).all()
    }

    target_career_ids = set()
    if career_slug:
        role = db.query(CareerRole).filter(CareerRole.slug == career_slug).first()
        if role:
            target_career_ids.add(role.id)

    projects = db.query(Project).all()
    scored = []
    for p in projects:
        score = 0
        if p.branch_code == branch_code:
            score += 45
        p_skills = db.query(ProjectSkill, Skill).join(Skill, ProjectSkill.skill_id == Skill.id).filter(ProjectSkill.project_id == p.id).all()
        matched = sum(1 for _, sk in p_skills if sk.name.lower() in student_skill_names)
        score += matched * 15
        if target_career_ids:
            linked = db.query(ProjectCareer).filter(ProjectCareer.project_id == p.id, ProjectCareer.career_id.in_(target_career_ids)).count()
            if linked > 0:
                score += 40
        if profile.current_year >= 3 and p.project_type == "final_year":
            score += 10
        scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [_serialize_project(db, p, student_skill_names, progs.get(p.id)) for _, p in scored[:6]]


@router.post("/{project_id}/progress")
def update_project_progress(
    project_id: uuid.UUID,
    payload: ProjectProgressRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    sp = (
        db.query(StudentProject)
        .filter(StudentProject.student_id == profile.id, StudentProject.project_id == project_id)
        .first()
    )
    if not sp:
        sp = StudentProject(student_id=profile.id, project_id=project_id)
        db.add(sp)

    sp.status = payload.status
    sp.progress_percent = 100 if payload.status == "completed" else payload.progress_percent
    if payload.github_repo_url is not None:
        sp.github_repo_url = payload.github_repo_url
    if payload.notes is not None:
        sp.notes = payload.notes

    if payload.status == "completed" and proj.title not in (profile.projects_summary or []):
        profile.projects_summary = list(profile.projects_summary or []) + [proj.title]

    db.commit()
    return {
        "project_id": str(project_id),
        "status": sp.status,
        "progress_percent": sp.progress_percent,
        "github_repo_url": sp.github_repo_url,
    }


@router.post("/{project_id}/presentation-outline")
def generate_presentation_outline(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    outline = {
        "project_title": proj.title,
        "slides": [
            {"slide": 1, "heading": "Title & Team Introduction", "bullets": [proj.title, f"Branch: {proj.branch_code} | Domain: {proj.domain}", f"Presenter: {current_user.full_name}"]},
            {"slide": 2, "heading": "Problem Statement & Motivation", "bullets": [proj.problem_statement, f"Real-World Use Case: {proj.real_world_use_case}"]},
            {"slide": 3, "heading": "Project Objectives", "bullets": proj.objectives},
            {"slide": 4, "heading": "System Architecture & Tech Stack", "bullets": [proj.system_architecture, f"Technologies: {', '.join(proj.technologies)}"]},
            {"slide": 5, "heading": "Module Breakdown & Database Design", "bullets": proj.module_breakdown + [f"DB Design: {proj.database_design}"]},
            {"slide": 6, "heading": "Implementation & Expected Output", "bullets": proj.implementation_steps[:3] + [f"Outcome: {proj.expected_output}"]},
            {"slide": 7, "heading": "Future Scope & Conclusion", "bullets": proj.future_enhancements},
        ],
    }

    sp = (
        db.query(StudentProject)
        .filter(StudentProject.student_id == profile.id, StudentProject.project_id == project_id)
        .first()
    )
    if not sp:
        sp = StudentProject(student_id=profile.id, project_id=project_id, status="saved")
        db.add(sp)
    sp.presentation_outline = outline
    db.commit()
    return outline
