from django.contrib import admin
from .models import FCMDevice, Notification

@admin.register(FCMDevice)
class FCMDeviceAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'device_type', 'created_at')
    search_fields = ('user__username', 'user__email', 'fcm_token')
    list_filter = ('device_type', 'created_at')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'user__email', 'title', 'body')
    list_filter = ('notification_type', 'is_read', 'created_at')
