from rest_framework import serializers
from .models import Venue, VenueAvailability, VenueReview


class VenueReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)

    class Meta:
        model = VenueReview
        fields = ['id', 'reviewer', 'reviewer_name', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['reviewer', 'created_at', 'updated_at']


class VenueAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = VenueAvailability
        fields = ['id', 'date', 'is_available', 'booked_by', 'booking_start_time', 'booking_end_time', 'notes']


class VenueSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    reviews = VenueReviewSerializer(many=True, read_only=True)
    availability = VenueAvailabilitySerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Venue
        fields = [
            'id', 'owner', 'owner_name', 'name', 'description', 'venue_type',
            'address', 'city', 'state', 'country', 'zip_code', 'latitude', 'longitude',
            'capacity_min', 'capacity_max', 'price_per_day', 'price_per_hour',
            'amenities', 'parking_available', 'catering_included', 'alcohol_allowed',
            'music_allowed', 'main_image', 'additional_images', 'rating', 'total_reviews',
            'is_active', 'is_featured', 'created_at', 'updated_at', 'reviews', 'availability', 'average_rating'
        ]
        read_only_fields = ['owner', 'rating', 'total_reviews', 'created_at', 'updated_at']

    def get_average_rating(self, obj):
        return obj.rating


class VenueListSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Venue
        fields = [
            'id', 'name', 'venue_type', 'city', 'state', 'capacity_max',
            'price_per_day', 'main_image', 'rating', 'total_reviews',
            'is_featured', 'owner_name', 'average_rating'
        ]

    def get_average_rating(self, obj):
        return obj.rating