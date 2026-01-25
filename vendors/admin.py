from django.contrib import admin
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Vendor, VendorService, VendorAvailability, VendorReview


class VendorServiceInline(admin.TabularInline):
    """Inline admin for vendor services."""
    model = VendorService
    extra = 1
    fields = ('name', 'description', 'price', 'duration_hours', 'is_active')
    ordering = ('name',)


class VendorAvailabilityInline(admin.TabularInline):
    """Inline admin for vendor availability."""
    model = VendorAvailability
    extra = 0
    fields = ('date', 'is_available', 'booking_start_time', 'booking_end_time', 'service_type', 'notes')
    ordering = ('date',)


class VendorReviewInline(admin.TabularInline):
    """Inline admin for vendor reviews."""
    model = VendorReview
    extra = 0
    readonly_fields = ('reviewer', 'rating', 'comment', 'service_quality', 'value_for_money', 'created_at')
    fields = ('reviewer', 'rating', 'comment', 'service_quality', 'value_for_money', 'created_at')
    ordering = ('-created_at',)
    can_delete = False
    max_num = 0  # Don't allow adding reviews from vendor admin


class VendorAdminForm(forms.ModelForm):
    """Custom form for Vendor admin."""

    class Meta:
        model = Vendor
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields more user-friendly
        self.fields['portfolio_images'].help_text = "Enter image URLs as comma-separated values"
        self.fields['portfolio_videos'].help_text = "Enter video URLs as comma-separated values"
        self.fields['service_area'].help_text = "Cities or regions where services are provided"


class VendorAdmin(admin.ModelAdmin):
    """Admin for Vendor model."""

    form = VendorAdminForm
    inlines = [VendorServiceInline, VendorAvailabilityInline, VendorReviewInline]

    # List display
    list_display = ('business_name', 'owner', 'vendor_type', 'city', 'starting_price',
                   'is_verified', 'rating', 'is_featured', 'is_active', 'created_at')
    list_filter = ('vendor_type', 'is_active', 'is_verified', 'is_featured', 'created_at')
    search_fields = ('business_name', 'owner__username', 'owner__email', 'city', 'vendor_type')
    ordering = ('-created_at',)

    # Fieldsets for better organization
    fieldsets = (
        (_('User Information'), {
            'fields': ('owner',)
        }),
        (_('Business Details'), {
            'fields': ('business_name', 'description', 'vendor_type', 'license_number',
                      'years_of_experience', 'service_area', 'minimum_notice_days')
        }),
        (_('Contact Information'), {
            'fields': ('address', 'city', 'state', 'country', 'zip_code', 'phone_number', 'email', 'website')
        }),
        (_('Pricing'), {
            'fields': ('starting_price', 'price_range')
        }),
        (_('Portfolio'), {
            'fields': ('portfolio_images', 'portfolio_videos'),
            'classes': ('collapse',)
        }),
        (_('Social Media'), {
            'fields': ('social_media_links',),
            'classes': ('collapse',)
        }),
        (_('Status & Ratings'), {
            'fields': ('rating', 'total_reviews', 'is_active', 'is_verified', 'is_featured')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('rating', 'total_reviews', 'created_at', 'updated_at')

    # Custom actions
    actions = ['activate_vendors', 'deactivate_vendors', 'verify_vendors', 'unverify_vendors',
              'feature_vendors', 'unfeature_vendors']

    def activate_vendors(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} vendor(s) activated.")
    activate_vendors.short_description = "Activate selected vendors"

    def deactivate_vendors(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} vendor(s) deactivated.")
    deactivate_vendors.short_description = "Deactivate selected vendors"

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


class VendorServiceAdmin(admin.ModelAdmin):
    """Admin for VendorService model."""

    list_display = ('name', 'vendor', 'price', 'duration_hours', 'is_active')
    list_filter = ('is_active', 'vendor__vendor_type', 'vendor__city')
    search_fields = ('name', 'description', 'vendor__business_name')
    ordering = ('vendor', 'name')

    fieldsets = (
        (_('Service Information'), {
            'fields': ('vendor', 'name', 'description')
        }),
        (_('Pricing & Duration'), {
            'fields': ('price', 'duration_hours')
        }),
        (_('Status'), {
            'fields': ('is_active',)
        }),
    )


class VendorAvailabilityAdmin(admin.ModelAdmin):
    """Admin for VendorAvailability model."""

    list_display = ('vendor', 'date', 'is_available', 'booked_by', 'service_type', 'booking_start_time')
    list_filter = ('is_available', 'date', 'vendor__vendor_type', 'service_type')
    search_fields = ('vendor__business_name', 'booked_by__username', 'service_type', 'notes')
    ordering = ('date', 'vendor')

    fieldsets = (
        (_('Vendor & Date'), {
            'fields': ('vendor', 'date')
        }),
        (_('Availability'), {
            'fields': ('is_available', 'booking_start_time', 'booking_end_time')
        }),
        (_('Booking Information'), {
            'fields': ('booked_by', 'service_type', 'notes')
        }),
    )


class VendorReviewAdmin(admin.ModelAdmin):
    """Admin for VendorReview model."""

    list_display = ('vendor', 'reviewer', 'rating', 'service_quality', 'value_for_money', 'created_at')
    list_filter = ('rating', 'created_at', 'vendor__vendor_type', 'vendor__city')
    search_fields = ('vendor__business_name', 'reviewer__username', 'comment')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (_('Review Information'), {
            'fields': ('vendor', 'reviewer', 'rating', 'comment')
        }),
        (_('Detailed Ratings'), {
            'fields': ('service_quality', 'value_for_money')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Register models
admin.site.register(Vendor, VendorAdmin)
admin.site.register(VendorService, VendorServiceAdmin)
admin.site.register(VendorAvailability, VendorAvailabilityAdmin)
admin.site.register(VendorReview, VendorReviewAdmin)
