import pytest


@pytest.mark.asyncio
async def test_animals_create_list_get_with_marks(client):
    payload = {
        "ident_number": "A-TEST-001",
        "special_marks": ["black ear", "scar on nose", "white tail tip"],
        "address": "Test address",
    }
    r = await client.post("/api/animals/", json=payload)
    assert r.status_code == 201, r.text
    animal = r.json()
    assert animal["ident_number"] == payload["ident_number"]
    assert animal["status"] == "CAPTURED"
    assert sorted(animal["special_marks"]) == sorted(payload["special_marks"])

    r = await client.get(f"/api/animals/{animal['id']}")
    assert r.status_code == 200
    got = r.json()
    assert got["id"] == animal["id"]
    assert sorted(got["special_marks"]) == sorted(payload["special_marks"])

    r = await client.get("/api/animals?limit=10&offset=0")
    assert r.status_code == 200
    page = r.json()
    assert page["total"] >= 1
    assert any(item["id"] == animal["id"] for item in page["items"])


@pytest.mark.asyncio
async def test_actions_happy_path_lifecycle(client):
    # CAPTURED -> UNDER_EXAM -> IN_SHELTER -> READY_FOR_ADOPTION -> ADOPTED
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-002"})
    assert r.status_code == 201, r.text
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/start-vet-exam")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "UNDER_EXAM"

    r = await client.post(f"/api/animals/{animal_id}/actions/move-to-shelter")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "IN_SHELTER"

    r = await client.post(f"/api/animals/{animal_id}/actions/ready-for-adoption")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "READY_FOR_ADOPTION"

    r = await client.post(f"/api/animals/{animal_id}/actions/adopt")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "ADOPTED"


@pytest.mark.asyncio
async def test_action_transfer_from_captured(client):
    # CAPTURED -> TRANSFERRED is allowed
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-TRANSFER-001"})
    assert r.status_code == 201
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/transfer")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "TRANSFERRED"


@pytest.mark.asyncio
async def test_action_mark_deceased_from_captured(client):
    # CAPTURED -> DECEASED is allowed
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-DEAD-001"})
    assert r.status_code == 201
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/mark-deceased")
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "DECEASED"


@pytest.mark.asyncio
async def test_invalid_transition_blocked_adopt_from_captured(client):
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-003"})
    assert r.status_code == 201
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/adopt")
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_invalid_transition_blocked_after_deceased(client):
    # Once deceased, further transitions must be blocked (e.g., move-to-shelter)
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-DEAD-002"})
    assert r.status_code == 201
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/mark-deceased")
    assert r.status_code == 200
    assert r.json()["status"] == "DECEASED"

    r = await client.post(f"/api/animals/{animal_id}/actions/move-to-shelter")
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_invalid_double_start_vet_exam(client):
    r = await client.post("/api/animals/", json={"ident_number": "A-TEST-004"})
    assert r.status_code == 201
    animal_id = r.json()["id"]

    r = await client.post(f"/api/animals/{animal_id}/actions/start-vet-exam")
    assert r.status_code == 200
    assert r.json()["status"] == "UNDER_EXAM"

    r = await client.post(f"/api/animals/{animal_id}/actions/start-vet-exam")
    assert r.status_code == 400
