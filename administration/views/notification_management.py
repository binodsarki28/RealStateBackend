from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from django.contrib.auth import get_user_model
from notifications.models import Notification
from administration.serializers import (
    AdminNotificationSerializer, SendNotificationSerializer, BroadcastNotificationSerializer
)
from notifications.utils import send_push_notification

User = get_user_model()

class AdminNotificationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminNotificationSerializer
    queryset = Notification.objects.all().order_by('-created_at')

class AdminNotificationSendView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request):
        serializer = SendNotificationSerializer(data=request.data)
        if serializer.is_valid():
            user_id = serializer.validated_data['user_id']
            title = serializer.validated_data['title']
            body = serializer.validated_data['body']
            notif_type = serializer.validated_data['notification_type']

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

            result = send_push_notification(
                user=user,
                title=title,
                body=body,
                notification_type=notif_type,
                data={"sent_by": "admin"}
            )
            return Response({
                "message": "Notification dispatched successfully",
                "result": result
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AdminNotificationBroadcastView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request):
        serializer = BroadcastNotificationSerializer(data=request.data)
        if serializer.is_valid():
            title = serializer.validated_data['title']
            body = serializer.validated_data['body']
            target_role = serializer.validated_data['target_role']
            notif_type = serializer.validated_data['notification_type']

            users = User.objects.all()
            if target_role != 'ALL':
                users = users.filter(role=target_role)

            success_count = 0
            for user in users:
                try:
                    send_push_notification(
                        user=user,
                        title=title,
                        body=body,
                        notification_type=notif_type,
                        data={"sent_by": "admin", "broadcast": "true"}
                    )
                    success_count += 1
                except Exception as e:
                    print(f"Broadcast failure to user {user.id}: {e}")

            return Response({
                "message": f"Broadcast complete. Dispatched to {success_count} users.",
                "total_target_users": users.count()
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
