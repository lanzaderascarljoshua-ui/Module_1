from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def api_root_landing(request):
    return Response({
        "message": "Welcome to the University Integration Hub API",
        "available_endpoints": {
            "admin": "/admin/",
            "api_endpoints": "/api/",
            "integration_hub": "/integration/"
        }
    })

urlpatterns = [
    path('', api_root_landing), 
    path('admin/', admin.site.urls),
    path('api/students/', include('student_app.urls')),
    path('api/library/', include('library_app.urls')),
    path('api/payments/', include('payment_app.urls')),
    path('api/hub/', include('integration_hub.urls')),
    path('api/', include('integration_hub.urls')), 
    path('integration/', include('integration_hub.urls')), 
]