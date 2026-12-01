from datetime import date
from uuid import UUID

from pydantic import BaseModel


class MaintenanceScheduleItem(BaseModel):
    maintenance_id: UUID
    equipment_id: UUID
    title: str
    maintenance_type: str
    maintenance_status: str
    next_maintenance_date: date
    due_status: str
    days_until_due: int
    technician_name: str | None


class MaintenanceDashboardResponse(BaseModel):
    total_scheduled: int
    overdue: int
    due_soon: int
    upcoming: int
    completed: int
