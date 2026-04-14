from rest_framework.routers import DefaultRouter

from drivers.views import DriverViewSet

router = DefaultRouter()
router.register("", DriverViewSet)

urlpatterns = router.urls
