from django.db import models
from django.conf import settings


class PlatformSettings(models.Model):
    """Key-value store for global platform configuration settings."""
    key = models.CharField(max_length=255, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Platform Settings'
        ordering = ['key']

    def __str__(self):
        return f"{self.key} = {self.value}"


class SupportedCountry(models.Model):
    """Countries supported by the platform for multi-country operations."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=5, unique=True)  # ISO 3166-1 alpha-2
    phone_code = models.CharField(max_length=10, blank=True, null=True)
    currency_code = models.CharField(max_length=10, default='NPR')
    flag_emoji = models.CharField(max_length=10, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Supported Countries'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class SupportedCurrency(models.Model):
    """Currencies supported by the platform."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)  # e.g., NPR, USD, INR
    symbol = models.CharField(max_length=10)  # e.g., Rs, $, ₹
    exchange_rate_to_npr = models.DecimalField(max_digits=15, decimal_places=6, default=1.0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Supported Currencies'
        ordering = ['code']

    def __str__(self):
        return f"{self.name} ({self.symbol})"


class ChatReport(models.Model):
    """Reports filed against chat rooms or messages by users."""
    REPORT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REVIEWED', 'Reviewed'),
        ('RESOLVED', 'Resolved'),
        ('DISMISSED', 'Dismissed'),
    ]
    REPORT_REASON_CHOICES = [
        ('SPAM', 'Spam'),
        ('HARASSMENT', 'Harassment'),
        ('INAPPROPRIATE', 'Inappropriate Content'),
        ('FRAUD', 'Fraud/Scam'),
        ('OTHER', 'Other'),
    ]

    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_reports')
    room = models.ForeignKey('chat.ChatRoom', on_delete=models.CASCADE, related_name='reports')
    message = models.ForeignKey('chat.ChatMessage', on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    reason = models.CharField(max_length=20, choices=REPORT_REASON_CHOICES)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=REPORT_STATUS_CHOICES, default='PENDING')
    admin_notes = models.TextField(blank=True, null=True)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report by {self.reporter.username} - Room {self.room.id} ({self.status})"


class AdminActivityLog(models.Model):
    """Audit log for admin actions."""
    ACTION_CHOICES = [
        ('USER_BLOCKED', 'User Blocked'),
        ('USER_UNBLOCKED', 'User Unblocked'),
        ('AGENT_APPROVED', 'Agent Approved'),
        ('AGENT_REJECTED', 'Agent Rejected'),
        ('PROPERTY_APPROVED', 'Property Approved'),
        ('PROPERTY_REJECTED', 'Property Rejected'),
        ('PROPERTY_FEATURED', 'Property Featured'),
        ('PROPERTY_UNFEATURED', 'Property Unfeatured'),
        ('PROPERTY_DELETED', 'Property Deleted'),
        ('BOOKING_STATUS_CHANGED', 'Booking Status Changed'),
        ('NOTIFICATION_SENT', 'Notification Sent'),
        ('BROADCAST_SENT', 'Broadcast Sent'),
        ('SETTINGS_UPDATED', 'Settings Updated'),
        ('CATEGORY_CREATED', 'Category Created'),
        ('CATEGORY_UPDATED', 'Category Updated'),
        ('CATEGORY_DELETED', 'Category Deleted'),
        ('REPORT_RESOLVED', 'Report Resolved'),
    ]

    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='admin_activities')
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    target_type = models.CharField(max_length=50)  # e.g., 'User', 'Property', 'Booking'
    target_id = models.IntegerField()
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Admin Activity Logs'

    def __str__(self):
        return f"{self.admin.username} - {self.action} - {self.target_type}#{self.target_id}"
