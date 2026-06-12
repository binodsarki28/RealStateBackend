from rest_framework import serializers
from .models import FCMDevice, Notification

class FCMDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FCMDevice
        fields = ['id', 'fcm_token', 'device_type']
        read_only_fields = ['id']

    def validate_device_type(self, value):
        choices = [choice[0] for choice in FCMDevice.DEVICE_TYPE_CHOICES]
        if value.upper() not in choices:
            raise serializers.ValidationError(f"Invalid device type. Choose from {choices}")
        return value.upper()

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'body', 'notification_type', 'data', 'is_read', 'created_at']
        read_only_fields = ['id', 'created_at']
