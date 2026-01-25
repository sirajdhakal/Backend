from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    path('', views.VendorListView.as_view(), name='vendor-list'),
    path('<int:pk>/', views.VendorDetailView.as_view(), name='vendor-detail'),
    path('search/', views.VendorSearchView.as_view(), name='vendor-search'),
    path('<int:vendor_id>/services/', views.VendorServiceView.as_view(), name='vendor-services'),
    path('<int:vendor_id>/availability/', views.VendorAvailabilityView.as_view(), name='vendor-availability'),
    path('<int:vendor_id>/reviews/', views.VendorReviewView.as_view(), name='vendor-reviews'),
    path('<int:vendor_id>/check-availability/', views.check_vendor_availability, name='check-availability'),
    path('featured/', views.get_featured_vendors, name='featured-vendors'),
    path('types/', views.get_vendor_types, name='vendor-types'),
]