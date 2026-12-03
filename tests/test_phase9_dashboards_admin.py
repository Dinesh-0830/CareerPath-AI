"""Phase 9 Tests: Student Progress Dashboard, Roadmap PDF Generator, Notifications, and Admin RBAC Console."""


def _auth_header(client, email="student@careerpath.demo", pw="Student@123"):
    res = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_student_dashboard_pdf_and_notifications(client):
    headers = _auth_header(client)
    dash = client.get("/api/progress/dashboard", headers=headers)
    assert dash.status_code == 200
    d = dash.json()
    assert 0 <= d["readiness_score"] <= 100
    assert len(d["recommended_careers"]) >= 5

    pdf_res = client.get("/api/progress/roadmap-pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content.startswith(b"%PDF")

    notifs = client.get("/api/notifications", headers=headers)
    assert notifs.status_code == 200
    assert len(notifs.json()) >= 1


def test_admin_rbac_analytics_and_content_management(client):
    student_headers = _auth_header(client, "student@careerpath.demo", "Student@123")
    denied = client.get("/api/admin/analytics", headers=student_headers)
    assert denied.status_code == 403

    admin_headers = _auth_header(client, "admin@careerpath.demo", "Admin@123")
    analytics = client.get("/api/admin/analytics", headers=admin_headers)
    assert analytics.status_code == 200
    assert analytics.json()["totals"]["branches"] >= 10
    assert analytics.json()["totals"]["projects"] >= 40

    # Admin creates a new branch & career
    br = client.post(
        "/api/admin/branches",
        headers=admin_headers,
        json={
            "code": "AERO",
            "name": "Aerospace Engineering",
            "short_name": "Aerospace",
            "description": "Aerodynamics, propulsion, and avionics systems.",
            "core_focus": "Aerodynamics, CFD & Flight Systems",
        },
    )
    assert br.status_code == 201

    logs = client.get("/api/admin/audit-logs", headers=admin_headers)
    assert logs.status_code == 200
    assert any(l["action"] == "admin_created_branch" for l in logs.json())
