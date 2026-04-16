from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role
from app.drivers.models import Driver
from app.vehicles.models import Vehicle


class FuelingCreateTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.motorista_user = CustomUser.objects.create_user(
            email="motorista@test.com", password="testpass123", name="Motorista", role=Role.MOTORISTA
        )
        self.driver = Driver.objects.create(
            user=self.motorista_user,
            name="Joao Silva",
            cpf="529.982.247-25",
            cnh_expiry=date.today() + timedelta(days=365),
        )
        self.vehicle = Vehicle.objects.create(
            plate="ABC-1234", model="Gol", brand="Volkswagen",
            year=2022, current_km=Decimal("50000.0"),
        )
        self.client.force_authenticate(user=self.motorista_user)

    def test_motorista_can_register_fueling(self):
        response = self.client.post(
            "/api/v1/fuelings/",
            {
                "vehicle": str(self.vehicle.id),
                "liters": "40.00",
                "fuel_price": "5.89",
                "total_cost": "235.60",
                "fuel_type": "gasoline",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(str(response.data["driver"]), str(self.driver.id))

    def test_motorista_only_sees_own_fuelings(self):
        self.client.post(
            "/api/v1/fuelings/",
            {
                "vehicle": str(self.vehicle.id),
                "liters": "40.00",
                "fuel_price": "5.89",
                "total_cost": "235.60",
                "fuel_type": "gasoline",
            },
        )
        other_user = CustomUser.objects.create_user(
            email="other@test.com", password="testpass123", name="Other", role=Role.MOTORISTA
        )
        Driver.objects.create(
            user=other_user, name="Other Driver", cpf="418.281.990-02",
            cnh_expiry=date.today() + timedelta(days=365),
        )
        self.client.force_authenticate(user=other_user)
        response = self.client.get("/api/v1/fuelings/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 0)
