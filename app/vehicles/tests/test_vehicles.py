from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role


class VehicleCreateTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.client.force_authenticate(user=self.admin)

    def test_create_vehicle_with_valid_old_plate(self):
        response = self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "ABC-1234",
                "model": "Gol",
                "brand": "Volkswagen",
                "year": 2022,
                "current_km": 50000,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "available")

    def test_create_vehicle_with_mercosul_plate(self):
        response = self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "ABC1D23",
                "model": "Onix",
                "brand": "Chevrolet",
                "year": 2023,
                "current_km": 10000,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_vehicle_with_invalid_plate_is_rejected(self):
        response = self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "INVALID",
                "model": "Gol",
                "brand": "Volkswagen",
                "year": 2022,
                "current_km": 50000,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("plate", response.data)

    def test_create_vehicle_with_duplicate_plate_is_rejected(self):
        self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "ABC-1234",
                "model": "Gol",
                "brand": "Volkswagen",
                "year": 2022,
                "current_km": 50000,
            },
        )
        response = self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "ABC-1234",
                "model": "Onix",
                "brand": "Chevrolet",
                "year": 2023,
                "current_km": 10000,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class VehicleDeleteTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/v1/vehicles/",
            {
                "plate": "ABC-1234",
                "model": "Gol",
                "brand": "Volkswagen",
                "year": 2022,
                "current_km": 50000,
            },
        )
        self.vehicle_id = response.data["id"]

    def test_delete_vehicle_without_open_movement_succeeds(self):
        response = self.client.delete(f"/api/v1/vehicles/{self.vehicle_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


class VehicleFilterTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com", password="testpass123", name="Admin", role=Role.ADMIN
        )
        self.client.force_authenticate(user=self.admin)
        self.client.post(
            "/api/v1/vehicles/",
            {"plate": "ABC-1234", "model": "Gol", "brand": "Volkswagen", "year": 2022, "current_km": 50000},
        )
        self.client.post(
            "/api/v1/vehicles/",
            {"plate": "DEF-5678", "model": "Onix", "brand": "Chevrolet", "year": 2023, "current_km": 10000},
        )

    def test_filter_vehicles_by_status(self):
        response = self.client.get("/api/v1/vehicles/?status=available")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 2)

    def test_search_vehicles_by_plate(self):
        response = self.client.get("/api/v1/vehicles/?search=ABC")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 1)
