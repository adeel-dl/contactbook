"""
URL configuration for vehicles app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VehicleUserViewSet

router = DefaultRouter()
router.register(r'vehicle-users', VehicleUserViewSet, basename='vehicleuser')

urlpatterns = [
    path('api/', include(router.urls)),
]

