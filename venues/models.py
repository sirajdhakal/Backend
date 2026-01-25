from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Venue(models.Model):
    VENUE_TYPE_CHOICES = [
        ('banquet_hall', 'Banquet Hall'),
        ('hotel', 'Hotel'),
        ('garden', 'Garden'),
        ('beach', 'Beach'),
        ('restaurant', 'Restaurant'),
        ('church', 'Church'),
        ('other', 'Other'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='venues')
    name = models.CharField(max_length=200)
    description = models.TextField()
    venue_type = models.CharField(max_length=20, choices=VENUE_TYPE_CHOICES)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=10)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)

    # Capacity and pricing
    capacity_min = models.PositiveIntegerField()
    capacity_max = models.PositiveIntegerField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    # Features and amenities
    amenities = models.JSONField(default=list, blank=True)  # List of amenities
    parking_available = models.BooleanField(default=True)
    catering_included = models.BooleanField(default=False)
    alcohol_allowed = models.BooleanField(default=True)
    music_allowed = models.BooleanField(default=True)

    # Images
    main_image = models.ImageField(upload_to='venue_images/')
    additional_images = models.JSONField(default=list, blank=True)  # List of image URLs

    # Ratings and reviews
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)

    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.city}"

    class Meta:
        ordering = ['-created_at']


class VenueAvailability(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='availability')
    date = models.DateField()
    is_available = models.BooleanField(default=True)
    booked_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    booking_start_time = models.TimeField(blank=True, null=True)
    booking_end_time = models.TimeField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ['venue', 'date']
        ordering = ['date']

    def __str__(self):
        return f"{self.venue.name} - {self.date}"


class VenueReview(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['venue', 'reviewer']
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.venue.name}"
