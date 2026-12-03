"""Resume PDF extraction (PyMuPDF) and ATS / Role-Fit Analyzer."""

import re
from typing import Any, Dict, List, Optional

import pymupdf as fitz


SECTION_PATTERNS = {
    "education": [r"\beducation\b", r"\bacademic\b", r"\bb\.?tech\b", r"\buniversity\b", r"\bcgpa\b"],
    "skills": [r"\bskills\b", r"\btechnical skills\b", r"\btechnologies\b", r"\btools\b"],
    "projects": [r"\bprojects\b", r"\bcapstone\b", r"\bmini project\b"],
    "experience": [r"\bexperience\b", r"\binternship\b", r"\bwork history\b"],
    "certifications": [r"\bcertifications\b", r"\bcertificates\b", r"\bcourses\b"],
    "achievements": [r"\bachievements\b", r"\bhonors\b", r"\bawards\b", r"\bhackathon\b"],
}

ACTION_VERBS = {
    "built", "designed", "developed", "implemented", "engineered", "automated",
    "optimized", "deployed", "analyzed", "created", "reduced", "improved", "led",
}


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Safely extract plain text from an uploaded PDF using PyMuPDF."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        return "\n".join(pages_text).strip()
    finally:
        doc.close()


def analyze_resume_text(
    text: str,
    known_skills: List[Dict[str, str]],
    target_role_name: Optional[str] = None,
    target_required_skills: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Extract structured resume entities and compute transparent ATS & completeness scoring."""
    clean_text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text or "")
    lower_text = clean_text.lower()
    word_count = len(re.findall(r"\b\w+\b", clean_text))

    # Personal info extraction (with basic pattern matching)
    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", clean_text)
    phones = re.findall(r"(?:\+?\d{1,3}[\s-]?)?\b\d{10}\b", clean_text)
    github_links = re.findall(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_.-]+", clean_text)
    linkedin_links = re.findall(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+", clean_text)

    # Section detection
    detected_sections = []
    missing_sections = []
    for section, patterns in SECTION_PATTERNS.items():
        if any(re.search(pat, lower_text) for pat in patterns):
            detected_sections.append(section)
        else:
            missing_sections.append(section)

    # Skills extraction
    detected_skills = []
    seen = set()
    for sk in known_skills:
        name = sk["name"]
        aliases = [name.lower()]
        if "react" in name.lower():
            aliases.append("react")
        if "aws" in name.lower():
            aliases.extend(["aws", "ec2", "s3"])
        if "data structures" in name.lower():
            aliases.extend(["dsa", "data structures"])
        if "machine learning" in name.lower():
            aliases.extend(["scikit-learn", "ml", "machine learning"])
        if "pandas" in name.lower():
            aliases.extend(["pandas", "numpy"])
        if "power bi" in name.lower():
            aliases.extend(["power bi", "tableau"])
        if "git" in name.lower():
            aliases.extend(["git", "github"])

        for alias in aliases:
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
            if re.search(pattern, lower_text) and name not in seen:
                seen.add(name)
                detected_skills.append({"skill_id": sk["id"], "skill_name": name, "confidence": 0.92})
                break

    detected_names_lower = {s["skill_name"].lower() for s in detected_skills}
    missing_skills = []
    if target_required_skills:
        for req in target_required_skills:
            if req.lower() not in detected_names_lower:
                missing_skills.append(req)

    # Action verbs & quantified metrics check
    action_hits = sum(1 for v in ACTION_VERBS if re.search(rf"\b{v}\b", lower_text))
    has_metrics = bool(re.search(r"\b\d+(?:\.\d+)?%|\b\d+x\b|\b\d+\+\b", clean_text))

    # Scoring criteria (transparent 0-100 rubric)
    section_score = round((len(detected_sections) / len(SECTION_PATTERNS)) * 30, 1)
    contact_score = 15.0 if (emails and (github_links or linkedin_links or phones)) else (8.0 if emails else 0.0)
    skill_score = min(25.0, round(len(detected_skills) * 3.5, 1))
    impact_score = min(20.0, round(action_hits * 2.5 + (7.5 if has_metrics else 0.0), 1))
    length_score = 10.0 if 180 <= word_count <= 900 else (5.0 if word_count >= 80 else 2.0)

    completeness_score = round((len(detected_sections) / len(SECTION_PATTERNS)) * 100, 1)
    ats_score = round(min(100.0, section_score + contact_score + skill_score + impact_score + length_score), 1)

    if target_required_skills:
        role_fit = round(
            ((len(target_required_skills) - len(missing_skills)) / max(len(target_required_skills), 1)) * 100,
            1,
        )
        overall_score = round(0.65 * ats_score + 0.35 * role_fit, 1)
    else:
        role_fit = None
        overall_score = ats_score

    grammar_suggestions = []
    if action_hits < 3:
        grammar_suggestions.append("Start bullet points with strong engineering action verbs (Built, Designed, Optimized, Automated).")
    if not has_metrics:
        grammar_suggestions.append("Add quantifiable metrics (e.g., 'Reduced API latency by 35%' or 'Achieved 92% F1-score').")
    if word_count < 180:
        grammar_suggestions.append("Resume appears too brief; expand project descriptions with tech stack, architecture, and outcomes.")
    elif word_count > 950:
        grammar_suggestions.append("Keep fresher B.Tech resumes concise (ideally 1 page, 350-750 words).")

    improvement_suggestions = []
    if missing_sections:
        improvement_suggestions.append(f"Add missing sections: {', '.join(s.title() for s in missing_sections)}.")
    if not github_links:
        improvement_suggestions.append("Include a clickable GitHub profile or project repository link.")
    if not linkedin_links:
        improvement_suggestions.append("Add your LinkedIn profile URL in the header.")
    if missing_skills:
        improvement_suggestions.append(
            f"For {target_role_name or 'your target role'}, build skills/projects in: {', '.join(missing_skills[:5])}."
        )

    return {
        "overall_score": overall_score,
        "completeness_score": completeness_score,
        "ats_score": ats_score,
        "scoring_criteria": {
            "section_structure_max_30": section_score,
            "contact_links_max_15": contact_score,
            "skills_density_max_25": skill_score,
            "action_impact_max_20": impact_score,
            "concise_length_max_10": length_score,
            "target_role_skill_match_pct": role_fit,
        },
        "parsed_info": {
            "emails": emails[:2],
            "phones": phones[:2],
            "github": github_links[:2],
            "linkedin": linkedin_links[:2],
            "word_count": word_count,
        },
        "detected_sections": detected_sections,
        "missing_sections": missing_sections,
        "detected_skills": detected_skills,
        "missing_skills": missing_skills,
        "grammar_suggestions": grammar_suggestions,
        "improvement_suggestions": improvement_suggestions,
    }
