from datetime import date


class EquipmentValidationError(ValueError):
    """Raised when equipment lifecycle dates violate business rules."""


def validate_equipment_dates(data: dict) -> None:
    """
    Validate equipment lifecycle dates.

    Only validates date relationships when the relevant dates are provided.
    """

    today = date.today()

    manufacturing_date = data.get("manufacturing_date")
    purchase_date = data.get("purchase_date")
    installation_date = data.get("installation_date")
    commissioning_date = data.get("commissioning_date")
    warranty_start_date = data.get("warranty_start_date")
    warranty_end_date = data.get("warranty_end_date")
    expected_end_of_life = data.get("expected_end_of_life")

    if manufacturing_date and manufacturing_date > today:
        raise EquipmentValidationError(
            "Manufacturing date cannot be in the future."
        )

    if manufacturing_date and purchase_date:
        if purchase_date < manufacturing_date:
            raise EquipmentValidationError(
                "Purchase date cannot be earlier than manufacturing date."
            )

    if manufacturing_date and installation_date:
        if installation_date < manufacturing_date:
            raise EquipmentValidationError(
                "Installation date cannot be earlier than manufacturing date."
            )

    if installation_date and commissioning_date:
        if commissioning_date < installation_date:
            raise EquipmentValidationError(
                "Commissioning date cannot be earlier than installation date."
            )

    if warranty_start_date and warranty_end_date:
        if warranty_start_date > warranty_end_date:
            raise EquipmentValidationError(
                "Warranty start date cannot be later than warranty end date."
            )

    if manufacturing_date and expected_end_of_life:
        if expected_end_of_life < manufacturing_date:
            raise EquipmentValidationError(
                "Expected end-of-life date cannot be earlier than manufacturing date."
            )
