"""Step 3 Expansion Routes: Text-Only Chat AI Mock Interview, AI Resume Builder,
Job Description Decoder, Job Match Analyzer, AI Project Evaluator, and Learning Difficulty Detector.
"""

from datetime import date, timedelta
from io import BytesIO
import re
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import httpx
from pydantic import BaseModel, Field
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from ai_engine.resume_parser import extract_pdf_text
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import Assessment, AssessmentAnswer, AssessmentQuestion, CareerRole, CareerSkill
from app.models.expansion import (
    CodingChallenge,
    CodingSubmission,
    GeneratedResume,
    JobDescriptionAnalysis,
    MockInterviewSession,
    MockInterviewTurn,
    ProjectEvaluation,
)
from app.models.intelligence import InterviewAttempt, InterviewQuestion
from app.models.learning import Course, CourseSkill
from app.models.opportunities import JobListing
from app.models.user import Branch, Skill, StudentSkill, User


router = APIRouter(prefix="/api/prep", tags=["Prep, Resume Builder & Decoders"])


# ---------- 2. AI Mock Interview (Chat Only) ----------
class StartMockChatRequest(BaseModel):
    role_title: str = Field(default="Software Developer", min_length=2, max_length=150)
    category: str = Field(default="Technical", pattern="^(Technical|HR|Aptitude|Coding)$")
    difficulty: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")


class SubmitMockChatAnswer(BaseModel):
    answer: str = Field(..., min_length=2, max_length=4000)


FALLBACK_CHAT_QUESTIONS = {
    "Technical": [
        ("Explain how indexing speeds up SQL queries and when an index can slow down writes.", ["B-tree", "lookup", "INSERT", "UPDATE", "overhead"], "Indexes create sorted B-tree/hash structures for fast reads, while inserts/updates must also maintain the index structure."),
        ("How do you design REST APIs to handle validation errors, authentication, and idempotency cleanly?", ["status codes", "JWT", "Pydantic", "401", "422"], "Use clear HTTP status codes (400/401/403/422), schema validation, stateless auth tokens, and idempotent PUT/key checks."),
        ("Describe how caching reduces database load and how you prevent stale cache data.", ["TTL", "invalidation", "Redis", "read-through", "hit rate"], "Store hot read results in Redis/memory with TTL expiry and explicit invalidation on writes."),
    ],
    "Coding": [
        ("How would you find the first non-repeating character in a string in O(n) time?", ["frequency", "hash map", "dictionary", "O(n)", "two pass"], "Count character frequencies in a hash map in pass 1, then return the first character with count 1 in pass 2."),
        ("Compare time and space complexity of Merge Sort vs Quick Sort and when each is preferred.", ["O(n log n)", "worst case", "O(n^2)", "stable", "in-place"], "Merge Sort guarantees O(n log n) and stability using O(n) space; Quick Sort is in-place O(log n) stack with fast average speed."),
        ("How do you detect and remove a cycle or duplicate elements efficiently using two pointers?", ["slow", "fast", "two pointers", "O(1)", "sorted"], "Two pointers traverse at different speeds or from opposite ends to solve array/list problems in O(1) space."),
    ],
    "HR": [
        ("Tell me about a time you faced a tight deadline on a B.Tech project and how you prioritized tasks.", ["Situation", "Task", "Action", "Result", "prioritized"], "Use STAR: clarify the scope, split must-have vs nice-to-have tasks, coordinate teammates, and share measurable delivery."),
        ("How do you handle receiving critical feedback on your code or engineering design?", ["listen", "objective", "improve", "learn", "collaborate"], "Separate ego from code, ask clarifying questions, verify trade-offs, and apply fixes constructively."),
        ("Why are you interested in this role and how do your B.Tech projects prepare you for it?", ["skills", "projects", "impact", "growth", "role"], "Connect 1-2 specific projects and skills directly to the role's core responsibilities."),
    ],
    "Aptitude": [
        ("A microservice processes 200 req/s. After a 25% optimization, how many requests can 3 instances handle in 1 minute?", ["250", "750", "45000", "60 seconds"], "200 * 1.25 = 250 req/s per instance -> 750 req/s for 3 instances -> 45,000 requests in 60 seconds."),
        ("A train 180m long passes a pole in 9 seconds. What is its speed in km/h?", ["20 m/s", "72", "km/h", "18/5"], "Speed = 180/9 = 20 m/s = 20 * 18/5 = 72 km/h."),
        ("If 6 engineers complete a module in 10 days, how many days will 15 engineers take at the same rate?", ["60", "4 days", "inverse"], "Total work = 6 * 10 = 60 engineer-days; 60 / 15 = 4 days."),
    ],
}


