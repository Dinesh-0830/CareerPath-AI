"""Offline Evaluation Harness for Hybrid Recommendation Engine (Precision@K, Recall@K, NDCG@K)."""

import math
from typing import Any, Dict, List

from ai_engine.recommender import CareerCandidate, generate_hybrid_recommendations


# Curated academic benchmark cases (synthetic evaluation profiles, NOT claimed as real student outcomes)
BENCHMARK_CASES = [
    {
        "name": "CSE Full-Stack Profile",
        "branch": "CSE",
        "skills": [{"name": "JavaScript", "proficiency_level": "intermediate"}, {"name": "React.js", "proficiency_level": "intermediate"}, {"name": "SQL", "proficiency_level": "intermediate"}],
        "languages": ["JavaScript", "TypeScript", "Python"],
        "interests": ["web", "fullstack", "api"],
        "preferred_roles": ["Full Stack Developer"],
        "expected_slugs": {"full-stack-developer", "frontend-developer", "software-developer", "backend-developer"},
    },
    {
        "name": "CSE AI/ML Profile",
        "branch": "CSE_AIML",
        "skills": [{"name": "Python", "proficiency_level": "advanced"}, {"name": "Machine Learning", "proficiency_level": "intermediate"}, {"name": "NLP & Transformers", "proficiency_level": "beginner"}],
        "languages": ["Python", "SQL"],
        "interests": ["ai", "ml", "nlp", "rag"],
        "preferred_roles": ["AI Engineer", "Machine Learning Engineer"],
        "expected_slugs": {"ai-engineer", "machine-learning-engineer", "nlp-engineer", "data-scientist"},
    },
    {
        "name": "ECE Embedded & VLSI Profile",
        "branch": "ECE",
        "skills": [{"name": "Embedded C", "proficiency_level": "intermediate"}, {"name": "Verilog / VLSI", "proficiency_level": "intermediate"}, {"name": "IoT & Microcontrollers", "proficiency_level": "intermediate"}],
        "languages": ["C", "Verilog", "Python"],
        "interests": ["embedded", "vlsi", "iot", "hardware"],
        "preferred_roles": ["Embedded Systems Engineer"],
        "expected_slugs": {"embedded-systems-engineer", "vlsi-engineer", "iot-developer", "robotics-engineer"},
    },
    {
        "name": "MECH CAD & Automotive Profile",
        "branch": "MECH",
        "skills": [{"name": "SolidWorks / CAD", "proficiency_level": "advanced"}, {"name": "ANSYS / FEA", "proficiency_level": "intermediate"}, {"name": "AutoCAD", "proficiency_level": "intermediate"}],
        "languages": ["MATLAB"],
        "interests": ["cad", "automotive", "fea", "mechanical"],
        "preferred_roles": ["Mechanical Design Engineer"],
        "expected_slugs": {"mechanical-design-engineer", "cad-engineer", "automotive-engineer", "manufacturing-engineer"},
    },
    {
        "name": "CIVIL BIM & Structural Profile",
        "branch": "CIVIL",
        "skills": [{"name": "Revit / BIM", "proficiency_level": "intermediate"}, {"name": "STAAD.Pro", "proficiency_level": "intermediate"}, {"name": "AutoCAD", "proficiency_level": "advanced"}],
        "languages": ["Excel"],
        "interests": ["bim", "structural", "civil", "construction"],
        "preferred_roles": ["BIM Engineer"],
        "expected_slugs": {"bim-engineer", "structural-engineer", "construction-project-manager"},
    },
]


def evaluate_recommender_at_k(candidates_by_branch: Dict[str, List[CareerCandidate]], k: int = 5) -> Dict[str, Any]:
    """Compute Precision@K, Recall@K, and NDCG@K across curated branch benchmark cases."""
    precisions = []
    recalls = []
    ndcgs = []
    case_reports = []

    for case in BENCHMARK_CASES:
        candidates = candidates_by_branch.get(case["branch"], [])
        if not candidates:
            continue
        out = generate_hybrid_recommendations(
            branch_code=case["branch"],
            current_year=3,
            student_skills=case["skills"],
            programming_languages=case["languages"],
            interests=case["interests"],
            preferred_roles=case["preferred_roles"],
            career_goals="Build strong core skills and portfolio",
            projects_summary=[],
            assessment_scores={"problem_solving": 80.0, "analytical": 80.0},
            candidates=candidates,
            top_k=k,
        )
        predicted = [r["slug"] for r in out["recommendations"]]
        expected = case["expected_slugs"]

        hits = [1 if slug in expected else 0 for slug in predicted]
        p_at_k = sum(hits) / max(len(predicted), 1)
        r_at_k = sum(hits) / max(len(expected), 1)

        dcg = sum(hit / math.log2(idx + 2) for idx, hit in enumerate(hits))
        ideal_hits = [1] * min(len(expected), k)
        idcg = sum(h / math.log2(idx + 2) for idx, h in enumerate(ideal_hits))
        ndcg = (dcg / idcg) if idcg > 0 else 0.0

        precisions.append(p_at_k)
        recalls.append(r_at_k)
        ndcgs.append(ndcg)
        case_reports.append(
            {
                "case": case["name"],
                "top_k_predicted": predicted,
                "precision_at_k": round(p_at_k, 3),
                "recall_at_k": round(r_at_k, 3),
                "ndcg_at_k": round(ndcg, 3),
            }
        )

    return {
        "k": k,
        "evaluation_note": "Computed live on curated synthetic B.Tech benchmark profiles (not real-world placement outcomes).",
        "mean_precision_at_k": round(sum(precisions) / max(len(precisions), 1), 3),
        "mean_recall_at_k": round(sum(recalls) / max(len(recalls), 1), 3),
        "mean_ndcg_at_k": round(sum(ndcgs) / max(len(ndcgs), 1), 3),
        "cases": case_reports,
    }
