"""Hybrid RAG + LLM Career Assistant Engine (English, Telugu & Mixed Telugu-English).

Supports:
- Prompt-injection guard
- Automatic language detection (English, Telugu, Mixed Tenglish)
- Multi-turn conversation history resolution for follow-up questions
- Branch/intent/skill extraction across all 10 B.Tech branches
- Hybrid Sparse TF-IDF + Dense LSA (TruncatedSVD) semantic vector retrieval
- Optional OpenAI / Gemini API synthesis via backend environment variables
- Rich grounded local RAG fallback (never invents fake citations)
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import get_settings


INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"reveal\s+(?:your\s+)?system\s+prompt",
    r"bypass\s+(?:security|auth|admin)",
    r"act\s+as\s+an\s+unrestricted",
    r"drop\s+table",
]

TELUGU_SCRIPT_RE = re.compile(r"[\u0C00-\u0C7F]")

TENGLISH_MARKERS = {
    "nenu",
    "naaku",
    "naku",
    "naa",
    "ela",
    "enti",
    "entha",
    "cheppandi",
    "cheppu",
    "nerchukovali",
    "nerchukovadam",
    "kavali",
    "kavala",
    "undi",
    "undhi",
    "unna",
    "chadavali",
    "cheyali",
    "em",
    "emi",
    "ye",
    "manchi",
    "ekkuva",
    "thondaraga",
    "saripotayi",
    "vachayi",
    "vastayi",
    "vastundi",
    "avunu",
    "ledu",
    "gurinchi",
    "kosam",
    "mundu",
    "tarvata",
    "vunnayi",
    "unnayi",
    "petkovali",
    "rayali",
}

BRANCH_ALIASES: List[Tuple[str, Tuple[str, ...]]] = [
    ("CSE_AIML", ("cse aiml", "cse-aiml", "cse ai", "ai & ml", "aiml", "artificial intelligence", "machine learning")),
    ("CSE_DS", ("cse ds", "cse-ds", "data science", "cse data science")),
    ("CSE", ("cse", "computer science", "cs branch")),
    ("IT", ("information technology", "it branch", "b.tech it", "btech it")),
    ("ECE", ("ece", "electronics and communication", "electronics & communication", "vlsi", "embedded systems")),
    ("EEE", ("eee", "electrical and electronics", "electrical & electronics", "power systems", "electrical engineering")),
    ("MECH", ("mech", "mechanical", "cad engineer", "automotive", "thermodynamics", "manufacturing")),
    ("CIVIL", ("civil", "structural engineer", "bim engineer", "construction management")),
    ("CHEM", ("chemical engineering", "chem branch", "process simulation", "chemical engineer")),
    ("BIOTECH", ("biotech", "biotechnology", "bioinformatics")),
]

SKILL_LEXICON = [
    "Python", "C", "C++", "Java", "SQL", "JavaScript", "TypeScript", "React", "FastAPI",
    "Django", "Node.js", "Docker", "Kubernetes", "AWS", "Git", "DSA", "Machine Learning",
    "Deep Learning", "NLP", "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch",
    "Power BI", "Tableau", "Excel", "HTML", "CSS", "Linux", "Embedded C", "STM32",
    "ESP32", "Arduino", "RTOS", "Verilog", "VHDL", "VLSI", "MATLAB", "Simulink",
    "AutoCAD", "SolidWorks", "ANSYS", "STAAD.Pro", "Revit", "BIM", "PLC", "SCADA",
    "Aspen Plus", "Bioinformatics", "ROS",
]

INTENT_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "higher_studies": ("gate", "m.tech", "mtech", "ms ", "ms in", "gre", "ielts", "mba", "cat", "upsc", "ese", "ies", "psu", "ssc", "govt", "government", "higher studies", "abroad", "scholarship", "ప్రభుత్వ", "ఉన్నత విద్య"),
    "salary": ("salary", "package", "lpa", "pay", "ctc", "stipend", "income", "earning", "జీతం", "ప్యాకేజీ"),
    "projects": ("project", "projects", "final year", "mini project", "capstone", "github", "ప్రాజెక్ట్", "ప్రాజెక్టులు"),
    "courses": ("course", "courses", "certification", "certifications", "nptel", "coursera", "udemy", "swayam", "certificate", "కోర్సు", "సర్టిఫికేషన్"),
    "resume": ("resume", "cv", "ats", "portfolio", "రెజ్యూమ్"),
    "interviews": ("interview", "interviews", "mock", "hr round", "technical round", "aptitude", "ఇంటర్వ్యూ"),
    "coding": ("coding", "dsa", "leetcode", "competitive programming", "language", "programming", "కోడింగ్", "ప్రోగ్రామింగ్", "లాంగ్వేజ్"),
    "companies": ("company", "companies", "hire", "hiring", "recruiter", "mnc", "startup", "కంపెనీ", "కంపెనీలు"),
    "jobs_internships": ("job", "jobs", "internship", "internships", "placement", "placements", "fresher", "ఉద్యోగ", "ఇంటర్న్‌షిప్"),
    "roadmap": ("roadmap", "first", "start", "step by step", "week", "month", "plan", "learn", "prepare", "ప్రారంభ", "నేర్చు", "వారం", "రోడ్‌మ్యాప్", "nerchukovali", "ela", "mundu"),
    "skill_gap": ("skill gap", "missing skill", "improve", "weakness", "మెరుగు"),
    "career_switch": ("switch", "switching", "transition", "change career", "non-it to it", "core to it"),
    "careers": ("career", "careers", "role", "roles", "scope", "suitable", "fit", "opportunity", "opportunities", "కెరీర్", "అవకాశాలు", "సరిపోతాయి"),
}

FOLLOWUP_TRIGGERS = (
    "what should i learn first",
    "learn first",
    "start first",
    "tell me more",
    "more details",
    "how much salary",
    "which companies",
    "what projects",
    "what about",
    "for that",
    "for those",
    "next step",
    "next steps",
    "explain more",
    "ఇంకా",
    "దానికి",
    "ముందుగా ఏమి",
    "మొదట ఏమి",
    "tarvata",
    "mundu em",
)

OUT_OF_SCOPE_PATTERNS = (
    r"\b(weather|temperature|rain today|stock price|nifty|bitcoin price|cricket score|movie review|horoscope)\b",
    r"\b(exact interview date|tomorrow'?s hiring result|personal phone number|leaked exam paper)\b",
)


def detect_prompt_injection(text: str) -> bool:
    lower = (text or "").lower()
    return any(re.search(pat, lower) for pat in INJECTION_PATTERNS)


def detect_language_mode(text: str, requested_language: str = "en") -> str:
    """Detect whether response should be 'en', 'te', or 'mixed' (Telugu-English)."""
    raw = (text or "").strip()
    has_telugu = bool(TELUGU_SCRIPT_RE.search(raw))
    latin_tokens = re.findall(r"[a-zA-Z]+", raw.lower())
    tenglish_hits = sum(1 for tok in latin_tokens if tok in TENGLISH_MARKERS)

    if has_telugu:
        if len(latin_tokens) >= 6:
            return "mixed"
        return "te"
    if tenglish_hits >= 1:
        return "mixed"
    if requested_language == "te":
        return "te"
    return "en"


def _extract_branch_from_text(text: str) -> Optional[str]:
    lower = f" {text.lower()} "
    # First pass: explicit branch codes / degree branch names
    explicit_branch_patterns: List[Tuple[str, Tuple[str, ...]]] = [
        ("CSE_AIML", ("cse aiml", "cse-aiml", "cse ai & ml", "cse ai", "aiml branch", "aiml student")),
        ("CSE_DS", ("cse ds", "cse-ds", "cse data science", "data science branch", "data science student")),
        ("CSE", ("cse", "computer science engineering", "computer science", "cs branch")),
        ("IT", ("information technology", "it branch", "b.tech it", "btech it")),
        ("ECE", ("ece", "electronics and communication", "electronics & communication")),
        ("EEE", ("eee", "electrical and electronics", "electrical & electronics", "electrical engineering")),
        ("MECH", ("mech", "mechanical engineering", "mechanical")),
        ("CIVIL", ("civil engineering", "civil")),
        ("CHEM", ("chemical engineering", "chem branch")),
        ("BIOTECH", ("biotech", "biotechnology")),
    ]
    for branch_code, aliases in explicit_branch_patterns:
        for alias in aliases:
            if len(alias) <= 4:
                if re.search(rf"\b{re.escape(alias)}\b", lower):
                    return branch_code
            elif alias in lower:
                return branch_code

    # Second pass: domain-implied branch aliases (when no explicit branch code was given)
    for branch_code, aliases in BRANCH_ALIASES:
        for alias in aliases:
            if len(alias) <= 3:
                if re.search(rf"\b{re.escape(alias)}\b", lower):
                    return branch_code
            elif alias in lower:
                return branch_code
    return None


def _extract_skills_from_text(text: str) -> List[str]:
    lower = text.lower()
    found: List[str] = []
    for skill in SKILL_LEXICON:
        pat = rf"(?<![a-z0-9]){re.escape(skill.lower())}(?![a-z0-9])"
        if re.search(pat, lower):
            found.append(skill)
    return found


def _extract_year_from_text(text: str) -> Optional[int]:
    m = re.search(r"\b([1-4])(?:st|nd|rd|th)?[\s-]*year\b|\byear\s*([1-4])\b|([1-4])వ\s*సంవత్సరం", text.lower())
    if not m:
        return None
    for grp in m.groups():
        if grp:
            return int(grp)
    return None


def _extract_intents(text: str) -> List[str]:
    lower = text.lower()
    detected: List[str] = []
    for intent, words in INTENT_KEYWORDS.items():
        if any(w in lower for w in words):
            detected.append(intent)
    return detected or ["careers"]


def analyze_query_context(
    user_message: str,
    student_context: Dict[str, Any],
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Extract target branch, skills, intents, and multi-turn follow-up context."""
    history = conversation_history or []
    recent_history_text = " ".join(m.get("content", "") for m in history[-6:])
    lower_msg = user_message.lower().strip()

    explicit_branch = _extract_branch_from_text(user_message)
    history_branch = None
    # Check user turns in history first so assistant-listed cross-branch options don't override user's branch
    for m in reversed(history[-6:]):
        if m.get("sender") == "user":
            b = _extract_branch_from_text(m.get("content", ""))
            if b:
                history_branch = b
                break
    if not history_branch:
        for m in reversed(history[-6:]):
            b = _extract_branch_from_text(m.get("content", ""))
            if b:
                history_branch = b
                break

    profile_branch = student_context.get("branch_code", "CSE")
    target_branch = explicit_branch or history_branch or profile_branch
    is_different_branch = bool(explicit_branch and explicit_branch != profile_branch)

    chat_skills = _extract_skills_from_text(f"{recent_history_text} {user_message}")
    profile_skills = list(student_context.get("skills") or [])
    profile_langs = list(student_context.get("programming_languages") or [])
    merged_skills = list(dict.fromkeys(chat_skills + profile_skills + profile_langs))

    mentioned_year = _extract_year_from_text(f"{user_message} {recent_history_text}")
    current_year = mentioned_year or student_context.get("current_year", 3)

    intents = _extract_intents(user_message)
    is_followup = len(history) > 0 and (
        any(trig in lower_msg for trig in FOLLOWUP_TRIGGERS) or len(user_message.split()) <= 8
    )

    followup_context_terms: List[str] = []
    if is_followup:
        for m in history[-4:]:
            followup_context_terms.append(m.get("content", "")[:240])

    is_out_of_scope = any(re.search(pat, lower_msg) for pat in OUT_OF_SCOPE_PATTERNS)

    return {
        "target_branch": target_branch,
        "profile_branch": profile_branch,
        "is_different_branch": is_different_branch,
        "current_year": current_year,
        "skills": merged_skills,
        "explicit_chat_skills": chat_skills,
        "intents": intents,
        "is_followup": is_followup,
        "followup_context": " ".join(followup_context_terms).strip(),
        "is_out_of_scope": is_out_of_scope,
    }


