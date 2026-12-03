# CareerPath AI — Final-Year B.Tech Project Report

## 1. Project Abstract
**CareerPath AI** is an AI-powered, personalized career navigation platform engineered for B.Tech undergraduate students across all major engineering branches (CSE, CSE Data Science, CSE AI & ML, IT, ECE, EEE, Mechanical, Civil, Chemical, and Biotechnology). Unlike generic job boards or CS-only prep portals, CareerPath AI unifies branch-aware career exploration, interactive bilingual assessments (English and Telugu), an explainable hybrid AI/ML recommendation engine (rule-based eligibility + TF-IDF cosine similarity + KMeans clustering + grounded RAG explanations), skill-gap radar analytics, curated learning roadmaps, 42+ engineering project blueprints, PyMuPDF-based ATS resume analysis, an AI interview simulator, higher-studies/PSU exam guidance, and an administrative analytics console.

## 2. Introduction
Engineering graduates frequently face fragmented guidance regarding which career roles fit their branch, which technical skills to prioritize, what capstone projects to build, and how to prepare for industry or higher studies. CareerPath AI provides a single, data-driven, transparent platform supporting students from their 1st year through final-year placements.

## 3. Problem Statement
Existing student guidance portals suffer from four key gaps:
1. Over-indexing on Computer Science while neglecting ECE, EEE, Mechanical, Civil, Chemical, and Biotech students.
2. Black-box or non-explainable recommendations without skill-gap remediation plans.
3. Disconnected tools across resume checking, project discovery, salary transparency, and GATE/PSU preparation.
4. Lack of regional-language accessibility (such as Telugu) alongside English.

## 4. Objectives
- Provide structured career blueprints across 10+ B.Tech engineering branches.
- Build an explainable hybrid AI/ML career recommendation system with Precision@K / Recall@K / NDCG@K evaluation.
- Deliver interactive skill-gap radar visualizations, curated learning roadmaps, and AI study planners.
- Enable secure PDF resume parsing (PyMuPDF), ATS scoring, and downloadable career roadmap PDFs.
- Support Student, Mentor, and Admin roles with JWT authentication, Argon2 hashing, and audit logs.

## 5. Existing System
Traditional college placement cells and static websites rely on spreadsheets, generic PDFs, and manual counseling, lacking personalized skill-gap quantification, automated resume parsing, or adaptive project recommendations.

## 6. Proposed System
CareerPath AI introduces a modular three-tier architecture (React/TypeScript SPA, FastAPI REST backend, PostgreSQL/SQLAlchemy database, and Python Scikit-learn/PyMuPDF/RAG AI engine) that computes personalized recommendations, tracks learning milestones, and maintains full data provenance (`verified_official`, `estimated`, `seeded_demo`).

## 7. Literature Review
- **Content-Based & Hybrid Recommenders**: Combining domain eligibility rules with TF-IDF vector space models mitigates cold-start issues in educational recommenders.
- **Retrieval-Augmented Generation (RAG)**: Grounding responses in curated institutional knowledge reduces hallucination and allows explicit citation of career/course records.
- **ATS & Skill Extraction**: Rule-anchored NLP extraction over structured PDF text enables deterministic, auditable scoring criteria.

## 8. System Requirements
### Functional Requirements
- User registration, login, password reset, email verification, RBAC, and account deletion.
- Student profile management, bilingual assessment, career explorer, and career change simulator.
- Hybrid AI recommendations, skill gap analyzer, learning navigator, and study planner.
- Company explorer, salary intelligence, job/internship tracker, project slideshow, resume analyzer, interview simulator, RAG chatbot, higher studies/govt exams, community forum, and admin console.

### Non-Functional Requirements
- Security: Argon2id hashing, JWT bearer auth, MIME/magic-header upload validation, SQL injection parameterization, rate limiting, and audit logging.
- Responsive UI across mobile, tablet, and desktop with Dark/Light modes.