@router.post("/mock-interview/start")
def start_mock_interview_chat(
    payload: StartMockChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    diff_map = {"beginner": "easy", "intermediate": "medium", "advanced": "hard"}
    mapped_diff = diff_map[payload.difficulty]

    db_qs = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.category == payload.category)
        .all()
    )
    selected = [
        (q.question_text, q.expected_key_points or [], q.sample_answer)
        for q in db_qs
        if q.difficulty == mapped_diff
    ]
    for q_text, pts, samp in FALLBACK_CHAT_QUESTIONS.get(payload.category, FALLBACK_CHAT_QUESTIONS["Technical"]):
        if len(selected) >= 3:
            break
        if not any(s[0] == q_text for s in selected):
            selected.append((q_text, pts, samp))

    selected = selected[:3]

    session = MockInterviewSession(
        student_id=profile.id,
        role_title=payload.role_title,
        category=payload.category,
        difficulty=payload.difficulty,
        status="active",
        overall_score=0.0,
        questions_count=len(selected),
    )
    db.add(session)
    db.flush()

    turns = []
    for idx, (q_text, pts, samp) in enumerate(selected, start=1):
        t = MockInterviewTurn(
            session_id=session.id,
            turn_order=idx,
            question_text=f"[{payload.role_title} · {payload.category} · {payload.difficulty.title()}] {q_text}",
            expected_points=pts,
            suggested_answer=samp,
        )
        db.add(t)
        turns.append(t)

    db.commit()
    for t in turns:
        db.refresh(t)

    return _serialize_mock_session(session, turns)


