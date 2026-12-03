"""Step 2 Expansion Routes: AI Career Twin, 3/6/12-Mo Roadmap Generator, Smart Skill Prediction,
Career Salary Predictor, Placement Readiness Score, Career Demand Analyzer, Career Comparison & Decision Simulator.
"""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.routes.recommendations import _generate_for_profile
from app.api.routes.students import _ensure_student_profile
from app.core.security import get_current_user, get_optional_user
from app.db.session import get_db
from app.models.career import Assessment, CareerRole, CareerSkill
from app.models.expansion import CareerDemandRecord, CareerTwin, CodingSubmission
from app.models.intelligence import InterviewAttempt, Resume, ResumeAnalysis
from app.models.learning import Course, CourseSkill, LearningRoadmap, RoadmapStep, StudentLearningProgress
from app.models.opportunities import SalaryRecord
from app.models.projects import Project, ProjectCareer, StudentProject
from app.models.user import Branch, Skill, StudentInterest, StudentProfile, StudentSkill, User


router = APIRouter(prefix="/api/intelligence", tags=["Career Intelligence Expansion"])


class TwinSimulateRequest(BaseModel):
    career_slugs: List[str] = Field(..., min_length=1, max_length=4)


class RoadmapGeneratorRequest(BaseModel):
    career_slug: str
    horizon_months: int = Field(default=6, pattern="^(3|6|12)$") if False else Field(default=6)


class SalaryPredictRequest(BaseModel):
    career_slug: str
    experience_years: float = Field(default=0.5, ge=0.0, le=25.0)
    location: str = Field(default="Hyderabad", max_length=100)
    skills: List[str] = Field(default_factory=list)


class DecisionSimRequest(BaseModel):
    option_a_slug: str
    option_b_slug: str


