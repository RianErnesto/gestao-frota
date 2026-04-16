from django.conf import settings
from django.db import models

from app.core.models import BaseModel
from app.utils.validators import validate_cpf


class Driver(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="driver"
    )
    name = models.CharField(max_length=255)
    cpf = models.CharField(max_length=14, unique=True, validators=[validate_cpf])
    cnh_expiry = models.DateField()
    phone = models.CharField(max_length=20, blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta(BaseModel.Meta):
        db_table = "drivers"

    def __str__(self):
        return self.name
