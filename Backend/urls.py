from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

def api_root(request):
    return JsonResponse({
        "message": "Welcome to WedNest API",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/accounts/",
            "venues": "/api/venues/",
            "vendors": "/api/vendors/",
            "bookings": "/api/bookings/",
            "token": "/api/token/",
            "admin": "/admin/"
        }
    })

urlpatterns = [
    path('', api_root, name='api-root'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('rest_framework.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/accounts/', include('accounts.urls')),
    path('api/venues/', include('venues.urls')),
    path('api/vendors/', include('vendors.urls')),
    path('api/bookings/', include('bookings.urls')),
]