def _compute_placement_readiness(db: Session, profile: StudentProfile) -> dict:
    skills_rows = (
        db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    )
    avg_skill = (
        sum(ss.proficiency_score for ss, _ in skills_rows) / len(skills_rows)
        if skills_rows
        else 0.0
    )
    tech_skills_score = round(min(100.0, len(skills_rows) * 10 + avg_skill * 0.4), 1)

    passed_coding = (
        db.query(CodingSubmission)
        .filter(CodingSubmission.student_id == profile.id, CodingSubmission.status == "passed")
        .count()
    )
    coding_score = round(min(100.0, passed_coding * 20.0 + (20.0 if profile.programming_languages else 0.0)), 1)

    completed_projects = (
        db.query(StudentProject)
        .filter(StudentProject.student_id == profile.id, StudentProject.status == "completed")
        .count()
    )
    total_projects = completed_projects + len(profile.projects_summary or [])
    projects_score = round(min(100.0, total_projects * 30.0), 1)

    latest_resume = (
        db.query(Resume)
        .filter(Resume.student_id == profile.id, Resume.is_deleted == False)  # noqa: E712
        .order_by(Resume.created_at.desc())
        .first()
    )
    latest_analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.resume_id == latest_resume.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
        if latest_resume
        else None
    )
    resume_score = round(latest_analysis.ats_score if latest_analysis else 0.0, 1)

    certs_count = len(profile.certifications or [])
    cert_score = round(min(100.0, certs_count * 35.0), 1)

    interviews = db.query(InterviewAttempt).filter(InterviewAttempt.student_id == profile.id).all()
    interview_score = round(sum(i.score for i in interviews) / len(interviews), 1) if interviews else 0.0

    latest_assess = (
        db.query(Assessment)
        .filter(Assessment.student_id == profile.id)
        .order_by(Assessment.attempt_number.desc())
        .first()
    )
    comm_score = round(
        float((latest_assess.dimension_scores or {}).get("communication", 0.0)) if latest_assess else 0.0,
        1,
    )

    weights = {
        "technical_skills": (tech_skills_score, 0.22),
        "coding_ability": (coding_score, 0.16),
        "projects": (projects_score, 0.18),
        "resume_quality": (resume_score, 0.14),
        "certifications": (cert_score, 0.08),
        "interview_preparation": (interview_score, 0.14),
        "communication": (comm_score, 0.08),
    }
    overall = round(sum(val * w for val, w in weights.values()), 1)

    missing_reqs = []
    suggestions = []
    if tech_skills_score < 60:
        missing_reqs.append("Fewer than 5 verified/rated technical skills")
        suggestions.append("Add and master core skills required by your target role in Skill Gap Analyzer.")
    if coding_score < 40:
        missing_reqs.append("No passed coding challenges in Coding Practice Arena")
        suggestions.append("Solve at least 3 beginner/intermediate DSA or SQL problems in Coding Practice Arena.")
    if projects_score < 50:
        missing_reqs.append("Fewer than 2 completed engineering projects")
        suggestions.append("Build and mark at least 2 projects as completed in Project Explorer.")
    if resume_score == 0:
        missing_reqs.append("No PDF resume uploaded for ATS analysis")
        suggestions.append("Generate or upload a resume in Resume Builder / Analyzer to benchmark ATS readiness.")
    if cert_score == 0:
        missing_reqs.append("No certifications recorded")
        suggestions.append("Complete 1+ verified NPTEL / Coursera / freeCodeCamp certification.")
    if interview_score < 50:
        missing_reqs.append("Limited mock interview practice")
        suggestions.append("Complete at least 3 chat-based mock interview rounds.")
    if comm_score == 0:
        missing_reqs.append("Career & communication assessment not yet completed")
        suggestions.append("Take the Interactive Career Assessment to benchmark communication & analytical skills.")

    return {
        "overall_readiness_score": overall,
        "categories": [
            {"category": k.replace("_", " ").title(), "score": v, "weight_pct": int(w * 100)}
            for k, (v, w) in weights.items()
        ],
        "missing_requirements": missing_reqs,
        "improvement_suggestions": suggestions or ["Strong preparation across all categories — continue applying and mocking!"],
        "preparation_roadmap": [
            {"phase": "Weeks 1-2", "focus": missing_reqs[0] if missing_reqs else "Mock Interviews & DSA", "target": "Close highest-weight missing requirement"},
            {"phase": "Weeks 3-4", "focus": "Portfolio & ATS Resume Polish", "target": "Complete capstone documentation and ATS score >= 75"},
            {"phase": "Weeks 5-6", "focus": "Targeted Applications & Interviews", "target": "Apply to matched internships/jobs and complete 5+ mock turns"},
        ],
        "disclaimer": "This Placement Readiness Score is a preparation indicator based on recorded platform activity, not a prediction or guarantee of placement success.",
    }


