from django.db import models
from django.conf import settings

class FCMDevice(models.Model):
    DEVICE_TYPE_CHOICES = [
        ('ANDROID', 'Android'),
        ('IOS', 'iOS'),
        ('WEB', 'Web'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='fcm_devices')
    fcm_token = models.CharField(max_length=255, unique=True)
    device_type = models.CharField(max_length=10, choices=DEVICE_TYPE_CHOICES, default='ANDROID')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Device for {self.user.username} ({self.device_type})"

class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('PRICE_DROP', 'Price Drop'),
        ('BOOKING_CONFIRMATION', 'Booking Confirmation'),
        ('BOOKING_REQUEST', 'Booking Request'),
        ('NEW_LEAD', 'New Lead'),
        ('PROPERTY_VIEWED', 'Property Viewed'),
        ('NEW_PROPERTY', 'New Property'),
        ('NEW_MESSAGE', 'New Message'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    body = models.TextField()
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPE_CHOICES)
    
    # Payload for routing/deep-linking (e.g. { "booking_id": 5, "room_id": 2 })
    data = models.JSONField(blank=True, null=True)
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username} ({self.notification_type})"
