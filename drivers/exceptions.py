from rest_framework.exceptions import ValidationError


class DriverHasOpenMovementError(ValidationError):
    default_detail = {"detail": "Motorista possui movimentacao em aberto e nao pode ser inativado."}
    default_code = "driver_has_open_movement"
