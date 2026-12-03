"""Student Career Progress Dashboard & Career Roadmap PDF Generator endpoints."""

from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.api.routes.recommendations import _generate_for_profile
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import Assessment, CareerRole
from app.models.community import Bookmark, Notification
from app.models.intelligence import InterviewAttempt, Resume, ResumeAnalysis
from app.models.learning import LearningRoadmap, RoadmapStep, StudentLearningProgress, StudyPlan
from app.models.opportunities import JobApplication, JobListing
from app.models.projects import Project, StudentProject
from app.models.user import Branch, Skill, StudentSkill, User


router = APIRouter(prefix="/api/progress", tags=["Student Progress"])


@router.get("/dashboard")
def get_student_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None

    # Ensure recommendations are fresh if none saved yet
    rec_bundle = _generate_for_profile(
        db,
        current_user,
        profile,
        language=current_user.preferred_language,
        top_k=5,
        persist=True,
    )
    top_recs = rec_bundle["recommendations"]

    skills_owned = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )
    courses_prog = (
        db.query(StudentLearningProgress)
        .filter(StudentLearningProgress.student_id == profile.id)
        .all()
    )
    courses_completed = sum(1 for c in courses_prog if c.status == "completed")

    proj_prog = db.query(StudentProject).filter(StudentProject.student_id == profile.id).all()
    projects_completed = sum(1 for p in proj_prog if p.status == "completed")

    latest_resume = (
        db.query(Resume)
        .filter(Resume.student_id == profile.id, Resume.is_deleted == False)  # noqa: E712
        .order_by(Resume.created_at.desc())
        .first()
    )
    latest_resume_analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.resume_id == latest_resume.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
        if latest_resume
        else None
    )

    interview_attempts = (
        db.query(InterviewAttempt)
        .filter(InterviewAttempt.student_id == profile.id)
        .order_by(InterviewAttempt.created_at.desc())
        .all()
    )
    avg_interview = (
        round(sum(a.score for a in interview_attempts) / len(interview_attempts), 1)
        if interview_attempts
        else 0.0
    )

    saved_jobs_count = (
        db.query(JobApplication)
        .filter(JobApplication.student_id == profile.id)
        .count()
    )
    upcoming_deadlines = (
        db.query(JobListing)
        .filter(JobListing.is_active == True)  # noqa: E712
        .order_by(JobListing.application_deadline.asc())
        .limit(4)
        .all()
    )

    personal_rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.student_id == profile.id)
        .order_by(LearningRoadmap.created_at.desc())
        .first()
    )
    roadmap_steps = []
    if personal_rm:
        steps = (
            db.query(RoadmapStep)
            .filter(RoadmapStep.roadmap_id == personal_rm.id)
            .order_by(RoadmapStep.step_order.asc())
            .all()
        )
        roadmap_steps = [
            {"title": s.title, "level": s.level, "is_completed": s.is_completed}
            for s in steps
        ]

    study_plan = (
        db.query(StudyPlan)
        .filter(StudyPlan.student_id == profile.id, StudyPlan.is_active == True)  # noqa: E712
        .first()
    )
    bookmarks = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.id)
        .order_by(Bookmark.created_at.desc())
        .limit(6)
        .all()
    )
    assessment_count = db.query(Assessment).filter(Assessment.student_id == profile.id).count()

    next_steps = []
    if profile.profile_completion < 80:
        next_steps.append("Complete your Student Profile (target >= 80%) for sharper ML matching.")
    if assessment_count == 0:
        next_steps.append("Take the Interactive Career Assessment to calibrate aptitude & interests.")
    if not latest_resume_analysis:
        next_steps.append("Upload your PDF resume to the AI Resume Analyzer for ATS scoring.")
    if projects_completed == 0:
        next_steps.append("Start and complete a branch-recommended project from Project Explorer.")
    if len(interview_attempts) < 3:
        next_steps.append("Practice 3+ questions in the Interview Simulator to boost placement readiness.")
    if not next_steps:
        next_steps.append("Keep maintaining your weekly learning streak and apply to matched roles!")

    readiness_score = round(
        min(
            100.0,
            0.25 * profile.profile_completion
            + 0.25 * (85.0 if assessment_count > 0 else 25.0)
            + 0.25 * (latest_resume_analysis.ats_score if latest_resume_analysis else 30.0)
            + 0.25 * min(100.0, len(skills_owned) * 10 + projects_completed * 20 + courses_completed * 15),
        ),
        1,
    )

    return {
        "student": {
            "full_name": current_user.full_name,
            "branch_code": branch.code if branch else "CSE",
            "branch_name": branch.name if branch else "Computer Science & Engineering",
            "current_year": profile.current_year,
            "profile_completion": profile.profile_completion,
            "learning_streak_days": profile.learning_streak_days,
            "weekly_learning_hours": profile.weekly_learning_hours,
        },
        "readiness_score": readiness_score,
        "counts": {
            "skills_tracked": len(skills_owned),
            "courses_completed": courses_completed,
            "projects_completed": projects_completed,
            "saved_or_applied_jobs": saved_jobs_count,
            "interview_attempts": len(interview_attempts),
            "average_interview_score": avg_interview,
            "latest_resume_score": latest_resume_analysis.overall_score if latest_resume_analysis else None,
        },
        "cluster": rec_bundle.get("cluster"),
        "recommended_careers": top_recs,
        "roadmap": {
            "title": personal_rm.title if personal_rm else None,
            "steps": roadmap_steps,
        },
        "weekly_goals": study_plan.weekly_goals if study_plan else [],
        "upcoming_deadlines": [
            {
                "id": str(j.id),
                "title": j.title,
                "company_name": j.company_name,
                "deadline": j.application_deadline,
                "listing_type": j.listing_type,
            }
            for j in upcoming_deadlines
        ],
        "bookmarks": [
            {"id": str(b.id), "entity_type": b.entity_type, "title": b.title, "subtitle": b.subtitle}
            for b in bookmarks
        ],
        "next_steps": next_steps,
    }


