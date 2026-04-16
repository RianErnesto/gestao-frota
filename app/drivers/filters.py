from django_filters import rest_framework as filters

from app.drivers.models import Driver


class DriverFilter(filters.FilterSet):
    name = filters.CharFilter(lookup_expr="icontains")
    cpf = filters.CharFilter(lookup_expr="icontains")
    is_active = filters.BooleanFilter()

    class Meta:
        model = Driver
        fields = ["name", "cpf", "is_active"]