## 9. Software and Hardware Requirements
- **Software**: Python 3.13+, FastAPI, SQLAlchemy 2.0, Alembic, Scikit-learn, Pandas, NumPy, XGBoost, PyMuPDF, ReportLab, Node.js 20+, React 18, TypeScript, Vite, Tailwind CSS, Recharts, PostgreSQL 16, Docker.
- **Hardware (Dev/Demo)**: 4-core CPU, 8 GB RAM, 5 GB disk space.

## 10. System Architecture
```mermaid
flowchart LR
    User["Student / Mentor / Admin Browser"] --> FE["React + TypeScript + Vite + Recharts"]
    FE -->|REST JSON + JWT| API["FastAPI Backend + RBAC + Rate Limiter"]
    API --> AI["AI Engine: TF-IDF + KMeans + Rules + RAG + PyMuPDF"]
    API --> DB["PostgreSQL / SQLAlchemy ORM (45+ Tables)"]
    API --> FS["Secure File Storage (Avatars & Private Resumes)"]
    API --> PDF["ReportLab PDF Generator"]
```

## 11. Data Flow Diagrams (DFD Level 0 & Level 1)
```mermaid
flowchart TD
    S["Student"] -->|Profile, Skills, Quiz, Resume PDF| CP["CareerPath AI Core"]
    CP -->|Hybrid Matches, Skill Radar, Study Plan, PDF| S
    A["Admin"] -->|Branch/Career/Project/Job Updates| CP
    CP -->|Analytics, Audit Logs, AI Metrics| A
    CP <-->|Read/Write Normalized Entities| PG["PostgreSQL Database"]
```

## 12. UML Diagrams (Use Case Overview)
```mermaid
flowchart LR
    Student((Student)) --> UC1["Manage Profile & Assessment"]
    Student --> UC2["Run Hybrid AI & Skill Gap"]
    Student --> UC3["Explore Projects & Resumes"]
    Student --> UC4["Chat with Bilingual RAG Assistant"]
    Mentor((Mentor)) --> UC5["Update Mentor Profile & Advise"]
    Admin((Admin)) --> UC6["Manage Content, Users & Audit Logs"]
```

## 13. ER Diagram
```mermaid
erDiagram
    USERS ||--o| STUDENT_PROFILES : has
    BRANCHES ||--o{ STUDENT_PROFILES : enrolls
    STUDENT_PROFILES ||--o{ STUDENT_SKILLS : possesses
    SKILLS ||--o{ STUDENT_SKILLS : defines
    CAREER_ROLES ||--o{ CAREER_SKILLS : requires
    SKILLS ||--o{ CAREER_SKILLS : required_in
    BRANCHES ||--o{ BRANCH_CAREERS : maps
    CAREER_ROLES ||--o{ BRANCH_CAREERS : mapped_to
    STUDENT_PROFILES ||--o{ ASSESSMENTS : takes
    STUDENT_PROFILES ||--o{ CAREER_RECOMMENDATIONS : receives
    STUDENT_PROFILES ||--o{ RESUMES : uploads
    RESUMES ||--o{ RESUME_ANALYSES : produces
    STUDENT_PROFILES ||--o{ STUDENT_PROJECTS : tracks
    PROJECTS ||--o{ STUDENT_PROJECTS : tracked_by
```

## 14. Database Design
Normalized schema with UUID primary keys (`GUID` type supporting PostgreSQL native UUID and SQLite fallback), foreign keys with cascade rules, unique composite constraints (`uq_student_skill`, `uq_branch_career`, `uq_student_project`), JSON/JSONB columns for structured criteria, and `created_at` / `updated_at` timestamps across 45+ tables.

