from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BorrowingViewSet

router = DefaultRouter()
router.register("", BorrowingViewSet)

app_name = "borrowings"

urlpatterns = [
    path("", include(router.urls)),
]
