"""Comprehensive Integration & Security Tests for all 23 Advanced Expansion Features."""

from datetime import date, timedelta


def _auth_header(client, email="student@careerpath.demo", pw="Student@123"):
    res = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_career_twin_readiness_roadmaps_skills_salary_demand_comparison(client):
    headers = _auth_header(client)

    # 1. AI Career Twin + Simulate
    twin = client.get("/api/intelligence/career-twin", headers=headers)
    assert twin.status_code == 200
    assert twin.json()["readiness_score"] >= 0
    assert len(twin.json()["pathway_simulations"]) >= 1

    sim = client.post(
        "/api/intelligence/career-twin/simulate",
        headers=headers,
        json={"career_slugs": ["full-stack-developer", "ai-engineer"]},
    )
    assert sim.status_code == 200
    assert len(sim.json()["simulations"]) == 2

    # 3. 3/6/12-Month Roadmap Generator
    for horizon in (3, 6, 12):
        rm = client.post(
            "/api/intelligence/roadmap-generator",
            headers=headers,
            json={"career_slug": "full-stack-developer", "horizon_months": horizon},
        )
        assert rm.status_code == 200
        assert rm.json()["total_weeks"] == horizon * 4
        assert len(rm.json()["milestones"]) == 4

    # 4. Smart Skill Prediction
    preds = client.get("/api/intelligence/skill-predictions?career_slug=ai-engineer", headers=headers)
    assert preds.status_code == 200
    assert len(preds.json()["predictions"]) >= 3

    # 11. Salary Predictor
    sal = client.post(
        "/api/intelligence/salary-predictor",
        json={"career_slug": "full-stack-developer", "experience_years": 2.0, "location": "Bengaluru", "skills": ["Python", "React.js"]},
    )
    assert sal.status_code == 200
    assert sal.json()["estimated_median_lpa"] > 0

    # 12. Placement Readiness Score
    pr = client.get("/api/intelligence/placement-readiness", headers=headers)
    assert pr.status_code == 200
    assert len(pr.json()["categories"]) == 7

    # 13. Career Demand Analyzer
    dm = client.get("/api/intelligence/career-demand")
    assert dm.status_code == 200
    assert len(dm.json()) >= 8

    # 18 & 22. Career Comparison & Decision Simulator
    cmp_res = client.get("/api/intelligence/compare-careers?slugs=data-analyst,data-scientist")
    assert cmp_res.status_code == 200
    assert len(cmp_res.json()["careers"]) == 2

    dec = client.post(
        "/api/intelligence/decision-simulator",
        headers=headers,
        json={"option_a_slug": "data-analyst", "option_b_slug": "data-scientist"},
    )
    assert dec.status_code == 200
    assert dec.json()["option_a"]["title"] == "Data Analyst"
    assert dec.json()["option_b"]["title"] == "Data Scientist"