## 15. Module Description
1. **Auth & RBAC**: Registration, Argon2id hashing, JWT issuance, password reset, and account deletion.
2. **Student & Assessment**: Academic profile builder, avatar upload, bilingual quiz engine, and attempt history.
3. **Career Explorer & Simulator**: Branch-filtered career roles and transition overlap simulator.
4. **Hybrid AI & Skill Gap**: Weighted rule + TF-IDF + KMeans engine and radar gap analyzer.
5. **Learning Navigator & Planner**: Multi-provider courses, trackable roadmaps, and 7-day study planner.
6. **Market Intelligence**: Companies, domestic/international salaries, jobs/internships, and application tracker.
7. **Project Explorer**: Interactive slideshow, 42+ blueprints, SVG illustrations, prerequisite detector, and PPT outline generator.
8. **Resume, Interview & Assistant**: PyMuPDF parser, rubric interview evaluator, and EN/TE RAG chatbot.
9. **Ecosystem & Admin**: Higher studies/PSU exams, scholarships, mentors, forum, team finder, PDF export, and admin analytics.

## 16. AI/ML Methodology
- **Feature Representation**: Student skills, proficiency weights, branch relevance, interests, and assessment dimensions.
- **TF-IDF + Cosine Similarity**: N-gram `(1, 2)` TF-IDF vectorization over student profile text vs career role corpus.
- **Student Clustering**: KMeans (`n_clusters=4`) over `[software_cloud, ai_data, core_hardware, communication_strategy]` affinity vectors.
- **RAG Grounding**: TF-IDF retrieval over curated DB records (roles, companies, projects) with prompt-injection sanitization.

## 17. Algorithm Explanation
1. Compute `rule_score = min(1, 0.55 * branch_relevance + 0.35 * weighted_skill_coverage + pref_boost + year_factor)`.
2. Compute `ml_score = min(1, 0.45 * scaled_tfidf_sim + 0.35 * tag_overlap + 0.20 * assessment_factor)`.
3. Combine via configurable baseline `match_score = round((0.55 * rule_score + 0.45 * ml_score) * 100, 1)`.
4. Rank descending and generate grounded natural-language explanations in English or Telugu.

## 18. Implementation
Implemented across modular FastAPI routers (`backend/app/api/routes/`), SQLAlchemy ORM models (`backend/app/models/`), AI/NLP modules (`ai_engine/`), and React TypeScript pages (`frontend/src/pages/`).

## 19. Testing
Automated verification covers 22 backend pytest integration/security tests (`tests/test_phase1_auth.py` through `tests/test_phase10_security.py`), frontend TypeScript strict checking (`tsc -b`), Vitest component tests, and Vite production bundling.

## 20. Results and Screenshots
The implemented system delivers live API documentation at `/docs`, interactive Recharts dashboards (Radar, Horizontal Bar, Vertical Bar), interactive project slideshow, downloadable PDF resume and career roadmap reports, and offline evaluation metrics (`Precision@5`, `Recall@5`, `NDCG@5`).

## 21. Advantages
- Inclusive across all 10+ B.Tech engineering branches.
- Explainable AI scoring with transparent limitations and data provenance.
- Bilingual English + Telugu support for broader student accessibility.

## 22. Limitations
- External job/salary/LLM feeds operate in clearly labeled seeded/local RAG mode unless live API keys are provided.
- Offline Precision@K metrics reflect curated synthetic B.Tech profiles rather than longitudinal placement outcomes.

## 23. Future Enhancements
- Live OAuth2/college SSO integration and verified campus placement imports.
- pgvector dense embeddings and fine-tuned domain LLMs for deeper Telugu technical mentoring.
- Automated GitHub repository skill verification.

## 24. Conclusion
CareerPath AI demonstrates a cohesive, secure, full-stack AI/ML engineering platform capable of guiding B.Tech students from skill discovery to career readiness.

## 25. References
1. FastAPI Documentation — https://fastapi.tiangolo.com/
2. SQLAlchemy 2.0 Documentation — https://docs.sqlalchemy.org/
3. Scikit-learn TF-IDF & Clustering — https://scikit-learn.org/
4. PyMuPDF Documentation — https://pymupdf.readthedocs.io/
5. NPTEL & SWAYAM Portals — https://nptel.ac.in/
