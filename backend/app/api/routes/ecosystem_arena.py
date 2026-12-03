"""Step 4 Expansion Routes: Coding Practice Arena, GitHub Profile Analyzer,
Hackathon Finder, Team Collaboration Workspace, and Student Leaderboard (non-gamified).
"""

from datetime import datetime, timedelta, timezone
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
import httpx
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ai_engine.code_sandbox import (
    execute_python_sandbox,
    execute_sql_sandbox,
    verify_compiled_language_sandbox,
)
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user, get_optional_user
from app.db.session import get_db
from app.models.community import Team, TeamMember
from app.models.expansion import (
    CodingChallenge,
    CodingSubmission,
    GitHubAnalysis,
    Hackathon,
    HackathonBookmark,
    TeamResource,
    TeamTask,
)
from app.models.learning import StudentLearningProgress
from app.models.projects import StudentProject
from app.models.user import Branch, Skill, StudentProfile, StudentSkill, User


router = APIRouter(prefix="/api/arena", tags=["Coding Arena, GitHub, Hackathons & Teams"])


class CodeSubmitRequest(BaseModel):
    code: str = Field(..., min_length=5, max_length=20000)


class GitHubAnalyzeRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100, pattern="^[A-Za-z0-9-]+$")


class TeamTaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    assignee_name: Optional[str] = Field(default="Unassigned", max_length=150)
    deadline: Optional[str] = None
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class TeamTaskStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(todo|in_progress|done)$")


class TeamResourceCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    resource_type: str = Field(default="link", max_length=40)
    url: str = Field(..., min_length=4, max_length=500)


