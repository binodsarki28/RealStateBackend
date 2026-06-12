from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import FCMDevice, Notification
from .serializers import FCMDeviceSerializer, NotificationSerializer
from properties.views import PropertyPagination

class FCMDeviceRegisterView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = FCMDeviceSerializer(data=request.data)
        if serializer.is_valid():
            fcm_token = serializer.validated_data['fcm_token']
            device_type = serializer.validated_data.get('device_type', 'ANDROID')

            # We use update_or_create to re-assign the device token to the logged-in user
            # If this token was previously owned by a logged-out user, it safely reassigns it.
            device, created = FCMDevice.objects.update_or_create(
                fcm_token=fcm_token,
                defaults={
                    'user': request.user,
                    'device_type': device_type
                }
            )

            return Response({
                "message": "Device token registered successfully",
                "created": created,
                "device": FCMDeviceSerializer(device).data
            }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        fcm_token = request.data.get('fcm_token')
        if not fcm_token:
            return Response({"message": "fcm_token is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Retrieve and delete device token
        try:
            device = FCMDevice.objects.get(fcm_token=fcm_token, user=request.user)
            device.delete()
            return Response({"message": "Device deregistered successfully"}, status=status.HTTP_200_OK)
        except FCMDevice.DoesNotExist:
            return Response({"message": "Device token not found or not owned by you"}, status=status.HTTP_404_NOT_FOUND)

class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PropertyPagination

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

class NotificationMarkReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, notification_id):
        notification = get_object_or_404(Notification, id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        
        return Response({
            "message": "Notification marked as read",
            "notification": NotificationSerializer(notification).data
        }, status=status.HTTP_200_OK)

class NotificationMarkAllReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        updated_count = Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({
            "message": f"Successfully marked all ({updated_count}) notifications as read."
        }, status=status.HTTP_200_OK)
