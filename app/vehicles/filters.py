from django_filters import rest_framework as filters

from app.vehicles.models import Vehicle


class VehicleFilter(filters.FilterSet):
    status = filters.CharFilter()
    brand = filters.CharFilter(lookup_expr="icontains")
    year = filters.NumberFilter()

    class Meta:
        model = Vehicle
        fields = ["status", "brand", "year"]
