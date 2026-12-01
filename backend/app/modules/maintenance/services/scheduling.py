from datetime import date, timedelta

from app.modules.maintenance.models.maintenance import (
    MaintenanceRecord,
    MaintenanceStatus,
)


def get_maintenance_due_status(
    next_maintenance_date: date | None,
    today: date | None = None,
    due_soon_days: int = 7,
) -> str:
    """
    Determine maintenance urgency based on the next maintenance date.

    Returns:
        overdue: Maintenance date has passed.
        due_soon: Maintenance is due within the next 7 days.
        upcoming: Maintenance is due later.
        unscheduled: No maintenance date is set.
    """
    if next_maintenance_date is None:
        return "unscheduled"

    today = today or date.today()

    if next_maintenance_date < today:
        return "overdue"

    if next_maintenance_date <= today + timedelta(days=due_soon_days):
        return "due_soon"

    return "upcoming"


def get_maintenance_schedule(
    records: list[MaintenanceRecord],
    today: date | None = None,
    due_soon_days: int = 7,
) -> list[dict]:
    """Convert maintenance records into schedule entries with due statuses."""

    today = today or date.today()

    schedule = []

    for record in records:
        if record.maintenance_status == MaintenanceStatus.CANCELLED:
            continue

        due_status = get_maintenance_due_status(
            next_maintenance_date=record.next_maintenance_date,
            today=today,
            due_soon_days=due_soon_days,
        )

        if due_status == "unscheduled":
            continue

        schedule.append(
            {
                "maintenance_id": record.id,
                "equipment_id": record.equipment_id,
                "title": record.title,
                "maintenance_type": record.maintenance_type,
                "maintenance_status": record.maintenance_status,
                "next_maintenance_date": record.next_maintenance_date,
                "due_status": due_status,
                "days_until_due": (
                    record.next_maintenance_date - today
                ).days,
                "technician_name": record.technician_name,
            }
        )

    return schedule
