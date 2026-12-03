"""Resume Analyzer routes: secure PDF upload, PyMuPDF extraction, ATS analysis, PDF report, and deletion."""

from io import BytesIO
from pathlib import Path
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from ai_engine.resume_parser import analyze_resume_text, extract_pdf_text
from app.api.routes.students import _ensure_student_profile
from app.core.config import get_settings
from app.core.security import get_current_user
from app.db.session import get_db
from app.models.career import CareerRole, CareerSkill
from app.models.intelligence import Resume, ResumeAnalysis, ResumeSkill
from app.models.projects import Project, ProjectCareer
from app.models.user import Skill, User
from app.services.audit import record_audit


router = APIRouter(prefix="/api/resumes", tags=["Resume Analyzer"])
settings = get_settings()


def _serialize_analysis(resume: Resume, analysis: ResumeAnalysis, detected_skills: list) -> dict:
    return {
        "resume_id": str(resume.id),
        "original_filename": resume.original_filename,
        "file_size_bytes": resume.file_size_bytes,
        "uploaded_at": resume.created_at.isoformat(),
        "analysis_id": str(analysis.id),
        "target_role_name": analysis.target_role_name,
        "overall_score": analysis.overall_score,
        "completeness_score": analysis.completeness_score,
        "ats_score": analysis.ats_score,
        "scoring_criteria": analysis.scoring_criteria,
        "parsed_info": analysis.parsed_info,
        "detected_sections": analysis.detected_sections,
        "missing_sections": analysis.missing_sections,
        "detected_skills": detected_skills,
        "missing_skills": analysis.missing_skills,
        "grammar_suggestions": analysis.grammar_suggestions,
        "improvement_suggestions": analysis.improvement_suggestions,
        "suggested_projects": analysis.suggested_projects,
    }


@router.post("/upload")
async def upload_and_analyze_resume(
    request: Request,
    file: UploadFile = File(...),
    target_career_slug: Optional[str] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)

    if file.content_type not in {"application/pdf", "application/x-pdf"} and not (
        file.filename or ""
    ).lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF resumes are accepted.",
        )

    pdf_bytes = await file.read()
    max_bytes = settings.MAX_RESUME_SIZE_MB * 1024 * 1024
    if len(pdf_bytes) == 0 or len(pdf_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Resume size must be between 1 byte and {settings.MAX_RESUME_SIZE_MB}MB.",
        )
    if not pdf_bytes.startswith(b"%PDF"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file header.",
        )

    try:
        extracted_text = extract_pdf_text(pdf_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not parse PDF text. Ensure the PDF is valid and uncorrupted.",
        ) from exc

    resumes_dir = Path(settings.UPLOAD_DIR) / "resumes"
    resumes_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{current_user.id}_{uuid.uuid4().hex[:12]}.pdf"
    storage_path = resumes_dir / stored_name
    storage_path.write_bytes(pdf_bytes)

    resume = Resume(
        student_id=profile.id,
        original_filename=Path(file.filename or "resume.pdf").name[:200],
        stored_filename=stored_name,
        storage_path=str(storage_path),
        file_size_bytes=len(pdf_bytes),
        mime_type="application/pdf",
        extracted_text=extracted_text[:20000],
        is_deleted=False,
    )
    db.add(resume)
    db.flush()

    target_role = None
    target_req_skills = None
    suggested_projects = []
    if target_career_slug:
        target_role = db.query(CareerRole).filter(CareerRole.slug == target_career_slug).first()
        if target_role:
            req_rows = (
                db.query(CareerSkill, Skill)
                .join(Skill, CareerSkill.skill_id == Skill.id)
                .filter(CareerSkill.career_id == target_role.id)
                .all()
            )
            target_req_skills = [sk.name for _, sk in req_rows]
            proj_rows = (
                db.query(Project)
                .join(ProjectCareer, ProjectCareer.project_id == Project.id)
                .filter(ProjectCareer.career_id == target_role.id)
                .limit(3)
                .all()
            )
            suggested_projects = [{"slug": p.slug, "title": p.title} for p in proj_rows]

    all_skills = [{"id": str(s.id), "name": s.name} for s in db.query(Skill).all()]
    result = analyze_resume_text(
        extracted_text,
        known_skills=all_skills,
        target_role_name=target_role.title if target_role else None,
        target_required_skills=target_req_skills,
    )

    analysis = ResumeAnalysis(
        resume_id=resume.id,
        target_career_id=target_role.id if target_role else None,
        target_role_name=target_role.title if target_role else None,
        overall_score=result["overall_score"],
        completeness_score=result["completeness_score"],
        ats_score=result["ats_score"],
        scoring_criteria=result["scoring_criteria"],
        parsed_info=result["parsed_info"],
        detected_sections=result["detected_sections"],
        missing_sections=result["missing_sections"],
        missing_skills=result["missing_skills"],
        grammar_suggestions=result["grammar_suggestions"],
        improvement_suggestions=result["improvement_suggestions"],
        suggested_projects=suggested_projects,
    )
    db.add(analysis)
    db.flush()

    for ds in result["detected_skills"]:
        db.add(
            ResumeSkill(
                resume_analysis_id=analysis.id,
                skill_name=ds["skill_name"],
                matched_skill_id=uuid.UUID(ds["skill_id"]),
                confidence=ds["confidence"],
            )
        )

    db.commit()
    db.refresh(resume)
    db.refresh(analysis)

    record_audit(
        db,
        action="resume_uploaded",
        resource_type="resume",
        resource_id=str(resume.id),
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        request=request,
    )

    return _serialize_analysis(resume, analysis, result["detected_skills"])


