from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.maintenance.models.maintenance import (
    MaintenanceStatus,
    MaintenanceType,
)


class MaintenanceCreate(BaseModel):
    equipment_id: UUID
    maintenance_type: MaintenanceType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None

    maintenance_status: MaintenanceStatus = MaintenanceStatus.SCHEDULED

    reported_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None

    technician_name: str | None = Field(default=None, max_length=150)
    technician_company: str | None = Field(default=None, max_length=200)

    diagnosis: str | None = None
    action_taken: str | None = None
    parts_replaced: str | None = None

    cost: Decimal | None = Field(default=None, ge=0)

    next_maintenance_date: date | None = None
    notes: str | None = None


class MaintenanceUpdate(BaseModel):
    maintenance_type: MaintenanceType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None

    maintenance_status: MaintenanceStatus | None = None

    reported_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None

    technician_name: str | None = Field(default=None, max_length=150)
    technician_company: str | None = Field(default=None, max_length=200)

    diagnosis: str | None = None
    action_taken: str | None = None
    parts_replaced: str | None = None

    cost: Decimal | None = Field(default=None, ge=0)

    next_maintenance_date: date | None = None
    notes: str | None = None


class MaintenanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    equipment_id: UUID

    maintenance_type: MaintenanceType
    title: str
    description: str | None

    maintenance_status: MaintenanceStatus

    reported_at: datetime | None
    started_at: datetime | None
    completed_at: datetime | None

    technician_name: str | None
    technician_company: str | None

    diagnosis: str | None
    action_taken: str | None
    parts_replaced: str | None

    cost: Decimal | None

    next_maintenance_date: date | None
    notes: str | None

    created_at: datetime
    updated_at: datetime


class MaintenanceSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    equipment_id: UUID

    maintenance_type: MaintenanceType
    title: str
    maintenance_status: MaintenanceStatus

    completed_at: datetime | None
    technician_name: str | None
    cost: Decimal | None
    next_maintenance_date: date | None
