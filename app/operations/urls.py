from rest_framework.routers import DefaultRouter

from app.operations.views import FuelingViewSet, MaintenanceViewSet, MovementViewSet

router = DefaultRouter()
router.register("movements", MovementViewSet)
router.register("fuelings", FuelingViewSet)
router.register("maintenances", MaintenanceViewSet)

urlpatterns = router.urls
