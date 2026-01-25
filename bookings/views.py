from rest_framework import generics, status, permissions, serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Booking, BookingService, Payment, Message
from .serializers import BookingSerializer, BookingListSerializer, BookingServiceSerializer, PaymentSerializer, MessageSerializer


class BookingListView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BookingListSerializer
        return BookingSerializer

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'client':
            return Booking.objects.filter(client=user)
        elif user.user_type == 'vendor':
            return Booking.objects.filter(
                Q(venue__owner=user) | Q(vendor__owner=user)
            )
        return Booking.objects.none()

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


class BookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'client':
            return Booking.objects.filter(client=user)
        elif user.user_type == 'vendor':
            return Booking.objects.filter(
                Q(venue__owner=user) | Q(vendor__owner=user)
            )
        return Booking.objects.none()


class BookingServiceView(generics.ListCreateAPIView):
    serializer_class = BookingServiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        booking_id = self.kwargs['booking_id']
        booking = get_object_or_404(Booking, id=booking_id)
        # Check if user has access to this booking
        if (booking.client == self.request.user or
            (booking.venue and booking.venue.owner == self.request.user) or
            (booking.vendor and booking.vendor.owner == self.request.user)):
            return BookingService.objects.filter(booking=booking)
        return BookingService.objects.none()

    def perform_create(self, serializer):
        booking_id = self.kwargs['booking_id']
        booking = get_object_or_404(Booking, id=booking_id, client=self.request.user)
        serializer.save(booking=booking)


class PaymentView(generics.ListCreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        booking_id = self.kwargs['booking_id']
        booking = get_object_or_404(Booking, id=booking_id)
        # Check if user has access to this booking
        if (booking.client == self.request.user or
            (booking.venue and booking.venue.owner == self.request.user) or
            (booking.vendor and booking.vendor.owner == self.request.user)):
            return Payment.objects.filter(booking=booking)
        return Payment.objects.none()

    def perform_create(self, serializer):
        booking_id = self.kwargs['booking_id']
        booking = get_object_or_404(Booking, id=booking_id)
        # Only allow payments for user's own bookings
        if booking.client != self.request.user:
            raise permissions.PermissionDenied("You can only make payments for your own bookings.")
        serializer.save(booking=booking)


class MessageView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        booking_id = self.kwargs.get('booking_id')
        if booking_id:
            booking = get_object_or_404(Booking, id=booking_id)
            # Check if user has access to this booking
            if (booking.client == self.request.user or
                (booking.venue and booking.venue.owner == self.request.user) or
                (booking.vendor and booking.vendor.owner == self.request.user)):
                return Message.objects.filter(booking=booking)
        else:
            # Return messages sent or received by the user
            return Message.objects.filter(
                Q(sender=self.request.user) | Q(recipient=self.request.user)
            )
        return Message.objects.none()

    def perform_create(self, serializer):
        booking_id = self.kwargs.get('booking_id')
        if booking_id:
            booking = get_object_or_404(Booking, id=booking_id)
            # Determine recipient based on booking
            if booking.client == self.request.user:
                # Client sending message to vendor/venue owner
                if booking.venue:
                    recipient = booking.venue.owner
                elif booking.vendor:
                    recipient = booking.vendor.owner
                else:
                    raise serializers.ValidationError("No recipient found for this booking.")
            else:
                # Vendor/venue owner sending message to client
                recipient = booking.client

            serializer.save(sender=self.request.user, recipient=recipient, booking=booking)
        else:
            serializer.save(sender=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_booking_status(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    new_status = request.data.get('status')

    # Check permissions
    user = request.user
    if user.user_type == 'client' and booking.client != user:
        return Response({'error': 'You can only update your own bookings'}, status=status.HTTP_403_FORBIDDEN)

    if user.user_type == 'vendor':
        if not ((booking.venue and booking.venue.owner == user) or
                (booking.vendor and booking.vendor.owner == user)):
            return Response({'error': 'You can only update bookings for your services'}, status=status.HTTP_403_FORBIDDEN)

    valid_statuses = ['pending', 'confirmed', 'cancelled', 'completed']
    if new_status not in valid_statuses:
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

    booking.status = new_status
    if new_status == 'confirmed':
        booking.confirmed_date = timezone.now()
    elif new_status == 'cancelled':
        booking.cancelled_date = timezone.now()

    booking.save()

    serializer = BookingSerializer(booking)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_booking_stats(request):
    user = request.user
    if user.user_type == 'client':
        total_bookings = Booking.objects.filter(client=user).count()
        pending_bookings = Booking.objects.filter(client=user, status='pending').count()
        confirmed_bookings = Booking.objects.filter(client=user, status='confirmed').count()
        completed_bookings = Booking.objects.filter(client=user, status='completed').count()
    elif user.user_type == 'vendor':
        total_bookings = Booking.objects.filter(
            Q(venue__owner=user) | Q(vendor__owner=user)
        ).count()
        pending_bookings = Booking.objects.filter(
            Q(venue__owner=user) | Q(vendor__owner=user), status='pending'
        ).count()
        confirmed_bookings = Booking.objects.filter(
            Q(venue__owner=user) | Q(vendor__owner=user), status='confirmed'
        ).count()
        completed_bookings = Booking.objects.filter(
            Q(venue__owner=user) | Q(vendor__owner=user), status='completed'
        ).count()
    else:
        return Response({'error': 'Invalid user type'}, status=status.HTTP_400_BAD_REQUEST)

    return Response({
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'completed_bookings': completed_bookings,
    })
