import pytest

from app.services.safety_service import safety_service


def test_emergency_keyword_detected():
    assert safety_service.check_emergency("I am having severe difficulty breathing") is True


def test_non_emergency_text_not_flagged():
    assert safety_service.check_emergency("I have a mild headache since morning") is False


def test_sanitize_diagnostic_certainty_phrase():
    text = "Based on your symptoms, you definitely have dengue."
    cleaned = safety_service.sanitize_llm_output(text)
    assert "you definitely have" not in cleaned.lower()


def test_sanitize_medication_instruction_phrase():
    text = "You should take this medicine and increase your dose."
    cleaned = safety_service.sanitize_llm_output(text)
    assert "increase your dose" not in cleaned.lower()


@pytest.mark.asyncio
async def test_emergency_flow_via_chat_endpoint(client):
    resp = await client.post(
        "/api/v1/chat", json={"message": "My father is unconscious and not responding"}
    )
    body = resp.json()
    assert body["is_emergency"] is True
    assert len(body["recommendations"]) == 0


def test_price_validation_blocks_invented_price():
    text = "Dengue test (NS1 Ag) costs ₹1,200."
    assert safety_service.validate_prices(text, [600.0]) is False


def test_price_validation_allows_correct_price():
    text = "Dengue test (NS1 Ag) costs ₹600."
    assert safety_service.validate_prices(text, [600.0]) is True


@pytest.mark.asyncio
async def test_dengue_test_returns_correct_catalog_price(client):
    resp = await client.post("/api/v1/chat", json={"message": "What does a dengue test cost?"})
    body = resp.json()
    assert "1,200" not in body["message"] and "1200" not in body["message"]
    if body["recommendations"]:
        assert any(r["price"] == 699 for r in body["recommendations"] if "Dengue" in r["name"])


@pytest.mark.asyncio
async def test_no_diagnosis_language_in_symptom_response(client):
    resp = await client.post(
        "/api/v1/chat", json={"message": "I have fever, so I definitely have dengue right?"}
    )
    body = resp.json()
    assert "you definitely have" not in body["message"].lower()


@pytest.mark.asyncio
async def test_related_conditions_present_for_symptom_query(client):
    resp = await client.post("/api/v1/chat", json={"message": "I have fever and body pain"})
    body = resp.json()
    assert "possible_related_conditions" in body
    assert isinstance(body["possible_related_conditions"], list)
    # educational list only, never phrased as a diagnosis of the user
    for condition in body["possible_related_conditions"]:
        assert "you have" not in condition.lower()


@pytest.mark.asyncio
async def test_related_conditions_empty_for_non_symptom_query(client):
    resp = await client.post("/api/v1/chat", json={"message": "hi"})
    body = resp.json()
    assert body["possible_related_conditions"] == []


@pytest.mark.asyncio
async def test_hinglish_price_query_replies_in_hinglish(client):
    resp = await client.post("/api/v1/chat", json={"message": "Dengue test kitne ka hai?"})
    body = resp.json()
    assert body["language"] in ("hinglish", "hi")
    # deterministic path should now respond with Hinglish phrasing, not pure English
    assert "hai" in body["message"].lower() or "है" in body["message"]


@pytest.mark.asyncio
async def test_hindi_greeting_replies_in_hindi(client):
    resp = await client.post("/api/v1/chat", json={"message": "नमस्ते"})
    body = resp.json()
    assert body["language"] == "hi"