from django_filters import rest_framework as filters

from app.operations.models import Fueling, Maintenance, Movement


class MovementFilter(filters.FilterSet):
    vehicle = filters.UUIDFilter()
    driver = filters.UUIDFilter()
    status = filters.CharFilter()
    departed_after = filters.DateTimeFilter(field_name="departed_at", lookup_expr="gte")
    departed_before = filters.DateTimeFilter(field_name="departed_at", lookup_expr="lte")

    class Meta:
        model = Movement
        fields = ["vehicle", "driver", "status", "departed_after", "departed_before"]


class FuelingFilter(filters.FilterSet):
    vehicle = filters.UUIDFilter()
    driver = filters.UUIDFilter()
    fuel_type = filters.CharFilter()
    created_after = filters.DateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.DateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Fueling
        fields = ["vehicle", "driver", "fuel_type", "created_after", "created_before"]


class MaintenanceFilter(filters.FilterSet):
    vehicle = filters.UUIDFilter()
    type = filters.CharFilter()
    started_after = filters.DateFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.DateFilter(field_name="started_at", lookup_expr="lte")

    class Meta:
        model = Maintenance
        fields = ["vehicle", "type", "started_after", "started_before"]
