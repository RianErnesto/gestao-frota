from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from app.accounts.views import LoginView, UserCreateView

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("users/", UserCreateView.as_view(), name="user-create"),
]
