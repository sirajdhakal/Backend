from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('vendor-profile/', views.VendorProfileView.as_view(), name='vendor-profile'),
    path('client-profile/', views.ClientProfileView.as_view(), name='client-profile'),
    path('user-profile/', views.get_user_profile, name='user-profile'),
]