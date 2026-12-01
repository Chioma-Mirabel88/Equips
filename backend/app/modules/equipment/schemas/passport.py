from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.modules.equipment.models.equipment import (
    EquipmentCriticality,
    EquipmentStatus,
)


class EquipmentPassportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    equipment_name: str
    category: str
    manufacturer: str
    model_number: str
    serial_number: str

    manufacturing_date: date | None = None
    country_of_manufacture: str | None = None

    facility_name: str | None = None
    department: str | None = None
    location_details: str | None = None
    owner_type: str

    purchase_date: date | None = None
    installation_date: date | None = None
    commissioning_date: date | None = None
    warranty_start_date: date | None = None
    warranty_end_date: date | None = None
    expected_end_of_life: date | None = None

    equipment_status: EquipmentStatus
    criticality: EquipmentCriticality

    created_at: datetime
    updated_at: datetime
