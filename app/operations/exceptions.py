from rest_framework.exceptions import ValidationError


class VehicleNotAvailableError(ValidationError):
    default_detail = {"vehicle": "Veiculo nao esta disponivel para saida."}
    default_code = "vehicle_not_available"


class ExpiredCnhError(ValidationError):
    default_detail = {"driver": "CNH do motorista esta vencida."}
    default_code = "expired_cnh"


class InactiveDriverError(ValidationError):
    default_detail = {"driver": "Motorista esta inativo."}
    default_code = "inactive_driver"


class DepartureKmBelowCurrentError(ValidationError):
    default_detail = {"departure_km": "Km de saida deve ser maior ou igual ao km atual do veiculo."}
    default_code = "departure_km_below_current"


class DuplicateOpenMovementError(ValidationError):
    default_detail = {"vehicle": "Veiculo ja possui uma movimentacao em aberto."}
    default_code = "duplicate_open_movement"


class ReturnKmBelowDepartureError(ValidationError):
    default_detail = {"return_km": "Km de retorno deve ser maior ou igual ao km de saida."}
    default_code = "return_km_below_departure"
