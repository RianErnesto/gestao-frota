from rest_framework.exceptions import ValidationError


class VehicleHasOpenMovementError(ValidationError):
    default_detail = {"detail": "Veiculo possui movimentacao em aberto e nao pode ser removido."}
    default_code = "vehicle_has_open_movement"
