from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from chat.models import ChatRoom, ChatMessage
from administration.models import ChatReport
from administration.serializers import (
    AdminChatRoomSerializer, AdminChatMessageSerializer, ChatReportSerializer, ChatReportCreateSerializer
)

class AdminChatRoomListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminChatRoomSerializer
    queryset = ChatRoom.objects.all().order_by('-updated_at')

class AdminChatMessageListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = AdminChatMessageSerializer

    def get_queryset(self):
        room_id = self.kwargs['room_id']
        return ChatMessage.objects.filter(room_id=room_id).order_by('created_at')

class AdminChatReportListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = ChatReportSerializer
    queryset = ChatReport.objects.all().order_by('-created_at')

class AdminChatReportResolveView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, report_id):
        try:
            report = ChatReport.objects.get(id=report_id)
        except ChatReport.DoesNotExist:
            return Response({"message": "Report not found"}, status=status.HTTP_404_NOT_FOUND)

        status_val = request.data.get('status')
        admin_notes = request.data.get('admin_notes')

        if status_val not in ['PENDING', 'REVIEWED', 'RESOLVED', 'DISMISSED']:
            return Response({"message": "Invalid status value"}, status=status.HTTP_400_BAD_REQUEST)

        report.status = status_val
        if admin_notes:
            report.admin_notes = admin_notes
        report.resolved_by = request.user
        report.save()

        return Response({
            "message": f"Report status updated to {status_val}",
            "report": ChatReportSerializer(report).data
        }, status=status.HTTP_200_OK)

class UserChatReportCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChatReportCreateSerializer(data=request.data)
        if serializer.is_valid():
            report = serializer.save(reporter=request.user)
            return Response({
                "message": "Report submitted successfully",
                "report": ChatReportSerializer(report).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
