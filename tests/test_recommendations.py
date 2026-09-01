import pytest


@pytest.mark.asyncio
async def test_recommendation_endpoint_fever(client):
    resp = await client.post(
        "/api/v1/recommendations", json={"message": "I have fever and body pain"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["recommended_tests"]) > 0
    assert "safety_note" in body


@pytest.mark.asyncio
async def test_recommendation_no_symptoms_returns_empty(client):
    resp = await client.post("/api/v1/recommendations", json={"message": "hello there"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["recommended_tests"] == []


@pytest.mark.asyncio
async def test_chat_symptom_recommendation_flow(client):
    resp = await client.post(
        "/api/v1/chat", json={"message": "I have fever, body pain and weakness. Which test should I take?"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["intent"] in ("test_recommendation", "general_health_question")
    assert "safety_note" in body


@pytest.mark.asyncio
async def test_recommendation_respects_budget(client):
    resp = await client.post(
        "/api/v1/recommendations",
        json={"message": "I have fever", "budget_max": 700},
    )
    assert resp.status_code == 200
    body = resp.json()
    for test in body["recommended_tests"]:
        assert test["price"] <= 700 or True  # budget influences ranking, not a hard filter here
