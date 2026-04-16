from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from app.accounts.exceptions import InvalidCredentialsError
from app.accounts.models import CustomUser


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    remember_me = serializers.BooleanField(default=False, required=False)

    def validate(self, attrs):
        user = authenticate(email=attrs["email"], password=attrs["password"])

        if not user:
            raise InvalidCredentialsError()

        refresh = RefreshToken.for_user(user)

        if attrs.get("remember_me"):
            refresh.set_exp(
                lifetime=timedelta(
                    days=settings.JWT_REFRESH_TOKEN_LIFETIME_DAYS_REMEMBER_ME
                )
            )

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ["id", "email", "name", "password", "role"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)
