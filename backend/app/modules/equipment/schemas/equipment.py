from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from app.modules.equipment.models.equipment import EquipmentStatus, EquipmentCriticality


class EquipmentCreate(BaseModel):
    equipment_name: str = Field(max_length=150)
    category: str = Field(max_length=100)
    manufacturer: str = Field(max_length=150)
    model_number: str = Field(max_length=100)
    serial_number: str = Field(max_length=100)


    manufacturing_date: date | None = None
    country_of_manufacture: str | None = Field(default=None, max_length=100)


    facility_name: str | None = Field(default=None, max_length=200)
    department: str | None = Field(default=None, max_length=150)
    location_details: str | None = Field(default=None, max_length=250)
    owner_type: str = Field(default="owned", max_length=50)


    purchase_date: date | None = None
    installation_date: date | None = None
    commissioning_date: date | None = None
    warranty_start_date: date | None = None
    warranty_end_date: date | None = None
    expected_end_of_life: date | None = None


    equipment_status: EquipmentStatus = EquipmentStatus.ACTIVE
    criticality: EquipmentCriticality = EquipmentCriticality.MEDIUM





class EquipmentUpdate(BaseModel):
    equipment_name: str | None = Field(default=None, max_length=150)
    category: str | None = Field(default=None, max_length=100)
    manufacturer: str | None = Field(default=None, max_length=150)
    model_number: str | None = Field(default=None, max_length=100)
    serial_number: str | None = Field(default=None, max_length=100)

    manufacturing_date: date | None = None
    country_of_manufacture: str | None = Field(default=None, max_length=100)

    facility_name: str | None = Field(default=None, max_length=200)
    department: str | None = Field(default=None, max_length=150)
    location_details: str | None = Field(default=None, max_length=250)
    owner_type: str | None = Field(default=None, max_length=50)


    purchase_date: date | None = None
    installation_date: date | None = None
    commissioning_date: date | None = None
    warranty_start_date: date | None = None
    warranty_end_date: date | None = None
    expected_end_of_life: date | None = None


    equipment_status: EquipmentStatus | None = None
    criticality: EquipmentCriticality | None = None


class EquipmentResponse(BaseModel):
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
