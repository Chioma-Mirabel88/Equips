from datetime import date

from app.modules.maintenance.services.scheduling import (
    get_maintenance_due_status,
)


TODAY = date(2026, 12, 1)


def test_maintenance_is_overdue():
    assert get_maintenance_due_status(
        date(2026, 11, 30), today=TODAY
    ) == "overdue"


def test_maintenance_due_today():
    assert get_maintenance_due_status(
        TODAY, today=TODAY
    ) == "due_soon"


def test_maintenance_due_within_seven_days():
    assert get_maintenance_due_status(
        date(2026, 12, 7), today=TODAY
    ) == "due_soon"


def test_maintenance_due_after_seven_days():
    assert get_maintenance_due_status(
        date(2026, 12, 9), today=TODAY
    ) == "upcoming"


def test_maintenance_without_date():
    assert get_maintenance_due_status(
        None, today=TODAY
    ) == "unscheduled"
