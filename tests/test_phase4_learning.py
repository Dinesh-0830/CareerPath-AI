"""Phase 4 Tests: Courses, Roadmaps, Step Toggle, and AI Study Planner."""


def _auth_header(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "student@careerpath.demo", "password": "Student@123"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_courses_and_progress(client):
    headers = _auth_header(client)
    res = client.get("/api/courses?is_free=true", headers=headers)
    assert res.status_code == 200
    courses = res.json()
    assert len(courses) >= 10

    first_id = courses[0]["id"]
    prog = client.post(
        "/api/courses/progress",
        headers=headers,
        json={"course_id": first_id, "status": "completed", "progress_percent": 100, "hours_logged": 12.5},
    )
    assert prog.status_code == 200
    assert prog.json()["status"] == "completed"


def test_roadmaps_and_study_planner(client):
    headers = _auth_header(client)
    gen = client.post("/api/roadmaps/generate", headers=headers, json={"career_slug": "full-stack-developer"})
    assert gen.status_code == 200
    rm = gen.json()
    assert len(rm["steps"]) >= 4

    step_id = rm["steps"][0]["id"]
    tog = client.patch(f"/api/roadmaps/steps/{step_id}/toggle", headers=headers)
    assert tog.status_code == 200
    assert tog.json()["completion_pct"] > 0

    sp = client.post(
        "/api/roadmaps/study-plan",
        headers=headers,
        json={"target_career": "Full Stack Developer", "weekly_hours": 15, "focus_skills": ["React.js", "PostgreSQL"]},
    )
    assert sp.status_code == 200
    assert len(sp.json()["schedule_blocks"]) == 7
