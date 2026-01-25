from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import Vendor, VendorService, VendorAvailability, VendorReview
from .serializers import VendorSerializer, VendorListSerializer, VendorServiceSerializer, VendorReviewSerializer, VendorAvailabilitySerializer


class VendorListView(generics.ListCreateAPIView):
    queryset = Vendor.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return VendorListSerializer
        return VendorSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class VendorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Vendor.objects.filter(is_active=True)
    serializer_class = VendorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_update(self, serializer):
        vendor = self.get_object()
        if vendor.owner != self.request.user:
            raise permissions.PermissionDenied("You can only edit your own vendor profile.")
        serializer.save()


class VendorSearchView(generics.ListAPIView):
    serializer_class = VendorListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Vendor.objects.filter(is_active=True)
        search_query = self.request.query_params.get('q', '')
        vendor_type = self.request.query_params.get('type', '')
        city = self.request.query_params.get('city', '')
        min_price = self.request.query_params.get('min_price', '')
        max_price = self.request.query_params.get('max_price', '')

        if search_query:
            queryset = queryset.filter(
                Q(business_name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(city__icontains=search_query)
            )

        if vendor_type:
            queryset = queryset.filter(vendor_type=vendor_type)

        if city:
            queryset = queryset.filter(city__icontains=city)

        if min_price:
            try:
                min_price = float(min_price)
                queryset = queryset.filter(starting_price__gte=min_price)
            except ValueError:
                pass

        if max_price:
            try:
                max_price = float(max_price)
                queryset = queryset.filter(starting_price__lte=max_price)
            except ValueError:
                pass

        return queryset


class VendorServiceView(generics.ListCreateAPIView):
    serializer_class = VendorServiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        vendor_id = self.kwargs['vendor_id']
        return VendorService.objects.filter(vendor_id=vendor_id, is_active=True)

    def perform_create(self, serializer):
        vendor_id = self.kwargs['vendor_id']
        vendor = get_object_or_404(Vendor, id=vendor_id, owner=self.request.user)
        serializer.save(vendor=vendor)


class VendorAvailabilityView(generics.ListCreateAPIView):
    serializer_class = VendorAvailabilitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        vendor_id = self.kwargs['vendor_id']
        return VendorAvailability.objects.filter(vendor_id=vendor_id)

    def perform_create(self, serializer):
        vendor_id = self.kwargs['vendor_id']
        vendor = get_object_or_404(Vendor, id=vendor_id, owner=self.request.user)
        serializer.save(vendor=vendor)


class VendorReviewView(generics.ListCreateAPIView):
    serializer_class = VendorReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        vendor_id = self.kwargs['vendor_id']
        return VendorReview.objects.filter(vendor_id=vendor_id)

    def perform_create(self, serializer):
        vendor_id = self.kwargs['vendor_id']
        vendor = get_object_or_404(Vendor, id=vendor_id)
        serializer.save(reviewer=self.request.user, vendor=vendor)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_featured_vendors(request):
    vendors = Vendor.objects.filter(is_active=True, is_featured=True)[:6]
    serializer = VendorListSerializer(vendors, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_vendor_types(request):
    vendor_types = [
        {'value': 'photographer', 'label': 'Photographer'},
        {'value': 'videographer', 'label': 'Videographer'},
        {'value': 'caterer', 'label': 'Caterer'},
        {'value': 'florist', 'label': 'Florist'},
        {'value': 'dj', 'label': 'DJ/Music'},
        {'value': 'decorator', 'label': 'Decorator'},
        {'value': 'planner', 'label': 'Wedding Planner'},
        {'value': 'makeup_artist', 'label': 'Makeup Artist'},
        {'value': 'tailor', 'label': 'Tailor/Dressmaker'},
        {'value': 'other', 'label': 'Other'},
    ]
    return Response(vendor_types)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_vendor_availability(request, vendor_id):
    vendor = get_object_or_404(Vendor, id=vendor_id)
    date = request.data.get('date')
    start_time = request.data.get('start_time')
    end_time = request.data.get('end_time')

    if not all([date, start_time, end_time]):
        return Response({'error': 'Date, start time, and end time are required'}, status=status.HTTP_400_BAD_REQUEST)

    availability = VendorAvailability.objects.filter(
        vendor=vendor,
        date=date,
        is_available=True
    ).first()

    if availability:
        return Response({'available': True, 'availability': VendorAvailabilitySerializer(availability).data})
    else:
        return Response({'available': False, 'message': 'Vendor is not available for the selected date'})
