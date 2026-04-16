from datetime import date, timedelta
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role
from app.drivers.models import Driver
from app.vehicles.models import Vehicle, VehicleStatus


@override_settings(DEFAULT_FILE_STORAGE="django.core.files.storage.InMemoryStorage")
class MovementDepartureTest(TestCase):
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
        self.photo = SimpleUploadedFile("photo.jpg", b"fake-image-data", content_type="image/jpeg")

    def test_register_departure_successfully(self):
        self.client.force_authenticate(user=self.motorista_user)
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "50000.0",
                "departure_photo": self.photo,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "open")
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.status, VehicleStatus.UNAVAILABLE)

    def test_departure_with_unavailable_vehicle_is_rejected(self):
        self.vehicle.status = VehicleStatus.UNAVAILABLE
        self.vehicle.save()
        self.client.force_authenticate(user=self.motorista_user)
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "50000.0",
                "departure_photo": self.photo,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_departure_with_expired_cnh_is_rejected(self):
        self.driver.cnh_expiry = date.today() - timedelta(days=1)
        self.driver.save()
        self.client.force_authenticate(user=self.motorista_user)
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "50000.0",
                "departure_photo": self.photo,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_departure_km_less_than_vehicle_current_km_is_rejected(self):
        self.client.force_authenticate(user=self.motorista_user)
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "49000.0",
                "departure_photo": self.photo,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_double_departure_for_same_vehicle_is_rejected(self):
        self.client.force_authenticate(user=self.motorista_user)
        self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "50000.0",
                "departure_photo": self.photo,
            },
            format="multipart",
        )
        photo2 = SimpleUploadedFile("photo2.jpg", b"fake-image-data", content_type="image/jpeg")
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Rio de Janeiro",
                "departure_km": "50000.0",
                "departure_photo": photo2,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


@override_settings(DEFAULT_FILE_STORAGE="django.core.files.storage.InMemoryStorage")
class MovementReturnTest(TestCase):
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
        photo = SimpleUploadedFile("photo.jpg", b"fake-image-data", content_type="image/jpeg")
        response = self.client.post(
            "/api/v1/movements/",
            {
                "vehicle": str(self.vehicle.id),
                "destination": "Sao Paulo",
                "departure_km": "50000.0",
                "departure_photo": photo,
            },
            format="multipart",
        )
        self.movement_id = response.data["id"]

    def test_register_return_updates_vehicle_status_and_km(self):
        return_photo = SimpleUploadedFile("return.jpg", b"fake-image-data", content_type="image/jpeg")
        response = self.client.patch(
            f"/api/v1/movements/{self.movement_id}/return/",
            {"return_km": "50500.0", "return_photo": return_photo},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "closed")
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.status, VehicleStatus.AVAILABLE)
        self.assertEqual(self.vehicle.current_km, Decimal("50500.0"))

    def test_return_km_less_than_departure_km_is_rejected(self):
        return_photo = SimpleUploadedFile("return.jpg", b"fake-image-data", content_type="image/jpeg")
        response = self.client.patch(
            f"/api/v1/movements/{self.movement_id}/return/",
            {"return_km": "49000.0", "return_photo": return_photo},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
