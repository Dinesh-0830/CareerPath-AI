"""FastAPI application entrypoint for CareerPath AI."""

from contextlib import asynccontextmanager
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[2]
for _p in (str(BACKEND_DIR), str(ROOT_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.db.init_db import init_db
from app.api.routes import (
    admin,
    assessments,
    assistant,
    auth,
    branches,
    career_intelligence,
    careers,
    community,
    companies,
    courses,
    ecosystem_arena,
    higher_studies,
    interviews,
    jobs,
    mentors,
    notifications,
    prep_and_evaluation,
    progress,
    projects,
    recommendations,
    resumes,
    roadmaps,
    salaries,
    scholarships,
    skill_gap,
    skills,
    student_services,
    students,
)


settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.UPLOAD_DIR, "avatars").mkdir(parents=True, exist_ok=True)
    Path(settings.UPLOAD_DIR, "resumes").mkdir(parents=True, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Personalized Career Navigation Platform for All B.Tech Students",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected server error occurred.", "error_type": type(exc).__name__},
    )


# Serve public user avatars only (resumes are NEVER mounted publicly)
avatars_dir = Path(settings.UPLOAD_DIR) / "avatars"
avatars_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads/avatars", StaticFiles(directory=str(avatars_dir)), name="avatars")

app.include_router(auth.router)
app.include_router(branches.router)
app.include_router(students.router)
app.include_router(skills.router)
app.include_router(careers.router)
app.include_router(assessments.router)
app.include_router(recommendations.router)
app.include_router(skill_gap.router)
app.include_router(courses.router)
app.include_router(roadmaps.router)
app.include_router(companies.router)
app.include_router(salaries.router)
app.include_router(jobs.router)
app.include_router(projects.router)
app.include_router(resumes.router)
app.include_router(interviews.router)
app.include_router(assistant.router)
app.include_router(higher_studies.router)
app.include_router(scholarships.router)
app.include_router(mentors.router)
app.include_router(community.router)
app.include_router(progress.router)
app.include_router(notifications.router)
app.include_router(admin.router)
app.include_router(career_intelligence.router)
app.include_router(prep_and_evaluation.router)
app.include_router(ecosystem_arena.router)
app.include_router(student_services.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_dialect": "sqlite" if settings.DATABASE_URL.startswith("sqlite") else "postgresql",
        "ai_mode": "local_rag_hybrid" if not (settings.OPENAI_API_KEY or settings.GEMINI_API_KEY) else "external_llm_enabled",
    }


# Serve built frontend dist/ if available so http://127.0.0.1:8000/ also opens the index page
frontend_dist = ROOT_DIR / "frontend" / "dist"
if (frontend_dist / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="frontend_assets")


@app.get("/", include_in_schema=False)
def serve_index():
    index_file = frontend_dist / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "frontend_dev_url": settings.FRONTEND_URL,
        "api_docs": "/docs",
    }


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa_fallback(full_path: str):
    if full_path.startswith(("api/", "uploads/", "docs", "redoc", "openapi.json")):
        raise HTTPException(status_code=404, detail="Not Found")
    index_file = frontend_dist / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    raise HTTPException(status_code=404, detail="Not Found")
