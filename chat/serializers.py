from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import ChatRoom, ChatMessage
from bookings.serializers import BookingSerializer

User = get_user_model()

class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'full_name', 'email', 'role']

class ChatMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.ReadOnlyField(source='sender.full_name')
    sender_role = serializers.ReadOnlyField(source='sender.role')
    booking_details = BookingSerializer(source='booking', read_only=True)

    class Meta:
        model = ChatMessage
        fields = [
            'id', 'room', 'sender', 'sender_name', 'sender_role',
            'message_type', 'content', 'attachment_url',
            'offered_price', 'booking', 'booking_details',
            'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'sender', 'is_read', 'created_at']

class ChatRoomSerializer(serializers.ModelSerializer):
    buyer_name = serializers.ReadOnlyField(source='buyer.full_name')
    agent_name = serializers.ReadOnlyField(source='agent.full_name')
    property_title = serializers.ReadOnlyField(source='property.title')
    property_image = serializers.SerializerMethodField()
    other_participant = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id', 'property', 'property_title', 'property_image',
            'buyer', 'buyer_name', 'agent', 'agent_name',
            'other_participant', 'last_message', 'unread_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'buyer', 'created_at', 'updated_at']

    def get_property_image(self, obj):
        if not obj.property:
            return None
        main_image = obj.property.images.filter(is_main=True).first()
        if main_image:
            return main_image.image_url
        first_image = obj.property.images.first()
        return first_image.image_url if first_image else None

    def get_other_participant(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        
        # If the logged-in user is the buyer, the "other" is the agent; and vice versa
        other_user = obj.agent if obj.buyer == request.user else obj.buyer
        return UserMiniSerializer(other_user).data

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        if not last_msg:
            return None
        return {
            'id': last_msg.id,
            'sender_id': last_msg.sender.id,
            'sender_name': last_msg.sender.full_name or last_msg.sender.username,
            'message_type': last_msg.message_type,
            'content': last_msg.content,
            'created_at': last_msg.created_at
        }

    def get_unread_count(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return 0
        return obj.messages.filter(is_read=False).exclude(sender=request.user).count()
