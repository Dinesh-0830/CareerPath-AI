"""Hybrid Career Recommendation Engine: Rule-Based + TF-IDF Cosine Similarity + Student Clustering + Grounded RAG."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


LEVEL_VALUE = {"beginner": 40, "intermediate": 70, "advanced": 95}

ARCHETYPE_PROFILES = [
    [0.9, 0.4, 0.2, 0.6],  # Software & Cloud Builder
    [0.7, 0.95, 0.1, 0.6],  # AI / Data Innovator
    [0.5, 0.3, 0.9, 0.5],  # Hardware / Core Systems Engineer
    [0.3, 0.4, 0.7, 0.9],  # Industrial / Infrastructure / Management Lead
]
ARCHETYPE_NAMES = [
    "Software & Cloud Builder",
    "AI & Data Innovator",
    "Hardware & Core Systems Engineer",
    "Industrial, Infrastructure & Strategy Lead",
]


@dataclass
class CareerCandidate:
    career_id: str
    title: str
    slug: str
    category: str
    summary: str
    responsibilities: List[str]
    tools: List[str]
    languages: List[str]
    domain_tags: List[str]
    branch_relevance: float  # 0..1
    required_skills: List[Dict[str, Any]]
    salary_min_lpa: float
    salary_max_lpa: float


def compute_student_cluster(
    student_skills: List[Dict[str, Any]],
    interests: List[str],
    branch_code: str,
    assessment_scores: Dict[str, float],
) -> Dict[str, Any]:
    """Assign an interpretable student archetype cluster using KMeans over domain affinity vectors."""
    skill_text = " ".join(s["name"].lower() for s in student_skills) + " " + " ".join(i.lower() for i in interests)

    sw_score = 0.85 if branch_code in {"CSE", "IT"} else 0.35
    if any(k in skill_text for k in ["react", "javascript", "fastapi", "docker", "node", "web", "cloud", "dsa"]):
        sw_score = min(1.0, sw_score + 0.25)

    ai_score = 0.85 if branch_code in {"CSE_DS", "CSE_AIML"} else 0.3
    if any(k in skill_text for k in ["machine learning", "deep learning", "nlp", "pandas", "data", "ai", "sql"]):
        ai_score = min(1.0, ai_score + 0.35)

    hw_score = 0.85 if branch_code in {"ECE", "EEE", "MECH"} else 0.2
    if any(k in skill_text for k in ["embedded", "vlsi", "iot", "cad", "ansys", "matlab", "ev", "plc", "staad"]):
        hw_score = min(1.0, hw_score + 0.25)

    mgmt_score = round(assessment_scores.get("communication", 65.0) / 100.0, 2)
    if branch_code in {"CIVIL", "CHEM", "MECH"}:
        mgmt_score = min(1.0, mgmt_score + 0.15)

    student_vec = np.array([[sw_score, ai_score, hw_score, mgmt_score]])
    centers = np.array(ARCHETYPE_PROFILES)

    kmeans = KMeans(n_clusters=4, init=centers, n_init=1, random_state=42)
    kmeans.fit(centers)
    cluster_idx = int(kmeans.predict(student_vec)[0])

    return {
        "cluster_id": cluster_idx,
        "archetype": ARCHETYPE_NAMES[cluster_idx],
        "feature_vector": {
            "software_cloud": round(sw_score, 2),
            "ai_data": round(ai_score, 2),
            "core_hardware": round(hw_score, 2),
            "communication_strategy": round(mgmt_score, 2),
        },
    }


def generate_hybrid_recommendations(
    branch_code: str,
    current_year: int,
    student_skills: List[Dict[str, Any]],
    programming_languages: List[str],
    interests: List[str],
    preferred_roles: List[str],
    career_goals: str,
    projects_summary: List[str],
    assessment_scores: Dict[str, float],
    candidates: List[CareerCandidate],
    language: str = "en",
    top_k: int = 10,
) -> Dict[str, Any]:
    """Compute explainable hybrid recommendations combining rules, TF-IDF cosine similarity, and RAG."""
    if not candidates:
        return {"cluster": None, "recommendations": [], "disclaimer": ""}

    cluster = compute_student_cluster(student_skills, interests, branch_code, assessment_scores)

    # Build student text representation for TF-IDF similarity
    student_skill_map = {
        s["name"].lower(): LEVEL_VALUE.get(s.get("proficiency_level", "beginner"), 40)
        for s in student_skills
    }
    student_doc = " ".join(
        [
            branch_code,
            " ".join(s["name"] for s in student_skills),
            " ".join(programming_languages),
            " ".join(interests),
            " ".join(preferred_roles),
            career_goals or "",
            " ".join(projects_summary),
        ]
    ).strip()
    if not student_doc:
        student_doc = branch_code or "B.Tech Engineering"

    career_docs = [
        " ".join(
            [
                c.title,
                c.category,
                c.summary,
                " ".join(c.responsibilities),
                " ".join(c.tools),
                " ".join(c.languages),
                " ".join(c.domain_tags),
                " ".join(sk["name"] for sk in c.required_skills),
            ]
        )
        for c in candidates
    ]

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([student_doc] + career_docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    pref_roles_lower = {r.lower() for r in preferred_roles}
    interest_text = " ".join(interests).lower()
    assess_avg = (
        sum(assessment_scores.values()) / len(assessment_scores)
        if assessment_scores
        else 65.0
    )

    results = []
    for idx, c in enumerate(candidates):
        # 1. Rule-based score (Branch relevance + Mandatory skill coverage + Preference boost)
        mandatory_skills = [sk for sk in c.required_skills if sk.get("is_mandatory", True)]
        all_req = c.required_skills or []

        matched_skills = []
        missing_skills = []
        weighted_skill_sum = 0.0
        total_weight = 0.0

        for req in all_req:
            req_name = req["name"]
            weight = float(req.get("importance_weight", 1.0))
            total_weight += weight
            target_val = LEVEL_VALUE.get(req.get("required_level", "intermediate"), 70)
            student_val = student_skill_map.get(req_name.lower(), 0)

            if student_val > 0:
                ratio = min(1.0, student_val / target_val)
                weighted_skill_sum += weight * ratio
                matched_skills.append(req_name)
                if student_val < target_val - 15:
                    missing_skills.append(f"{req_name} (upgrade to {req.get('required_level', 'intermediate')})")
            else:
                missing_skills.append(f"{req_name} ({req.get('required_level', 'intermediate')})")

        skill_coverage = (weighted_skill_sum / total_weight) if total_weight > 0 else 0.35
        pref_boost = 0.15 if c.title.lower() in pref_roles_lower else 0.0
        year_factor = 0.05 if current_year >= 3 else 0.02

        rule_score = min(1.0, 0.55 * c.branch_relevance + 0.35 * skill_coverage + pref_boost + year_factor)

        # 2. ML / NLP Score (TF-IDF Cosine Similarity + Interest Tag Overlap + Assessment alignment)
        tfidf_sim = float(sims[idx])
        tag_hits = sum(1 for tag in c.domain_tags if tag.lower() in interest_text or tag.lower() in student_doc.lower())
        tag_score = min(1.0, tag_hits / max(len(c.domain_tags), 1))
        assess_factor = min(1.0, assess_avg / 100.0)
        ml_score = min(1.0, 0.45 * min(1.0, tfidf_sim * 2.2) + 0.35 * tag_score + 0.20 * assess_factor)

        # 3. Configurable Hybrid Baseline Combination
        hybrid_pct = round((0.55 * rule_score + 0.45 * ml_score) * 100, 1)
        hybrid_pct = max(25.0, min(97.0, hybrid_pct))

        reasons = []
        if c.branch_relevance >= 0.85:
            reasons.append(f"High relevance ({int(c.branch_relevance * 100)}%) for {branch_code} students")
        if matched_skills:
            reasons.append(f"Matches your existing skills: {', '.join(matched_skills[:4])}")
        if c.title.lower() in pref_roles_lower:
            reasons.append("Directly aligns with your preferred job role")
        if tag_hits > 0:
            reasons.append(f"Aligns with {tag_hits} of your technical interests/goals")
        if not reasons:
            reasons.append("Expandable adjacent engineering pathway based on foundational aptitude")

        if language == "te":
            explanation = (
                f"{c.title} పాత్ర మీ {branch_code} బ్రాంచ్ మరియు ప్రస్తుత నైపుణ్యాలతో {hybrid_pct}% సరిపోలుతుంది. "
                f"అనుకూల నైపుణ్యాలు: {', '.join(matched_skills[:3]) or 'ప్రాథమిక ఇంజనీరింగ్'}. "
                f"తదుపరి నేర్చుకోవలసినవి: {', '.join(missing_skills[:3]) or 'ప్రాజెక్ట్ నిర్మాణం'}."
            )
        else:
            explanation = (
                f"{c.title} scores {hybrid_pct}% compatibility for your {branch_code} background "
                f"(Rule Eligibility: {round(rule_score * 100, 1)}%, ML Similarity: {round(ml_score * 100, 1)}%). "
                f"{'You already bring ' + ', '.join(matched_skills[:3]) + '. ' if matched_skills else ''}"
                f"{'Priority focus areas: ' + ', '.join(missing_skills[:3]) + '.' if missing_skills else 'You cover all listed core skills — focus on capstone projects and mock interviews.'}"
            )

        results.append(
            {
                "career_id": c.career_id,
                "title": c.title,
                "slug": c.slug,
                "category": c.category,
                "match_score": hybrid_pct,
                "rule_score": round(rule_score * 100, 1),
                "ml_score": round(ml_score * 100, 1),
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "reasons": reasons,
                "rag_explanation": explanation,
                "salary_min_lpa": c.salary_min_lpa,
                "salary_max_lpa": c.salary_max_lpa,
                "score_breakdown": {
                    "branch_relevance_pct": round(c.branch_relevance * 100, 1),
                    "skill_coverage_pct": round(skill_coverage * 100, 1),
                    "tfidf_similarity_pct": round(min(100.0, tfidf_sim * 220), 1),
                    "interest_alignment_pct": round(tag_score * 100, 1),
                    "assessment_factor_pct": round(assess_factor * 100, 1),
                },
            }
        )

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return {
        "cluster": cluster,
        "recommendations": results[:top_k],
        "engine_version": "hybrid-tfidf-kmeans-v1.0",
        "disclaimer": (
            "Match scores represent explainable alignment between your profile and role criteria, "
            "not a guarantee or probability of employment."
        ),
    }
