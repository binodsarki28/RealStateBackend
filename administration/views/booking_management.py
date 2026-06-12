from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from bookings.models import Booking
from administration.serializers import AdminBookingSerializer
from notifications.utils import send_push_notification

class AdminBookingListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminBookingSerializer

    def get_queryset(self):
        queryset = Booking.objects.all().order_by('-created_at')
        status_val = self.request.query_params.get('status')
        property_id = self.request.query_params.get('property_id')
        user_id = self.request.query_params.get('user_id')

        if status_val:
            queryset = queryset.filter(status=status_val)
        if property_id:
            queryset = queryset.filter(property_id=property_id)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        return queryset

class AdminBookingStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            booking = Booking.objects.get(id=id)
        except Booking.DoesNotExist:
            return Response({"message": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)

        status_val = request.data.get('status')
        if status_val not in ['PENDING', 'ACCEPTED', 'REJECTED', 'COMPLETED', 'CANCELLED']:
            return Response({"message": "Invalid status value"}, status=status.HTTP_400_BAD_REQUEST)

        booking.status = status_val
        
        # Reschedule logic (if date or time is passed in payload)
        new_date = request.data.get('visit_date')
        new_time = request.data.get('visit_time')
        if new_date:
            booking.visit_date = new_date
        if new_time:
            booking.visit_time = new_time

        booking.save()

        # Notify buyer/user
        try:
            send_push_notification(
                user=booking.user,
                title="Booking Status Update",
                body=f"Your visit request for '{booking.property.title}' has been marked as {status_val.lower()} by the administration.",
                notification_type="BOOKING_CONFIRMATION",
                data={"booking_id": booking.id, "property_id": booking.property.id}
            )
        except Exception as e:
            print(f"Notification error: {e}")

        # Notify agent/owner
        try:
            send_push_notification(
                user=booking.property.owner,
                title="Booking Status Update (Admin)",
                body=f"Visit request for '{booking.property.title}' by {booking.user.username} has been marked as {status_val.lower()} by the administration.",
                notification_type="BOOKING_REQUEST",
                data={"booking_id": booking.id, "property_id": booking.property.id}
            )
        except Exception as e:
            print(f"Notification error: {e}")

        return Response({
            "message": f"Booking status updated successfully to {status_val}",
            "booking": AdminBookingSerializer(booking).data
        }, status=status.HTTP_200_OK)
