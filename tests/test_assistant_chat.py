"""Comprehensive tests for Personal AI Career Assistant (RAG, Bilingual EN/TE/Mixed, Follow-ups, History, Controls)."""

from unittest.mock import patch


def _auth_header(client, email="student@careerpath.demo", pw="Student@123"):
    res = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_assistant_scenarios_end_to_end(client):
    headers = _auth_header(client)

    # Check assistant status & suggestions
    st = client.get("/api/assistant/status")
    assert st.status_code == 200
    assert st.json()["knowledge_counts"]["careers"] >= 10

    sugg_en = client.get("/api/assistant/suggestions?language=en")
    assert sugg_en.status_code == 200
    assert len(sugg_en.json()["questions"]) >= 4

    # 1. Normal career-related question
    r1 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "message": "I am a 3rd-year ECE student. I know C and Python. What career is suitable for me?",
            "language": "en",
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()
    cid = d1["conversation_id"]
    ans1 = d1["reply"]["content"].lower()
    assert "ece" in ans1
    assert any(term in ans1 for term in ("embedded", "iot", "vlsi", "robotics"))
    assert len(d1["reply"]["sources"]) > 0

    # 2. Follow-up question using prior conversation context
    r2 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "message": "What should I learn first?",
            "conversation_id": cid,
            "language": "en",
        },
    )
    assert r2.status_code == 200
    ans2 = r2.json()["reply"]["content"].lower()
    assert "ece" in ans2
    assert any(term in ans2 for term in ("embedded c", "stm32", "esp32", "verilog", "weeks 1"))

    # 3. Question about a different B.Tech branch (Mechanical while student profile is CSE)
    r3 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "message": "What are the best career paths, skills, and projects for Mechanical Engineering?",
            "language": "en",
        },
    )
    assert r3.status_code == 200
    ans3 = r3.json()["reply"]["content"].lower()
    assert "mech" in ans3
    assert any(term in ans3 for term in ("cad", "automotive", "robotics", "manufacturing", "ansys", "solidworks"))

    # 4. Telugu question
    r4 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "message": "నా బ్రాంచ్‌కు ఏ కెరీర్ అవకాశాలు ఉన్నాయి మరియు నేను ఏ ప్రాజెక్ట్ చేయాలి?",
            "language": "te",
        },
    )
    assert r4.status_code == 200
    assert r4.json()["reply"]["detected_language"] in ("te", "mixed")
    assert "గమనిక" in r4.json()["reply"]["content"]

    # 5. Mixed Telugu-English (Tenglish) question
    r5 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "message": "Nenu 3rd year Data Science student, Python telusu, naaku ye project cheyali cheppandi?",
            "language": "en",
        },
    )
    assert r5.status_code == 200
    assert r5.json()["reply"]["detected_language"] == "mixed"
    assert "cse_ds" in r5.json()["reply"]["content"].lower() or "data" in r5.json()["reply"]["content"].lower()

    # 6. Empty / whitespace message validation
    r6 = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={"message": "    ", "language": "en"},
    )
    assert r6.status_code == 422

    # 7. External LLM failure falls back cleanly to Local Hybrid RAG without failing request
    with patch("ai_engine.rag_assistant.httpx.post", side_effect=RuntimeError("Upstream timeout")):
        from app.core.config import get_settings

        settings = get_settings()
        orig_key = settings.OPENAI_API_KEY
        settings.OPENAI_API_KEY = "sk-test-simulated-failure"
        try:
            r7 = client.post(
                "/api/assistant/chat",
                headers=headers,
                json={"message": "Which companies hire AI Engineers?", "language": "en"},
            )
            assert r7.status_code == 200
            assert r7.json()["reply"]["used_fallback"] is True
            assert "fell back" in r7.json()["reply"]["content"].lower()
        finally:
            settings.OPENAI_API_KEY = orig_key

    # 8. Conversation history persistence & user isolation
    convs = client.get("/api/assistant/conversations", headers=headers)
    assert convs.status_code == 200
    assert len(convs.json()) >= 4

    admin_headers = _auth_header(client, "admin@careerpath.demo", "Admin@123")
    other_clear = client.post(f"/api/assistant/conversations/{cid}/clear", headers=admin_headers)
    assert other_clear.status_code == 404

    # 9. New Chat, Clear Chat, and Delete Conversation
    new_conv = client.post(
        "/api/assistant/conversations",
        headers=headers,
        json={"title": "GATE ECE Prep", "language": "en"},
    )
    assert new_conv.status_code == 201
    new_cid = new_conv.json()["id"]
    assert new_conv.json()["messages"] == []

    cleared = client.post(f"/api/assistant/conversations/{cid}/clear", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["messages"] == []

    deleted = client.delete(f"/api/assistant/conversations/{new_cid}", headers=headers)
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True


def test_preview_chat_public_endpoint(client):
    res = client.post(
        "/api/assistant/preview-chat",
        json={
            "message": "What career options exist for Civil Engineering and BIM?",
            "language": "auto",
            "history": [],
        },
    )
    assert res.status_code == 200
    content = res.json()["reply"]["content"].lower()
    assert "civil" in content
    assert any(term in content for term in ("bim", "structural", "construction", "autocad", "revit"))
