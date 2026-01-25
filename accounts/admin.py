from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, VendorProfile, ClientProfile


class CustomUserCreationForm(UserCreationForm):
    """Custom form for creating new users in admin."""

    user_type = forms.ChoiceField(
        choices=CustomUser.USER_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text="Select the type of user account."
    )

    phone_number = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
        help_text="Optional phone number with country code."
    )

    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        help_text="User's date of birth (optional)."
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'user_type')


class CustomUserChangeForm(UserChangeForm):
    """Custom form for editing users in admin."""

    user_type = forms.ChoiceField(
        choices=CustomUser.USER_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text="Select the type of user account."
    )

    phone_number = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
        help_text="Optional phone number with country code."
    )

    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        help_text="User's date of birth (optional)."
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'user_type',
                 'phone_number', 'date_of_birth', 'profile_picture', 'address',
                 'city', 'state', 'country', 'zip_code', 'is_active', 'is_staff',
                 'is_superuser', 'groups', 'user_permissions')


class CustomUserAdmin(UserAdmin):
    """Custom admin for CustomUser model."""

    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser

    # List display
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type',
                   'phone_number', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('user_type', 'is_active', 'is_staff', 'is_superuser',
                  'date_joined', 'groups')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-date_joined',)

    # Fieldsets for add/edit forms
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'user_type',
                      'first_name', 'last_name', 'phone_number', 'date_of_birth'),
        }),
    )

    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        (_('Personal Information'), {
            'fields': ('first_name', 'last_name', 'email', 'user_type', 'phone_number',
                      'date_of_birth', 'profile_picture')
        }),
        (_('Address Information'), {
            'fields': ('address', 'city', 'state', 'country', 'zip_code'),
            'classes': ('collapse',)
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )

    # Custom actions
    actions = ['activate_users', 'deactivate_users', 'make_clients', 'make_vendors']

    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} user(s) activated.")
    activate_users.short_description = "Activate selected users"

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} user(s) deactivated.")
    deactivate_users.short_description = "Deactivate selected users"

    def make_clients(self, request, queryset):
        queryset.update(user_type='client')
        self.message_user(request, f"{queryset.count()} user(s) set as clients.")
    make_clients.short_description = "Set selected users as clients"

    def make_vendors(self, request, queryset):
        queryset.update(user_type='vendor')
        self.message_user(request, f"{queryset.count()} user(s) set as vendors.")
    make_vendors.short_description = "Set selected users as vendors"

    # Custom methods for list display
    def get_queryset(self, request):
        return super().get_queryset(request).select_related()


class VendorProfileAdmin(admin.ModelAdmin):
    """Admin for VendorProfile model."""

    list_display = ('user', 'business_name', 'business_category', 'is_verified',
                   'rating', 'total_reviews')
    list_filter = ('business_category', 'is_verified', 'years_of_experience')
    search_fields = ('user__username', 'user__email', 'business_name', 'business_category',
                    'license_number')
    ordering = ('-user__date_joined',)
    readonly_fields = ('rating', 'total_reviews')

    fieldsets = (
        (_('User Information'), {
            'fields': ('user',)
        }),
        (_('Business Details'), {
            'fields': ('business_name', 'business_description', 'business_category',
                      'license_number', 'years_of_experience', 'website')
        }),
        (_('Contact Information'), {
            'fields': ('phone_number', 'email')
        }),
        (_('Portfolio & Social'), {
            'fields': ('social_media_links',),
            'classes': ('collapse',)
        }),
        (_('Pricing & Status'), {
            'fields': ('starting_price', 'price_range', 'is_verified')
        }),
        (_('Reviews & Ratings'), {
            'fields': ('rating', 'total_reviews'),
            'classes': ('collapse',)
        }),
    )

    # Custom actions
    actions = ['verify_vendors', 'unverify_vendors', 'feature_vendors', 'unfeature_vendors']

    def verify_vendors(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, f"{queryset.count()} vendor(s) verified.")
    verify_vendors.short_description = "Verify selected vendors"

    def unverify_vendors(self, request, queryset):
        queryset.update(is_verified=False)
        self.message_user(request, f"{queryset.count()} vendor(s) unverified.")
    unverify_vendors.short_description = "Unverify selected vendors"

    def feature_vendors(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f"{queryset.count()} vendor(s) featured.")
    feature_vendors.short_description = "Feature selected vendors"

    def unfeature_vendors(self, request, queryset):
        queryset.update(is_featured=False)
        self.message_user(request, f"{queryset.count()} vendor(s) unfeatured.")
    unfeature_vendors.short_description = "Unfeature selected vendors"


class ClientProfileAdmin(admin.ModelAdmin):
    """Admin for ClientProfile model."""

    list_display = ('user', 'wedding_date', 'budget_range', 'get_city', 'get_user_type')
    list_filter = ('wedding_date', 'budget_range', 'wedding_style')
    search_fields = ('user__username', 'user__email', 'wedding_style', 'special_requirements')
    ordering = ('-wedding_date',)

    fieldsets = (
        (_('User Information'), {
            'fields': ('user', 'get_user_type')
        }),
        (_('Wedding Details'), {
            'fields': ('wedding_date', 'budget_range', 'guest_count', 'wedding_style')
        }),
        (_('Contact Information'), {
            'fields': ('get_address', 'get_city', 'get_state', 'get_country', 'get_zip_code'),
            'classes': ('collapse',)
        }),
        (_('Additional Information'), {
            'fields': ('special_requirements',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('get_user_type', 'get_address', 'get_city', 'get_state', 'get_country', 'get_zip_code')

    def get_user_type(self, obj):
        return obj.user.user_type
    get_user_type.short_description = 'User Type'

    def get_address(self, obj):
        return obj.user.address
    get_address.short_description = 'Address'

    def get_city(self, obj):
        return obj.user.city
    get_city.short_description = 'City'

    def get_state(self, obj):
        return obj.user.state
    get_state.short_description = 'State'

    def get_country(self, obj):
        return obj.user.country
    get_country.short_description = 'Country'

    def get_zip_code(self, obj):
        return obj.user.zip_code
    get_zip_code.short_description = 'ZIP Code'


# Register models
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(VendorProfile, VendorProfileAdmin)
admin.site.register(ClientProfile, ClientProfileAdmin)

# Customize admin site
admin.site.site_header = "WedNest Administration"
admin.site.site_title = "WedNest Admin Portal"
admin.site.index_title = "Welcome to WedNest Admin Portal"
