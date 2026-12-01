from uuid import UUID
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy.orm import Session

import qrcode

from app.core.database import get_db
from app.modules.equipment.models.equipment import Equipment
from app.modules.equipment.schemas import EquipmentCreate, EquipmentUpdate, EquipmentResponse
from app.modules.equipment.schemas.passport import EquipmentPassportResponse
from app.modules.equipment.services.validation import EquipmentValidationError, validate_equipment_dates

router = APIRouter()


@router.post(
    "/",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment(
    equipment_data: EquipmentCreate,
    db: Session = Depends(get_db),
):
    try:
        validate_equipment_dates(equipment_data.model_dump())
    except EquipmentValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

    existing_equipment = (
        db.query(Equipment)
        .filter(
            Equipment.manufacturer == equipment_data.manufacturer,
            Equipment.serial_number == equipment_data.serial_number,
        )
        .first()
    )

    if existing_equipment:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Equipment with this manufacturer and serial number already exists.",
        )

    new_equipment = Equipment(**equipment_data.model_dump())

    try:
        db.add(new_equipment)
        db.commit()
        db.refresh(new_equipment)
        return new_equipment

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Equipment with this manufacturer and serial number already exists.",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register equipment.",
        )


@router.get("/", response_model=list[EquipmentResponse])
def list_equipment(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return (
        db.query(Equipment)
        .order_by(Equipment.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{equipment_id}", response_model=EquipmentResponse)
def get_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    return equipment


@router.patch("/{equipment_id}", response_model=EquipmentResponse)
def update_equipment(
    equipment_id: UUID,
    equipment_data: EquipmentUpdate,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    update_data = equipment_data.model_dump(exclude_unset=True)

    resulting_data = {
        "manufacturing_date": equipment.manufacturing_date,
        "purchase_date": equipment.purchase_date,
        "installation_date": equipment.installation_date,
        "commissioning_date": equipment.commissioning_date,
        "warranty_start_date": equipment.warranty_start_date,
        "warranty_end_date": equipment.warranty_end_date,
        "expected_end_of_life": equipment.expected_end_of_life,
    }

    resulting_data.update(update_data)

    try:
        validate_equipment_dates(resulting_data)
    except EquipmentValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

    for field, value in update_data.items():
        setattr(equipment, field, value)

    try:
        db.commit()
        db.refresh(equipment)
        return equipment
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update equipment.",
        )


@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    try:
        db.delete(equipment)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete equipment.",
        )


@router.get("/{equipment_id}/passport", response_model=EquipmentPassportResponse)
def get_equipment_passport(
    equipment_id: UUID,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    return equipment

@router.get("/{equipment_id}/qr")
def generate_equipment_qr(
    equipment_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()

    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    passport_url = str(request.url).rsplit("/qr", 1)[0] + "/passport"

    qr_image = qrcode.make(passport_url)

    image_buffer = BytesIO()
    qr_image.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    return Response(
        content=image_buffer.getvalue(),
        media_type="image/png",
        headers={
            "Content-Disposition": f"inline; filename=equipment-{equipment_id}-qr.png"
        },
    )

