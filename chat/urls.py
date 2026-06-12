from django.urls import path
from . import views

urlpatterns = [
    path('rooms/get-or-create/', views.ChatRoomGetOrCreateView.as_view(), name='chat-room-get-or-create'),
    path('rooms/', views.ChatRoomListView.as_view(), name='chat-room-list'),
    path('rooms/<int:room_id>/messages/', views.ChatMessageListView.as_view(), name='chat-message-list'),
    path('upload/', views.ChatAttachmentUploadView.as_view(), name='chat-attachment-upload'),
]
