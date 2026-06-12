from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer
from .permissions import IsAdmin
from .models import User
from notifications.utils import send_push_notification

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            message = "User registered successfully"
            if user.role == 'AGENT':
                message = "Agent registered successfully. Awaiting admin approval"
            return Response({
                "message": message,
                "user": UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ApproveAgentView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, user_id):
        try:
            user = User.objects.get(id=user_id, role='AGENT')
        except User.DoesNotExist:
            return Response({
                "message": "Agent not found"
            }, status=status.HTTP_404_NOT_FOUND)

        if user.is_approved:
            return Response({
                "message": "Agent is already approved"
            }, status=status.HTTP_400_BAD_REQUEST)

        user.is_approved = True
        user.save()
        
        # Trigger Push Notification to newly approved Agent
        try:
            send_push_notification(
                user=user,
                title="Account Approved! 🎉",
                body="Congratulations! Your agent account has been verified and approved by the admin. You can now post property listings.",
                notification_type="NEW_LEAD", # Triggers alert badge for agent
                data={"type": "agent_approval"}
            )
        except Exception as e:
            print(f"Error sending agent approval push notification: {e}")

        return Response({
            "message": "Agent approved successfully",
            "user": UserSerializer(user).data
        }, status=status.HTTP_200_OK)

class RejectAgentView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, user_id):
        try:
            # only allow rejecting agents who are not yet approved
            user = User.objects.get(id=user_id, role='AGENT', is_approved=False)
        except User.DoesNotExist:
            return Response({
                "message": "Pending agent not found"
            }, status=status.HTTP_404_NOT_FOUND)

        user.delete()
        return Response({
            "message": "Agent rejected. Please apply again."
        }, status=status.HTTP_200_OK)

class PendingAgentsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        pending_agents = User.objects.filter(role='AGENT', is_approved=False)
        serializer = UserSerializer(pending_agents, many=True)
        return Response({
            "message": "Pending agent list fetch successfully.",
            "count": pending_agents.count(),
            "agents": serializer.data
        }, status=status.HTTP_200_OK)
