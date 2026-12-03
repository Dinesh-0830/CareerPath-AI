"""Phase 3 Tests: Hybrid AI Recommendation Engine, Precision/Recall Evaluation, and Skill Gap Analyzer."""


def _auth_header(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "student@careerpath.demo", "password": "Student@123"},
    )
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_hybrid_recommendations_and_evaluation(client):
    headers = _auth_header(client)

    res = client.get("/api/recommendations?top_k=5&language=en", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["cluster"] is not None
    assert data["cluster"]["archetype"]
    assert len(data["recommendations"]) == 5
    top = data["recommendations"][0]
    assert 0 <= top["match_score"] <= 100
    assert top["rag_explanation"]
    assert "disclaimer" in data

    # Telugu explanation check
    te_res = client.post("/api/recommendations/generate?top_k=5&language=te", headers=headers)
    assert te_res.status_code == 200
    assert len(te_res.json()["recommendations"]) == 5

    # Offline evaluation metrics
    eval_res = client.get("/api/recommendations/evaluation-metrics?k=5")
    assert eval_res.status_code == 200
    eval_data = eval_res.json()
    assert eval_data["mean_precision_at_k"] > 0.5
    assert eval_data["mean_recall_at_k"] > 0.5


def test_skill_gap_analyzer(client):
    headers = _auth_header(client)
    res = client.get("/api/skills/gap-analysis?career_slug=full-stack-developer", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["career"]["slug"] == "full-stack-developer"
    assert 0 <= data["readiness_pct"] <= 100
    assert 0 <= data["skill_gap_pct"] <= 100
    assert len(data["radar_data"]) >= 4
