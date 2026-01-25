from django.contrib import admin
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Venue, VenueAvailability, VenueReview


class VenueAvailabilityInline(admin.TabularInline):
    """Inline admin for venue availability."""
    model = VenueAvailability
    extra = 0
    fields = ('date', 'is_available', 'booking_start_time', 'booking_end_time', 'notes')
    ordering = ('date',)


class VenueReviewInline(admin.TabularInline):
    """Inline admin for venue reviews."""
    model = VenueReview
    extra = 0
    readonly_fields = ('reviewer', 'rating', 'comment', 'created_at')
    fields = ('reviewer', 'rating', 'comment', 'created_at')
    ordering = ('-created_at',)
    can_delete = False
    max_num = 0  # Don't allow adding reviews from venue admin


class VenueAdminForm(forms.ModelForm):
    """Custom form for Venue admin."""

    class Meta:
        model = Venue
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields more user-friendly
        self.fields['amenities'].help_text = "Enter amenities as comma-separated values (e.g., WiFi, Parking, Catering)"
        self.fields['additional_images'].help_text = "Enter image URLs as comma-separated values"


class VenueAdmin(admin.ModelAdmin):
    """Admin for Venue model."""

    form = VenueAdminForm
    inlines = [VenueAvailabilityInline, VenueReviewInline]

    # List display
    list_display = ('name', 'owner', 'venue_type', 'city', 'state', 'capacity_max',
                   'price_per_day', 'rating', 'is_featured', 'is_active', 'created_at')
    list_filter = ('venue_type', 'is_active', 'is_featured', 'parking_available',
                  'catering_included', 'alcohol_allowed', 'music_allowed', 'created_at')
    search_fields = ('name', 'owner__username', 'owner__email', 'city', 'state', 'address')
    ordering = ('-created_at',)

    # Fieldsets for better organization
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('owner', 'name', 'description', 'venue_type')
        }),
        (_('Location'), {
            'fields': ('address', 'city', 'state', 'country', 'zip_code', 'latitude', 'longitude')
        }),
        (_('Capacity & Pricing'), {
            'fields': ('capacity_min', 'capacity_max', 'price_per_day', 'price_per_hour')
        }),
        (_('Features & Amenities'), {
            'fields': ('amenities', 'parking_available', 'catering_included',
                      'alcohol_allowed', 'music_allowed'),
            'classes': ('collapse',)
        }),
        (_('Images'), {
            'fields': ('main_image', 'additional_images'),
            'classes': ('collapse',)
        }),
        (_('Status & Ratings'), {
            'fields': ('rating', 'total_reviews', 'is_active', 'is_featured')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('rating', 'total_reviews', 'created_at', 'updated_at')

    # Custom actions
    actions = ['activate_venues', 'deactivate_venues', 'feature_venues', 'unfeature_venues']

    def activate_venues(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} venue(s) activated.")
    activate_venues.short_description = "Activate selected venues"

    def deactivate_venues(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} venue(s) deactivated.")
    deactivate_venues.short_description = "Deactivate selected venues"

    def feature_venues(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f"{queryset.count()} venue(s) featured.")
    feature_venues.short_description = "Feature selected venues"

    def unfeature_venues(self, request, queryset):
        queryset.update(is_featured=False)
        self.message_user(request, f"{queryset.count()} venue(s) unfeatured.")
    unfeature_venues.short_description = "Unfeature selected venues"

    # Custom save method to handle amenities
    def save_model(self, request, obj, form, change):
        if 'amenities' in form.cleaned_data:
            amenities = form.cleaned_data['amenities']
            if isinstance(amenities, str):
                # Convert comma-separated string to list
                obj.amenities = [item.strip() for item in amenities.split(',') if item.strip()]
            else:
                obj.amenities = amenities
        super().save_model(request, obj, form, change)


class VenueAvailabilityAdmin(admin.ModelAdmin):
    """Admin for VenueAvailability model."""

    list_display = ('venue', 'date', 'is_available', 'booked_by', 'booking_start_time', 'booking_end_time')
    list_filter = ('is_available', 'date', 'venue__city', 'venue__venue_type')
    search_fields = ('venue__name', 'booked_by__username', 'notes')
    ordering = ('date', 'venue')

    fieldsets = (
        (_('Venue & Date'), {
            'fields': ('venue', 'date')
        }),
        (_('Availability'), {
            'fields': ('is_available', 'booking_start_time', 'booking_end_time')
        }),
        (_('Booking Information'), {
            'fields': ('booked_by', 'notes')
        }),
    )


class VenueReviewAdmin(admin.ModelAdmin):
    """Admin for VenueReview model."""

    list_display = ('venue', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at', 'venue__city', 'venue__venue_type')
    search_fields = ('venue__name', 'reviewer__username', 'comment')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        (_('Review Information'), {
            'fields': ('venue', 'reviewer', 'rating', 'comment')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Register models
admin.site.register(Venue, VenueAdmin)
admin.site.register(VenueAvailability, VenueAvailabilityAdmin)
admin.site.register(VenueReview, VenueReviewAdmin)
