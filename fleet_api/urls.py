from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("app.accounts.urls")),
    path("api/v1/drivers/", include("app.drivers.urls")),
    path("api/v1/vehicles/", include("app.vehicles.urls")),
    path("api/v1/", include("app.operations.urls")),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
