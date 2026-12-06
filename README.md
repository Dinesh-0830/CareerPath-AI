# CareerPath AI — AI-Powered Personalized Career Navigation Platform for All B.Tech Students

![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-TypeScript-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-blue) 

CareerPath AI is a full-stack, production-style web application built with **React + TypeScript + Vite + Tailwind CSS + Recharts**, **FastAPI + SQLAlchemy + PostgreSQL**, and a **Hybrid AI/ML Engine (Scikit-learn TF-IDF + Cosine Similarity + KMeans Clustering + Rule Eligibility + Grounded RAG + PyMuPDF)** tailored for every B.Tech engineering branch (`CSE`, `CSE_DS`, `CSE_AIML`, `IT`, `ECE`, `EEE`, `MECH`, `CIVIL`, `CHEM`, `BIOTECH`).

> **Transparency & Demo Mode Notice:** Seeded market ranges, company benchmarks, sample mentor profiles, and demo job listings are clearly labeled (`seeded_demo`, `estimated`, or `verified_official`). When external LLM API keys (`OPENAI_API_KEY` / `GEMINI_API_KEY`) are not configured, the platform runs deterministically using its local hybrid AI + RAG engine. Match scores are explainable recommendations, not guarantees of employment.

## 🌐 Live Demo

- **Frontend:** https://careerpath-ai-frontend-8w8m.onrender.com
- **Backend API:** https://careerpath-ai-mi6o.onrender.com
- **API Documentation (Swagger):** https://careerpath-ai-mi6o.onrender.com/docs

**GitHub Repository:** https://github.com/Dinesh-0830/CareerPath-AI

## Key Features

- **Authentication & RBAC**: Argon2id password hashing, JWT authentication, Student/Mentor/Admin roles, password recovery, email verification flow, rate limiting, audit logs, and full user account deletion.
- **Student Profile & Branch Comparison**: Branch selection, skills with proficiency levels, programming languages, certifications, internships, avatar upload, and cross-branch comparison.
- **Interactive Bilingual Career Assessment (EN + తెలుగు)**: Evaluates technical interests, problem-solving, analytical thinking, coding preference, communication, and work style with radar chart visualization and retake comparison.
- **Career Explorer & Career Change Simulator**: 25+ career blueprints across all B.Tech branches with responsibilities, skills, tools, salary bands, and transition simulation.
- **Hybrid AI/ML Career Recommendations & Evaluation**: Combines branch eligibility rules, TF-IDF cosine similarity, KMeans student clustering, grounded RAG explanations, and Precision@K / Recall@K / NDCG@K evaluation harness.
- **Skill Gap Analyzer**: Current vs target radar & bar charts, priority ranking, practical exercises, and linked courses/projects.
- **Learning Navigator & AI Study Planner**: Filterable courses (NPTEL, SWAYAM, freeCodeCamp, Coursera, edX, YouTube, Official Docs, NASSCOM FutureSkills), step-tracked roadmaps, and Mon–Sun study scheduler.
- **Company Explorer, Salary Intelligence & Jobs Finder**: Domestic/international salary charts, company hiring pipelines, and job/internship application status tracking.
- **AI Project Idea Explorer with Slideshow**: 42+ branch-mapped project blueprints (5+ per major branch) with SVG technical illustrations, interactive carousel, missing prerequisite detection, progress tracking, and 7-slide PPT outline generator.
- **AI Resume Analyzer**: Secure private PDF upload (PyMuPDF extraction), ATS scoring rubric, role-fit skill gaps, downloadable ReportLab PDF analysis report, and permanent deletion controls.
- **Interview Prep & AI Simulator**: Categorized technical/HR/coding/SQL/ML/core questions with rubric-scored answer evaluation.
- **Higher Studies, Govt Jobs & Scholarships**: GATE, MS, MBA, PSUs, UPSC ESE, SSC JE, IBPS, State PSC, scholarships, and certification directory.
- **CareerPath AI Assistant (English + తెలుగు)**: Context-aware RAG chatbot with prompt-injection guards and grounded source citations.
- **Student Dashboard & Admin Console**: Career readiness index, Roadmap PDF export, notifications, bookmarks, mentor directory, community forum, project team finder, placement analytics, and full admin RBAC console.
- **Advanced Expansion Suite (23 Modules)**:
  - **AI Career Twin, Placement Readiness Score, Career Demand Analyzer, Smart Skill Prediction, Salary Predictor & Decision Simulator** (`/career-twin`)
  - **Text-Only Chat AI Mock Interviewer, Multi-Template AI Resume Builder (PDF export), Job Description Decoder, Job Match Analyzer & AI Project Evaluator** (`/interviews`, `/resume`, `/jobs`, `/projects`)
  - **3/6/12-Month AI Career Roadmap Generator, Smart Daily Planner (with missed-task rescheduling) & Learning Difficulty Detector** (`/learning`)
  - **Sandboxed Coding Practice Arena (Python, SQL, Java, C, C++, DSA) & Official GitHub Profile Analyzer** (`/coding-arena`)
  - **Hackathon Finder, Team Collaboration Workspaces, Mentor Booking System & Non-Gamified Student Leaderboard** (`/community`)
  - **Digital Achievement Passport & Parent/Faculty Scoped Progress View** (`/passport`, `/portfolio/:slug`, `/shared-progress/:token`)

