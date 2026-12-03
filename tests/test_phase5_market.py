"""Phase 5 Tests: Companies, Salary Intelligence, Jobs, and Application Tracking."""


def _auth_header(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "student@careerpath.demo", "password": "Student@123"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_companies_and_salaries(client):
    comp_res = client.get("/api/companies?branch=ECE")
    assert comp_res.status_code == 200
    companies = comp_res.json()
    assert len(companies) >= 3

    sal_res = client.get("/api/salaries?region_scope=domestic")
    assert sal_res.status_code == 200
    assert len(sal_res.json()) >= 10

    intl_res = client.get("/api/salaries?region_scope=international")
    assert intl_res.status_code == 200
    assert len(intl_res.json()) >= 2


def test_jobs_and_application_tracking(client):
    headers = _auth_header(client)
    jobs_res = client.get("/api/jobs?branch=CSE", headers=headers)
    assert jobs_res.status_code == 200
    jobs = jobs_res.json()
    assert len(jobs) >= 2
    assert jobs[0]["fit_score"] is not None

    job_id = jobs[0]["id"]
    app_res = client.post(
        "/api/jobs/applications",
        headers=headers,
        json={"job_id": job_id, "status": "applied", "notes": "Submitted via portal"},
    )
    assert app_res.status_code == 200
    assert app_res.json()["status"] == "applied"
