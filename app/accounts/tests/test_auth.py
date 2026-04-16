from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from app.accounts.models import CustomUser, Role


class LoginTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(
            email="admin@test.com",
            password="testpass123",
            name="Admin User",
            role=Role.ADMIN,
        )

    def test_login_with_valid_credentials_returns_tokens(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"email": "admin@test.com", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_with_invalid_credentials_returns_401_generic_message(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"email": "admin@test.com", "password": "wrongpass"},
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn("email", str(response.data["detail"]).lower())
        self.assertNotIn("senha", str(response.data["detail"]).lower())

    def test_login_with_nonexistent_email_returns_same_401(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {"email": "nobody@test.com", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_with_remember_me_returns_tokens(self):
        response = self.client.post(
            "/api/v1/auth/login/",
            {
                "email": "admin@test.com",
                "password": "testpass123",
                "remember_me": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("refresh", response.data)


class UserCreateTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = CustomUser.objects.create_user(
            email="admin@test.com",
            password="testpass123",
            name="Admin",
            role=Role.ADMIN,
        )
        self.gestor = CustomUser.objects.create_user(
            email="gestor@test.com",
            password="testpass123",
            name="Gestor",
            role=Role.GESTOR,
        )

    def test_admin_can_create_user(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "email": "new@test.com",
                "password": "newpass123",
                "name": "New User",
                "role": Role.MOTORISTA,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_gestor_cannot_create_user(self):
        self.client.force_authenticate(user=self.gestor)
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "email": "new@test.com",
                "password": "newpass123",
                "name": "New User",
                "role": Role.MOTORISTA,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_duplicate_email_returns_error(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "email": "admin@test.com",
                "password": "newpass123",
                "name": "Duplicate",
                "role": Role.MOTORISTA,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated_cannot_access_protected_route(self):
        response = self.client.post(
            "/api/v1/auth/users/",
            {
                "email": "new@test.com",
                "password": "newpass123",
                "name": "New",
                "role": Role.MOTORISTA,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
