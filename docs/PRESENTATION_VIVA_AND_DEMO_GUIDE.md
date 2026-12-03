# CareerPath AI — Presentation PPT Outline, Live Demo Flow & Viva Q&A

## 1. Project PPT Outline (12 Slides)
1. **Title Slide**: CareerPath AI — AI-Powered Personalized Career Navigation for All B.Tech Students
2. **Problem Statement & Motivation**: Fragmented guidance and CS-only bias in existing tools
3. **Objectives & Supported Branches**: 10+ B.Tech branches (CSE, DS, AIML, IT, ECE, EEE, MECH, CIVIL, CHEM, BIOTECH)
4. **System Architecture**: React + TS + FastAPI + PostgreSQL + Scikit-learn + PyMuPDF + RAG
5. **Database Design (ER Overview)**: 45+ normalized UUID tables with provenance metadata
6. **Hybrid AI/ML Engine**: Rule Eligibility + TF-IDF Cosine Similarity + KMeans Clustering + RAG
7. **Evaluation Methodology**: Precision@K, Recall@K, NDCG@K & transparency disclaimers
8. **Core Modules Showcase**: Assessment, Skill Gap Radar, Learning Navigator & Study Planner
9. **Flagship Modules Showcase**: Project Explorer Slideshow (42+ blueprints), PyMuPDF Resume Analyzer, Interview Simulator
10. **Bilingual RAG Chatbot & Ecosystem**: English + Telugu support, Higher Studies/PSUs, Community & Admin Console
11. **Security & Testing**: Argon2id, JWT RBAC, private resume isolation, prompt-injection guards, 22 pytest + Vitest tests
12. **Conclusion & Future Scope**: Live SSO, pgvector dense embeddings, and industry API integrations

---

## 2. Live Demo Presentation Flow (10 Minutes)
1. **Landing Page**: Show Dark/Light toggle, English ↔ తెలుగు switch, interactive Project Slideshow preview, and Demo Notice.
2. **Sign In (`student@careerpath.demo`)**: Show Dashboard KPIs, Career Readiness Index, and download Personalized Roadmap PDF.
3. **Profile & Branch Comparison**: Edit skills, compare `CSE,ECE,MECH` side-by-side.
4. **Career Assessment**: Show Radar Chart & Attempt Comparison History.
5. **Hybrid AI Recommendations**: Show KMeans Archetype, Match Score breakdown, RAG explanation, and Precision@K metrics.
6. **Skill Gap Analyzer & Learning Navigator**: Pick a role, view Radar chart, open Study Planner.
7. **Project Explorer Slideshow**: Navigate carousel, inspect architecture & prerequisites, generate 7-slide PPT outline.
8. **Resume Analyzer & Interview Simulator**: Upload a sample PDF, inspect ATS score, download PDF report; test an interview answer.
9. **Bilingual Assistant**: Switch to తెలుగు and ask *"ఈ వారం నేను ఏమి నేర్చుకోవాలి?"*.
10. **Admin Console (`admin@careerpath.demo`)**: Show platform analytics, branch distribution, add branch, and inspect Audit Logs.

---

## 3. Viva Questions & Model Answers
- **Q1: Why use a Hybrid Engine instead of pure ML or pure Rules?**
  - *A:* Pure rules miss semantic overlap in projects/goals, while pure ML can recommend ineligible roles (e.g., recommending specialized VLSI to a branch without prerequisites). Combining rule eligibility (55%) with TF-IDF + assessment ML alignment (45%) ensures both eligibility and personalization.
- **Q2: How do you ensure match scores are not misinterpreted?**
  - *A:* The UI and API explicitly state that match scores measure skill/branch alignment, not employment probabilities.
- **Q3: How are uploaded PDF resumes secured?**
  - *A:* Validated for `application/pdf`, `%PDF` magic bytes, and 5MB size limit; stored outside static public mounts; scoped strictly to the owning `student_id`; and deletable via `DELETE /api/resumes/{id}`.
- **Q4: How do you protect the AI Assistant from prompt injection?**
  - *A:* Untrusted user inputs pass through `detect_prompt_injection()` before RAG synthesis, ignoring override instructions and keeping system behavior anchored to curated career knowledge.
- **Q5: How does the app support both PostgreSQL and local development?**
  - *A:* SQLAlchemy models use a custom dialect-independent `GUID` type and `JSON().with_variant(JSONB, "postgresql")`, enabling seamless execution on PostgreSQL 16 (via Docker/managed PG) and SQLite locally.

---

## 4. Feature Demonstration Checklist
- [x] Register / Login / Forgot & Reset Password / Email Verify / Delete Account
- [x] Student Profile + Avatar Upload + Branch Comparison
- [x] Bilingual Career Assessment + Radar + Retake Comparison
- [x] Career Explorer + Career Change Simulator
- [x] Hybrid AI Recommendations + Precision@K / Recall@K / NDCG@K
- [x] Skill Gap Analyzer (Radar + Bar + Priority List)
- [x] Learning Navigator + Roadmap Step Toggles + AI Study Planner
- [x] Company Explorer + Salary Intelligence + Jobs/Internships Tracker
- [x] Project Explorer Slideshow (42+ projects, 5+ per major branch) + PPT Outline
- [x] Resume Analyzer (PyMuPDF + ATS + PDF Report + Delete)
- [x] Interview Prep Simulator + Rubric Evaluation
- [x] Higher Studies (M.Tech/MS/MBA), Govt/PSU Exams, Scholarships, Certifications
- [x] Bilingual CareerPath AI Assistant (English + తెలుగు)
- [x] Mentors, Community Forum, Project Team Finder, Placement Analytics, News
- [x] Student Progress Dashboard + Career Roadmap PDF Export
- [x] Admin Console (Users, Roles, Branches, Careers, Projects, Broadcasts, Audit Logs)
