import pytest


@pytest.mark.asyncio
async def test_openapi_contains_action_paths(client):
    r = await client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    paths = spec.get("paths", {})
    required = [
        "/api/animals/{animal_id}/actions/start-vet-exam",
        "/api/animals/{animal_id}/actions/move-to-shelter",
        "/api/animals/{animal_id}/actions/ready-for-adoption",
        "/api/animals/{animal_id}/actions/adopt",
        "/api/animals/{animal_id}/actions/transfer",
        "/api/animals/{animal_id}/actions/mark-deceased",
    ]
    for p in required:
        assert p in paths, f"Missing path in OpenAPI: {p}"
