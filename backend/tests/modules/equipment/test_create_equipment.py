from app.modules.equipment.models.equipment import Equipment


def test_create_equipment(client, db_session):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "TEST-PM-001",
        "facility_name": "Test General Hospital",
        "department": "Emergency Department",
        "location_details": "Emergency Ward, Bed 3",
        "owner_type": "owned",
        "criticality": "high",
    }

    # Send the API request
    response = client.post("/api/v1/equipment/", json=payload)

    # Verify the HTTP response
    assert response.status_code == 201

    response_data = response.json()

    # Verify the returned equipment data
    assert response_data["equipment_name"] == payload["equipment_name"]
    assert response_data["category"] == payload["category"]
    assert response_data["manufacturer"] == payload["manufacturer"]
    assert response_data["model_number"] == payload["model_number"]
    assert response_data["serial_number"] == payload["serial_number"]
    assert response_data["facility_name"] == payload["facility_name"]
    assert response_data["department"] == payload["department"]
    assert response_data["criticality"] == payload["criticality"]

    # Verify the API generated an equipment ID
    assert response_data["id"] is not None

    # Verify the equipment was persisted in the test database
    saved_equipment = (
        db_session.query(Equipment)
        .filter(Equipment.serial_number == payload["serial_number"])
        .first()
    )

    assert saved_equipment is not None
    assert saved_equipment.equipment_name == payload["equipment_name"]
    assert saved_equipment.manufacturer == payload["manufacturer"]
    assert saved_equipment.serial_number == payload["serial_number"]
