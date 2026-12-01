from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from app.modules.maintenance.models.maintenance import MaintenanceStatus
from app.modules.maintenance.services.validation import (
    MaintenanceValidationError,
    validate_maintenance_data,
)


def test_valid_maintenance_data_passes():
    data = {
        "reported_at": datetime(2026, 11, 30, 9, 0),
        "started_at": datetime(2026, 11, 30, 10, 0),
        "maintenance_status": MaintenanceStatus.IN_PROGRESS,
        "cost": Decimal("15000.00"),
    }

    validate_maintenance_data(data)


def test_maintenance_cannot_start_before_reported():
    data = {
        "reported_at": datetime(2026, 11, 30, 10, 0),
        "started_at": datetime(2026, 11, 30, 9, 0),
    }

    with pytest.raises(MaintenanceValidationError):
        validate_maintenance_data(data)


def test_maintenance_cannot_complete_before_started():
    data = {
        "started_at": datetime(2026, 11, 30, 10, 0),
        "completed_at": datetime(2026, 11, 30, 9, 0),
    }

    with pytest.raises(MaintenanceValidationError):
        validate_maintenance_data(data)


def test_completed_maintenance_requires_completion_timestamp():
    data = {
        "maintenance_status": MaintenanceStatus.COMPLETED,
        "completed_at": None,
    }

    with pytest.raises(MaintenanceValidationError):
        validate_maintenance_data(data)


def test_cancelled_maintenance_cannot_have_completion_timestamp():
    data = {
        "maintenance_status": MaintenanceStatus.CANCELLED,
        "completed_at": datetime(2026, 11, 30, 10, 0),
    }

    with pytest.raises(MaintenanceValidationError):
        validate_maintenance_data(data)


def test_maintenance_cost_cannot_be_negative():
    data = {
        "cost": Decimal("-5000.00"),
    }

    with pytest.raises(MaintenanceValidationError):
        validate_maintenance_data(data)
