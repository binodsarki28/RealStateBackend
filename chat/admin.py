from django.contrib import admin
from .models import ChatRoom, ChatMessage

@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'agent', 'property', 'created_at', 'updated_at')
    search_fields = ('buyer__username', 'buyer__email', 'agent__username', 'agent__email', 'property__title')
    list_filter = ('created_at', 'updated_at')

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'room', 'sender', 'message_type', 'is_read', 'created_at')
    search_fields = ('sender__username', 'sender__email', 'content')
    list_filter = ('message_type', 'is_read', 'created_at')
