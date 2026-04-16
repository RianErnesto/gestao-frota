from datetime import date, timedelta

from rest_framework import serializers

from app.drivers.models import Driver

CNH_EXPIRY_WARNING_DAYS = 30


class DriverSerializer(serializers.ModelSerializer):
    cnh_status = serializers.SerializerMethodField()

    class Meta:
        model = Driver
        fields = [
            "id", "user", "name", "cpf", "cnh_expiry", "phone",
            "is_active", "cnh_status", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "cnh_status", "created_at", "updated_at"]

    def get_cnh_status(self, obj):
        today = date.today()
        if obj.cnh_expiry < today:
            return "expired"
        if obj.cnh_expiry <= today + timedelta(days=CNH_EXPIRY_WARNING_DAYS):
            return "expiring_soon"
        return "valid"
