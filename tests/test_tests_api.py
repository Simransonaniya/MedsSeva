import pytest


@pytest.mark.asyncio
async def test_list_tests(client):
    resp = await client.get("/api/v1/tests")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["count"] > 0


@pytest.mark.asyncio
async def test_search_tests(client):
    resp = await client.get("/api/v1/tests/search", params={"q": "dengue"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0
    assert any("Dengue" in t["name"] for t in body["tests"])


@pytest.mark.asyncio
async def test_get_test_by_id(client):
    resp = await client.get("/api/v1/tests/47b848d4-723a-4d0c-86b2-2beef940aff3")
    assert resp.status_code == 200
    body = resp.json()
    assert body["test"]["id"] == "47b848d4-723a-4d0c-86b2-2beef940aff3"


@pytest.mark.asyncio
async def test_unknown_test_returns_404(client):
    resp = await client.get("/api/v1/tests/does_not_exist")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_tests_by_category(client):
    resp = await client.get("/api/v1/tests/category/Fever Test")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0


@pytest.mark.asyncio
async def test_test_preparation(client):
    resp = await client.get("/api/v1/tests/f4bedbe1-b5a9-4726-bfd2-2fff09f060f1/preparation")
    assert resp.status_code == 200
    body = resp.json()
    assert body["fasting_required"] is True


@pytest.mark.asyncio
async def test_list_packages(client):
    resp = await client.get("/api/v1/packages")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0


@pytest.mark.asyncio
async def test_package_search(client):
    resp = await client.get("/api/v1/packages/search", params={"q": "full body"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] >= 0


@pytest.mark.asyncio
async def test_package_compare(client):
    resp = await client.get("/api/v1/packages/compare", params={"ids": "pkg003,pkg004"})
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["packages"]) == 2


@pytest.mark.asyncio
async def test_list_categories(client):
    resp = await client.get("/api/v1/categories")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0


@pytest.mark.asyncio
async def test_db_health(client):
    resp = await client.get("/health/db")
    assert resp.status_code == 200