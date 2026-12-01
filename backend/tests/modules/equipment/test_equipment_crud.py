from uuid import uuid4

from app.modules.equipment.models.equipment import Equipment


def create_test_equipment(client):
    payload = {
        "equipment_name": "Ultrasound Machine",
        "category": "Imaging",
        "manufacturer": "GE Healthcare",
        "model_number": "LOGIQ P9",
        "serial_number": "CRUD-TEST-001",
        "facility_name": "Test Hospital",
        "department": "Radiology",
        "criticality": "high",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 201

    return response.json()


def test_get_equipment_by_id(client):
    equipment = create_test_equipment(client)

    response = client.get(f"/api/v1/equipment/{equipment['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == equipment["id"]
    assert response.json()["equipment_name"] == "Ultrasound Machine"


def test_list_equipment(client):
    create_test_equipment(client)

    response = client.get("/api/v1/equipment/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["equipment_name"] == "Ultrasound Machine"


def test_update_equipment(client):
    equipment = create_test_equipment(client)

    payload = {
        "equipment_name": "Updated Ultrasound Machine",
        "department": "Cardiology",
    }

    response = client.patch(
        f"/api/v1/equipment/{equipment['id']}",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["equipment_name"] == "Updated Ultrasound Machine"
    assert response.json()["department"] == "Cardiology"


def test_delete_equipment(client, db_session):
    equipment = create_test_equipment(client)

    response = client.delete(
        f"/api/v1/equipment/{equipment['id']}"
    )

    assert response.status_code == 204

    deleted_equipment = (
        db_session.query(Equipment)
        .filter(Equipment.id == equipment["id"])
        .first()
    )

    assert deleted_equipment is None


def test_get_nonexistent_equipment(client):
    nonexistent_id = str(uuid4())

    response = client.get(f"/api/v1/equipment/{nonexistent_id}")

    assert response.status_code == 404