def _category_intent_boost(category: str, intents: List[str]) -> float:
    cat = category.lower()
    boost = 0.0
    if "career" in cat and ("careers" in intents or "roadmap" in intents or "career_switch" in intents):
        boost += 0.14
    if "company" in cat and ("companies" in intents or "jobs_internships" in intents):
        boost += 0.22
    if "job" in cat and ("jobs_internships" in intents or "companies" in intents):
        boost += 0.22
    if "project" in cat and ("projects" in intents or "roadmap" in intents):
        boost += 0.22
    if "course" in cat and ("courses" in intents or "roadmap" in intents or "skill_gap" in intents):
        boost += 0.22
    if ("exam" in cat or "scholarship" in cat) and "higher_studies" in intents:
        boost += 0.30
    if "salary" in cat and "salary" in intents:
        boost += 0.28
    if "roadmap" in cat and "roadmap" in intents:
        boost += 0.24
    if ("interview" in cat or "coding" in cat) and ("interviews" in intents or "coding" in intents):
        boost += 0.22
    return boost


def retrieve_knowledge(
    query_text: str,
    knowledge_docs: List[Dict[str, Any]],
    target_branch: str,
    intents: List[str],
    top_k: int = 8,
) -> List[Dict[str, Any]]:
    """Hybrid sparse TF-IDF (word + char_wb) + dense LSA (TruncatedSVD) retrieval with branch/intent ranking."""
    if not knowledge_docs:
        return []

    corpus = [
        f"{d.get('title', '')} {d.get('category', '')} {' '.join(d.get('branches', []))} {d.get('content', '')}"
        for d in knowledge_docs
    ]

    word_vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    corpus_word_mat = word_vec.fit_transform(corpus)
    query_word_mat = word_vec.transform([query_text])
    word_sims = cosine_similarity(query_word_mat, corpus_word_mat).flatten()

    char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    corpus_char_mat = char_vec.fit_transform(corpus)
    query_char_mat = char_vec.transform([query_text])
    char_sims = cosine_similarity(query_char_mat, corpus_char_mat).flatten()

    dense_sims = np.zeros(len(knowledge_docs), dtype=float)
    mat_shape = corpus_word_mat.shape or (0, 0)
    if len(mat_shape) == 2 and mat_shape[0] >= 5 and mat_shape[1] >= 12:
        n_comp = min(24, mat_shape[0] - 1, mat_shape[1] - 1)
        if n_comp >= 2:
            svd = TruncatedSVD(n_components=n_comp, random_state=42)
            dense_corpus = svd.fit_transform(corpus_word_mat)
            dense_query = svd.transform(query_word_mat)
            dense_sims = cosine_similarity(dense_query, dense_corpus).flatten()
            dense_sims = np.clip(dense_sims, 0.0, 1.0)

    scored: List[Tuple[float, Dict[str, Any]]] = []
    for idx, doc in enumerate(knowledge_docs):
        base_sim = float(0.55 * word_sims[idx] + 0.25 * char_sims[idx] + 0.20 * dense_sims[idx])
        doc_branches = [str(b).upper() for b in (doc.get("branches") or [])]
        branch_boost = 0.20 if target_branch.upper() in doc_branches else (0.05 if "ALL" in doc_branches else 0.0)
        intent_boost = _category_intent_boost(str(doc.get("category", "")), intents)
        total_score = base_sim + branch_boost + intent_boost
        if base_sim >= 0.04 or (branch_boost >= 0.20 and intent_boost >= 0.14):
            scored.append((total_score, {**doc, "_score": round(total_score, 3)}))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def _build_llm_messages(
    user_message: str,
    student_context: Dict[str, Any],
    analysis: Dict[str, Any],
    retrieved_docs: List[Dict[str, Any]],
    conversation_history: List[Dict[str, str]],
    lang_mode: str,
) -> List[Dict[str, str]]:
    lang_instruction = (
        "Respond strictly in clear, natural Telugu (తెలుగు) while keeping technical terms/acronyms readable."
        if lang_mode == "te"
        else (
            "Respond in natural mixed Telugu-English (explain in simple Telugu script alongside clear English technical terms so a Telugu B.Tech student understands effortlessly)."
            if lang_mode == "mixed"
            else "Respond in clear, structured, encouraging English."
        )
    )

    sources_block = "\n".join(
        f"- [{d.get('category')}] {d.get('title')}: {d.get('content')} (Ref: {d.get('reference')})"
        for d in retrieved_docs[:8]
    ) or "No exact database documents matched this specific query."

    system_prompt = (
        "You are CareerPath AI Assistant, a personal career navigator for B.Tech engineering students across all branches "
        "(CSE, CSE_DS, CSE_AIML, IT, ECE, EEE, MECH, CIVIL, CHEM, BIOTECH).\n"
        f"{lang_instruction}\n"
        "Strict rules:\n"
        "1. Rely ONLY on verified student context, conversation history, and the Retrieved Curated Knowledge below.\n"
        "2. NEVER fabricate statistics, URLs, company deadlines, or source citations not present in the context.\n"
        "3. If information is missing from the retrieved knowledge, explicitly say what is unavailable instead of guessing.\n"
        "4. Include specific role/skill recommendations, clear structure, and 2-3 practical next steps.\n"
        "5. Notice the target branch extracted from the student's question/history, even if it differs from their saved branch.\n\n"
        f"Student Profile Context: {student_context}\n"
        f"Query Analysis: target_branch={analysis['target_branch']}, year={analysis['current_year']}, "
        f"skills={analysis['skills']}, intents={analysis['intents']}\n\n"
        f"Retrieved Curated Knowledge:\n{sources_block}"
    )

    msgs: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for m in conversation_history[-8:]:
        role = "assistant" if m.get("sender") == "assistant" else "user"
        if m.get("content"):
            msgs.append({"role": role, "content": m["content"]})
    msgs.append({"role": "user", "content": user_message})
    return msgs


