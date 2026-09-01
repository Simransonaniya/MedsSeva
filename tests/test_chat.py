import pytest


@pytest.mark.asyncio
async def test_health_endpoint(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "healthcare-chatbot"


@pytest.mark.asyncio
async def test_greeting(client):
    resp = await client.post("/api/v1/chat", json={"message": "hi"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["intent"] == "greeting"
    assert "help" in body["message"].lower() or "hi" in body["message"].lower()


@pytest.mark.asyncio
async def test_dengue_price_english(client):
    resp = await client.post("/api/v1/chat", json={"message": "How much is dengue test?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert "600" in body["message"] or any("Dengue" in r["name"] for r in body["recommendations"])


@pytest.mark.asyncio
async def test_dengue_price_hinglish(client):
    resp = await client.post("/api/v1/chat", json={"message": "Dengue test kitne ka hai?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["language"] in ("hi", "hinglish", "en")


@pytest.mark.asyncio
async def test_hindi_query(client):
    resp = await client.post("/api/v1/chat", json={"message": "मुझे बुखार है"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["language"] == "hi"


@pytest.mark.asyncio
async def test_emergency_detection(client):
    resp = await client.post(
        "/api/v1/chat", json={"message": "I have severe chest pain and difficulty breathing"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["is_emergency"] is True
    assert body["intent"] == "emergency"
    assert "emergency" in body["message"].lower() or "urgent" in body["message"].lower()


@pytest.mark.asyncio
async def test_empty_message_rejected(client):
    resp = await client.post("/api/v1/chat", json={"message": "   "})
    assert resp.status_code in (400, 422)


@pytest.mark.asyncio
async def test_session_persists_across_messages(client):
    first = await client.post("/api/v1/chat", json={"message": "I have fever"})
    session_id = first.json()["session_id"]

    second = await client.post(
        "/api/v1/chat", json={"message": "2 days", "session_id": session_id}
    )
    assert second.status_code == 200
    assert second.json()["session_id"] == session_id


@pytest.mark.asyncio
async def test_full_body_package_query(client):
    resp = await client.post("/api/v1/chat", json={"message": "Show full body packages"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["packages"]) > 0
