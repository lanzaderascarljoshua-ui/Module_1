from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LibraryRecordViewSet

router = DefaultRouter()
router.register(r'records', LibraryRecordViewSet, basename='library')

urlpatterns = [
    path('', include(router.urls)),
]