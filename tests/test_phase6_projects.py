"""Phase 6 Tests: Project Explorer (5+ per major branch), SVG illustration, recommendations, progress, PPT outline."""


def _auth_header(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "student@careerpath.demo", "password": "Student@123"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_projects_catalog_per_branch_and_illustration(client):
    all_res = client.get("/api/projects")
    assert all_res.status_code == 200
    projects = all_res.json()
    assert len(projects) >= 40

    for branch in ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL"]:
        b_res = client.get(f"/api/projects?branch={branch}")
        assert b_res.status_code == 200
        assert len(b_res.json()) >= 5, f"Expected >=5 projects for {branch}"

    svg_res = client.get(projects[0]["thumbnail_url"])
    assert svg_res.status_code == 200
    assert "image/svg+xml" in svg_res.headers["content-type"]


def test_project_ai_recommendations_tracking_and_outline(client):
    headers = _auth_header(client)
    rec = client.get("/api/projects/recommended", headers=headers)
    assert rec.status_code == 200
    recs = rec.json()
    assert len(recs) >= 3

    pid = recs[0]["id"]
    prog = client.post(
        f"/api/projects/{pid}/progress",
        headers=headers,
        json={"status": "completed", "progress_percent": 100, "github_repo_url": "https://github.com/example/repo"},
    )
    assert prog.status_code == 200
    assert prog.json()["status"] == "completed"

    ppt = client.post(f"/api/projects/{pid}/presentation-outline", headers=headers)
    assert ppt.status_code == 200
    assert len(ppt.json()["slides"]) == 7