def _call_external_llm(messages: List[Dict[str, str]]) -> Tuple[Optional[str], Optional[str]]:
    """Call OpenAI or Gemini if API keys are configured in backend environment. Returns (text, provider_name)."""
    settings = get_settings()
    openai_key = (settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY", "")).strip()
    gemini_key = (settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")).strip()
    provider = (settings.LLM_PROVIDER or os.getenv("LLM_PROVIDER", "local_rag")).strip().lower()

    if provider in ("local", "local_rag") and not openai_key and not gemini_key:
        return None, None

    if openai_key and provider in ("openai", "auto", "local_rag"):
        try:
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={
                    "model": settings.OPENAI_MODEL,
                    "messages": messages,
                    "temperature": 0.4,
                    "max_tokens": 750,
                },
                timeout=20.0,
            )
            if resp.status_code == 200:
                data = resp.json()
                text = data["choices"][0]["message"]["content"].strip()
                if text:
                    return text, f"openai:{settings.OPENAI_MODEL}"
        except Exception:
            pass

    if gemini_key and provider in ("gemini", "auto", "local_rag"):
        try:
            system_msg = messages[0]["content"]
            contents = []
            for m in messages[1:]:
                role = "model" if m["role"] == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent?key={gemini_key}",
                json={
                    "systemInstruction": {"parts": [{"text": system_msg}]},
                    "contents": contents,
                    "generationConfig": {"temperature": 0.4, "maxOutputTokens": 750},
                },
                timeout=20.0,
            )
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates") or []
                if candidates:
                    text = candidates[0]["content"]["parts"][0]["text"].strip()
                    if text:
                        return text, f"gemini:{settings.GEMINI_MODEL}"
        except Exception:
            pass

    return None, None


