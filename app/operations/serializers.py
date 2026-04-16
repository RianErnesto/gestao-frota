from datetime import date

from django.utils import timezone
from rest_framework import serializers

from app.operations.exceptions import (
    DepartureKmBelowCurrentError,
    DuplicateOpenMovementError,
    ExpiredCnhError,
    InactiveDriverError,
    ReturnKmBelowDepartureError,
    VehicleNotAvailableError,
)
from app.operations.models import Fueling, Maintenance, Movement, MovementStatus
from app.utils.validators import validate_photo_format, validate_photo_size
from app.vehicles.models import VehicleStatus


class MovementSerializer(serializers.ModelSerializer):
    departure_photo = serializers.FileField()

    class Meta:
        model = Movement
        fields = [
            "id", "driver", "vehicle", "destination", "departure_km",
            "return_km", "departure_photo", "return_photo", "departed_at",
            "returned_at", "status", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "driver", "return_km", "return_photo",
            "departed_at", "returned_at", "status", "created_at", "updated_at",
        ]

    def validate_departure_photo(self, value):
        validate_photo_size(value)
        validate_photo_format(value)
        return value

    def validate(self, attrs):
        vehicle = attrs["vehicle"]
        driver = self.context["request"].user.driver

        if vehicle.status != VehicleStatus.AVAILABLE:
            raise VehicleNotAvailableError()

        if driver.cnh_expiry < date.today():
            raise ExpiredCnhError()

        if not driver.is_active:
            raise InactiveDriverError()

        if attrs["departure_km"] < vehicle.current_km:
            raise DepartureKmBelowCurrentError()

        has_open_movement = Movement.objects.filter(
            vehicle=vehicle, status=MovementStatus.OPEN
        ).exists()
        if has_open_movement:
            raise DuplicateOpenMovementError()

        attrs["driver"] = driver
        return attrs

    def create(self, validated_data):
        movement = super().create(validated_data)
        vehicle = movement.vehicle
        vehicle.status = VehicleStatus.UNAVAILABLE
        vehicle.save()
        return movement


class MovementReturnSerializer(serializers.Serializer):
    return_km = serializers.DecimalField(max_digits=10, decimal_places=1)
    return_photo = serializers.FileField()

    def validate_return_photo(self, value):
        validate_photo_size(value)
        validate_photo_format(value)
        return value

    def validate_return_km(self, value):
        movement = self.context["movement"]
        if value < movement.departure_km:
            raise ReturnKmBelowDepartureError()
        return value

    def save(self):
        movement = self.context["movement"]
        movement.return_km = self.validated_data["return_km"]
        movement.return_photo = self.validated_data["return_photo"]
        movement.returned_at = timezone.now()
        movement.status = MovementStatus.CLOSED
        movement.save()

        vehicle = movement.vehicle
        vehicle.current_km = movement.return_km
        vehicle.status = VehicleStatus.AVAILABLE
        vehicle.save()

        return movement


class MovementEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movement
        fields = [
            "id", "driver", "vehicle", "destination", "departure_km",
            "return_km", "departed_at", "returned_at", "status",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "driver", "vehicle", "departed_at", "status",
            "created_at", "updated_at",
        ]

    def update(self, instance, validated_data):
        new_return_km = validated_data.get("return_km")
        instance = super().update(instance, validated_data)

        if new_return_km and instance.status == MovementStatus.CLOSED:
            latest_movement = Movement.objects.filter(
                vehicle=instance.vehicle, status=MovementStatus.CLOSED
            ).order_by("-returned_at").first()
            if latest_movement and latest_movement.id == instance.id:
                instance.vehicle.current_km = new_return_km
                instance.vehicle.save()

        return instance


class FuelingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fueling
        fields = [
            "id", "driver", "vehicle", "liters", "fuel_price",
            "total_cost", "fuel_type", "created_at",
        ]
        read_only_fields = ["id", "driver", "created_at"]

    def create(self, validated_data):
        validated_data["driver"] = self.context["request"].user.driver
        return super().create(validated_data)


class MaintenanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Maintenance
        fields = [
            "id", "vehicle", "registered_by", "type", "description",
            "cost", "started_at", "finished_at", "created_at",
        ]
        read_only_fields = ["id", "registered_by", "created_at"]

    def create(self, validated_data):
        validated_data["registered_by"] = self.context["request"].user
        maintenance = super().create(validated_data)
        vehicle = maintenance.vehicle
        vehicle.status = VehicleStatus.IN_MAINTENANCE
        vehicle.save()
        return maintenance

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        if instance.finished_at:
            vehicle = instance.vehicle
            vehicle.status = VehicleStatus.AVAILABLE
            vehicle.save()
        return instance
