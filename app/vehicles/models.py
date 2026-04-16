from django.db import models

from app.core.models import BaseModel
from app.utils.validators import validate_brazilian_plate


class VehicleStatus(models.TextChoices):
    AVAILABLE = "available", "Disponivel"
    UNAVAILABLE = "unavailable", "Indisponivel"
    IN_MAINTENANCE = "in_maintenance", "Em Manutencao"


class Vehicle(BaseModel):
    plate = models.CharField(max_length=8, unique=True, validators=[validate_brazilian_plate])
    model = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    current_km = models.DecimalField(max_digits=10, decimal_places=1)
    status = models.CharField(
        max_length=20, choices=VehicleStatus.choices, default=VehicleStatus.AVAILABLE
    )

    class Meta(BaseModel.Meta):
        db_table = "vehicles"

    def __str__(self):
        return f"{self.plate} - {self.brand} {self.model}"
