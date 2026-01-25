from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404
from .models import Venue, VenueAvailability, VenueReview
from .serializers import VenueSerializer, VenueListSerializer, VenueReviewSerializer, VenueAvailabilitySerializer


class VenueListView(generics.ListCreateAPIView):
    queryset = Venue.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return VenueListSerializer
        return VenueSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class VenueDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Venue.objects.filter(is_active=True)
    serializer_class = VenueSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        venue = self.get_object()
        if venue.owner != self.request.user:
            raise permissions.PermissionDenied("You can only edit your own venues.")
        serializer.save()


class VenueSearchView(generics.ListAPIView):
    serializer_class = VenueListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Venue.objects.filter(is_active=True)
        search_query = self.request.query_params.get('q', '')
        venue_type = self.request.query_params.get('type', '')
        city = self.request.query_params.get('city', '')
        capacity = self.request.query_params.get('capacity', '')
        min_price = self.request.query_params.get('min_price', '')
        max_price = self.request.query_params.get('max_price', '')

        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(city__icontains=search_query)
            )

        if venue_type:
            queryset = queryset.filter(venue_type=venue_type)

        if city:
            queryset = queryset.filter(city__icontains=city)

        if capacity:
            try:
                capacity = int(capacity)
                queryset = queryset.filter(capacity_max__gte=capacity)
            except ValueError:
                pass

        if min_price:
            try:
                min_price = float(min_price)
                queryset = queryset.filter(price_per_day__gte=min_price)
            except ValueError:
                pass

        if max_price:
            try:
                max_price = float(max_price)
                queryset = queryset.filter(price_per_day__lte=max_price)
            except ValueError:
                pass

        return queryset


class VenueAvailabilityView(generics.ListCreateAPIView):
    serializer_class = VenueAvailabilitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        venue_id = self.kwargs['venue_id']
        return VenueAvailability.objects.filter(venue_id=venue_id)

    def perform_create(self, serializer):
        venue_id = self.kwargs['venue_id']
        venue = get_object_or_404(Venue, id=venue_id, owner=self.request.user)
        serializer.save(venue=venue)


class VenueReviewView(generics.ListCreateAPIView):
    serializer_class = VenueReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        venue_id = self.kwargs['venue_id']
        return VenueReview.objects.filter(venue_id=venue_id)

    def perform_create(self, serializer):
        venue_id = self.kwargs['venue_id']
        venue = get_object_or_404(Venue, id=venue_id)
        serializer.save(reviewer=self.request.user, venue=venue)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_featured_venues(request):
    venues = Venue.objects.filter(is_active=True, is_featured=True)[:6]
    serializer = VenueListSerializer(venues, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_venue_types(request):
    venue_types = [
        {'value': 'banquet_hall', 'label': 'Banquet Hall'},
        {'value': 'hotel', 'label': 'Hotel'},
        {'value': 'garden', 'label': 'Garden'},
        {'value': 'beach', 'label': 'Beach'},
        {'value': 'restaurant', 'label': 'Restaurant'},
        {'value': 'church', 'label': 'Church'},
        {'value': 'other', 'label': 'Other'},
    ]
    return Response(venue_types)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_venue_availability(request, venue_id):
    venue = get_object_or_404(Venue, id=venue_id)
    date = request.data.get('date')
    start_time = request.data.get('start_time')
    end_time = request.data.get('end_time')

    if not all([date, start_time, end_time]):
        return Response({'error': 'Date, start time, and end time are required'}, status=status.HTTP_400_BAD_REQUEST)

    availability = VenueAvailability.objects.filter(
        venue=venue,
        date=date,
        is_available=True
    ).first()

    if availability:
        return Response({'available': True, 'availability': VenueAvailabilitySerializer(availability).data})
    else:
        return Response({'available': False, 'message': 'Venue is not available for the selected date'})
