"""
Integration tests for the /api/v1/packages endpoints.
"""

import pytest


@pytest.mark.asyncio
async def test_list_packages_empty(client):
    response = await client.get("/api/v1/packages/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_register_and_list_package(client):
    payload = {"name": "requests", "ecosystem": "pypi"}
    create_resp = await client.post("/api/v1/packages/", json=payload)
    assert create_resp.status_code == 201
    body = create_resp.json()
    assert body["name"] == "requests"
    assert body["ecosystem"] == "pypi"
    assert "id" in body

    list_resp = await client.get("/api/v1/packages/")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_register_duplicate_package_returns_409(client):
    payload = {"name": "flask", "ecosystem": "pypi"}
    await client.post("/api/v1/packages/", json=payload)
    resp = await client.post("/api/v1/packages/", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_package_not_found(client):
    resp = await client.get("/api/v1/packages/9999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_package(client):
    payload = {"name": "numpy", "ecosystem": "pypi"}
    create_resp = await client.post("/api/v1/packages/", json=payload)
    pkg_id = create_resp.json()["id"]

    del_resp = await client.delete(f"/api/v1/packages/{pkg_id}")
    assert del_resp.status_code == 204

    get_resp = await client.get(f"/api/v1/packages/{pkg_id}")
    assert get_resp.status_code == 404
