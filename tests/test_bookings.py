import pytest


@pytest.mark.asyncio
async def test_create_booking_single_test(client):
    resp = await client.post(
        "/api/v1/bookings",
        json={
            "items": [{"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test"}],
            "patient_name": "Simran Sonaniya",
            "patient_age": 28,
            "patient_gender": "female",
            "relation": "self",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    booking = body["booking"]
    assert booking["status"] == "pending_confirmation"
    assert booking["total_amount"] == 699  # Dengue Duo NS1+IgG+IgM, must match catalog price
    assert booking["items"][0]["name"] == "Dengue Duo NS1+IgG+IgM"
    return booking["booking_id"]


@pytest.mark.asyncio
async def test_booking_price_ignores_client_supplied_price(client):
    """The client should not be able to influence price even if it tried to send one —
    our request schema doesn't accept a price field on booking items at all."""
    resp = await client.post(
        "/api/v1/bookings",
        json={
            "items": [{"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test", "price": 1}],
            "patient_name": "Test Patient",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["booking"]["total_amount"] == 699  # ignored the injected price=1


@pytest.mark.asyncio
async def test_booking_multiple_items_totals_correctly(client):
    resp = await client.post(
        "/api/v1/bookings",
        json={
            "items": [
                {"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test"},   # 699
                {"item_id": "2560d944-53cc-46ee-aaa8-4c25c239b3af", "item_type": "test"},   # 299
            ],
            "patient_name": "Combo Patient",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["booking"]["total_amount"] == 998


@pytest.mark.asyncio
async def test_booking_unknown_test_rejected(client):
    resp = await client.post(
        "/api/v1/bookings",
        json={"items": [{"item_id": "does_not_exist", "item_type": "test"}], "patient_name": "Someone"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_booking_home_collection_requires_address(client):
    resp = await client.post(
        "/api/v1/bookings",
        json={
            "items": [{"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test"}],
            "patient_name": "Someone",
            "home_collection": True,
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_booking_lifecycle_and_cancel(client):
    create_resp = await client.post(
        "/api/v1/bookings",
        json={"items": [{"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test"}], "patient_name": "Lifecycle Patient"},
    )
    booking_id = create_resp.json()["booking"]["booking_id"]

    get_resp = await client.get(f"/api/v1/bookings/{booking_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["status"] == "pending_confirmation"

    status_resp = await client.patch(f"/api/v1/bookings/{booking_id}/status", json={"status": "confirmed"})
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "confirmed"

    cancel_resp = await client.patch(f"/api/v1/bookings/{booking_id}/cancel")
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled"

    # cancelling again should fail
    second_cancel = await client.patch(f"/api/v1/bookings/{booking_id}/cancel")
    assert second_cancel.status_code == 409


@pytest.mark.asyncio
async def test_list_bookings_requires_user_or_session(client):
    resp = await client.get("/api/v1/bookings")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_bookings_by_user(client):
    await client.post(
        "/api/v1/bookings",
        json={
            "items": [{"item_id": "47b848d4-723a-4d0c-86b2-2beef940aff3", "item_type": "test"}],
            "patient_name": "List Test Patient",
            "user_id": "user_list_test_123",
        },
    )
    resp = await client.get("/api/v1/bookings", params={"user_id": "user_list_test_123"})
    assert resp.status_code == 200
    assert resp.json()["count"] >= 1