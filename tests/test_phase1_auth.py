"""Phase 1 Tests: Health check, Branches, Registration, Login, Password Reset, and RBAC."""

def test_health_and_branches(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"

    branches_res = client.get("/api/branches")
    assert branches_res.status_code == 200
    branches = branches_res.json()
    assert len(branches) >= 10
    codes = {b["code"] for b in branches}
    assert {"CSE", "CSE_DS", "CSE_AIML", "ECE", "EEE", "MECH", "CIVIL"}.issubset(codes)


def test_register_login_verify_and_password_reset(client):
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Phase1 Tester",
            "email": "phase1@college.edu",
            "password": "Password@123",
            "branch_code": "ECE",
            "current_year": 2,
            "graduation_year": 2028,
        },
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["access_token"]
    assert reg_data["user"]["email"] == "phase1@college.edu"
    verify_token = reg_data["email_verification_demo_token"]
    assert verify_token

    # Verify email
    v_res = client.post("/api/auth/verify-email", json={"token": verify_token})
    assert v_res.status_code == 200

    # Check /me
    me_res = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {reg_data['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["is_email_verified"] is True

    # Forgot + Reset password
    fp_res = client.post("/api/auth/forgot-password", json={"email": "phase1@college.edu"})
    assert fp_res.status_code == 200
    reset_token = fp_res.json()["demo_reset_token"]
    rp_res = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token, "new_password": "NewPassword@456"},
    )
    assert rp_res.status_code == 200

    # Login with new password
    login_res = client.post(
        "/api/auth/login",
        json={"email": "phase1@college.edu", "password": "NewPassword@456"},
    )
    assert login_res.status_code == 200


def test_demo_accounts_login(client):
    for email, pw, expected_role in [
        ("student@careerpath.demo", "Student@123", "student"),
        ("admin@careerpath.demo", "Admin@123", "admin"),
        ("mentor@careerpath.demo", "Mentor@123", "mentor"),
    ]:
        res = client.post("/api/auth/login", json={"email": email, "password": pw})
        assert res.status_code == 200
        assert res.json()["user"]["role"] == expected_role
