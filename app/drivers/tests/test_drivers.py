from datetime import date, timedelta

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role


class DriverCreateTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.motorista_user = CustomUser.objects.create_user(
            email="motorista@test.com", password="testpass123", name="Motorista", role=Role.MOTORISTA
        )
        self.client.force_authenticate(user=self.admin)

    def test_create_driver_with_valid_cpf(self):
        response = self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Joao Silva",
                "cpf": "529.982.247-25",
                "cnh_expiry": "2027-12-31",
                "user": str(self.motorista_user.id),
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_driver_with_invalid_cpf_is_rejected(self):
        response = self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Joao Silva",
                "cpf": "111.111.111-11",
                "cnh_expiry": "2027-12-31",
                "user": str(self.motorista_user.id),
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cpf", response.data)

    def test_create_driver_with_duplicate_cpf_is_rejected(self):
        self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Joao Silva",
                "cpf": "529.982.247-25",
                "cnh_expiry": "2027-12-31",
                "user": str(self.motorista_user.id),
            },
        )
        motorista_user_2 = CustomUser.objects.create_user(
            email="motorista2@test.com", password="testpass123", name="Motorista 2", role=Role.MOTORISTA
        )
        response = self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Maria Santos",
                "cpf": "529.982.247-25",
                "cnh_expiry": "2027-12-31",
                "user": str(motorista_user_2.id),
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class DriverDeactivateTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.motorista_user = CustomUser.objects.create_user(
            email="motorista@test.com", password="testpass123", name="Motorista", role=Role.MOTORISTA
        )
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Joao Silva",
                "cpf": "529.982.247-25",
                "cnh_expiry": "2027-12-31",
                "user": str(self.motorista_user.id),
            },
        )
        self.driver_id = response.data["id"]

    def test_deactivate_driver_without_open_movement_succeeds(self):
        response = self.client.delete(f"/api/v1/drivers/{self.driver_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


class DriverCnhExpiryTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.client.force_authenticate(user=self.admin)

    def test_driver_with_expiring_cnh_has_warning_in_response(self):
        motorista_user = CustomUser.objects.create_user(
            email="motorista@test.com", password="testpass123", name="Motorista", role=Role.MOTORISTA
        )
        expiring_date = date.today() + timedelta(days=15)
        self.client.post(
            "/api/v1/drivers/",
            {
                "name": "Joao Silva",
                "cpf": "529.982.247-25",
                "cnh_expiry": expiring_date.isoformat(),
                "user": str(motorista_user.id),
            },
        )
        response = self.client.get("/api/v1/drivers/")
        driver_data = response.data["data"][0]
        self.assertIn("cnh_status", driver_data)
        self.assertEqual(driver_data["cnh_status"], "expiring_soon")
