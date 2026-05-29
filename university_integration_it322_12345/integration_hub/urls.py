from django.urls import path
from .views import StudentConsolidatedProfileView

urlpatterns = [
    path('student-profile/<str:student_id>/', StudentConsolidatedProfileView.as_view(), name='consolidated-profile'),
]
