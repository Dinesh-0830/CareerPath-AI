"""Phase 2 Tests: Student profile CRUD, branch comparison, career explorer, and assessment flow."""


def _auth_header(client, email: str = "student@careerpath.demo", password: str = "Student@123"):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_career_explorer_and_change_simulator(client):
    res = client.get("/api/careers?branch=CSE")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 6
    titles = {item["title"] for item in data["items"]}
    assert "Full Stack Developer" in titles

    ece_res = client.get("/api/careers?branch=ECE")
    assert ece_res.status_code == 200
    ece_titles = {item["title"] for item in ece_res.json()["items"]}
    assert "VLSI Engineer" in ece_titles

    sim = client.get("/api/careers/simulate-change?from_slug=software-developer&to_slug=machine-learning-engineer")
    assert sim.status_code == 200
    sim_data = sim.json()
    assert sim_data["from_career"] == "Software Developer"
    assert sim_data["to_career"] == "Machine Learning Engineer"
    assert sim_data["estimated_transition_weeks"] >= 4


def test_student_profile_and_assessment(client):
    headers = _auth_header(client)

    prof = client.get("/api/students/profile", headers=headers)
    assert prof.status_code == 200
    prof_data = prof.json()
    assert prof_data["branch"]["code"] == "CSE"

    skills_res = client.get("/api/skills")
    assert skills_res.status_code == 200
    skills = skills_res.json()
    assert len(skills) >= 20

    upd = client.put(
        "/api/students/profile",
        headers=headers,
        json={
            "college_name": "NIT Warangal",
            "cgpa_or_percentage": 8.75,
            "weekly_learning_hours": 16,
            "skills": [
                {"skill_id": skills[0]["id"], "proficiency_level": "advanced"},
                {"skill_id": skills[1]["id"], "proficiency_level": "intermediate"},
                {"skill_id": skills[2]["id"], "proficiency_level": "beginner"},
            ],
            "interests": ["Artificial Intelligence", "Cloud Systems"],
        },
    )
    assert upd.status_code == 200
    assert upd.json()["college_name"] == "NIT Warangal"

    cmp_res = client.get("/api/students/compare-branches?codes=CSE,ECE,MECH")
    assert cmp_res.status_code == 200
    assert len(cmp_res.json()["branches"]) == 3

    # Assessment flow
    qs_res = client.get("/api/assessments/questions")
    assert qs_res.status_code == 200
    qs = qs_res.json()
    assert len(qs) >= 10

    submit_res = client.post(
        "/api/assessments/submit",
        headers=headers,
        json={"answers": [{"question_id": q["id"], "selected_option_index": 0} for q in qs]},
    )
    assert submit_res.status_code == 200
    sub_data = submit_res.json()
    assert sub_data["overall_score"] > 0
    assert len(sub_data["suggested_careers"]) > 0

    hist_res = client.get("/api/assessments/history", headers=headers)
    assert hist_res.status_code == 200
    assert len(hist_res.json()) >= 1
