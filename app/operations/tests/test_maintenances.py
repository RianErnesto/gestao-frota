from decimal import Decimal

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role
from app.vehicles.models import Vehicle, VehicleStatus


class MaintenanceTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.gestor = CustomUser.objects.create_user(
            email="gestor@test.com", password="testpass123", name="Gestor", role=Role.GESTOR
        )
        self.vehicle = Vehicle.objects.create(
            plate="ABC-1234", model="Gol", brand="Volkswagen",
            year=2022, current_km=Decimal("50000.0"),
        )
        self.client.force_authenticate(user=self.gestor)

    def test_register_maintenance_changes_vehicle_status(self):
        response = self.client.post(
            "/api/v1/maintenances/",
            {
                "vehicle": str(self.vehicle.id),
                "type": "preventive",
                "description": "Troca de oleo e filtros",
                "cost": "350.00",
                "started_at": "2026-04-14",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.status, VehicleStatus.IN_MAINTENANCE)

    def test_finish_maintenance_changes_vehicle_status_to_available(self):
        response = self.client.post(
            "/api/v1/maintenances/",
            {
                "vehicle": str(self.vehicle.id),
                "type": "corrective",
                "description": "Troca de pastilhas de freio",
                "started_at": "2026-04-10",
            },
        )
        maintenance_id = response.data["id"]
        response = self.client.patch(
            f"/api/v1/maintenances/{maintenance_id}/",
            {"finished_at": "2026-04-14"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.status, VehicleStatus.AVAILABLE)

    def test_motorista_cannot_register_maintenance(self):
        motorista = CustomUser.objects.create_user(
            email="motorista@test.com", password="testpass123", name="Motorista", role=Role.MOTORISTA
        )
        self.client.force_authenticate(user=motorista)
        response = self.client.post(
            "/api/v1/maintenances/",
            {
                "vehicle": str(self.vehicle.id),
                "type": "preventive",
                "description": "Troca de oleo",
                "started_at": "2026-04-14",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