@router.get("/roadmap-pdf")
def download_career_roadmap_pdf(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a personalized Career Roadmap PDF for the authenticated student."""
    dash = get_student_dashboard(current_user=current_user, db=db)

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    y = 750

    def line(text: str, font="Helvetica", size=10, step=16, indent=50):
        nonlocal y
        if y < 65:
            c.showPage()
            y = 750
        c.setFont(font, size)
        c.drawString(indent, y, text[:95])
        y -= step

    line("CareerPath AI — Personalized B.Tech Career Roadmap", "Helvetica-Bold", 16, 24)
    line(
        f"Student: {dash['student']['full_name']} | Branch: {dash['student']['branch_name']} (Year {dash['student']['current_year']})",
        "Helvetica",
        10,
        16,
    )
    line(
        f"Career Readiness Index: {dash['readiness_score']}% | Profile Completion: {dash['student']['profile_completion']}%",
        "Helvetica-Bold",
        11,
        24,
    )

    line("Top AI-Recommended Career Paths (Match Score, Not Employment Guarantee):", "Helvetica-Bold", 12, 18)
    for idx, rec in enumerate(dash["recommended_careers"][:5], start=1):
        line(
            f"{idx}. {rec['title']} — {rec['match_score']}% Fit (Est. Rs {rec['salary_min_lpa']}-{rec['salary_max_lpa']} LPA)",
            "Helvetica-Bold",
            10,
            14,
            60,
        )
        if rec["missing_skills"]:
            line(f"   Focus Skills: {', '.join(rec['missing_skills'][:4])}", "Helvetica", 9, 15, 65)

    y -= 8
    line("Personalized Next-Step Action Plan:", "Helvetica-Bold", 12, 18)
    for step in dash["next_steps"]:
        line(f"- {step}", "Helvetica", 10, 15, 60)

    if dash["roadmap"]["steps"]:
        y -= 8
        line(f"Active Learning Roadmap ({dash['roadmap']['title']}):", "Helvetica-Bold", 12, 18)
        for st in dash["roadmap"]["steps"]:
            mark = "[DONE]" if st["is_completed"] else "[PENDING]"
            line(f"{mark} {st['title']} ({st['level']})", "Helvetica", 10, 15, 60)

    c.save()
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="careerpath_personalized_roadmap.pdf"'},
    )