@router.get("/career-twin")
def get_career_twin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    branch_code = branch.code if branch else "CSE"

    rec_bundle = _generate_for_profile(
        db, current_user, profile, language=current_user.preferred_language, top_k=5, persist=True
    )
    readiness = _compute_placement_readiness(db, profile)

    skills_owned = [
        f"{sk.name} ({ss.proficiency_level})"
        for ss, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    ]
    interests = [
        i.interest_name
        for i in db.query(StudentInterest).filter(StudentInterest.student_id == profile.id).all()
    ]

    top_recs = rec_bundle["recommendations"]
    missing_skills = []
    if top_recs:
        missing_skills = top_recs[0]["missing_skills"][:6]

    pathway_sims = [
        {
            "career_slug": r["slug"],
            "career_title": r["title"],
            "match_score": r["match_score"],
            "missing_skills_count": len(r["missing_skills"]),
            "estimated_prep_weeks": max(4, len(r["missing_skills"]) * 2),
            "salary_band_lpa": f"₹{r['salary_min_lpa']}–{r['salary_max_lpa']} LPA",
            "explanation": r["rag_explanation"],
        }
        for r in top_recs[:4]
    ]

    summary = (
        f"Digital Career Twin for {current_user.full_name} ({branch_code}, Year {profile.current_year}"
        f"{', CGPA ' + str(profile.cgpa_or_percentage) if profile.cgpa_or_percentage else ''}). "
        f"Profile completeness is {profile.profile_completion}% with {len(skills_owned)} tracked skills and "
        f"{len(profile.projects_summary or [])} listed projects."
    )

    twin = db.query(CareerTwin).filter(CareerTwin.student_id == profile.id).first()
    if not twin:
        twin = CareerTwin(student_id=profile.id)
        db.add(twin)

    twin.readiness_score = readiness["overall_readiness_score"]
    twin.profile_summary = summary
    twin.strengths = skills_owned[:6] + interests[:3]
    twin.missing_skills = missing_skills
    twin.improvement_areas = readiness["missing_requirements"]
    twin.pathway_simulations = pathway_sims
    twin.snapshot_metrics = {
        "branch_code": branch_code,
        "cgpa": profile.cgpa_or_percentage,
        "academic_year": profile.current_year,
        "projects_count": len(profile.projects_summary or []),
        "certifications_count": len(profile.certifications or []),
        "archetype": (rec_bundle.get("cluster") or {}).get("archetype"),
    }
    db.commit()
    db.refresh(twin)

    return {
        "id": str(twin.id),
        "profile_summary": twin.profile_summary,
        "readiness_score": twin.readiness_score,
        "strengths": twin.strengths,
        "missing_skills": twin.missing_skills,
        "improvement_areas": twin.improvement_areas,
        "pathway_simulations": twin.pathway_simulations,
        "snapshot_metrics": twin.snapshot_metrics,
        "top_recommendations": top_recs,
        "updated_at": twin.updated_at.isoformat(),
    }


