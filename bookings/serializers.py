from rest_framework import serializers
from .models import Booking, BookingService, Payment, Message


class BookingServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingService
        fields = ['id', 'service_name', 'service_description', 'quantity', 'unit_price', 'total_price']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'amount', 'payment_method', 'payment_status', 'transaction_id', 'payment_date', 'notes']


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'sender_name', 'recipient', 'recipient_name', 'booking', 'message_type', 'subject', 'content', 'is_read', 'sent_date']
        read_only_fields = ['sender', 'sent_date']


class BookingSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    venue_name = serializers.CharField(source='venue.name', read_only=True)
    vendor_name = serializers.CharField(source='vendor.business_name', read_only=True)
    services = BookingServiceSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'client', 'client_name', 'booking_type', 'venue', 'venue_name',
            'vendor', 'vendor_name', 'event_date', 'event_start_time', 'event_end_time',
            'guest_count', 'event_type', 'base_price', 'additional_fees', 'total_price',
            'deposit_amount', 'deposit_paid', 'status', 'booking_date', 'confirmed_date',
            'cancelled_date', 'special_requests', 'notes', 'payment_method', 'payment_status',
            'services', 'payments', 'messages'
        ]
        read_only_fields = ['client', 'booking_date', 'confirmed_date', 'cancelled_date']


class BookingListSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    venue_name = serializers.CharField(source='venue.name', read_only=True)
    vendor_name = serializers.CharField(source='vendor.business_name', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'client_name', 'booking_type', 'venue_name', 'vendor_name',
            'event_date', 'event_start_time', 'event_end_time', 'guest_count',
            'total_price', 'status', 'booking_date'
        ]