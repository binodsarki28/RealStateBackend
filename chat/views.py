from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.shortcuts import get_object_or_404
from .models import ChatRoom, ChatMessage
from .serializers import ChatRoomSerializer, ChatMessageSerializer
from properties.models import Property
from properties.views import PropertyPagination

User = get_user_model()

class ChatRoomGetOrCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        agent_id = request.data.get('agent_id')
        property_id = request.data.get('property_id')

        if not agent_id:
            return Response({"message": "agent_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Retrieve the agent
        agent = get_object_or_404(User, id=agent_id)

        # Owner/Agent cannot start a chat with themselves
        if agent == request.user:
            return Response({"message": "You cannot start a chat with yourself."}, status=status.HTTP_400_BAD_REQUEST)

        # Retrieve the property if provided
        property_obj = None
        if property_id:
            try:
                property_obj = Property.objects.get(id=property_id)
            except Property.DoesNotExist:
                return Response({"message": "Property not found"}, status=status.HTTP_404_NOT_FOUND)

        # Check if chat room already exists (either user can be buyer/agent, but typically requester is buyer)
        # However, to be fully robust and prevent duplicates:
        room = ChatRoom.objects.filter(
            Q(buyer=request.user, agent=agent, property=property_obj) |
            Q(buyer=agent, agent=request.user, property=property_obj)
        ).first()

        created = False
        if not room:
            # Create a new room with requester as buyer, and the other party as agent
            room = ChatRoom.objects.create(
                buyer=request.user,
                agent=agent,
                property=property_obj
            )
            created = True

        serializer = ChatRoomSerializer(room, context={'request': request})
        return Response({
            "message": "Chat room retrieved successfully" if not created else "Chat room created successfully",
            "created": created,
            "room": serializer.data
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class ChatRoomListView(generics.ListAPIView):
    serializer_class = ChatRoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PropertyPagination

    def get_queryset(self):
        user = self.request.user
        # Retrieve rooms where the user is either the buyer or the agent
        return ChatRoom.objects.filter(Q(buyer=user) | Q(agent=user)).order_by('-updated_at')

class ChatMessageListView(generics.ListAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PropertyPagination

    def get_queryset(self):
        room_id = self.kwargs['room_id']
        user = self.request.user
        room = get_object_or_404(ChatRoom, id=room_id)

        # Security: Validate that the user is part of the room
        if room.buyer != user and room.agent != user:
            return ChatMessage.objects.none() # Handled by permission or returns empty

        # Automatically mark all messages sent by the other user in this room as READ
        ChatMessage.objects.filter(room=room, is_read=False).exclude(sender=user).update(is_read=True)

        return ChatMessage.objects.filter(room=room).order_by('created_at')

    def list(self, request, *args, **kwargs):
        room_id = self.kwargs['room_id']
        user = self.request.user
        room = get_object_or_404(ChatRoom, id=room_id)

        if room.buyer != user and room.agent != user:
            return Response({
                "message": "You do not have permission to access this chat room."
            }, status=status.HTTP_403_FORBIDDEN)

        return super().list(request, *args, **kwargs)

class ChatAttachmentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if 'file' not in request.FILES:
            return Response({"message": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = request.FILES['file']
        
        # Save file to Django default storage (Cloudinary is configured)
        file_path = f"chat_attachments/{request.user.id}_{uploaded_file.name}"
        saved_path = default_storage.save(file_path, uploaded_file)
        
        # Get the absolute URL of the uploaded file
        file_url = default_storage.url(saved_path)

        return Response({
            "message": "File uploaded successfully",
            "attachment_url": file_url
        }, status=status.HTTP_201_CREATED)
