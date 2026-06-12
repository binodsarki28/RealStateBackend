from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Booking
from .serializers import BookingSerializer, BookingCreateSerializer
from users.permissions import IsAgent
from properties.views import PropertyPagination
from notifications.utils import send_push_notification

class BookingRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BookingCreateSerializer(data=request.data)
        if serializer.is_valid():
            property_obj = serializer.validated_data['property']
            
            # VALIDATION: Owner cannot book their own property
            if property_obj.owner == request.user:
                return Response({
                    "message": "You cannot request a visit for your own property."
                }, status=status.HTTP_400_BAD_REQUEST)

            booking = serializer.save(user=request.user)
            
            # Trigger Push Notification to Property Owner (Agent)
            try:
                send_push_notification(
                    user=property_obj.owner,
                    title="New Visit Request",
                    body=f"{request.user.full_name or request.user.username} has requested a visit for '{property_obj.title}'.",
                    notification_type="BOOKING_REQUEST",
                    data={"booking_id": booking.id, "property_id": property_obj.id}
                )
            except Exception as e:
                print(f"Error sending booking request push notification: {e}")

            return Response({
                "message": "Visit request sent successfully",
                "booking": serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserBookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PropertyPagination

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by('-created_at')

class AgentBookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated, IsAgent]
    pagination_class = PropertyPagination

    def get_queryset(self):
        return Booking.objects.filter(property__owner=self.request.user).order_by('-created_at')

class BookingStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAgent]

    def patch(self, request, booking_id):
        try:
            booking = Booking.objects.get(id=booking_id, property__owner=request.user)
        except Booking.DoesNotExist:
            return Response({
                "message": "Booking not found or you don't have permission"
            }, status=status.HTTP_404_NOT_FOUND)

        status_val = request.data.get('status')
        if status_val not in ['ACCEPTED', 'REJECTED', 'COMPLETED', 'CANCELLED']:
            return Response({
                "message": "Invalid status"
            }, status=status.HTTP_400_BAD_REQUEST)

        booking.status = status_val
        booking.save()
        
        # Trigger Push Notification to Buyer/User
        try:
            send_push_notification(
                user=booking.user,
                title=f"Visit Booking {status_val.capitalize()}",
                body=f"Your visit request for '{booking.property.title}' has been {status_val.lower()}.",
                notification_type="BOOKING_CONFIRMATION",
                data={"booking_id": booking.id, "property_id": booking.property.id}
            )
        except Exception as e:
            print(f"Error sending booking update push notification: {e}")
        
        return Response({
            "message": f"Booking status updated to {status_val}",
            "booking": BookingSerializer(booking).data
        }, status=status.HTTP_200_OK)

class UserCancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, booking_id):
        try:
            booking = Booking.objects.get(id=booking_id, user=request.user)
        except Booking.DoesNotExist:
            return Response({
                "message": "Booking not found"
            }, status=status.HTTP_404_NOT_FOUND)

        if booking.status not in ['PENDING', 'ACCEPTED']:
            return Response({
                "message": f"Cannot cancel booking with status: {booking.status}"
            }, status=status.HTTP_400_BAD_REQUEST)

        booking.status = 'CANCELLED'
        booking.save()
        
        return Response({
            "message": "Booking cancelled successfully",
            "booking": BookingSerializer(booking).data
        }, status=status.HTTP_200_OK)
