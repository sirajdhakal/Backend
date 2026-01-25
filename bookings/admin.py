from django.contrib import admin
from django import forms
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Booking, BookingService, Payment, Message


class BookingServiceInline(admin.TabularInline):
    """Inline admin for booking services."""
    model = BookingService
    extra = 0
    fields = ('service_name', 'service_description', 'quantity', 'unit_price', 'total_price')
    readonly_fields = ('total_price',)
    ordering = ('service_name',)


class PaymentInline(admin.TabularInline):
    """Inline admin for booking payments."""
    model = Payment
    extra = 0
    fields = ('amount', 'payment_method', 'payment_status', 'transaction_id', 'payment_date', 'notes')
    readonly_fields = ('payment_date',)
    ordering = ('-payment_date',)


class MessageInline(admin.TabularInline):
    """Inline admin for booking messages."""
    model = Message
    extra = 0
    fields = ('sender', 'recipient', 'message_type', 'subject', 'content', 'is_read', 'sent_date')
    readonly_fields = ('sent_date',)
    ordering = ('-sent_date',)
    can_delete = False
    max_num = 0  # Don't allow adding messages from booking admin


class BookingAdminForm(forms.ModelForm):
    """Custom form for Booking admin."""

    class Meta:
        model = Booking
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter venue/vendor choices based on booking type
        if self.instance and self.instance.booking_type == 'venue':
            self.fields['venue'].queryset = self.fields['venue'].queryset.filter(is_active=True)
            self.fields['vendor'].queryset = self.fields['vendor'].queryset.none()
        elif self.instance and self.instance.booking_type == 'vendor':
            self.fields['vendor'].queryset = self.fields['vendor'].queryset.filter(is_active=True)
            self.fields['venue'].queryset = self.fields['venue'].queryset.none()