def test_chat_mock_interview_resume_builder_jd_match_project_eval_difficulty(client):
    headers = _auth_header(client)

    # 2. Chat-only AI Mock Interview
    start = client.post(
        "/api/prep/mock-interview/start",
        headers=headers,
        json={"role_title": "Backend Developer", "category": "Technical", "difficulty": "intermediate"},
    )
    assert start.status_code == 200
    sid = start.json()["id"]

    ans = client.post(
        f"/api/prep/mock-interview/{sid}/answer",
        headers=headers,
        json={"answer": "SQL B-tree indexes speed up SELECT lookups significantly, though INSERT and UPDATE operations incur index maintenance overhead."},
    )
    assert ans.status_code == 200
    assert ans.json()["overall_score"] > 0

    # 5. AI Resume Builder + PDF Export
    built = client.post(
        "/api/prep/resume-builder",
        headers=headers,
        json={"title": "Campus Placement CV", "template_name": "modern_navy", "target_career_slug": "full-stack-developer"},
    )
    assert built.status_code == 200
    bid = built.json()["id"]
    pdf_res = client.get(f"/api/prep/resume-builder/{bid}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content.startswith(b"%PDF")

    # 14. Job Description Decoder
    jd = client.post(
        "/api/prep/decode-jd",
        headers=headers,
        data={"jd_text": "Full Stack Developer (0-2 years). B.Tech CSE/IT. Must build React.js and FastAPI APIs with PostgreSQL, Python, Docker, and Git."},
    )
    assert jd.status_code == 200
    assert "Python" in jd.json()["required_skills"] or "Python" in jd.json()["tools_and_technologies"]

    # 15. Job Match Analyzer
    jobs = client.get("/api/jobs", headers=headers).json()
    jm = client.get(f"/api/prep/job-match/{jobs[0]['id']}", headers=headers)
    assert jm.status_code == 200
    assert 0 <= jm.json()["job_match_score"] <= 100

    # 16. AI Project Evaluator
    pe = client.post(
        "/api/prep/evaluate-project",
        headers=headers,
        json={
            "project_title": "Smart Energy Grid Monitor",
            "description": "Problem: reduce campus peak load waste. Objective: monitor real-time power factor using FastAPI, PostgreSQL, MQTT, and automated tests.",
            "documentation_text": "Includes ER schema, API endpoints, and benchmark latency results.",
        },
    )
    assert pe.status_code == 200
    assert pe.json()["overall_score"] >= 60

    # 17. Learning Difficulty Detector
    ld = client.get("/api/prep/learning-difficulty", headers=headers)
    assert ld.status_code == 200
    assert "difficult_topics" in ld.json()


def test_coding_arena_sandbox_hackathons_teams_leaderboard(client):
    headers = _auth_header(client)

    challenges = client.get("/api/arena/coding/challenges").json()
    assert len(challenges) >= 7

    py_ch = next(c for c in challenges if c["language"] == "python")
    # Valid sandbox run
    py_pass = client.post(
        f"/api/arena/coding/challenges/{py_ch['id']}/submit",
        headers=headers,
        json={"code": py_ch["starter_code"]},
    )
    assert py_pass.status_code == 200
    assert py_pass.json()["status"] == "passed"

    # Sandbox security test: forbidden import os must be blocked
    py_block = client.post(
        f"/api/arena/coding/challenges/{py_ch['id']}/submit",
        headers=headers,
        json={"code": "import os\ndef solve(nums, target):\n    return []"},
    )
    assert py_block.status_code == 200
    assert py_block.json()["status"] == "error"
    assert "not permitted" in py_block.json()["execution_output"]

    # SQL sandbox run
    sql_ch = next(c for c in challenges if c["language"] == "sql")
    sql_pass = client.post(
        f"/api/arena/coding/challenges/{sql_ch['id']}/submit",
        headers=headers,
        json={"code": sql_ch["starter_code"]},
    )
    assert sql_pass.status_code == 200
    assert sql_pass.json()["status"] == "passed"

    # 8. Hackathons
    hacks = client.get("/api/arena/hackathons").json()
    assert len(hacks) >= 5
    bm = client.post(f"/api/arena/hackathons/{hacks[0]['id']}/bookmark", headers=headers)
    assert bm.status_code == 200
    assert bm.json()["bookmarked"] is True

    # 9. Team Collaboration Workspace
    teams = client.get("/api/community/teams").json()
    tid = teams[0]["id"]
    ws = client.get(f"/api/arena/teams/{tid}/workspace")
    assert ws.status_code == 200
    task = client.post(
        f"/api/arena/teams/{tid}/tasks",
        headers=headers,
        json={"title": "Write API docs", "assignee_name": "Aarav", "priority": "high"},
    )
    assert task.status_code == 200
    upd_task = client.patch(
        f"/api/arena/teams/tasks/{task.json()['id']}",
        headers=headers,
        json={"status": "done"},
    )
    assert upd_task.status_code == 200
    assert upd_task.json()["status"] == "done"

    # 10. Student Leaderboard
    lb = client.get("/api/arena/leaderboard?period=all")
    assert lb.status_code == 200
    assert len(lb.json()["entries"]) >= 1
    assert "scoring_formula" in lb.json()


def test_planner_bookings_passport_and_faculty_sharing(client):
    headers = _auth_header(client)

    # 19. Smart Daily Planner + Missed Task Rescheduling
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    t_res = client.post(
        "/api/student-services/planner/tasks",
        headers=headers,
        json={"title": "Overdue Graph Lab", "scheduled_date": yesterday, "priority": "medium"},
    )
    assert t_res.status_code == 200

    resched = client.post("/api/student-services/planner/reschedule-missed", headers=headers)
    assert resched.status_code == 200
    assert resched.json()["rescheduled_count"] >= 1

    # 20. Mentor Booking
    mentors = client.get("/api/mentors").json()
    bk = client.post(
        "/api/student-services/mentor-bookings",
        headers=headers,
        json={
            "mentor_id": mentors[0]["id"],
            "session_date": "2027-01-15",
            "time_slot": "5:00 PM IST",
            "topic": "System design mock review",
        },
    )
    assert bk.status_code == 200
    bid = bk.json()["id"]
    fb = client.patch(
        f"/api/student-services/mentor-bookings/{bid}/feedback",
        headers=headers,
        json={"rating": 5, "student_feedback": "Super clear roadmap advice!"},
    )
    assert fb.status_code == 200
    assert fb.json()["status"] == "completed"

    # 21. Digital Achievement Passport + Privacy toggle
    pp = client.get("/api/student-services/passport", headers=headers).json()
    slug = pp["public_slug"]
    pub_ok = client.get(f"/api/student-services/passport/public/{slug}")
    assert pub_ok.status_code == 200

    client.put(
        "/api/student-services/passport",
        headers=headers,
        json={"is_public": False, "headline": "Private Mode", "show_academics": False},
    )
    pub_hidden = client.get(f"/api/student-services/passport/public/{slug}")
    assert pub_hidden.status_code == 404

    # 23. Parent / Faculty Progress View + Revoke
    share = client.post(
        "/api/student-services/progress-shares",
        headers=headers,
        json={"viewer_label": "Prof. Sharma", "viewer_role": "faculty", "permissions": ["learning_progress", "projects"]},
    )
    assert share.status_code == 200
    token = share.json()["share_token"]
    sid = share.json()["id"]

    view = client.get(f"/api/student-services/progress-shares/view/{token}")
    assert view.status_code == 200
    assert "projects" in view.json()
    assert "roadmap" not in view.json()  # scoped permission check

    rev = client.delete(f"/api/student-services/progress-shares/{sid}", headers=headers)
    assert rev.status_code == 200
    view_revoked = client.get(f"/api/student-services/progress-shares/view/{token}")
    assert view_revoked.status_code == 403