# ---------- 6. Coding Practice Arena ----------
@router.get("/coding/challenges")
def list_coding_challenges(
    language: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    topic: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    query = db.query(CodingChallenge)
    if language:
        query = query.filter(CodingChallenge.language == language.lower())
    if difficulty:
        query = query.filter(CodingChallenge.difficulty == difficulty.lower())
    if topic:
        query = query.filter(CodingChallenge.topic.ilike(f"%{topic.strip()}%"))

    challenges = query.order_by(CodingChallenge.difficulty.asc(), CodingChallenge.title.asc()).all()

    solved_ids = set()
    if current_user:
        prof = _ensure_student_profile(db, current_user)
        solved_ids = {
            s.challenge_id
            for s in db.query(CodingSubmission)
            .filter(CodingSubmission.student_id == prof.id, CodingSubmission.status == "passed")
            .all()
        }

    return [
        {
            "id": str(c.id),
            "title": c.title,
            "slug": c.slug,
            "language": c.language,
            "topic": c.topic,
            "difficulty": c.difficulty,
            "problem_statement": c.problem_statement,
            "starter_code": c.starter_code,
            "sample_input": c.sample_input,
            "sample_output": c.sample_output,
            "hints": c.hints,
            "is_solved": c.id in solved_ids,
        }
        for c in challenges
    ]


@router.post("/coding/challenges/{challenge_id}/submit")
def submit_coding_solution(
    challenge_id: uuid.UUID,
    payload: CodeSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    ch = db.query(CodingChallenge).filter(CodingChallenge.id == challenge_id).first()
    if not ch:
        raise HTTPException(status_code=404, detail="Coding challenge not found.")

    if ch.language == "python":
        result = execute_python_sandbox(payload.code, ch.test_cases or [])
    elif ch.language == "sql":
        result = execute_sql_sandbox(payload.code, ch.sql_setup_script or "", ch.test_cases or [])
    else:
        result = verify_compiled_language_sandbox(ch.language, payload.code, ch.test_cases or [])

    sub = CodingSubmission(
        student_id=profile.id,
        challenge_id=ch.id,
        language=ch.language,
        code=payload.code,
        status=result["status"],
        passed_tests=result["passed_tests"],
        total_tests=result["total_tests"],
        execution_output=result["output"],
        execution_mode=result["execution_mode"],
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)

    return {
        "submission_id": str(sub.id),
        "status": sub.status,
        "passed_tests": sub.passed_tests,
        "total_tests": sub.total_tests,
        "execution_output": sub.execution_output,
        "execution_mode": sub.execution_mode,
        "created_at": sub.created_at.isoformat(),
    }


@router.get("/coding/analytics")
def get_coding_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    subs = (
        db.query(CodingSubmission, CodingChallenge)
        .join(CodingChallenge, CodingSubmission.challenge_id == CodingChallenge.id)
        .filter(CodingSubmission.student_id == profile.id)
        .order_by(CodingSubmission.created_at.desc())
        .all()
    )
    total_challenges = db.query(CodingChallenge).count()
    solved_unique = len({ch.id for s, ch in subs if s.status == "passed"})
    by_lang = {}
    for s, ch in subs:
        by_lang.setdefault(ch.language, {"attempts": 0, "passed": 0})
        by_lang[ch.language]["attempts"] += 1
        if s.status == "passed":
            by_lang[ch.language]["passed"] += 1

    return {
        "total_challenges": total_challenges,
        "solved_count": solved_unique,
        "total_submissions": len(subs),
        "by_language": [{"language": k.upper(), **v} for k, v in by_lang.items()],
        "recent_submissions": [
            {
                "id": str(s.id),
                "challenge_title": ch.title,
                "language": s.language,
                "status": s.status,
                "passed_tests": s.passed_tests,
                "total_tests": s.total_tests,
                "execution_mode": s.execution_mode,
                "created_at": s.created_at.isoformat(),
            }
            for s, ch in subs[:15]
        ],
    }


# ---------- 7. GitHub Profile Analyzer ----------
@router.post("/github/analyze")
async def analyze_github_profile(
    payload: GitHubAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    username = payload.username.strip()

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "CareerPath-AI"}
    try:
        async with httpx.AsyncClient(timeout=8.0) as client_http:
            user_resp = await client_http.get(f"https://api.github.com/users/{username}", headers=headers)
            if user_resp.status_code == 404:
                raise HTTPException(status_code=404, detail=f"GitHub user '{username}' not found.")
            if user_resp.status_code == 403:
                raise HTTPException(status_code=429, detail="GitHub API rate limit reached. Please retry later.")
            user_resp.raise_for_status()
            gh_user = user_resp.json()

            repos_resp = await client_http.get(
                f"https://api.github.com/users/{username}/repos?per_page=30&sort=updated",
                headers=headers,
            )
            repos_resp.raise_for_status()
            repos = repos_resp.json()
            rate_rem = repos_resp.headers.get("X-RateLimit-Remaining", "unknown")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Could not reach GitHub API ({type(exc).__name__}). Verify network connectivity and retry.",
        ) from exc

    non_fork_repos = [r for r in repos if not r.get("fork")]
    langs = {}
    with_desc = 0
    for r in non_fork_repos:
        lang = r.get("language")
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
        if r.get("description"):
            with_desc += 1

    # Check README presence for top 5 recent non-fork repos (respecting rate limit)
    readme_hits = 0
    checked = 0
    async with httpx.AsyncClient(timeout=5.0) as client_http:
        for r in non_fork_repos[:5]:
            checked += 1
            try:
                rm_resp = await client_http.get(
                    f"https://api.github.com/repos/{username}/{r['name']}/readme",
                    headers=headers,
                )
                if rm_resp.status_code == 200:
                    readme_hits += 1
            except Exception:
                pass

    readme_score = round((readme_hits / max(checked, 1)) * 100, 1) if checked > 0 else 0.0
    desc_ratio = (with_desc / max(len(non_fork_repos), 1)) if non_fork_repos else 0.0
    diversity_score = round(min(100.0, len(langs) * 22.0), 1)
    completeness_score = round(min(100.0, (0.35 * min(100, len(non_fork_repos) * 15)) + (0.35 * desc_ratio * 100) + (0.30 * readme_score)), 1)

    suggestions = []
    if len(non_fork_repos) < 4:
        suggestions.append("Publish at least 4 original (non-fork) repositories showcasing your B.Tech projects.")
    if desc_ratio < 0.8:
        suggestions.append("Add concise one-line descriptions and topic tags to every public repository.")
    if readme_score < 80:
        suggestions.append("Add structured README.md files (problem, architecture, setup steps, screenshots) to your top repositories.")
    if len(langs) < 2:
        suggestions.append("Diversify repositories across core language + SQL/frontend/tooling stacks.")
    if not suggestions:
        suggestions.append("Strong developer portfolio! Pin your top 4 repositories and link live demos.")

    career_relevance = []
    lang_keys = {k.lower() for k in langs}
    if "python" in lang_keys:
        career_relevance.append("Strong signal for Backend, Data Science, and AI/ML roles.")
    if "javascript" in lang_keys or "typescript" in lang_keys:
        career_relevance.append("Relevant for Frontend and Full-Stack Developer roles.")
    if "c" in lang_keys or "c++" in lang_keys or "verilog" in lang_keys:
        career_relevance.append("Supports Systems, Embedded, Robotics, or VLSI tracks.")
    if not career_relevance:
        career_relevance.append("Add language-tagged repositories so recruiters can verify technical focus.")

    analysis = GitHubAnalysis(
        student_id=profile.id,
        github_username=username,
        profile_data={
            "name": gh_user.get("name"),
            "bio": gh_user.get("bio"),
            "public_repos": gh_user.get("public_repos"),
            "followers": gh_user.get("followers"),
            "html_url": gh_user.get("html_url"),
            "rate_limit_remaining": rate_rem,
        },
        repo_count=len(non_fork_repos),
        languages_breakdown=langs,
        readme_quality_score=readme_score,
        portfolio_completeness_score=completeness_score,
        diversity_score=diversity_score,
        career_relevance=career_relevance,
        suggestions=suggestions,
        source_status="github_official_api",
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return {
        "id": str(analysis.id),
        "github_username": analysis.github_username,
        "profile_data": analysis.profile_data,
        "repo_count": analysis.repo_count,
        "languages_breakdown": analysis.languages_breakdown,
        "readme_quality_score": analysis.readme_quality_score,
        "portfolio_completeness_score": analysis.portfolio_completeness_score,
        "diversity_score": analysis.diversity_score,
        "career_relevance": analysis.career_relevance,
        "suggestions": analysis.suggestions,
        "top_repositories": [
            {
                "name": r.get("name"),
                "description": r.get("description"),
                "language": r.get("language"),
                "stars": r.get("stargazers_count"),
                "updated_at": r.get("updated_at"),
                "html_url": r.get("html_url"),
            }
            for r in non_fork_repos[:8]
        ],
        "source_status": analysis.source_status,
    }


@router.get("/github/history")
def get_github_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rows = (
        db.query(GitHubAnalysis)
        .filter(GitHubAnalysis.student_id == profile.id)
        .order_by(GitHubAnalysis.created_at.desc())
        .limit(5)
        .all()
    )
    return [
        {
            "id": str(r.id),
            "github_username": r.github_username,
            "repo_count": r.repo_count,
            "portfolio_completeness_score": r.portfolio_completeness_score,
            "readme_quality_score": r.readme_quality_score,
            "languages_breakdown": r.languages_breakdown,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


# ---------- 8. Hackathon Finder ----------
@router.get("/hackathons")
def list_hackathons(
    category: Optional[str] = Query(default=None),
    mode: Optional[str] = Query(default=None),
    branch: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    rows = db.query(Hackathon).order_by(Hackathon.registration_deadline.asc()).all()
    bm_map = {}
    if current_user:
        prof = _ensure_student_profile(db, current_user)
        bms = db.query(HackathonBookmark).filter(HackathonBookmark.student_id == prof.id).all()
        bm_map = {b.hackathon_id: b for b in bms}

    items = []
    for h in rows:
        if category and h.category != category:
            continue
        if mode and h.mode != mode:
            continue
        if branch and branch.upper() not in [b.upper() for b in (h.eligible_branches or [])]:
            continue
        if search and search.lower() not in f"{h.title} {h.organizer} {h.description}".lower():
            continue
        bm = bm_map.get(h.id)
        items.append(
            {
                "id": str(h.id),
                "title": h.title,
                "organizer": h.organizer,
                "category": h.category,
                "mode": h.mode,
                "location": h.location,
                "eligible_branches": h.eligible_branches,
                "eligibility": h.eligibility,
                "team_size": h.team_size,
                "registration_deadline": h.registration_deadline,
                "official_url": h.official_url,
                "description": h.description,
                "is_bookmarked": bm is not None,
                "reminder_enabled": bm.reminder_enabled if bm else False,
                "data_status": h.data_status,
                "last_verified_date": h.last_verified_date,
            }
        )
    return items


@router.post("/hackathons/{hackathon_id}/bookmark")
def toggle_hackathon_bookmark(
    hackathon_id: uuid.UUID,
    reminder_enabled: bool = True,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    h = db.query(Hackathon).filter(Hackathon.id == hackathon_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="Hackathon not found.")
    existing = (
        db.query(HackathonBookmark)
        .filter(HackathonBookmark.student_id == profile.id, HackathonBookmark.hackathon_id == hackathon_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False, "reminder_enabled": False}
    bm = HackathonBookmark(student_id=profile.id, hackathon_id=hackathon_id, reminder_enabled=reminder_enabled)
    db.add(bm)
    db.commit()
    return {"bookmarked": True, "reminder_enabled": reminder_enabled}


# ---------- 9. Team Collaboration Workspace ----------
@router.get("/teams/find-teammates")
def find_complementary_teammates(
    needed_skill: Optional[str] = Query(default=None),
    branch: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profiles = db.query(StudentProfile, User).join(User, StudentProfile.user_id == User.id).all()
    results = []
    for p, u in profiles:
        if u.id == current_user.id:
            continue
        br = db.query(Branch).filter(Branch.id == p.branch_id).first() if p.branch_id else None
        b_code = br.code if br else "CSE"
        if branch and b_code != branch.upper():
            continue
        sk_names = [
            sk.name
            for _, sk in db.query(StudentSkill, Skill)
            .join(Skill, StudentSkill.skill_id == Skill.id)
            .filter(StudentSkill.student_id == p.id)
            .all()
        ]
        if needed_skill and not any(needed_skill.lower() in s.lower() for s in sk_names):
            continue
        results.append(
            {
                "full_name": u.full_name,
                "branch_code": b_code,
                "current_year": p.current_year,
                "skills": sk_names,
                "preferred_roles": p.preferred_job_roles,
            }
        )
    return results[:20]


@router.get("/teams/{team_id}/workspace")
def get_team_workspace(
    team_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found.")
    members = db.query(TeamMember).filter(TeamMember.team_id == team.id).all()
    tasks = db.query(TeamTask).filter(TeamTask.team_id == team.id).order_by(TeamTask.created_at.desc()).all()
    resources = db.query(TeamResource).filter(TeamResource.team_id == team.id).order_by(TeamResource.created_at.desc()).all()

    done_count = sum(1 for t in tasks if t.status == "done")
    progress_pct = round((done_count / len(tasks)) * 100, 1) if tasks else 0.0

    return {
        "team": {
            "id": str(team.id),
            "name": team.name,
            "project_topic": team.project_topic,
            "branch_preference": team.branch_preference,
            "needed_skills": team.needed_skills,
            "max_members": team.max_members,
            "description": team.description,
        },
        "progress_pct": progress_pct,
        "members": [{"id": str(m.id), "member_name": m.member_name, "role_in_team": m.role_in_team} for m in members],
        "tasks": [
            {
                "id": str(t.id),
                "title": t.title,
                "assignee_name": t.assignee_name,
                "deadline": t.deadline,
                "priority": t.priority,
                "status": t.status,
            }
            for t in tasks
        ],
        "resources": [
            {
                "id": str(r.id),
                "title": r.title,
                "resource_type": r.resource_type,
                "url": r.url,
                "added_by": r.added_by,
            }
            for r in resources
        ],
    }


@router.post("/teams/{team_id}/tasks")
def add_team_task(
    team_id: uuid.UUID,
    payload: TeamTaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found.")
    task = TeamTask(team_id=team.id, **payload.model_dump(), status="todo")
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": str(task.id), "title": task.title, "status": task.status}


@router.patch("/teams/tasks/{task_id}")
def update_team_task_status(
    task_id: uuid.UUID,
    payload: TeamTaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(TeamTask).filter(TeamTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    task.status = payload.status
    db.commit()
    return {"id": str(task.id), "status": task.status}


@router.post("/teams/{team_id}/resources")
def add_team_resource(
    team_id: uuid.UUID,
    payload: TeamResourceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found.")
    res = TeamResource(team_id=team.id, **payload.model_dump(), added_by=current_user.full_name)
    db.add(res)
    db.commit()
    db.refresh(res)
    return {"id": str(res.id), "title": res.title, "url": res.url}


# ---------- 10. Student Leaderboard (Transparent Academic Metrics Only, No Gamification) ----------
@router.get("/leaderboard")
def get_student_leaderboard(
    period: str = Query(default="all", pattern="^(weekly|monthly|all)$"),
    branch: Optional[str] = Query(default=None),
    college: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    cutoff = None
    if period == "weekly":
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    elif period == "monthly":
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    students = (
        db.query(StudentProfile, User)
        .join(User, StudentProfile.user_id == User.id)
        .filter(User.role == "student", User.is_active == True)  # noqa: E712
        .all()
    )

    entries = []
    for prof, user in students:
        br = db.query(Branch).filter(Branch.id == prof.branch_id).first() if prof.branch_id else None
        b_code = br.code if br else "CSE"
        if branch and b_code != branch.upper():
            continue
        if college and (not prof.college_name or college.lower() not in prof.college_name.lower()):
            continue

        coding_q = db.query(CodingSubmission).filter(
            CodingSubmission.student_id == prof.id, CodingSubmission.status == "passed"
        )
        proj_q = db.query(StudentProject).filter(
            StudentProject.student_id == prof.id, StudentProject.status == "completed"
        )
        course_q = db.query(StudentLearningProgress).filter(
            StudentLearningProgress.student_id == prof.id, StudentLearningProgress.status == "completed"
        )
        if cutoff:
            coding_q = coding_q.filter(CodingSubmission.created_at >= cutoff)
            proj_q = proj_q.filter(StudentProject.updated_at >= cutoff)
            course_q = course_q.filter(StudentLearningProgress.updated_at >= cutoff)

        coding_solved = coding_q.count()
        projects_done = proj_q.count() + (len(prof.projects_summary or []) if period == "all" else 0)
        courses_done = course_q.count()
        skills_count = db.query(StudentSkill).filter(StudentSkill.student_id == prof.id).count()
        achievements_count = len(prof.achievements or []) + len(prof.certifications or [])

        # Transparent weighted preparation index (NOT gamification XP)
        composite_index = round(
            coding_solved * 12.0
            + projects_done * 18.0
            + courses_done * 10.0
            + skills_count * 4.0
            + achievements_count * 6.0,
            1,
        )

        # Privacy-safe display name (First name + Last initial)
        parts = user.full_name.strip().split()
        display_name = f"{parts[0]} {parts[-1][0]}." if len(parts) > 1 else parts[0]

        entries.append(
            {
                "display_name": display_name,
                "branch_code": b_code,
                "college_name": prof.college_name or "Partner College",
                "academic_year": prof.current_year,
                "coding_solved": coding_solved,
                "projects_completed": projects_done,
                "courses_completed": courses_done,
                "skills_developed": skills_count,
                "verified_achievements": achievements_count,
                "preparation_index": composite_index,
            }
        )

    entries.sort(key=lambda x: x["preparation_index"], reverse=True)
    for idx, item in enumerate(entries, start=1):
        item["rank"] = idx

    return {
        "period": period,
        "scoring_formula": "Transparent Metric Sum: 12×Coding Solved + 18×Completed Projects + 10×Completed Courses + 4×Skills + 6×Achievements & Certifications (no gamification badges or streak rewards).",
        "entries": entries[:50],
    }
