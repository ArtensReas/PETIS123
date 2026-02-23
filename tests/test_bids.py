import pytest
from sqlalchemy import text

from app.db.session import engine


@pytest.mark.asyncio
async def test_bids_create_list_get(client):
    # create municipality org (required FK)
    async with engine.begin() as conn:
        res = await conn.execute(
            text("INSERT INTO organization (type, name) VALUES (:type, :name) RETURNING id"),
            {"type": "MO", "name": "Test Municipality"},
        )
        municipality_id = res.scalar_one()

    payload = {
        "municipality_id": municipality_id,
        "number": "BID-TEST-001",
        "bid_date": "2026-02-20",
        "address": "addr",
        "status": "CREATED",
        "animal_ids": [],
    }
    r = await client.post("/api/bids/", json=payload)
    assert r.status_code == 201, r.text
    bid = r.json()
    assert bid["number"] == payload["number"]
    assert bid["animal_ids"] == []

    r = await client.get("/api/bids?limit=10&offset=0")
    assert r.status_code == 200
    page = r.json()
    assert page["total"] >= 1

    r = await client.get(f"/api/bids/{bid['id']}")
    assert r.status_code == 200
    assert r.json()["id"] == bid["id"]
