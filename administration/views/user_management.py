from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from django.contrib.auth import get_user_model
from administration.serializers import AdminUserListSerializer, AdminUserDetailSerializer
from notifications.utils import send_push_notification

User = get_user_model()

class AdminUserListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminUserListSerializer

    def get_queryset(self):
        queryset = User.objects.all().order_by('-date_joined')
        role = self.request.query_params.get('role')
        is_blocked = self.request.query_params.get('is_blocked')
        is_approved = self.request.query_params.get('is_approved')
        search = self.request.query_params.get('search')

        if role:
            queryset = queryset.filter(role=role)
        if is_blocked is not None:
            queryset = queryset.filter(is_blocked=is_blocked.lower() == 'true')
        if is_approved is not None:
            queryset = queryset.filter(is_approved=is_approved.lower() == 'true')
        if search:
            queryset = queryset.filter(
                email__icontains=search) | queryset.filter(
                username__icontains=search) | queryset.filter(
                full_name__icontains=search)
        return queryset

class AdminUserDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminUserDetailSerializer
    queryset = User.objects.all()
    lookup_field = 'id'

class AdminUserBlockToggleView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            user = User.objects.get(id=id)
        except User.DoesNotExist:
            return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        if user.role == 'ADMIN':
            return Response({"message": "Cannot block another admin user"}, status=status.HTTP_400_BAD_REQUEST)

        user.is_blocked = not user.is_blocked
        # Also toggle is_active accordingly if blocking/unblocking
        user.is_active = not user.is_blocked
        user.save()

        action = "blocked" if user.is_blocked else "unblocked"
        return Response({
            "message": f"User successfully {action}",
            "user": AdminUserListSerializer(user).data
        }, status=status.HTTP_200_OK)

class AdminAgentApproveView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            user = User.objects.get(id=id, role='AGENT')
        except User.DoesNotExist:
            return Response({"message": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        user.is_approved = True
        user.save()

        # Send notifications
        try:
            send_push_notification(
                user=user,
                title="Account Approved! 🎉",
                body="Congratulations! Your agent account has been verified and approved by the admin. You can now post property listings.",
                notification_type="NEW_LEAD",
                data={"type": "agent_approval"}
            )
        except Exception as e:
            print(f"Notification error: {e}")

        return Response({
            "message": "Agent approved successfully",
            "user": AdminUserListSerializer(user).data
        }, status=status.HTTP_200_OK)

class AdminAgentRejectView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        try:
            user = User.objects.get(id=id, role='AGENT')
        except User.DoesNotExist:
            return Response({"message": "Agent not found"}, status=status.HTTP_404_NOT_FOUND)

        user.is_approved = False
        user.save()

        return Response({
            "message": "Agent registration rejected/revoked",
            "user": AdminUserListSerializer(user).data
        }, status=status.HTTP_200_OK)