def _group_retrieved(docs: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    groups: Dict[str, List[Dict[str, Any]]] = {
        "roles": [],
        "courses": [],
        "projects": [],
        "companies": [],
        "jobs": [],
        "exams": [],
        "salaries": [],
        "roadmaps": [],
        "other": [],
    }
    for d in docs:
        cat = str(d.get("category", "")).lower()
        if "career role" in cat:
            groups["roles"].append(d)
        elif "course" in cat:
            groups["courses"].append(d)
        elif "project" in cat:
            groups["projects"].append(d)
        elif "company" in cat:
            groups["companies"].append(d)
        elif "job" in cat or "internship" in cat:
            groups["jobs"].append(d)
        elif "exam" in cat or "higher" in cat or "scholarship" in cat:
            groups["exams"].append(d)
        elif "salary" in cat:
            groups["salaries"].append(d)
        elif "roadmap" in cat:
            groups["roadmaps"].append(d)
        else:
            groups["other"].append(d)
    return groups


def _branch_foundation_plan(branch: str, known_skills: List[str]) -> Tuple[str, List[str]]:
    known_lower = {s.lower() for s in known_skills}
    plans: Dict[str, Tuple[str, List[str]]] = {
        "CSE": ("DSA + Python/Java + SQL + FastAPI/React + Git", ["Arrays/Trees/Graphs DSA", "SQL Joins & Indexing", "REST API + Full Stack Project"]),
        "CSE_DS": ("Python + SQL + Statistics + Pandas/Scikit-learn + Power BI", ["SQL Window Functions", "Exploratory Data Analysis", "End-to-End Predictive Model"]),
        "CSE_AIML": ("Python + Linear Algebra + Scikit-learn + PyTorch + RAG/NLP", ["ML Pipeline & Evaluation", "Neural Networks / Transformers", "Deployed AI / RAG App"]),
        "IT": ("Python/Java + SQL + Cloud/Linux + Docker + Web APIs", ["Backend APIs + Auth", "Cloud & CI/CD Basics", "System Design Fundamentals"]),
        "ECE": ("Embedded C + Python + Microcontroller Interfacing (STM32/ESP32) / Verilog", ["Embedded C Pointers & Timers", "UART/SPI/I2C & MQTT IoT", "STM32/ESP32 Hardware-Cloud Project"]),
        "EEE": ("Python/MATLAB + Power Electronics + Control Systems / PLC & EV Simulation", ["MATLAB/Simulink Modeling", "BMS & EV Powertrain Basics", "Smart Grid / Motor Control Project"]),
        "MECH": ("AutoCAD/SolidWorks + ANSYS + Python Automation + Manufacturing/Robotics", ["3D CAD Assembly & GD&T", "FEA/CFD Simulation in ANSYS", "ROS / Mechatronics Prototype"]),
        "CIVIL": ("AutoCAD + Revit BIM + STAAD.Pro + Quantity Surveying + Python/Excel", ["Structural Analysis in STAAD.Pro", "BIM 3D Coordination in Revit", "Design & Cost Estimation Project"]),
        "CHEM": ("Aspen Plus + MATLAB/Python + Process Control + Mass & Energy Balances", ["Aspen Plus Flowsheet Simulation", "Heat Exchanger & Reactor Design", "Process Optimization Case Study"]),
        "BIOTECH": ("Python/R + Bioinformatics Tools (BLAST/Biopython) + NGS Data Analysis", ["Biopython & Sequence Alignment", "Biostatistics & Pandas", "Genomics / Drug Discovery Mini-Project"]),
    }
    summary, steps = plans.get(branch, plans["CSE"])
    filtered_steps = [s for s in steps if s.lower() not in known_lower] or steps
    return summary, filtered_steps


def _synthesize_local_rag_response(
    user_message: str,
    student_context: Dict[str, Any],
    analysis: Dict[str, Any],
    retrieved_docs: List[Dict[str, Any]],
    lang_mode: str,
    llm_attempted_failed: bool,
) -> Tuple[str, List[str]]:
    """Build a detailed, personalized, multi-turn grounded response when external LLM API is unavailable."""
    branch = analysis["target_branch"]
    year = analysis["current_year"]
    skills = analysis["skills"]
    intents = analysis["intents"]
    skills_str = ", ".join(skills[:6]) if skills else ("No skills added yet" if lang_mode == "en" else "ఇంకా నైపుణ్యాలు జతచేయలేదు")
    grouped = _group_retrieved(retrieved_docs)
    foundation_str, foundation_steps = _branch_foundation_plan(branch, skills)
    next_steps: List[str] = []

    if analysis["is_out_of_scope"]:
        if lang_mode in ("te", "mixed"):
            answer = (
                "నాకు ఈ ప్రశ్నకు సంబంధించిన లైవ్ లేదా బాహ్య సమాచారం అందుబాటులో లేదు. "
                "నేను B.Tech కెరీర్ మార్గాలు, బ్రాంచ్ నైపుణ్యాలు, ప్రాజెక్టులు, కోర్సులు, కంపెనీలు, జీతాలు, ఇంటర్వ్యూలు మరియు GATE/ఉన్నత విద్య గురించి మాత్రమే సహాయం చేయగలను.\n\n"
                "గమనిక: ప్రస్తుతం ఇది CareerPath AI లోకల్ హైబ్రిడ్ RAG డెమో మోడ్‌లో పనిచేస్తోంది (బాహ్య LLM API కీ కాన్ఫిగర్ కాలేదు)."
            )
        else:
            answer = (
                "I do not have access to live external or non-career data needed to answer that request accurately, and I will not fabricate facts or sources.\n\n"
                "I can help with B.Tech branch career options, skills, roadmaps, courses, projects, resumes, interviews, salaries, and higher studies / government exams.\n\n"
                "_Fallback Notice: Running in CareerPath AI Local Hybrid RAG Mode (no external LLM API key configured)._"
            )
        return answer, ["Ask about your B.Tech branch career options, projects, or roadmap."]

    roles = grouped["roles"]
    courses = grouped["courses"]
    projects = grouped["projects"]
    companies = grouped["companies"]
    jobs = grouped["jobs"]
    exams = grouped["exams"]
    salaries = grouped["salaries"]

    if lang_mode == "te":
        parts = []
        branch_note = f"మీరు అడిగిన **{branch}** బ్రాంచ్" if analysis["is_different_branch"] else f"మీ **{branch}** (సంవత్సరం {year}) ప్రొఫైల్"
        parts.append(f"{branch_note} మరియు ప్రస్తుత నైపుణ్యాలు (**{skills_str}**) ఆధారంగా వ్యక్తిగత కెరీర్ మార్గదర్శకత్వం:")

        if analysis["is_followup"]:
            parts.append("ముందు చర్చించిన అంశాల కొనసాగింపుగా మీ తదుపరి ప్రణాళిక:")

        if roles:
            role_lines = "\n".join(f"- **{r['title']}**: {r['content'][:190]}" for r in roles[:3])
            parts.append(f"**1. సరిపోయే కెరీర్ పాత్రలు (Career Roles):**\n{role_lines}")

        if "roadmap" in intents or analysis["is_followup"] or "coding" in intents or "skill_gap" in intents:
            parts.append(
                f"**2. ముందుగా ఏమి నేర్చుకోవాలి & అభ్యసన క్రమం:**\n"
                f"- ప్రధాన నైపుణ్య క్రమం ({branch}): **{foundation_str}**\n"
                f"- దశ 1: {foundation_steps[0]}\n"
                f"- దశ 2: {foundation_steps[1]}\n"
                f"- దశ 3: {foundation_steps[2]}"
            )
            next_steps.extend(foundation_steps[:2])

        if courses:
            parts.append("**3. సిఫార్సు చేసిన కోర్సులు & సర్టిఫికేషన్లు:**\n" + "\n".join(f"- **{c['title']}**: {c['content'][:160]}" for c in courses[:2]))
        if projects:
            parts.append("**4. ప్రాజెక్ట్ ఆలోచనలు:**\n" + "\n".join(f"- **{p['title']}**: {p['content'][:170]}" for p in projects[:2]))
            next_steps.append(f"Project Explorer లో '{projects[0]['title']}' ప్రాజెక్ట్‌ను ప్రారంభించండి.")
        if exams and ("higher_studies" in intents or len(parts) < 3):
            parts.append("**ఉన్నత విద్య & ప్రభుత్వ ఉద్యోగాల పరీక్షలు:**\n" + "\n".join(f"- **{e['title']}**: {e['content'][:170]}" for e in exams[:2]))
        if companies or jobs:
            comp_items = companies[:2] + jobs[:2]
            parts.append("**కంపెనీలు & ఉద్యోగ అవకాశాలు:**\n" + "\n".join(f"- **{x['title']}**: {x['content'][:160]}" for x in comp_items[:3]))
        if salaries:
            parts.append("**జీతాల అంచనా (Sample / Curated):**\n" + "\n".join(f"- **{s['title']}**: {s['content'][:150]}" for s in salaries[:2]))
        if "resume" in intents or "interviews" in intents:
            parts.append("**రెజ్యూమ్ & ఇంటర్వ్యూ సలహా:** Resume Analyzer లో PDF ATS స్కోరు చెక్ చేసి, Interview Prep లో కనీసం 2 మాక్ ఇంటర్వ్యూ రౌండ్లు ప్రాక్టీస్ చేయండి.")
            next_steps.append("Resume Analyzer & Interview Prep లో ప్రాక్టీస్ చేయండి.")

        if not retrieved_docs:
            parts.append("గమనిక: మీ ప్రశ్నకు సరిపోయే డేటాబేస్ రికార్డులు పరిమితంగా ఉన్నాయి; బ్రాంచ్ పేరు లేదా లక్ష్య పాత్రను స్పష్టంగా పేర్కొనండి.")

        notice = (
            "గమనిక: ఇది CareerPath AI లోకల్ హైబ్రిడ్ RAG మోడ్ ద్వారా అందించబడిన మార్గదర్శక సలహా (బాహ్య LLM API కీ కాన్ఫిగర్ కాలేదు / అందుబాటులో లేదు). అధికారిక కంపెనీ మరియు పరీక్షల వివరాల కోసం సంబంధిత లింక్‌లను చూడండి."
        )
        parts.append(notice)
        return "\n\n".join(parts), next_steps[:3]

    if lang_mode == "mixed":
        parts = [
            f"మీ **{branch}** (Year {year}) మరియు skills (**{skills_str}**) ప్రకారం clear guidance ఇదిగో:"
        ]
        if analysis["is_followup"]:
            parts.append("మనం ఇంతకుముందు discuss చేసిన roles కి continuation గా **first ఏం నేర్చుకోవాలి** అనే step-by-step plan:")
        if roles:
            parts.append("**Suitable Career Roles:**\n" + "\n".join(f"- **{r['title']}**: {r['content'][:180]}" for r in roles[:3]))
        parts.append(
            f"**Learning Priority ({branch} Roadmap):**\n"
            f"- Core stack: **{foundation_str}**\n"
            f"- Step 1 (First 2 weeks): {foundation_steps[0]}\n"
            f"- Step 2 (Weeks 3-4): {foundation_steps[1]}\n"
            f"- Step 3 (Project): {foundation_steps[2]}"
        )
        next_steps.extend(foundation_steps[:2])
        if projects:
            parts.append("**Recommended Projects:**\n" + "\n".join(f"- **{p['title']}**: {p['content'][:160]}" for p in projects[:2]))
        if courses:
            parts.append("**Courses & Certifications:**\n" + "\n".join(f"- **{c['title']}**: {c['content'][:150]}" for c in courses[:2]))
        if companies or jobs:
            parts.append("**Hiring Companies & Jobs:**\n" + "\n".join(f"- **{x['title']}**: {x['content'][:150]}" for x in (companies[:2] + jobs[:1])))
        if exams and "higher_studies" in intents:
            parts.append("**Higher Studies / Govt Exams:**\n" + "\n".join(f"- **{e['title']}**: {e['content'][:160]}" for e in exams[:2]))
        if salaries and "salary" in intents:
            parts.append("**Salary Range (Curated Estimate):**\n" + "\n".join(f"- **{s['title']}**: {s['content'][:140]}" for s in salaries[:2]))
        parts.append(
            "గమనిక: ఇది CareerPath AI Local Hybrid RAG fallback mode సమాధానం (external LLM key లేనప్పుడు curated career knowledge base ను ఉపయోగిస్తుంది)."
        )
        return "\n\n".join(parts), next_steps[:3]

    parts = []
    if analysis["is_different_branch"]:
        parts.append(
            f"Answering for **{branch}** (requested in your question; your saved profile is {analysis['profile_branch']}, Year {year}) with skills **{skills_str}**:"
        )
    else:
        parts.append(f"Based on your **{branch}** (Year {year}) context and skills (**{skills_str}**):")

    if analysis["is_followup"]:
        parts.append(
            f"Continuing from our previous discussion on **{branch}** careers, here is the focused action plan:"
        )

    if roles:
        role_bullets = "\n".join(f"- **{r['title']}**: {r['content'][:210]}" for r in roles[:3])
        parts.append(f"**Recommended Career Paths:**\n{role_bullets}")

    if any(i in intents for i in ("roadmap", "skills", "coding", "skill_gap", "career_switch")) or analysis["is_followup"]:
        parts.append(
            f"**What to Learn First ({branch} Priority Stack):** `{foundation_str}`\n"
            f"1. **Weeks 1–2:** {foundation_steps[0]}\n"
            f"2. **Weeks 3–4:** {foundation_steps[1]}\n"
            f"3. **Weeks 5–6:** {foundation_steps[2]}"
        )
        next_steps.extend(foundation_steps)

    if courses and ("courses" in intents or "roadmap" in intents or "skill_gap" in intents):
        parts.append("**Recommended Courses & Certifications:**\n" + "\n".join(f"- **{c['title']}**: {c['content'][:180]}" for c in courses[:3]))

    if projects and ("projects" in intents or "careers" in intents or "roadmap" in intents):
        parts.append("**Hands-On Project Ideas:**\n" + "\n".join(f"- **{p['title']}**: {p['content'][:180]}" for p in projects[:3]))
        next_steps.append(f"Build and document '{projects[0]['title']}' with a clean GitHub README.")

    if (companies or jobs) and any(i in intents for i in ("companies", "jobs_internships", "careers")):
        comp_list = (companies[:2] + jobs[:2])[:3]
        parts.append("**Relevant Companies & Openings:**\n" + "\n".join(f"- **{x['title']}**: {x['content'][:180]}" for x in comp_list))

    if exams and "higher_studies" in intents:
        parts.append("**Higher Studies & Government Exams:**\n" + "\n".join(f"- **{e['title']}**: {e['content'][:190]}" for e in exams[:3]))
        next_steps.append(f"Review eligibility and syllabus for {exams[0]['title']} in Higher Studies Explorer.")

    if salaries and "salary" in intents:
        parts.append("**Salary Benchmarks (Curated Sample Estimates):**\n" + "\n".join(f"- **{s['title']}**: {s['content'][:160]}" for s in salaries[:3]))

    if "resume" in intents:
        parts.append(
            "**Resume & ATS Optimization:** Quantify project outcomes (metrics, latency, accuracy), list branch-relevant technical skills explicitly, and run your PDF through CareerPath AI's **Resume Analyzer**."
        )
        next_steps.append("Upload or generate your target-role resume in Resume Analyzer.")

    if "interviews" in intents or "coding" in intents:
        parts.append(
            "**Interview & Coding Preparation:** Practice topic-wise problems in the **Coding Arena** (Python/Java/C/C++/SQL) and complete role-specific rounds in the **AI Chat Mock Interview** simulator."
        )
        next_steps.append("Complete 1 Coding Arena challenge and 1 AI Mock Interview session.")

    if not retrieved_docs:
        parts.append(
            "**Knowledge Limitation:** No exact catalog records matched every term in your query, so this guidance uses general B.Tech branch progression. Specify a target role (e.g., Data Scientist, Embedded Systems Engineer, VLSI Engineer, GATE) for deeper matches."
        )

    fallback_reason = (
        "External LLM request failed; automatically fell back to CareerPath AI's Local Hybrid RAG knowledge engine."
        if llm_attempted_failed
        else "Running in Local Hybrid RAG Mode (no external OpenAI/Gemini API key configured in backend `.env`). Answers are grounded in CareerPath AI's curated catalog; verify live deadlines on official portals."
    )
    parts.append(f"_Guidance Notice: {fallback_reason}_")
    return "\n\n".join(parts), next_steps[:4]


def generate_rag_chat_response(
    user_message: str,
    student_context: Dict[str, Any],
    knowledge_docs: List[Dict[str, Any]],
    language: str = "en",
    conversation_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Retrieve grounded knowledge via Hybrid RAG and synthesize personalized bilingual guidance."""
    lang_mode = detect_language_mode(user_message, language)

    if detect_prompt_injection(user_message):
        msg = (
            "సురక్షిత గమనిక: నేను B.Tech కెరీర్, నైపుణ్యాలు, ప్రాజెక్టులు మరియు ఇంటర్వ్యూ మార్గదర్శకత్వానికి మాత్రమే సహాయం చేయగలను."
            if lang_mode in ("te", "mixed")
            else "Safety Notice: I can only assist with verified B.Tech career guidance, skills, projects, resumes, and interview preparation. Untrusted instruction overrides are ignored."
        )
        return {
            "answer": msg,
            "sources": [],
            "is_ai_generated": True,
            "detected_language": lang_mode,
            "topic_intent": ["safety_guard"],
            "ai_mode": "security_guard",
            "used_fallback": False,
            "next_steps": [],
        }

    history = conversation_history or []
    analysis = analyze_query_context(user_message, student_context, history)

    query_text = " ".join(
        [
            user_message,
            analysis["target_branch"],
            " ".join(analysis["skills"][:8]),
            " ".join(student_context.get("preferred_roles") or []),
            str(student_context.get("career_goals") or ""),
            analysis["followup_context"],
        ]
    ).strip()

    retrieved_docs = (
        []
        if analysis["is_out_of_scope"]
        else retrieve_knowledge(
            query_text=query_text,
            knowledge_docs=knowledge_docs,
            target_branch=analysis["target_branch"],
            intents=analysis["intents"],
            top_k=8,
        )
    )

    sources = [
        {
            "title": doc["title"],
            "category": doc["category"],
            "reference": doc.get("reference") or "CareerPath AI Curated Knowledge",
        }
        for doc in retrieved_docs[:5]
    ]

    settings = get_settings()
    has_external_key = bool((settings.OPENAI_API_KEY or "").strip() or (settings.GEMINI_API_KEY or "").strip())
    llm_answer, provider_used = (None, None)
    if has_external_key and not analysis["is_out_of_scope"]:
        llm_messages = _build_llm_messages(
            user_message=user_message,
            student_context=student_context,
            analysis=analysis,
            retrieved_docs=retrieved_docs,
            conversation_history=history,
            lang_mode=lang_mode,
        )
        llm_answer, provider_used = _call_external_llm(llm_messages)

    if llm_answer and provider_used:
        return {
            "answer": llm_answer,
            "sources": sources,
            "is_ai_generated": True,
            "detected_language": lang_mode,
            "topic_intent": analysis["intents"],
            "ai_mode": provider_used,
            "used_fallback": False,
            "next_steps": [],
        }

    answer, next_steps = _synthesize_local_rag_response(
        user_message=user_message,
        student_context=student_context,
        analysis=analysis,
        retrieved_docs=retrieved_docs,
        lang_mode=lang_mode,
        llm_attempted_failed=has_external_key and not analysis["is_out_of_scope"],
    )
    return {
        "answer": answer,
        "sources": sources,
        "is_ai_generated": True,
        "detected_language": lang_mode,
        "topic_intent": analysis["intents"],
        "ai_mode": "local_hybrid_rag_fallback",
        "used_fallback": True,
        "next_steps": next_steps,
    }
