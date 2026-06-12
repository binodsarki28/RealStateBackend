from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from properties.models import Property
from administration.serializers import AdminPropertyListSerializer
from properties.serializers import PropertySerializer
from notifications.utils import send_push_notification

class AdminPropertyListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminPropertyListSerializer

    def get_queryset(self):
        queryset = Property.objects.all().order_by('-created_at')
        status_val = self.request.query_params.get('status')
        approval_status = self.request.query_params.get('approval_status')
        is_featured = self.request.query_params.get('is_featured')
        property_type = self.request.query_params.get('property_type')
        search = self.request.query_params.get('search')

        if status_val:
            queryset = queryset.filter(status=status_val)
        if approval_status:
            queryset = queryset.filter(approval_status=approval_status)
        if is_featured is not None:
            queryset = queryset.filter(is_featured=is_featured.lower() == 'true')
        if property_type:
            queryset = queryset.filter(property_type=property_type)
        if search:
            queryset = queryset.filter(title__icontains=search) | queryset.filter(description__icontains=search)
        return queryset

class AdminPropertyApproveView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            prop = Property.objects.get(id=id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        prop.approval_status = 'APPROVED'
        prop.save()

        # Notify owner
        try:
            send_push_notification(
                user=prop.owner,
                title="Property Approved! 🏠",
                body=f"Your listing '{prop.title}' has been approved by the admin and is now public.",
                notification_type="NEW_PROPERTY",
                data={"property_id": prop.id}
            )
        except Exception as e:
            print(f"Notification error: {e}")

        return Response({
            "message": "Property approved successfully",
            "property": AdminPropertyListSerializer(prop).data
        }, status=status.HTTP_200_OK)

class AdminPropertyRejectView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            prop = Property.objects.get(id=id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        reason = request.data.get('reason', 'No reason provided')
        prop.approval_status = 'REJECTED'
        prop.rejection_reason = reason
        prop.save()

        # Notify owner
        try:
            send_push_notification(
                user=prop.owner,
                title="Property Rejected ⚠️",
                body=f"Your listing '{prop.title}' was not approved: {reason}",
                notification_type="NEW_PROPERTY",
                data={"property_id": prop.id}
            )
        except Exception as e:
            print(f"Notification error: {e}")

        return Response({
            "message": "Property listing rejected",
            "property": AdminPropertyListSerializer(prop).data
        }, status=status.HTTP_200_OK)

class AdminPropertyFeatureToggleView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            prop = Property.objects.get(id=id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        prop.is_featured = not prop.is_featured
        prop.save()

        action = "featured" if prop.is_featured else "unfeatured"
        return Response({
            "message": f"Property listing is now {action}",
            "property": AdminPropertyListSerializer(prop).data
        }, status=status.HTTP_200_OK)

class AdminPropertyStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            prop = Property.objects.get(id=id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        status_val = request.data.get('status')
        if status_val not in ['AVAILABLE', 'SOLD', 'RENTED']:
            return Response({"message": "Invalid status value"}, status=status.HTTP_400_BAD_REQUEST)

        prop.status = status_val
        prop.save()

        return Response({
            "message": f"Property status updated to {status_val}",
            "property": AdminPropertyListSerializer(prop).data
        }, status=status.HTTP_200_OK)

class AdminPropertyDeleteView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, id):
        try:
            prop = Property.objects.get(id=id)
        except Property.DoesNotExist:
            return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        prop.delete()
        return Response({"message": "Property listing deleted successfully"}, status=status.HTTP_200_OK)
