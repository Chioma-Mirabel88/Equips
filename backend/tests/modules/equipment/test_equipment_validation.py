def test_create_equipment_missing_required_field(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        # manufacturer intentionally omitted
        "model_number": "BeneVision N12",
        "serial_number": "TEST-PM-002",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 422


def test_create_equipment_name_exceeds_max_length(client):
    payload = {
        "equipment_name": "A" * 151,
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "TEST-PM-003",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 422


def test_duplicate_equipment_returns_conflict(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "DUPLICATE-TEST-001",
    }

    first_response = client.post("/api/v1/equipment/", json=payload)
    second_response = client.post("/api/v1/equipment/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "Equipment with this manufacturer and serial number already exists."
    )


def test_same_serial_different_manufacturer_is_allowed(client):
    first_payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "SHARED-SERIAL-001",
    }

    second_payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "GE Healthcare",
        "model_number": "CARESCAPE B450",
        "serial_number": "SHARED-SERIAL-001",
    }

    first_response = client.post("/api/v1/equipment/", json=first_payload)
    second_response = client.post("/api/v1/equipment/", json=second_payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 201


from datetime import date, timedelta
from app.modules.equipment.models.equipment import Equipment


def test_future_manufacturing_date_rejected(client, db_session):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "DATE-TEST-001",
        "manufacturing_date": (date.today() + timedelta(days=1)).isoformat(),
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 422

    saved_equipment = (
        db_session.query(Equipment)
        .filter(Equipment.serial_number == payload["serial_number"])
        .first()
    )
    assert saved_equipment is None


def test_installation_before_manufacturing_rejected(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "DATE-TEST-002",
        "manufacturing_date": "2022-06-15",
        "installation_date": "2022-06-10",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 422


def test_commissioning_before_installation_rejected(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "DATE-TEST-003",
        "manufacturing_date": "2022-01-10",
        "installation_date": "2022-02-10",
        "commissioning_date": "2022-02-05",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 422


def test_valid_equipment_lifecycle_dates_accepted(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "DATE-TEST-004",
        "manufacturing_date": "2022-01-10",
        "purchase_date": "2022-01-15",
        "installation_date": "2022-02-10",
        "commissioning_date": "2022-02-15",
        "warranty_start_date": "2022-02-15",
        "warranty_end_date": "2023-02-15",
        "expected_end_of_life": "2032-01-10",
    }

    response = client.post("/api/v1/equipment/", json=payload)

    assert response.status_code == 201


def test_patch_installation_date_conflicting_with_commissioning_rejected(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "PATCH-DATE-001",
        "manufacturing_date": "2020-01-10",
        "installation_date": "2020-02-10",
        "commissioning_date": "2020-03-10",
    }

    create_response = client.post("/api/v1/equipment/", json=payload)
    assert create_response.status_code == 201

    equipment_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={"installation_date": "2020-04-10"},
    )

    assert update_response.status_code == 422
    assert update_response.json()["detail"] == (
        "Commissioning date cannot be earlier than installation date."
    )


def test_patch_invalid_warranty_dates_rejected(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "PATCH-DATE-002",
        "warranty_start_date": "2022-01-10",
        "warranty_end_date": "2023-01-10",
    }

    create_response = client.post("/api/v1/equipment/", json=payload)
    assert create_response.status_code == 201

    equipment_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={"warranty_start_date": "2024-01-10"},
    )

    assert update_response.status_code == 422
    assert update_response.json()["detail"] == (
        "Warranty start date cannot be later than warranty end date."
    )


def test_patch_valid_lifecycle_date_update_accepted(client):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "PATCH-DATE-003",
        "manufacturing_date": "2020-01-10",
        "installation_date": "2020-02-10",
        "commissioning_date": "2020-03-10",
    }

    create_response = client.post("/api/v1/equipment/", json=payload)
    assert create_response.status_code == 201

    equipment_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={"installation_date": "2020-02-15"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["installation_date"] == "2020-02-15"


def test_patch_invalid_date_does_not_modify_existing_equipment(client, db_session):
    payload = {
        "equipment_name": "Patient Monitor",
        "category": "Patient Monitoring",
        "manufacturer": "Mindray",
        "model_number": "BeneVision N12",
        "serial_number": "PATCH-DATE-004",
        "manufacturing_date": "2020-01-10",
        "installation_date": "2020-02-10",
        "commissioning_date": "2020-03-10",
    }

    create_response = client.post("/api/v1/equipment/", json=payload)
    assert create_response.status_code == 201

    equipment_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/equipment/{equipment_id}",
        json={"installation_date": "2020-04-10"},
    )

    assert update_response.status_code == 422

    saved_equipment = (
        db_session.query(Equipment)
        .filter(Equipment.serial_number == payload["serial_number"])
        .first()
    )

    assert saved_equipment is not None
    assert saved_equipment.installation_date == date(2020, 2, 10)
    assert saved_equipment.commissioning_date == date(2020, 3, 10)
