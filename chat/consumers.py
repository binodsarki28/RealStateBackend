import json
import asyncio
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import ChatRoom, ChatMessage
from bookings.models import Booking
from notifications.utils import send_push_notification

User = get_user_model()

class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope.get('user')
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_room_{self.room_id}'

        # 1. Reject if user is not authenticated
        if not self.user or self.user.is_anonymous:
            await self.close(code=4001) # Custom close code for unauthorized
            return

        # 2. Check if the user is a participant of the ChatRoom
        self.room = await self.get_room_if_participant(self.room_id, self.user)
        if not self.room:
            await self.close(code=4003) # Forbidden
            return

        # Join the channel room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        # Accept connection
        await self.accept()

    async def disconnect(self, close_code):
        # Leave channel room group
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    # Receive message from WebSocket (Client -> Server)
    async def receive_json(self, content):
        message_type = content.get('message_type', 'TEXT')
        message_text = content.get('content', '')
        attachment_url = content.get('attachment_url')
        offered_price = content.get('offered_price')
        booking_id = content.get('booking_id')

        if not message_text and not attachment_url and not offered_price and not booking_id:
            return # Ignore empty messages

        # Save message to database
        saved_message = await self.save_chat_message(
            room=self.room,
            sender=self.user,
            message_type=message_type,
            content=message_text,
            attachment_url=attachment_url,
            offered_price=offered_price,
            booking_id=booking_id
        )

        # Broadcast the message to the group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': saved_message
            }
        )

        # Trigger background Push Notification to the recipient asynchronously (non-blocking)
        recipient = self.room.agent if self.user.id == self.room.buyer_id else self.room.buyer
        
        # Build preview body depending on type
        body_preview = message_text
        if message_type == 'IMAGE':
            body_preview = "📷 Sent an image"
        elif message_type == 'DOCUMENT':
            body_preview = "📄 Sent a document"
        elif message_type == 'MAKE_OFFER':
            body_preview = f"💰 Made an offer of NPR {offered_price}"
        elif message_type == 'SCHEDULE_VISIT':
            body_preview = "📅 Requested a visit schedule"

        asyncio.create_task(
            asyncio.to_thread(
                send_push_notification,
                user=recipient,
                title=self.user.full_name or self.user.username,
                body=body_preview,
                notification_type="NEW_MESSAGE",
                data={"room_id": self.room.id}
            )
        )

    # Receive message from the group (Server -> Client)
    async def chat_message(self, event):
        message = event['message']

        # Send message to WebSocket
        await self.send_json(message)

    # --- Database Helpers ---

    @database_sync_to_async
    def get_room_if_participant(self, room_id, user):
        try:
            room = ChatRoom.objects.get(id=room_id)
            if room.buyer_id == user.id or room.agent_id == user.id:
                return room
        except ChatRoom.DoesNotExist:
            pass
        return None

    @database_sync_to_async
    def save_chat_message(self, room, sender, message_type, content, attachment_url=None, offered_price=None, booking_id=None):
        booking_obj = None
        if booking_id:
            try:
                booking_obj = Booking.objects.get(id=booking_id)
            except Booking.DoesNotExist:
                pass

        # Create message record
        msg = ChatMessage.objects.create(
            room=room,
            sender=sender,
            message_type=message_type,
            content=content,
            attachment_url=attachment_url,
            offered_price=offered_price,
            booking=booking_obj
        )

        # Touch the room to update updated_at (which helps sorting rooms by last message)
        room.save() # Triggers auto_now update

        # Serialize user fields manually to keep it simple and lightweight
        return {
            'id': msg.id,
            'room_id': room.id,
            'sender_id': sender.id,
            'sender_name': sender.full_name or sender.username,
            'message_type': msg.message_type,
            'content': msg.content,
            'attachment_url': msg.attachment_url,
            'offered_price': str(msg.offered_price) if msg.offered_price else None,
            'booking_id': msg.booking.id if msg.booking else None,
            'is_read': msg.is_read,
            'created_at': msg.created_at.isoformat()
        }
