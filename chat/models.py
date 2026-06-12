from django.db import models
from django.conf import settings
from properties.models import Property
from bookings.models import Booking

class ChatRoom(models.Model):
    property = models.ForeignKey(Property, on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_rooms')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='buyer_chats')
    agent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='agent_chats')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # A buyer can have one chat session per agent per property
        unique_together = ('buyer', 'agent', 'property')
        ordering = ['-updated_at']

    def __str__(self):
        prop_title = self.property.title if self.property else "General Query"
        return f"Chat between {self.buyer.full_name or self.buyer.username} & {self.agent.full_name or self.agent.username} re: {prop_title}"

class ChatMessage(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('TEXT', 'Text'),
        ('IMAGE', 'Image'),
        ('DOCUMENT', 'Document'),
        ('MAKE_OFFER', 'Make Offer'),
        ('SCHEDULE_VISIT', 'Schedule Visit'),
    ]

    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPE_CHOICES, default='TEXT')
    content = models.TextField() # Text content, or description of offer/visit
    
    # Media/Attachments
    attachment_url = models.URLField(max_length=500, blank=True, null=True)
    
    # Quick Action Metadata (Optional fields for special message types)
    offered_price = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True) # for MAKE_OFFER
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, blank=True, null=True, related_name='chat_messages') # for SCHEDULE_VISIT
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"From {self.sender.username} in Room {self.room.id} ({self.message_type})"
