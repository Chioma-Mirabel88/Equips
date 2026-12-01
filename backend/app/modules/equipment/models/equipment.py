import uuid
from enum import Enum

from datetime import date, datetime, timezone

from sqlalchemy import String, Date, DateTime, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EquipmentStatus(str, Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"
    RETIRED = "retired"
    DISPOSED = "disposed"


class EquipmentCriticality(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"



class Equipment(Base):
    __tablename__ = "equipment"

    __table_args__ = (
        UniqueConstraint(
            "manufacturer",
            "serial_number",
            name="uq_equipment_manufacturer_serial_number",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    equipment_name: Mapped[str] = mapped_column(String(150), nullable=False)

    category: Mapped[str] = mapped_column(String(100), nullable=False)

    manufacturer: Mapped[str] = mapped_column(String(150), nullable=False)

    model_number: Mapped[str] = mapped_column(String(100), nullable=False)

    serial_number: Mapped[str] = mapped_column(String(100), nullable=False)

    manufacturing_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    country_of_manufacture: Mapped[str | None] = mapped_column(String(100), nullable=True)

    facility_name: Mapped[str | None] = mapped_column(String(200), nullable=True)

    department: Mapped[str | None] = mapped_column(String(150), nullable=True)

    location_details: Mapped[str | None] = mapped_column(String(250), nullable=True)

    owner_type: Mapped[str] = mapped_column(String(50), nullable=False, default="owned")

    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    installation_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    commissioning_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    warranty_start_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    warranty_end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    expected_end_of_life: Mapped[date | None] = mapped_column(Date, nullable=True)

    equipment_status: Mapped[EquipmentStatus] = mapped_column(
        SQLEnum(
            EquipmentStatus,
            name="equipment_status",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
        default=EquipmentStatus.ACTIVE,
    )

    criticality: Mapped[EquipmentCriticality] = mapped_column(
        SQLEnum(
            EquipmentCriticality,
            name="equipment_criticality",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
        default=EquipmentCriticality.MEDIUM,
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
