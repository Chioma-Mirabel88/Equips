from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.maintenance.models.maintenance import (
    MaintenanceRecord,
    MaintenanceStatus,
)
from app.modules.maintenance.schemas.scheduling import (
    MaintenanceScheduleItem,
    MaintenanceDashboardResponse,
)
from app.modules.maintenance.services.scheduling import (
    get_maintenance_schedule,
)

router = APIRouter()


@router.get(
    "/maintenance/schedule",
    response_model=list[MaintenanceScheduleItem],
)
def get_maintenance_schedule_endpoint(
    due_status: str | None = Query(
        default=None,
        pattern="^(overdue|due_soon|upcoming)$",
    ),
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    today = date.today()
    cutoff = today + timedelta(days=days)

    records = (
        db.query(MaintenanceRecord)
        .filter(
            MaintenanceRecord.next_maintenance_date.isnot(None),
            MaintenanceRecord.maintenance_status != MaintenanceStatus.CANCELLED,
        )
        .order_by(MaintenanceRecord.next_maintenance_date.asc())
        .all()
    )

    schedule = get_maintenance_schedule(records, today=today)

    schedule = [
        item
        for item in schedule
        if item["due_status"] == "overdue"
        or item["next_maintenance_date"] <= cutoff
    ]

    if due_status:
        schedule = [
            item for item in schedule
            if item["due_status"] == due_status
        ]

    return schedule


@router.get(
    "/maintenance/dashboard",
    response_model=MaintenanceDashboardResponse,
)
def get_maintenance_dashboard(
    db: Session = Depends(get_db),
):
    today = date.today()

    records = (
        db.query(MaintenanceRecord)
        .filter(
            MaintenanceRecord.maintenance_status != MaintenanceStatus.CANCELLED,
        )
        .all()
    )

    schedule = get_maintenance_schedule(records, today=today)

    overdue = sum(item["due_status"] == "overdue" for item in schedule)
    due_soon = sum(item["due_status"] == "due_soon" for item in schedule)
    upcoming = sum(item["due_status"] == "upcoming" for item in schedule)

    completed = (
        db.query(MaintenanceRecord)
        .filter(
            MaintenanceRecord.maintenance_status == MaintenanceStatus.COMPLETED,
        )
        .count()
    )

    return {
        "total_scheduled": len(schedule),
        "overdue": overdue,
        "due_soon": due_soon,
        "upcoming": upcoming,
        "completed": completed,
    }
