from django.urls import path
from . import views

app_name = 'venues'

urlpatterns = [
    path('', views.VenueListView.as_view(), name='venue-list'),
    path('<int:pk>/', views.VenueDetailView.as_view(), name='venue-detail'),
    path('search/', views.VenueSearchView.as_view(), name='venue-search'),
    path('<int:venue_id>/availability/', views.VenueAvailabilityView.as_view(), name='venue-availability'),
    path('<int:venue_id>/reviews/', views.VenueReviewView.as_view(), name='venue-reviews'),
    path('<int:venue_id>/check-availability/', views.check_venue_availability, name='check-availability'),
    path('featured/', views.get_featured_venues, name='featured-venues'),
    path('types/', views.get_venue_types, name='venue-types'),
]