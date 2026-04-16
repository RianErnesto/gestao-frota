from django.conf import settings
from django.db import models

from app.core.models import BaseModel


class MovementStatus(models.TextChoices):
    OPEN = "open", "Aberta"
    CLOSED = "closed", "Encerrada"


class Movement(BaseModel):
    driver = models.ForeignKey(
        "drivers.Driver", on_delete=models.PROTECT, related_name="movements"
    )
    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.PROTECT, related_name="movements"
    )
    destination = models.CharField(max_length=255)
    departure_km = models.DecimalField(max_digits=10, decimal_places=1)
    return_km = models.DecimalField(max_digits=10, decimal_places=1, null=True, blank=True)
    departure_photo = models.FileField(upload_to="movements/departure/")
    return_photo = models.FileField(upload_to="movements/return/", null=True, blank=True)
    departed_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=10, choices=MovementStatus.choices, default=MovementStatus.OPEN
    )

    class Meta:
        db_table = "movements"
        ordering = ["-departed_at"]

    def __str__(self):
        return f"{self.vehicle.plate} - {self.driver.name} - {self.destination}"


class FuelType(models.TextChoices):
    GASOLINE = "gasoline", "Gasolina"
    ETHANOL = "ethanol", "Etanol"
    DIESEL = "diesel", "Diesel"
    CNG = "cng", "GNV"


class Fueling(BaseModel):
    driver = models.ForeignKey(
        "drivers.Driver", on_delete=models.PROTECT, related_name="fuelings"
    )
    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.PROTECT, related_name="fuelings"
    )
    liters = models.DecimalField(max_digits=8, decimal_places=2)
    fuel_price = models.DecimalField(max_digits=8, decimal_places=2)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    fuel_type = models.CharField(max_length=20, choices=FuelType.choices)

    class Meta(BaseModel.Meta):
        db_table = "fuelings"

    def __str__(self):
        return f"{self.vehicle.plate} - {self.liters}L - {self.fuel_type}"


class MaintenanceType(models.TextChoices):
    PREVENTIVE = "preventive", "Preventiva"
    CORRECTIVE = "corrective", "Corretiva"


class Maintenance(BaseModel):
    vehicle = models.ForeignKey(
        "vehicles.Vehicle", on_delete=models.PROTECT, related_name="maintenances"
    )
    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="registered_maintenances"
    )
    type = models.CharField(max_length=20, choices=MaintenanceType.choices)
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    started_at = models.DateField()
    finished_at = models.DateField(null=True, blank=True)

    class Meta(BaseModel.Meta):
        db_table = "maintenances"

    def __str__(self):
        return f"{self.vehicle.plate} - {self.type} - {self.started_at}"