---

## Project Structure

```text
CareerPath-AI/
├── ai_engine/              # Hybrid recommender, evaluation metrics, PyMuPDF resume analyzer, RAG assistant
├── backend/                # FastAPI app, SQLAlchemy models (45+ tables), Alembic, routes, seeders, Dockerfile
├── docs/                   # Final-year academic report, ER/architecture diagrams, Viva/PPT guide, API docs
├── frontend/               # React + TypeScript + Vite + Tailwind CSS + Recharts + Vitest
├── scripts/                # DB seed runner and local dev launcher
├── tests/                  # Automated pytest suite across all 10 phases
├── docker-compose.yml      # PostgreSQL 16 + Redis + FastAPI Backend + Nginx Frontend
├── .env.example
└── DEVELOPMENT_PROGRESS.md
```

---

## Local Installation & Setup

### 1. Environment Configuration
Copy `.env.example` to `.env` and update `SECRET_KEY` and `DATABASE_URL`:
- For **PostgreSQL**, set `DATABASE_URL=postgresql+psycopg://careerpath:careerpath_secret@localhost:5432/careerpath_db`.
- For **zero-config local development**, omit `DATABASE_URL` and the backend automatically uses local SQLite (`careerpath_dev.db`).

### 2. Backend Setup (Python 3.13+)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
The API docs will be available at `http://localhost:8000/docs`.

### 3. Seed Database Explicitly (Optional — auto-runs on startup)
```powershell
.\backend\.venv\Scripts\python.exe scripts\seed_db.py
```

### 4. Frontend Setup (Node.js 20+)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Demo Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| **Student** | `student@careerpath.demo` | `Student@123` |
| **Mentor** | `mentor@careerpath.demo` | `Mentor@123` |
| **Admin** | `admin@careerpath.demo` | `Admin@123` |

---

## Running Tests

```powershell
# Backend integration, AI, PDF, and security tests
.\backend\.venv\Scripts\python.exe -m pytest tests\ -v

# Frontend TypeScript check, Vitest component tests, and production build
cd frontend
npx tsc -b
npm test
npm run build
```

---

## Docker Setup

```powershell
docker compose up --build
```
- Frontend: `http://localhost`
- Backend API & Swagger: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

---

## Deployment Guide

1. **Database**: Provision Managed PostgreSQL (Render, Neon, Supabase, or RDS) and set `DATABASE_URL`. Run `alembic upgrade head` or `python scripts/seed_db.py`.
2. **Backend (Render / Railway)**: Deploy `backend/` with `PYTHONPATH=/app` and start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Configure `SECRET_KEY`, `ALLOWED_ORIGINS`, and persistent volume/object storage for `UPLOAD_DIR`.
3. **Frontend (Vercel / Netlify)**: Set build command `npm run build`, output directory `dist`, and configure API proxy / `VITE_API_URL` pointing to your HTTPS backend domain.

---

## GitHub Setup

```powershell
git init
git add .
git commit -m "Initial production build of CareerPath AI platform"
git branch -M main
git remote add origin https://github.com/<your-username>/CareerPath-AI.git
git push -u origin main
```
