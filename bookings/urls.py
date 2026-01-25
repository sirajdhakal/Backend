from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.BookingListView.as_view(), name='booking-list'),
    path('<int:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('<int:booking_id>/services/', views.BookingServiceView.as_view(), name='booking-services'),
    path('<int:booking_id>/payments/', views.PaymentView.as_view(), name='booking-payments'),
    path('<int:booking_id>/messages/', views.MessageView.as_view(), name='booking-messages'),
    path('<int:booking_id>/update-status/', views.update_booking_status, name='update-booking-status'),
    path('messages/', views.MessageView.as_view(), name='messages'),
    path('stats/', views.get_booking_stats, name='booking-stats'),
]