from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Booking(models.Model):
    BOOKING_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    BOOKING_TYPE_CHOICES = [
        ('venue', 'Venue'),
        ('vendor', 'Vendor'),
    ]

    # Client information
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')

    # Booking details
    booking_type = models.CharField(max_length=10, choices=BOOKING_TYPE_CHOICES)
    venue = models.ForeignKey('venues.Venue', on_delete=models.CASCADE, blank=True, null=True)
    vendor = models.ForeignKey('vendors.Vendor', on_delete=models.CASCADE, blank=True, null=True)

    # Event details
    event_date = models.DateField()
    event_start_time = models.TimeField()
    event_end_time = models.TimeField()
    guest_count = models.PositiveIntegerField()
    event_type = models.CharField(max_length=100, default='Wedding')

    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    additional_fees = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    deposit_paid = models.BooleanField(default=False)

    # Status and dates
    status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default='pending')
    booking_date = models.DateTimeField(auto_now_add=True)
    confirmed_date = models.DateTimeField(blank=True, null=True)
    cancelled_date = models.DateTimeField(blank=True, null=True)

    # Additional information
    special_requests = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    # Payment information
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    payment_status = models.CharField(max_length=20, default='pending')

    def __str__(self):
        if self.booking_type == 'venue':
            service_name = self.venue.name if self.venue else 'Unknown Venue'
        else:
            service_name = self.vendor.business_name if self.vendor else 'Unknown Vendor'

        return f"{self.client.username} - {service_name} ({self.event_date})"

    class Meta:
        ordering = ['-booking_date']


class BookingService(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='services')
    service_name = models.CharField(max_length=200)
    service_description = models.TextField(blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.service_name} - {self.booking}"


class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('paypal', 'PayPal'),
        ('cash', 'Cash'),
        ('check', 'Check'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Payment for {self.booking} - ${self.amount}"

    class Meta:
        ordering = ['-payment_date']


class Message(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('inquiry', 'Inquiry'),
        ('booking_request', 'Booking Request'),
        ('confirmation', 'Confirmation'),
        ('update', 'Update'),
        ('cancellation', 'Cancellation'),
        ('review', 'Review'),
    ]

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, blank=True, null=True, related_name='messages')
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPE_CHOICES, default='inquiry')
    subject = models.CharField(max_length=200)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    sent_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"

    class Meta:
        ordering = ['-sent_date']