@router.post("/mock-interview/{session_id}/answer")
def answer_mock_interview_turn(
    session_id: uuid.UUID,
    payload: SubmitMockChatAnswer,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    session = db.query(MockInterviewSession).filter(
        MockInterviewSession.id == session_id, MockInterviewSession.student_id == profile.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Mock interview session not found.")

    turns = (
        db.query(MockInterviewTurn)
        .filter(MockInterviewTurn.session_id == session.id)
        .order_by(MockInterviewTurn.turn_order.asc())
        .all()
    )
    pending = next((t for t in turns if t.student_answer is None), None)
    if not pending:
        raise HTTPException(status_code=400, detail="All questions in this session are already answered.")

    ans = payload.answer.strip()
    lower = ans.lower()
    words = re.findall(r"\b\w+\b", ans)
    pts = pending.expected_points or []
    matched = [p for p in pts if p.lower() in lower]
    missed = [p for p in pts if p.lower() not in lower]

    cov = (len(matched) / max(len(pts), 1)) * 60.0
    depth = min(25.0, (len(words) / 40.0) * 25.0)
    clarity = 15.0 if len(words) >= 15 else 8.0
    score = round(min(100.0, cov + depth + clarity), 1)

    strengths = []
    if matched:
        strengths.append(f"Addressed key concepts: {', '.join(matched[:4])}")
    if len(words) >= 20:
        strengths.append("Provided sufficient explanatory detail.")
    if not strengths:
        strengths.append("Attempted response concisely.")

    weaknesses = []
    if missed:
        weaknesses.append(f"Missed expected points: {', '.join(missed[:4])}")
    if len(words) < 15:
        weaknesses.append("Answer is brief — expand with concrete examples or complexity/trade-offs.")

    feedback = (
        "Excellent structured answer!" if score >= 80
        else ("Solid attempt — incorporate the missing technical specifics below." if score >= 55
              else "Needs deeper coverage of core concepts and structured reasoning.")
    )

    pending.student_answer = ans
    pending.score = score
    pending.feedback = feedback
    pending.strengths = strengths
    pending.weaknesses = weaknesses

    answered_scores = [t.score for t in turns if t.score is not None]
    session.overall_score = round(sum(answered_scores) / len(answered_scores), 1)
    if all(t.student_answer is not None for t in turns):
        session.status = "completed"

    db.commit()
    return _serialize_mock_session(session, turns)


@router.get("/mock-interview/sessions")
def list_mock_interview_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    sessions = (
        db.query(MockInterviewSession)
        .filter(MockInterviewSession.student_id == profile.id)
        .order_by(MockInterviewSession.created_at.desc())
        .all()
    )
    out = []
    for s in sessions:
        turns = (
            db.query(MockInterviewTurn)
            .filter(MockInterviewTurn.session_id == s.id)
            .order_by(MockInterviewTurn.turn_order.asc())
            .all()
        )
        out.append(_serialize_mock_session(s, turns))
    return out


def _serialize_mock_session(session: MockInterviewSession, turns: List[MockInterviewTurn]) -> dict:
    return {
        "id": str(session.id),
        "role_title": session.role_title,
        "category": session.category,
        "difficulty": session.difficulty,
        "status": session.status,
        "overall_score": session.overall_score,
        "questions_count": session.questions_count,
        "created_at": session.created_at.isoformat(),
        "turns": [
            {
                "id": str(t.id),
                "turn_order": t.turn_order,
                "question_text": t.question_text,
                "student_answer": t.student_answer,
                "score": t.score,
                "feedback": t.feedback,
                "strengths": t.strengths,
                "weaknesses": t.weaknesses,
                "suggested_answer": t.suggested_answer if t.student_answer is not None else None,
            }
            for t in turns
        ],
    }


# ---------- 5. AI Resume Builder ----------
class ResumeBuilderRequest(BaseModel):
    resume_id: Optional[uuid.UUID] = None
    title: str = Field(default="My B.Tech Engineering Resume", max_length=180)
    template_name: str = Field(default="modern_navy", pattern="^(modern_navy|classic_ats|executive_minimal)$")
    target_career_slug: Optional[str] = None
    sections: Optional[dict] = None


def _build_default_sections(db: Session, user: User, profile) -> dict:
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    skills = [
        sk.name
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    ]
    return {
        "full_name": user.full_name,
        "email": user.email,
        "phone": profile.phone or "+91-90000-00000",
        "location": (profile.preferred_locations or ["Hyderabad, India"])[0],
        "summary": profile.career_goals or f"Motivated B.Tech {branch.short_name if branch else 'Engineering'} undergraduate skilled in {', '.join(skills[:5]) or 'software and engineering problem-solving'}.",
        "education": [
            {
                "degree": f"{profile.degree} in {branch.name if branch else 'Engineering'}",
                "institution": profile.college_name or "Engineering Institute",
                "year": f"Graduating {profile.graduation_year} (Year {profile.current_year})",
                "score": f"CGPA: {profile.cgpa_or_percentage}" if profile.cgpa_or_percentage else "Pursuing",
            }
        ],
        "skills": skills + [l for l in (profile.programming_languages or []) if l not in skills],
        "projects": profile.projects_summary or ["Capstone Engineering Prototype"],
        "internships": profile.internship_experience or [],
        "certifications": profile.certifications or [],
        "achievements": profile.achievements or [],
    }


def _resume_ats_tips(sections: dict, role: Optional[CareerRole], role_skills: List[str]) -> List[str]:
    tips = []
    skills_lower = {s.lower() for s in sections.get("skills", [])}
    missing = [rs for rs in role_skills if rs.lower() not in skills_lower]
    if role and missing:
        tips.append(f"For {role.title}, highlight or add evidence for: {', '.join(missing[:4])}.")
    if len(sections.get("projects", [])) < 2:
        tips.append("Include at least 2 projects with action verbs and measurable metrics (latency, accuracy, cost savings).")
    if not sections.get("internships"):
        tips.append("Add any academic lab projects, open-source contributions, or virtual internships if formal internships are empty.")
    tips.append("Use standard ATS headings (Education, Technical Skills, Projects, Experience, Certifications) and avoid multi-column graphics.")
    return tips


@router.get("/resume-builder")
def list_built_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rows = (
        db.query(GeneratedResume)
        .filter(GeneratedResume.student_id == profile.id)
        .order_by(GeneratedResume.updated_at.desc())
        .all()
    )
    return {
        "default_sections": _build_default_sections(db, current_user, profile),
        "resumes": [
            {
                "id": str(r.id),
                "title": r.title,
                "template_name": r.template_name,
                "target_career_slug": r.target_career_slug,
                "sections": r.sections_json,
                "ats_suggestions": r.ats_suggestions,
                "updated_at": r.updated_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.post("/resume-builder")
def save_or_generate_resume(
    payload: ResumeBuilderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    sections = payload.sections or _build_default_sections(db, current_user, profile)

    role = db.query(CareerRole).filter(CareerRole.slug == payload.target_career_slug).first() if payload.target_career_slug else None
    role_skills = (
        [sk.name for _, sk in db.query(CareerSkill, Skill).join(Skill, CareerSkill.skill_id == Skill.id).filter(CareerSkill.career_id == role.id).all()]
        if role
        else []
    )
    tips = _resume_ats_tips(sections, role, role_skills)

    rec = None
    if payload.resume_id:
        rec = db.query(GeneratedResume).filter(
            GeneratedResume.id == payload.resume_id, GeneratedResume.student_id == profile.id
        ).first()
    if not rec:
        rec = GeneratedResume(student_id=profile.id)
        db.add(rec)

    rec.title = payload.title
    rec.template_name = payload.template_name
    rec.target_career_slug = payload.target_career_slug
    rec.sections_json = sections
    rec.ats_suggestions = tips
    db.commit()
    db.refresh(rec)

    return {
        "id": str(rec.id),
        "title": rec.title,
        "template_name": rec.template_name,
        "target_career_slug": rec.target_career_slug,
        "sections": rec.sections_json,
        "ats_suggestions": rec.ats_suggestions,
        "updated_at": rec.updated_at.isoformat(),
    }


@router.get("/resume-builder/{resume_id}/pdf")
def export_built_resume_pdf(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    rec = db.query(GeneratedResume).filter(
        GeneratedResume.id == resume_id, GeneratedResume.student_id == profile.id
    ).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Generated resume not found.")

    sec = rec.sections_json or {}
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    y = 755

    accent_color = colors.HexColor("#1D4ED8") if rec.template_name == "modern_navy" else (
        colors.HexColor("#0F172A") if rec.template_name == "executive_minimal" else colors.black
    )

    def write_line(text: str, font="Helvetica", size=10, step=15, x=50, color=colors.black):
        nonlocal y
        if y < 60:
            c.showPage()
            y = 755
        c.setFillColor(color)
        c.setFont(font, size)
        c.drawString(x, y, str(text)[:95])
        y -= step

    write_line(sec.get("full_name", current_user.full_name), "Helvetica-Bold", 18, 22, 50, accent_color)
    write_line(
        f"{sec.get('email', '')}  |  {sec.get('phone', '')}  |  {sec.get('location', '')}",
        "Helvetica",
        9,
        18,
        50,
        colors.HexColor("#475569"),
    )

    def heading(title: str):
        nonlocal y
        y -= 4
        write_line(title.upper(), "Helvetica-Bold", 11, 14, 50, accent_color)
        c.setStrokeColor(accent_color)
        c.line(50, y + 10, 560, y + 10)
        y -= 4

    heading("Professional Summary")
    write_line(sec.get("summary", ""), "Helvetica", 10, 15)

    heading("Education")
    for ed in sec.get("education", []):
        write_line(f"{ed.get('degree', '')} — {ed.get('institution', '')}", "Helvetica-Bold", 10, 14)
        write_line(f"{ed.get('year', '')} | {ed.get('score', '')}", "Helvetica", 9, 15)

    heading("Technical Skills")
    write_line(", ".join(sec.get("skills", [])), "Helvetica", 10, 16)

    heading("Projects")
    for p in sec.get("projects", []):
        write_line(f"• {p}", "Helvetica", 10, 14, 55)

    if sec.get("internships"):
        heading("Internships & Experience")
        for it in sec.get("internships", []):
            write_line(f"• {it}", "Helvetica", 10, 14, 55)

    if sec.get("certifications"):
        heading("Certifications")
        for ct in sec.get("certifications", []):
            write_line(f"• {ct}", "Helvetica", 10, 14, 55)

    c.save()
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{rec.template_name}_resume.pdf"'},
    )


# ---------- 14. Job Description Decoder ----------
@router.post("/decode-jd")
async def decode_job_description(
    jd_text: Optional[str] = Form(default=None),
    file: Optional[UploadFile] = File(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    raw = (jd_text or "").strip()

    if file is not None:
        content = await file.read()
        if len(content) > 3 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="JD file must be <= 3MB.")
        if (file.filename or "").lower().endswith(".pdf") and content.startswith(b"%PDF"):
            raw = (raw + "\n" + extract_pdf_text(content)).strip()
        else:
            raw = (raw + "\n" + content.decode("utf-8", errors="ignore")).strip()

    if len(raw) < 20:
        raise HTTPException(status_code=400, detail="Please provide at least 20 characters of job description text.")

    lower = raw.lower()
    all_skills = db.query(Skill).all()
    extracted_skills = []
    for sk in all_skills:
        token = sk.name.lower().split("/")[0].strip()
        if re.search(rf"(?<!\w){re.escape(token)}(?!\w)", lower):
            extracted_skills.append(sk.name)

    extra_tools = [t for t in ["Docker", "Kubernetes", "Git", "AWS", "Azure", "FastAPI", "React", "PostgreSQL", "PyTorch", "TensorFlow", "AutoCAD", "SolidWorks", "ANSYS", "Revit", "MATLAB"] if t.lower() in lower]
    tools = sorted(set(extracted_skills + extra_tools))

    req_skills = extracted_skills[:8] if extracted_skills else tools[:6]
    pref_skills = extracted_skills[8:14]

    # Extract role title from first line or known career matches
    first_line = raw.splitlines()[0].strip()[:120]
    known_roles = [r.title for r in db.query(CareerRole).all()]
    matched_role = next((r for r in known_roles if r.lower() in lower), first_line or "Engineering Role")

    exp_match = re.search(r"(\d+\s*[-–to]+\s*\d+\s*years?|fresher|0-2\s*years?)", lower)
    exp_req = exp_match.group(0).title() if exp_match else "Entry-Level / Not explicitly specified"

    qual_match = re.findall(r"(b\.?tech|b\.?e\.?|m\.?tech|computer science|ece|eee|mechanical|civil|cgpa[^.\n]*)", lower)
    qualifications = ", ".join(dict.fromkeys(q.upper() if len(q) <= 6 else q.title() for q in qual_match)) or "B.Tech / B.E. in relevant engineering branch"

    responsibilities = [
        line.strip("•-* \t")
        for line in raw.splitlines()
        if len(line.strip()) > 20 and any(v in line.lower() for v in ["build", "design", "develop", "analyze", "collaborate", "maintain", "implement", "manage", "test"])
    ][:5] or ["Design, implement, and test engineering components described in the JD."]

    owned = {
        sk.name.lower()
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    }
    missing = [s for s in req_skills if s.lower() not in owned]

    learning_recs = []
    if missing:
        courses = db.query(Course).limit(6).all()
        for c in courses:
            if any(m.lower() in c.title.lower() or m.lower() in c.description.lower() for m in missing):
                learning_recs.append({"title": c.title, "provider": c.provider, "url": c.url})

    resume_tips = [
        f"Mirror JD keywords ({', '.join(req_skills[:5])}) accurately in your Skills and Projects sections." if req_skills else "Include relevant technical keywords from the JD.",
        f"Address missing skills before applying: {', '.join(missing[:4])}." if missing else "Your profile already covers the extracted required skills!",
    ]

    record = JobDescriptionAnalysis(
        student_id=profile.id,
        raw_text=raw[:15000],
        extracted_role=matched_role,
        required_skills=req_skills,
        preferred_skills=pref_skills,
        qualifications=qualifications,
        experience_req=exp_req,
        responsibilities=responsibilities,
        tools=tools,
        missing_skills=missing,
        resume_suggestions=resume_tips,
    )
    db.add(record)
    db.commit()

    return {
        "id": str(record.id),
        "extracted_role": matched_role,
        "summary": f"Decoded JD for '{matched_role}' ({exp_req}). Identified {len(req_skills)} required skills and {len(missing)} skill gaps against your profile.",
        "required_skills": req_skills,
        "preferred_skills": pref_skills,
        "qualifications": qualifications,
        "experience_requirements": exp_req,
        "responsibilities": responsibilities,
        "tools_and_technologies": tools,
        "eligibility_criteria": qualifications,
        "missing_skills": missing,
        "learning_recommendations": learning_recs[:4],
        "resume_suggestions": resume_tips,
    }


# ---------- 15. Job Match Analyzer ----------
@router.get("/job-match/{job_id}")
def analyze_job_match(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    job = db.query(JobListing).filter(JobListing.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job listing not found.")

    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    branch_code = branch.code if branch else "CSE"

    owned = {
        sk.name.lower(): sk.name
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    }
    for lang in profile.programming_languages or []:
        owned.setdefault(lang.lower(), lang)

    req_skills = job.required_skills or []
    matching = [s for s in req_skills if s.lower() in owned]
    missing = [s for s in req_skills if s.lower() not in owned]

    skill_score = (len(matching) / max(len(req_skills), 1)) * 100.0
    branch_eligible = branch_code in (job.eligible_branches or [])
    branch_score = 100.0 if branch_eligible else 40.0
    exp_fit = 90.0 if (profile.current_year >= 3 or len(profile.internship_experience or []) > 0) else 65.0

    match_score = round(0.55 * skill_score + 0.25 * branch_score + 0.20 * exp_fit, 1)

    suggested_courses = []
    if missing:
        for c in db.query(Course).all():
            if any(m.lower() in c.title.lower() or m.lower() in c.description.lower() for m in missing):
                suggested_courses.append({"title": c.title, "provider": c.provider, "url": c.url})

    return {
        "job_id": str(job.id),
        "job_title": job.title,
        "company_name": job.company_name,
        "job_match_score": match_score,
        "matching_skills": matching,
        "missing_skills": missing,
        "qualification_match": f"{'Eligible' if branch_eligible else 'Adjacent Branch'} ({branch_code} vs {', '.join(job.eligible_branches or [])})",
        "experience_gap": "Meets fresher/intern criteria" if exp_fit >= 85 else "Gain 1 mini-project or summer internship to strengthen readiness",
        "score_calculation": {
            "skill_overlap_55pct": round(skill_score, 1),
            "branch_qualification_25pct": branch_score,
            "experience_year_20pct": exp_fit,
        },
        "recommended_improvements": [
            f"Learn missing skills: {', '.join(missing)}" if missing else "All listed required skills matched!",
            "Tailor your resume bullet points to match the job's required technologies.",
        ],
        "suggested_learning_resources": suggested_courses[:4],
        "disclaimer": "This Job Match Score reflects skill and qualification alignment, NOT the probability of getting hired.",
    }


# ---------- 16. AI Project Evaluator ----------
class ProjectEvalRequest(BaseModel):
    project_title: str = Field(..., min_length=3, max_length=220)
    description: str = Field(..., min_length=20, max_length=6000)
    documentation_text: str = Field(default="", max_length=12000)
    github_url: Optional[str] = Field(default=None, max_length=500)


@router.post("/evaluate-project")
async def evaluate_student_project(
    payload: ProjectEvalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    repo_inspected = False
    repo_notes = "No GitHub repository fetched; evaluation is based strictly on submitted description and documentation."

    readme_extra = ""
    if payload.github_url and "github.com/" in payload.github_url:
        m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", payload.github_url)
        if m:
            owner, repo = m.group(1), m.group(2).rstrip(".git")
            try:
                async with httpx.AsyncClient(timeout=5.0) as client_http:
                    resp = await client_http.get(
                        f"https://api.github.com/repos/{owner}/{repo}",
                        headers={"Accept": "application/vnd.github+json", "User-Agent": "CareerPath-AI"},
                    )
                    if resp.status_code == 200:
                        rdata = resp.json()
                        repo_inspected = True
                        repo_notes = f"Fetched public GitHub metadata for {owner}/{repo} (Language: {rdata.get('language')}, Stars: {rdata.get('stargazers_count')}). Source code internals were not executed."
                        readme_extra = rdata.get("description") or ""
            except Exception:
                repo_notes = "GitHub repository could not be reached online; evaluated submitted text only (source code not inspected)."

    combined = f"{payload.description} {payload.documentation_text} {readme_extra}".lower()
    words = len(re.findall(r"\b\w+\b", combined))

    prob_score = 18.0 if any(k in combined for k in ["problem", "challenge", "solve", "gap", "reduce"]) else 11.0
    obj_score = 14.0 if any(k in combined for k in ["objective", "goal", "aim", "target"]) else 9.0
    tech_score = 22.0 if any(k in combined for k in ["api", "model", "algorithm", "database", "architecture", "test", "docker"]) else 13.0
    doc_score = 20.0 if (len(payload.documentation_text) >= 120 or words >= 120) else 10.0
    use_score = 18.0 if any(k in combined for k in ["user", "student", "real-world", "industry", "dashboard", "deploy"]) else 11.0

    overall = round(min(100.0, prob_score + obj_score + tech_score + doc_score + use_score), 1)

    strengths = []
    weaknesses = []
    improvements = []
    if prob_score >= 16:
        strengths.append("Clear problem motivation and practical engineering framing.")
    else:
        weaknesses.append("Problem statement lacks explicit baseline metrics or target user pain points.")
        improvements.append("Quantify the problem impact (e.g., time saved, error rate reduced).")

    if tech_score >= 20:
        strengths.append("Strong technical stack and implementation structure described.")
    else:
        weaknesses.append("System architecture, database schema, or testing methodology is under-specified.")
        improvements.append("Document system architecture diagram, API endpoints, and automated test coverage.")

    if doc_score < 16:
        weaknesses.append("Documentation is brief; add setup instructions, sample outputs, and limitations.")
        improvements.append("Include README installation steps, ER diagram, and benchmark results.")
    else:
        strengths.append("Well-detailed documentation supporting project reproducibility.")

    ev = ProjectEvaluation(
        student_id=profile.id,
        project_title=payload.project_title,
        description=payload.description,
        documentation_text=payload.documentation_text,
        github_url=payload.github_url,
        repo_inspected=repo_inspected,
        overall_score=overall,
        criteria_scores={
            "problem_statement_max_20": prob_score,
            "objectives_max_15": obj_score,
            "technical_implementation_max_25": tech_score,
            "documentation_quality_max_20": doc_score,
            "practical_usefulness_max_20": use_score,
        },
        strengths=strengths,
        weaknesses=weaknesses or ["Minor polish on edge-case testing."],
        improvements=improvements or ["Add CI/CD and performance benchmarks."],
        future_enhancements=[
            "Add automated integration tests and Docker containerization",
            "Publish live demo screenshots and reproducible benchmark dataset",
        ],
    )
    db.add(ev)
    db.commit()

    return {
        "id": str(ev.id),
        "project_title": ev.project_title,
        "overall_score": ev.overall_score,
        "repo_inspected": repo_inspected,
        "inspection_notice": repo_notes,
        "criteria_scores": ev.criteria_scores,
        "strengths": ev.strengths,
        "weaknesses": ev.weaknesses,
        "improvements": ev.improvements,
        "future_enhancements": ev.future_enhancements,
    }


# ---------- 17. Learning Difficulty Detector ----------
@router.get("/learning-difficulty")
def detect_learning_difficulties(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    assessments = db.query(Assessment).filter(Assessment.student_id == profile.id).all()
    a_ids = [a.id for a in assessments]

    difficult_topics = {}
    if a_ids:
        ans_rows = (
            db.query(AssessmentAnswer, AssessmentQuestion)
            .join(AssessmentQuestion, AssessmentAnswer.question_id == AssessmentQuestion.id)
            .filter(AssessmentAnswer.assessment_id.in_(a_ids))
            .all()
        )
        for ans, q in ans_rows:
            if ans.score_earned < 70:
                dim = q.dimension.replace("_", " ").title()
                difficult_topics.setdefault(dim, {"misses": 0, "sample_question": q.prompt})
                difficult_topics[dim]["misses"] += 1

    # Check failed coding submissions
    failed_coding = (
        db.query(CodingSubmission, CodingChallenge)
        .join(CodingChallenge, CodingSubmission.challenge_id == CodingChallenge.id)
        .filter(CodingSubmission.student_id == profile.id, CodingSubmission.status != "passed")
        .all()
    )
    for sub, ch in failed_coding:
        topic = f"{ch.topic} ({ch.language.upper()})"
        difficult_topics.setdefault(topic, {"misses": 0, "sample_question": ch.title})
        difficult_topics[topic]["misses"] += 1

    # Check low-scoring interview attempts
    low_interviews = (
        db.query(InterviewAttempt, InterviewQuestion)
        .join(InterviewQuestion, InterviewAttempt.question_id == InterviewQuestion.id)
        .filter(InterviewAttempt.student_id == profile.id, InterviewAttempt.score < 65)
        .all()
    )
    for att, iq in low_interviews:
        topic = f"Interview: {iq.category}"
        difficult_topics.setdefault(topic, {"misses": 0, "sample_question": iq.question_text[:90]})
        difficult_topics[topic]["misses"] += 1

    gap_items = []
    today = date.today()
    revision_schedule = []
    for idx, (topic, info) in enumerate(sorted(difficult_topics.items(), key=lambda x: x[1]["misses"], reverse=True)):
        gap_items.append(
            {
                "topic": topic,
                "repeated_gap_count": info["misses"],
                "severity": "High" if info["misses"] >= 2 else "Moderate",
                "simpler_explanation": f"Break '{topic}' down into first-principles examples: start with 1 solved walkthrough before timed practice.",
                "suggested_practice": f"Complete 3 beginner-level drills related to '{info['sample_question'][:70]}'.",
            }
        )
        revision_schedule.append(
            {
                "day": (today + timedelta(days=idx + 1)).isoformat(),
                "topic": topic,
                "duration_minutes": 45,
                "activity": f"Concept review + 2 practice problems on {topic}",
            }
        )

    return {
        "detected_difficulties_count": len(gap_items),
        "difficult_topics": gap_items,
        "revision_schedule": revision_schedule,
        "status_message": (
            "Identified repeated gap areas from your quizzes, coding attempts, and interview scores."
            if gap_items
            else "No repeated learning difficulties detected yet! Keep taking assessments and coding challenges."
        ),
    }
