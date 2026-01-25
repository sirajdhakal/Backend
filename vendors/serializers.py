from rest_framework import serializers
from .models import Vendor, VendorService, VendorAvailability, VendorReview


class VendorReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)

    class Meta:
        model = VendorReview
        fields = ['id', 'reviewer', 'reviewer_name', 'rating', 'comment', 'service_quality', 'value_for_money', 'created_at', 'updated_at']
        read_only_fields = ['reviewer', 'created_at', 'updated_at']


class VendorServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorService
        fields = ['id', 'name', 'description', 'price', 'duration_hours', 'is_active']


class VendorAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorAvailability
        fields = ['id', 'date', 'is_available', 'booked_by', 'booking_start_time', 'booking_end_time', 'service_type', 'notes']


class VendorSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    services = VendorServiceSerializer(many=True, read_only=True)
    reviews = VendorReviewSerializer(many=True, read_only=True)
    availability = VendorAvailabilitySerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = [
            'id', 'owner', 'owner_name', 'business_name', 'description', 'vendor_type',
            'address', 'city', 'state', 'country', 'zip_code', 'phone_number', 'email',
            'website', 'license_number', 'years_of_experience', 'service_area',
            'minimum_notice_days', 'starting_price', 'price_range', 'portfolio_images',
            'portfolio_videos', 'social_media_links', 'rating', 'total_reviews',
            'is_active', 'is_verified', 'is_featured', 'created_at', 'updated_at',
            'services', 'reviews', 'availability', 'average_rating'
        ]
        read_only_fields = ['owner', 'rating', 'total_reviews', 'created_at', 'updated_at']

    def get_average_rating(self, obj):
        return obj.rating


class VendorListSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = [
            'id', 'business_name', 'vendor_type', 'city', 'state', 'starting_price',
            'rating', 'total_reviews', 'is_featured', 'is_verified', 'owner_name', 'average_rating'
        ]

    def get_average_rating(self, obj):
        return obj.rating