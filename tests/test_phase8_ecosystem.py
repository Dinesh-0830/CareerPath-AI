"""Phase 8 Tests: Higher Studies, Govt Jobs, Scholarships, Mentors, Forum, Teams, Bookmarks, Placements."""


def _auth_header(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "student@careerpath.demo", "password": "Student@123"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_higher_studies_govt_and_scholarships(client):
    hs = client.get("/api/higher-studies?category=higher_studies")
    assert hs.status_code == 200
    assert len(hs.json()) >= 3

    govt = client.get("/api/higher-studies?category=government_jobs")
    assert govt.status_code == 200
    assert len(govt.json()) >= 4

    sch = client.get("/api/scholarships")
    assert sch.status_code == 200
    assert len(sch.json()) >= 3

    certs = client.get("/api/scholarships/certifications")
    assert certs.status_code == 200
    assert len(certs.json()) >= 10


def test_mentors_forum_teams_and_bookmarks(client):
    headers = _auth_header(client)
    mentors = client.get("/api/mentors").json()
    assert len(mentors) >= 3

    post_res = client.post(
        "/api/community/posts",
        headers=headers,
        json={"title": "GATE vs Product Placement", "content": "How should 3rd-year CSE students balance GATE CS and DSA?"},
    )
    assert post_res.status_code == 201
    pid = post_res.json()["id"]

    up = client.post(f"/api/community/posts/{pid}/upvote", headers=headers)
    assert up.status_code == 200
    assert up.json()["upvotes"] == 2

    team_res = client.post(
        "/api/community/teams",
        headers=headers,
        json={"name": "EV Diagnostics Team", "project_topic": "BMS Analytics", "description": "Looking for EEE/CSE partners."},
    )
    assert team_res.status_code == 201

    bm = client.post(
        "/api/community/bookmarks",
        headers=headers,
        json={"entity_type": "career", "entity_id": "test-id-1", "title": "Full Stack Developer"},
    )
    assert bm.status_code == 200
    assert len(client.get("/api/community/bookmarks", headers=headers).json()) >= 1

    assert len(client.get("/api/community/placements").json()) >= 6
    assert len(client.get("/api/community/news").json()) >= 3