@router.post("/career-twin/simulate")
def simulate_twin_pathways(
    payload: TwinSimulateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    student_skill_names = {
        sk.name.lower()
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    }
    roles = db.query(CareerRole).filter(CareerRole.slug.in_(payload.career_slugs)).all()
    sims = []
    for r in roles:
        req = [
            sk.name
            for _, sk in db.query(CareerSkill, Skill)
            .join(Skill, CareerSkill.skill_id == Skill.id)
            .filter(CareerSkill.career_id == r.id)
            .all()
        ]
        matched = [s for s in req if s.lower() in student_skill_names]
        missing = [s for s in req if s.lower() not in student_skill_names]
        fit_pct = round((len(matched) / max(len(req), 1)) * 100, 1)
        sims.append(
            {
                "career_slug": r.slug,
                "career_title": r.title,
                "skill_alignment_pct": fit_pct,
                "matched_skills": matched,
                "missing_skills": missing,
                "estimated_prep_weeks": max(4, len(missing) * 3),
                "salary_band_lpa": f"₹{r.salary_min_lpa}–{r.salary_max_lpa} LPA",
            }
        )
    return {
        "simulations": sims,
        "note": "Simulated pathway alignment based on your current Career Twin skills; not a hiring probability.",
    }


@router.post("/roadmap-generator")
def generate_horizon_roadmap(
    payload: RoadmapGeneratorRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.horizon_months not in {3, 6, 12}:
        raise HTTPException(status_code=400, detail="horizon_months must be 3, 6, or 12.")

    profile = _ensure_student_profile(db, current_user)
    role = db.query(CareerRole).filter(CareerRole.slug == payload.career_slug).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")

    owned_skill_ids = {
        ss.skill_id
        for ss in db.query(StudentSkill).filter(StudentSkill.student_id == profile.id).all()
        if ss.proficiency_score >= 60
    }
    req_skills = (
        db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .filter(CareerSkill.career_id == role.id)
        .all()
    )
    missing_skills = [sk for _, sk in req_skills if sk.id not in owned_skill_ids]
    all_req_names = [sk.name for _, sk in req_skills]

    # Check completed courses & projects to adapt roadmap
    completed_courses = (
        db.query(StudentLearningProgress)
        .filter(StudentLearningProgress.student_id == profile.id, StudentLearningProgress.status == "completed")
        .count()
    )
    completed_projects = (
        db.query(StudentProject)
        .filter(StudentProject.student_id == profile.id, StudentProject.status == "completed")
        .count()
    )

    courses = (
        db.query(Course)
        .join(CourseSkill, CourseSkill.course_id == Course.id)
        .filter(CourseSkill.skill_id.in_([sk.id for _, sk in req_skills]))
        .distinct()
        .limit(4)
        .all()
    ) if req_skills else []

    projects = (
        db.query(Project)
        .join(ProjectCareer, ProjectCareer.project_id == Project.id)
        .filter(ProjectCareer.career_id == role.id)
        .limit(3)
        .all()
    )

    total_weeks = payload.horizon_months * 4
    start = date.today()
    phases = [
        ("Foundations & Core Skill Gaps", 0.30, "beginner", [s.name for s in missing_skills[:3]] or all_req_names[:2]),
        ("Hands-On Tooling & Mini-Projects", 0.30, "intermediate", role.tools_technologies[:3] or ["Core Tooling"]),
        ("Capstone Build & Certification", 0.25, "intermediate", [p.title for p in projects[:2]] or [f"{role.title} Capstone"]),
        ("Internship, Resume & Interview Prep", 0.15, "advanced", ["ATS Resume Tailoring", "Coding & Mock Interviews", "Internship Applications"]),
    ]

    # Save into LearningRoadmap + RoadmapStep for persistent completion tracking
    rm = LearningRoadmap(
        student_id=profile.id,
        career_id=role.id,
        title=f"{role.title} — {payload.horizon_months}-Month Personalized Roadmap",
        description=(
            f"Adaptive {payload.horizon_months}-month plan ({total_weeks} weeks). "
            f"Accounts for {completed_courses} completed courses and {completed_projects} completed projects."
        ),
        estimated_weeks=total_weeks,
        is_template=False,
    )
    db.add(rm)
    db.flush()

    weekly_tasks = []
    step_list = []
    cur_week = 1
    for idx, (title, frac, lvl, topics) in enumerate(phases, start=1):
        span = max(1, round(total_weeks * frac))
        deadline = (start + timedelta(weeks=cur_week + span - 1)).isoformat()
        step = RoadmapStep(
            roadmap_id=rm.id,
            step_order=idx,
            level=lvl,
            title=f"Weeks {cur_week}-{cur_week + span - 1}: {title}",
            description=f"Milestone due {deadline}. Focus: {', '.join(topics)}.",
            topics=topics,
            practice_exercises=[f"Complete weekly labs on {topics[0]}", "Update GitHub & progress tracker"],
            mini_project_idea=projects[idx % len(projects)].title if projects else f"{role.title} Milestone Project",
            estimated_hours=span * (profile.weekly_learning_hours or 10),
            resource_links=[{"label": c.title, "url": c.url} for c in courses[:2]],
            is_completed=False,
        )
        db.add(step)
        db.flush()
        step_list.append(
            {
                "id": str(step.id),
                "step_order": idx,
                "level": lvl,
                "title": step.title,
                "deadline": deadline,
                "topics": topics,
                "is_completed": False,
            }
        )
        for w in range(cur_week, min(total_weeks + 1, cur_week + span)):
            weekly_tasks.append(
                {
                    "week": w,
                    "milestone_phase": title,
                    "task": f"Week {w}: Practice {topics[w % len(topics)]} ({profile.weekly_learning_hours or 10} hrs)",
                    "due_date": (start + timedelta(weeks=w)).isoformat(),
                }
            )
        cur_week += span

    db.commit()

    return {
        "roadmap_id": str(rm.id),
        "title": rm.title,
        "horizon_months": payload.horizon_months,
        "total_weeks": total_weeks,
        "required_skills": all_req_names,
        "missing_skills": [s.name for s in missing_skills],
        "recommended_courses": [{"title": c.title, "provider": c.provider, "url": c.url} for c in courses],
        "certifications": role.recommended_certifications,
        "projects": [{"slug": p.slug, "title": p.title, "difficulty": p.difficulty} for p in projects],
        "internship_prep": f"Target {role.title} summer/final-year internships after Milestone 2; apply with tailored ATS resume.",
        "interview_prep": f"Complete 10+ {role.title} technical & coding turns in AI Mock Interview Chat.",
        "milestones": step_list,
        "weekly_tasks": weekly_tasks,
    }


@router.get("/skill-predictions")
def smart_skill_predictions(
    career_slug: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    branch = db.query(Branch).filter(Branch.id == profile.branch_id).first() if profile.branch_id else None
    branch_code = branch.code if branch else "CSE"

    owned_names = {
        sk.name.lower()
        for _, sk in db.query(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .filter(StudentSkill.student_id == profile.id)
        .all()
    }

    role = db.query(CareerRole).filter(CareerRole.slug == career_slug).first() if career_slug else None
    demand_rows = db.query(CareerDemandRecord).all()
    matching_demands = [
        d for d in demand_rows
        if (role and d.career_role.lower() == role.title.lower()) or (not role and d.branch_code == branch_code)
    ] or demand_rows[:3]

    predictions = []
    seen = set()

    if role:
        req_rows = (
            db.query(CareerSkill, Skill)
            .join(Skill, CareerSkill.skill_id == Skill.id)
            .filter(CareerSkill.career_id == role.id)
            .order_by(CareerSkill.importance_weight.desc())
            .all()
        )
        for cs, sk in req_rows:
            if sk.name.lower() not in owned_names and sk.name.lower() not in seen:
                seen.add(sk.name.lower())
                predictions.append(
                    {
                        "skill": sk.name,
                        "importance_score": int(min(99, cs.importance_weight * 72)),
                        "priority": "High" if cs.is_mandatory else "Medium",
                        "trend_tag": "Core Career Requirement",
                        "reason": f"Mandatory/core skill for {role.title} ({cs.required_level} level expected).",
                        "source_name": role.source_name,
                        "last_verified_date": role.last_verified_date,
                    }
                )

    for d in matching_demands:
        for em in d.emerging_skills or []:
            if em.lower() not in owned_names and em.lower() not in seen:
                seen.add(em.lower())
                predictions.append(
                    {
                        "skill": em,
                        "importance_score": min(98, d.demand_index),
                        "priority": "High" if d.demand_index >= 85 else "Medium",
                        "trend_tag": f"Emerging (+{d.yoy_growth_pct}% YoY role growth)",
                        "reason": f"Frequently emerging in {d.career_role} job descriptions ({d.industry_notes})",
                        "source_name": d.source_name,
                        "last_verified_date": d.last_verified_date,
                    }
                )
        for fq in d.frequent_jd_skills or []:
            if fq.lower() not in owned_names and fq.lower() not in seen:
                seen.add(fq.lower())
                predictions.append(
                    {
                        "skill": fq,
                        "importance_score": max(70, d.demand_index - 5),
                        "priority": "Medium",
                        "trend_tag": "Frequently Requested in JDs",
                        "reason": f"Appears across top hiring hubs ({', '.join(d.top_locations[:3])}) for {d.career_role}.",
                        "source_name": d.source_name,
                        "last_verified_date": d.last_verified_date,
                    }
                )

    predictions.sort(key=lambda x: x["importance_score"], reverse=True)
    return {"branch_code": branch_code, "target_role": role.title if role else f"{branch_code} Roles", "predictions": predictions[:12]}


@router.post("/salary-predictor")
def predict_career_salary(
    payload: SalaryPredictRequest,
    db: Session = Depends(get_db),
):
    role = db.query(CareerRole).filter(CareerRole.slug == payload.career_slug).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")

    base_min = role.salary_min_lpa
    base_max = role.salary_max_lpa
    base_mid = (base_min + base_max) / 2.0

    # Experience multiplier
    exp = payload.experience_years
    exp_mult = 1.0 if exp <= 1.5 else (1.45 if exp <= 3.5 else (2.1 if exp <= 6.5 else 2.8))

    # Location factor
    loc_lower = payload.location.lower()
    loc_mult = 1.15 if any(c in loc_lower for c in ["bengaluru", "bangalore", "hyderabad", "mumbai", "gurugram"]) else 1.0
    is_intl = any(c in loc_lower for c in ["us", "united states", "germany", "uk", "europe", "remote global"])

    # Skill coverage factor
    req_skills = [
        sk.name.lower()
        for _, sk in db.query(CareerSkill, Skill)
        .join(Skill, CareerSkill.skill_id == Skill.id)
        .filter(CareerSkill.career_id == role.id)
        .all()
    ]
    user_skills_lower = {s.lower().strip() for s in payload.skills}
    matched_count = sum(1 for rs in req_skills if rs in user_skills_lower)
    skill_ratio = (matched_count / max(len(req_skills), 1)) if req_skills else 0.5
    skill_mult = 0.90 + 0.25 * skill_ratio

    est_min = round(base_min * exp_mult * loc_mult * skill_mult, 1)
    est_mid = round(base_mid * exp_mult * loc_mult * skill_mult, 1)
    est_max = round(base_max * exp_mult * loc_mult * skill_mult, 1)

    market_refs = db.query(SalaryRecord).filter(SalaryRecord.career_role.ilike(f"%{role.title}%")).all()
    currency = "INR (LPA)"
    if is_intl and "germany" in loc_lower:
        currency = "EUR (Estimated Annual Equivalent)"
    elif is_intl:
        currency = "USD (Estimated Annual Equivalent)"

    return {
        "career_role": role.title,
        "location": payload.location,
        "experience_years": exp,
        "currency": currency,
        "estimated_min_lpa": est_min,
        "estimated_median_lpa": est_mid,
        "estimated_max_lpa": est_max,
        "entry_vs_experienced": [
            {"band": "Entry (0-2 yrs)", "min_lpa": round(base_min * loc_mult, 1), "max_lpa": round(base_max * loc_mult, 1)},
            {"band": "Mid (3-5 yrs)", "min_lpa": round(base_min * 1.6 * loc_mult, 1), "max_lpa": round(base_max * 1.75 * loc_mult, 1)},
            {"band": "Senior (6+ yrs)", "min_lpa": round(base_min * 2.5 * loc_mult, 1), "max_lpa": round(base_max * 2.8 * loc_mult, 1)},
        ],
        "factors": [
            f"Base fresher market range for {role.title}: ₹{base_min}–{base_max} LPA",
            f"Experience factor ({exp} yrs): {exp_mult}x multiplier",
            f"Location tier ({payload.location}): {loc_mult}x market adjustment",
            f"Skill alignment ({matched_count}/{len(req_skills)} role skills matched): {round(skill_mult, 2)}x adjustment",
        ],
        "source_name": market_refs[0].source_name if market_refs else role.source_name,
        "last_updated_date": market_refs[0].last_verified_date if market_refs else role.last_verified_date,
        "disclaimer": "Estimated compensation range derived from curated market benchmarks and heuristic adjustments — never a guaranteed salary or offer.",
    }


@router.get("/placement-readiness")
def get_placement_readiness(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_student_profile(db, current_user)
    return _compute_placement_readiness(db, profile)


@router.get("/career-demand")
def get_career_demand(
    branch: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(CareerDemandRecord)
    if branch:
        query = query.filter(CareerDemandRecord.branch_code == branch.upper())
    rows = query.order_by(CareerDemandRecord.demand_index.desc()).all()
    return [
        {
            "id": str(r.id),
            "career_role": r.career_role,
            "branch_code": r.branch_code,
            "demand_index": r.demand_index,
            "yoy_growth_pct": r.yoy_growth_pct,
            "top_locations": r.top_locations,
            "emerging_skills": r.emerging_skills,
            "frequent_jd_skills": r.frequent_jd_skills,
            "industry_notes": r.industry_notes,
            "source_name": r.source_name,
            "last_verified_date": r.last_verified_date,
            "data_status": r.data_status,
        }
        for r in rows
    ]


@router.get("/compare-careers")
def compare_multiple_careers(
    slugs: str = Query(default="full-stack-developer,ai-engineer,data-scientist"),
    db: Session = Depends(get_db),
):
    slug_list = [s.strip() for s in slugs.split(",") if s.strip()][:4]
    roles = db.query(CareerRole).filter(CareerRole.slug.in_(slug_list)).all()
    items = []
    for r in roles:
        req_skills = [
            f"{sk.name} ({cs.required_level})"
            for cs, sk in db.query(CareerSkill, Skill)
            .join(Skill, CareerSkill.skill_id == Skill.id)
            .filter(CareerSkill.career_id == r.id)
            .all()
        ]
        demand = db.query(CareerDemandRecord).filter(CareerDemandRecord.career_role.ilike(f"%{r.title}%")).first()
        projs = (
            db.query(Project)
            .join(ProjectCareer, ProjectCareer.project_id == Project.id)
            .filter(ProjectCareer.career_id == r.id)
            .limit(3)
            .all()
        )
        items.append(
            {
                "slug": r.slug,
                "title": r.title,
                "required_skills": req_skills,
                "learning_duration_weeks": max(8, len(req_skills) * 2),
                "salary_range_lpa": f"₹{r.salary_min_lpa}–{r.salary_max_lpa} LPA",
                "salary_max_lpa": r.salary_max_lpa,
                "demand_index": demand.demand_index if demand else 78,
                "certifications": r.recommended_certifications,
                "projects": [p.title for p in projs],
                "education": r.educational_qualifications,
                "growth_outlook": r.growth_outlook,
            }
        )
    return {"careers": items}


@router.post("/decision-simulator")
def career_decision_simulator(
    payload: DecisionSimRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    a = db.query(CareerRole).filter(CareerRole.slug == payload.option_a_slug).first()
    b = db.query(CareerRole).filter(CareerRole.slug == payload.option_b_slug).first()
    if not a or not b:
        raise HTTPException(status_code=404, detail="Selected career role not found.")

    owned = set()
    if current_user:
        prof = _ensure_student_profile(db, current_user)
        owned = {
            sk.name.lower()
            for _, sk in db.query(StudentSkill, Skill)
            .join(Skill, StudentSkill.skill_id == Skill.id)
            .filter(StudentSkill.student_id == prof.id)
            .all()
        }

    def _build_option(role: CareerRole) -> dict:
        skills = [
            sk.name
            for _, sk in db.query(CareerSkill, Skill)
            .join(Skill, CareerSkill.skill_id == Skill.id)
            .filter(CareerSkill.career_id == role.id)
            .all()
        ]
        missing = [s for s in skills if s.lower() not in owned]
        demand = db.query(CareerDemandRecord).filter(CareerDemandRecord.career_role.ilike(f"%{role.title}%")).first()
        projs = (
            db.query(Project)
            .join(ProjectCareer, ProjectCareer.project_id == Project.id)
            .filter(ProjectCareer.career_id == role.id)
            .limit(3)
            .all()
        )
        return {
            "slug": role.slug,
            "title": role.title,
            "skills_needed": skills,
            "missing_for_you": missing,
            "learning_requirements": role.tools_technologies[:4],
            "estimated_prep_months": round(max(1.5, len(missing or skills) * 0.6), 1),
            "relevant_projects": [p.title for p in projs],
            "salary_range": f"₹{role.salary_min_lpa}–{role.salary_max_lpa} LPA (Est.)",
            "demand_index": demand.demand_index if demand else 78,
            "advantages": [
                role.growth_outlook,
                f"Uses tools: {', '.join((role.tools_technologies or [])[:3])}",
            ],
            "limitations": [
                f"Requires dedicated ramp-up in: {', '.join((missing or skills)[:3])}",
                "Entry roles are competitive without portfolio projects.",
            ],
        }

    return {
        "option_a": _build_option(a),
        "option_b": _build_option(b),
        "disclaimer": "Scenario comparisons illustrate skill and learning trade-offs, not guaranteed career outcomes.",
    }
