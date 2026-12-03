"""Phase 10 Security & Privacy Tests: Auth guards, Security headers, SQLi resilience, Account deletion."""


def test_security_headers_and_unauthenticated_guards(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"

    for protected_url in [
        "/api/students/profile",
        "/api/recommendations",
        "/api/resumes",
        "/api/progress/dashboard",
        "/api/admin/analytics",
    ]:
        unauth = client.get(protected_url)
        assert unauth.status_code == 401


def test_sqli_parameterized_search_and_account_deletion(client):
    # SQLi string in search must never cause 500 or bypass query
    sqli = client.get("/api/careers?search=' OR 1=1 --")
    assert sqli.status_code == 200

    # Register throwaway user and verify full account deletion
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Delete Me",
            "email": "deleteme@college.edu",
            "password": "Password@999",
            "branch_code": "IT",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]

    del_res = client.delete("/api/auth/account", headers={"Authorization": f"Bearer {token}"})
    assert del_res.status_code == 200

    login_after = client.post(
        "/api/auth/login",
        json={"email": "deleteme@college.edu", "password": "Password@999"},
    )
    assert login_after.status_code == 401
