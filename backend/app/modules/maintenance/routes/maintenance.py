from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.equipment.models.equipment import Equipment
from app.modules.maintenance.models.maintenance import MaintenanceRecord
from app.modules.maintenance.schemas.maintenance import (
    MaintenanceCreate,
    MaintenanceUpdate,
    MaintenanceResponse,
    MaintenanceSummary,
)
from app.modules.maintenance.services.validation import (
    MaintenanceValidationError,
    validate_maintenance_data,
)

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"],
)


@router.post(
    "/",
    response_model=MaintenanceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_maintenance_record(
    payload: MaintenanceCreate,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(
        Equipment.id == payload.equipment_id
    ).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    maintenance_data = payload.model_dump()

    try:
        validate_maintenance_data(maintenance_data)
    except MaintenanceValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    maintenance_record = MaintenanceRecord(**maintenance_data)

    db.add(maintenance_record)
    db.commit()
    db.refresh(maintenance_record)

    return maintenance_record


@router.get(
    "/",
    response_model=list[MaintenanceSummary],
)
def list_maintenance_records(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return (
        db.query(MaintenanceRecord)
        .order_by(MaintenanceRecord.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get(
    "/{maintenance_id}",
    response_model=MaintenanceResponse,
)
def get_maintenance_record(
    maintenance_id: str,
    db: Session = Depends(get_db),
):
    record = db.query(MaintenanceRecord).filter(
        MaintenanceRecord.id == maintenance_id
    ).first()

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found.",
        )

    return record


@router.patch(
    "/{maintenance_id}",
    response_model=MaintenanceResponse,
)
def update_maintenance_record(
    maintenance_id: str,
    payload: MaintenanceUpdate,
    db: Session = Depends(get_db),
):
    record = db.query(MaintenanceRecord).filter(
        MaintenanceRecord.id == maintenance_id
    ).first()

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found.",
        )

    update_data = payload.model_dump(exclude_unset=True)

    existing_data = {
        field: getattr(record, field)
        for field in MaintenanceUpdate.model_fields
    }

    merged_data = {**existing_data, **update_data}

    try:
        validate_maintenance_data(merged_data)
    except MaintenanceValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)

    return record


@router.delete(
    "/{maintenance_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_maintenance_record(
    maintenance_id: str,
    db: Session = Depends(get_db),
):
    record = db.query(MaintenanceRecord).filter(
        MaintenanceRecord.id == maintenance_id
    ).first()

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Maintenance record not found.",
        )

    db.delete(record)
    db.commit()

    return None


@router.get(
    "/equipment/{equipment_id}/history",
    response_model=list[MaintenanceResponse],
)
def get_equipment_maintenance_history(
    equipment_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(
        Equipment.id == equipment_id
    ).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    return (
        db.query(MaintenanceRecord)
        .filter(MaintenanceRecord.equipment_id == equipment_id)
        .order_by(MaintenanceRecord.created_at.desc())
        .limit(limit)
        .all()
    )
