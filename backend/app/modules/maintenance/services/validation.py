from datetime import datetime
from decimal import Decimal

from app.modules.maintenance.models.maintenance import MaintenanceStatus


class MaintenanceValidationError(ValueError):
    """Raised when maintenance data violates business rules."""


def validate_maintenance_data(data: dict) -> None:
    """
    Validate maintenance record data.

    Validates chronological relationships, completion requirements,
    cancelled records, and maintenance costs.
    """

    reported_at = data.get("reported_at")
    started_at = data.get("started_at")
    completed_at = data.get("completed_at")

    maintenance_status = data.get("maintenance_status")
    cost = data.get("cost")

    if reported_at and started_at:
        if started_at < reported_at:
            raise MaintenanceValidationError(
                "Maintenance start time cannot be earlier than reported time."
            )

    if started_at and completed_at:
        if completed_at < started_at:
            raise MaintenanceValidationError(
                "Maintenance completion time cannot be earlier than start time."
            )

    if reported_at and completed_at:
        if completed_at < reported_at:
            raise MaintenanceValidationError(
                "Maintenance completion time cannot be earlier than reported time."
            )

    if maintenance_status == MaintenanceStatus.COMPLETED:
        if completed_at is None:
            raise MaintenanceValidationError(
                "Completed maintenance must have a completion timestamp."
            )

    if maintenance_status == MaintenanceStatus.CANCELLED:
        if completed_at is not None:
            raise MaintenanceValidationError(
                "Cancelled maintenance cannot have a completion timestamp."
            )

    if cost is not None:
        if cost < Decimal("0"):
            raise MaintenanceValidationError(
                "Maintenance cost cannot be negative."
            )