class BookingAdmin(admin.ModelAdmin):
    """Admin for Booking model."""

    form = BookingAdminForm
    inlines = [BookingServiceInline, PaymentInline, MessageInline]

    # List display
    list_display = ('id', 'client', 'booking_type', 'get_service_name', 'event_date',
                   'total_price', 'status', 'deposit_paid', 'booking_date')
    list_filter = ('booking_type', 'status', 'event_date', 'booking_date', 'deposit_paid')
    search_fields = ('client__username', 'client__email', 'venue__name', 'vendor__business_name')
    ordering = ('-booking_date',)

    # Fieldsets for better organization
    fieldsets = (
        (_('Booking Information'), {
            'fields': ('client', 'booking_type', 'venue', 'vendor')
        }),
        (_('Event Details'), {
            'fields': ('event_date', 'event_start_time', 'event_end_time',
                      'guest_count', 'event_type')
        }),
        (_('Pricing'), {
            'fields': ('base_price', 'additional_fees', 'total_price', 'deposit_amount', 'deposit_paid')
        }),
        (_('Status & Dates'), {
            'fields': ('status', 'booking_date', 'confirmed_date', 'cancelled_date')
        }),
        (_('Additional Information'), {
            'fields': ('special_requests', 'notes'),
            'classes': ('collapse',)
        }),
        (_('Payment Information'), {
            'fields': ('payment_method', 'payment_status'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('booking_date', 'confirmed_date', 'cancelled_date')

    # Custom actions
    actions = ['confirm_bookings', 'cancel_bookings', 'mark_deposit_paid', 'mark_completed']

    def confirm_bookings(self, request, queryset):
        queryset.filter(status='pending').update(status='confirmed')
        self.message_user(request, f"{queryset.filter(status='confirmed').count()} booking(s) confirmed.")
    confirm_bookings.short_description = "Confirm selected pending bookings"

    def cancel_bookings(self, request, queryset):
        queryset.exclude(status='completed').update(status='cancelled')
        self.message_user(request, f"{queryset.filter(status='cancelled').count()} booking(s) cancelled.")
    cancel_bookings.short_description = "Cancel selected bookings"

    def mark_deposit_paid(self, request, queryset):
        queryset.update(deposit_paid=True)
        self.message_user(request, f"Deposit marked as paid for {queryset.count()} booking(s).")
    mark_deposit_paid.short_description = "Mark deposit as paid"

    def mark_completed(self, request, queryset):
        queryset.filter(status='confirmed').update(status='completed')
        self.message_user(request, f"{queryset.filter(status='completed').count()} booking(s) marked as completed.")
    mark_completed.short_description = "Mark selected confirmed bookings as completed"

    # Custom methods for list display
    def get_service_name(self, obj):
        if obj.booking_type == 'venue' and obj.venue:
            return obj.venue.name
        elif obj.booking_type == 'vendor' and obj.vendor:
            return obj.vendor.business_name
        return "N/A"
    get_service_name.short_description = "Service"
    get_service_name.admin_order_field = 'venue__name'

    # Color coding for status
    def status_colored(self, obj):
        colors = {
            'pending': 'orange',
            'confirmed': 'green',
            'cancelled': 'red',
            'completed': 'blue',
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.status, 'black'),
            obj.get_status_display()
        )
    status_colored.short_description = "Status"


class BookingServiceAdmin(admin.ModelAdmin):
    """Admin for BookingService model."""

    list_display = ('booking', 'service_name', 'quantity', 'unit_price', 'total_price')
    list_filter = ('booking__status', 'booking__booking_type')
    search_fields = ('service_name', 'booking__client__username', 'booking__venue__name')
    ordering = ('-booking__created_at', 'service_name')

    fieldsets = (
        (_('Booking Information'), {
            'fields': ('booking',)
        }),
        (_('Service Details'), {
            'fields': ('service_name', 'service_description', 'quantity', 'unit_price', 'total_price')
        }),
    )

    readonly_fields = ('total_price',)


class PaymentAdmin(admin.ModelAdmin):
    """Admin for Payment model."""

    list_display = ('booking', 'amount', 'payment_method', 'payment_status', 'payment_date')
    list_filter = ('payment_method', 'payment_status', 'payment_date')
    search_fields = ('booking__client__username', 'transaction_id', 'booking__venue__name')
    ordering = ('-payment_date',)

    fieldsets = (
        (_('Payment Information'), {
            'fields': ('booking', 'amount', 'payment_method', 'payment_status')
        }),
        (_('Transaction Details'), {
            'fields': ('transaction_id', 'payment_date', 'notes')
        }),
    )

    readonly_fields = ('payment_date',)

    # Custom actions
    actions = ['mark_completed', 'mark_failed']

    def mark_completed(self, request, queryset):
        queryset.filter(payment_status='pending').update(payment_status='completed')
        self.message_user(request, f"{queryset.filter(payment_status='completed').count()} payment(s) marked as completed.")
    mark_completed.short_description = "Mark selected payments as completed"

    def mark_failed(self, request, queryset):
        queryset.exclude(payment_status='completed').update(payment_status='failed')
        self.message_user(request, f"{queryset.filter(payment_status='failed').count()} payment(s) marked as failed.")
    mark_failed.short_description = "Mark selected payments as failed"


class MessageAdmin(admin.ModelAdmin):
    """Admin for Message model."""

    list_display = ('sender', 'recipient', 'booking', 'message_type', 'subject', 'is_read', 'sent_date')
    list_filter = ('message_type', 'is_read', 'sent_date')
    search_fields = ('sender__username', 'recipient__username', 'subject', 'content')
    ordering = ('-sent_date',)

    fieldsets = (
        (_('Message Information'), {
            'fields': ('sender', 'recipient', 'booking', 'message_type', 'subject', 'content')
        }),
        (_('Status'), {
            'fields': ('is_read', 'sent_date')
        }),
    )

    readonly_fields = ('sent_date',)

    # Custom actions
    actions = ['mark_as_read', 'mark_as_unread']

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
        self.message_user(request, f"{queryset.count()} message(s) marked as read.")
    mark_as_read.short_description = "Mark selected messages as read"

    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
        self.message_user(request, f"{queryset.count()} message(s) marked as unread.")
    mark_as_unread.short_description = "Mark selected messages as unread"


# Register models
admin.site.register(Booking, BookingAdmin)
admin.site.register(BookingService, BookingServiceAdmin)
admin.site.register(Payment, PaymentAdmin)
admin.site.register(Message, MessageAdmin)