@router.get("")
def list_my_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    resumes = (
        db.query(Resume)
        .filter(Resume.student_id == profile.id, Resume.is_deleted == False)  # noqa: E712
        .order_by(Resume.created_at.desc())
        .all()
    )
    items = []
    for r in resumes:
        analysis = (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.resume_id == r.id)
            .order_by(ResumeAnalysis.created_at.desc())
            .first()
        )
        if analysis:
            skills = [
                {"skill_name": rs.skill_name, "confidence": rs.confidence}
                for rs in db.query(ResumeSkill).filter(ResumeSkill.resume_analysis_id == analysis.id).all()
            ]
            items.append(_serialize_analysis(r, analysis, skills))
    return items


@router.get("/{resume_id}/report")
def download_resume_report_pdf(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.is_deleted == False).first()  # noqa: E712
    if not resume or resume.student_id != profile.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.resume_id == resume.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")

    skills = [rs.skill_name for rs in db.query(ResumeSkill).filter(ResumeSkill.resume_analysis_id == analysis.id).all()]

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    y = 750
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "CareerPath AI — Resume Analysis Report")
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Candidate: {current_user.full_name} ({current_user.email})")
    y -= 16
    c.drawString(50, y, f"File: {resume.original_filename} | Target Role: {analysis.target_role_name or 'General B.Tech'}")
    y -= 24
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, f"Scores: Overall {analysis.overall_score}/100 | ATS {analysis.ats_score}/100 | Completeness {analysis.completeness_score}%")
    y -= 24
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Detected Skills:")
    y -= 16
    c.setFont("Helvetica", 10)
    c.drawString(60, y, ", ".join(skills) or "None detected")
    y -= 22
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Missing Skills for Target Role:")
    y -= 16
    c.setFont("Helvetica", 10)
    c.drawString(60, y, ", ".join(analysis.missing_skills or []) or "None")
    y -= 22
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Actionable Improvement Suggestions:")
    y -= 16
    c.setFont("Helvetica", 10)
    for sug in (analysis.grammar_suggestions or []) + (analysis.improvement_suggestions or []):
        if y < 70:
            c.showPage()
            y = 750
        c.drawString(60, y, f"- {sug[:95]}")
        y -= 15
    c.save()
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="resume_report_{resume_id}.pdf"'},
    )


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.is_deleted == False).first()  # noqa: E712
    if not resume or resume.student_id != profile.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    p = Path(resume.storage_path)
    if p.exists():
        p.unlink()
    resume.is_deleted = True
    resume.extracted_text = ""
    db.commit()

    record_audit(
        db,
        action="resume_deleted",
        resource_type="resume",
        resource_id=str(resume.id),
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        request=request,
    )
    return {"message": "Resume and extracted text permanently deleted."}
