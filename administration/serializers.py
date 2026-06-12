from rest_framework import serializers
from django.contrib.auth import get_user_model
from properties.models import (
    Property, PropertyFeature, PropertyImage, PropertyCategory,
    PropertySubcategory, PropertyLocation, PropertySpecification, PropertyAnalytics
)
from bookings.models import Booking
from notifications.models import Notification
from chat.models import ChatRoom, ChatMessage
from .models import (
    PlatformSettings, SupportedCountry, SupportedCurrency,
    ChatReport, AdminActivityLog
)

User = get_user_model()


# ──────────────────────────────────────────
# Dashboard Serializers
# ──────────────────────────────────────────
class DashboardStatsSerializer(serializers.Serializer):
    total_users = serializers.IntegerField()
    total_agents = serializers.IntegerField()
    total_properties = serializers.IntegerField()
    total_bookings = serializers.IntegerField()
    pending_agents = serializers.IntegerField()
    pending_bookings = serializers.IntegerField()
    featured_properties = serializers.IntegerField()
    total_revenue_properties = serializers.IntegerField()
    active_users = serializers.IntegerField()
    blocked_users = serializers.IntegerField()
    properties_by_type = serializers.DictField()
    bookings_by_status = serializers.DictField()
    recent_registrations = serializers.ListField()
    monthly_property_trend = serializers.ListField()


# ──────────────────────────────────────────
# User Management Serializers
# ──────────────────────────────────────────
class AdminUserListSerializer(serializers.ModelSerializer):
    properties_count = serializers.SerializerMethodField()
    bookings_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'full_name', 'role',
            'phone_number', 'profile_image', 'is_verified', 'is_approved',
            'is_blocked', 'is_active', 'date_joined', 'last_login',
            'properties_count', 'bookings_count'
        ]

    def get_properties_count(self, obj):
        return obj.properties.count()

    def get_bookings_count(self, obj):
        return obj.bookings.count()


class AdminUserDetailSerializer(serializers.ModelSerializer):
    properties_count = serializers.SerializerMethodField()
    bookings_count = serializers.SerializerMethodField()
    total_favorites = serializers.SerializerMethodField()
    recent_properties = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'full_name', 'role',
            'phone_number', 'profile_image', 'is_verified', 'is_approved',
            'is_blocked', 'is_active', 'date_joined', 'last_login',
            'properties_count', 'bookings_count', 'total_favorites',
            'recent_properties'
        ]

    def get_properties_count(self, obj):
        return obj.properties.count()

    def get_bookings_count(self, obj):
        return obj.bookings.count()

    def get_total_favorites(self, obj):
        return obj.favorites.count()

    def get_recent_properties(self, obj):
        properties = obj.properties.all().order_by('-created_at')[:5]
        return [{
            'id': p.id,
            'title': p.title,
            'price': str(p.price),
            'status': p.status,
            'created_at': p.created_at.isoformat()
        } for p in properties]


# ──────────────────────────────────────────
# Property Management Serializers
# ──────────────────────────────────────────
class AdminPropertyListSerializer(serializers.ModelSerializer):
    owner_name = serializers.ReadOnlyField(source='owner.full_name')
    owner_email = serializers.ReadOnlyField(source='owner.email')
    location_city = serializers.SerializerMethodField()
    location_area = serializers.SerializerMethodField()
    main_image = serializers.SerializerMethodField()
    views_count = serializers.SerializerMethodField()
    saves_count = serializers.SerializerMethodField()
    bookings_count = serializers.SerializerMethodField()
    category_name = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = Property
        fields = [
            'id', 'title', 'property_type', 'listing_type', 'price',
            'currency', 'status', 'is_featured', 'approval_status',
            'owner', 'owner_name', 'owner_email',
            'location_city', 'location_area', 'main_image',
            'views_count', 'saves_count', 'bookings_count',
            'category_name', 'created_at', 'updated_at'
        ]

    def get_location_city(self, obj):
        try:
            return obj.location.city
        except Exception:
            return None

    def get_location_area(self, obj):
        try:
            return obj.location.area
        except Exception:
            return None

    def get_main_image(self, obj):
        img = obj.images.filter(is_main=True).first()
        if img:
            return img.image_url
        img = obj.images.first()
        return img.image_url if img else None

    def get_views_count(self, obj):
        try:
            return obj.analytics.views_count
        except Exception:
            return 0

    def get_saves_count(self, obj):
        try:
            return obj.analytics.saves_count
        except Exception:
            return 0

    def get_bookings_count(self, obj):
        return obj.bookings.count()


# ──────────────────────────────────────────
# Category Management Serializers
# ──────────────────────────────────────────
class PropertySubcategorySerializer(serializers.ModelSerializer):
    properties_count = serializers.SerializerMethodField()

    class Meta:
        model = PropertySubcategory
        fields = ['id', 'name', 'icon', 'description', 'is_active', 'category', 'properties_count', 'created_at']
        extra_kwargs = {
            'category': {'required': True}
        }

    def get_properties_count(self, obj):
        return obj.properties_in_subcategory.count()


class PropertyCategorySerializer(serializers.ModelSerializer):
    subcategories = PropertySubcategorySerializer(many=True, read_only=True)
    properties_count = serializers.SerializerMethodField()

    class Meta:
        model = PropertyCategory
        fields = ['id', 'name', 'icon', 'description', 'is_active', 'subcategories', 'properties_count', 'created_at']

    def get_properties_count(self, obj):
        return obj.properties_in_category.count()


class PropertyFeatureAdminSerializer(serializers.ModelSerializer):
    properties_count = serializers.SerializerMethodField()

    class Meta:
        model = PropertyFeature
        fields = ['id', 'name', 'icon', 'properties_count']

    def get_properties_count(self, obj):
        return obj.properties.count()


# ──────────────────────────────────────────
# Booking Management Serializers
# ──────────────────────────────────────────
class AdminBookingSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.full_name')
    user_email = serializers.ReadOnlyField(source='user.email')
    property_title = serializers.ReadOnlyField(source='property.title')
    property_owner = serializers.ReadOnlyField(source='property.owner.full_name')
    property_image = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'user_name', 'user_email',
            'property', 'property_title', 'property_owner', 'property_image',
            'visit_date', 'visit_time', 'status', 'message',
            'created_at', 'updated_at'
        ]

    def get_property_image(self, obj):
        main_image = obj.property.images.filter(is_main=True).first()
        if main_image:
            return main_image.image_url
        first_image = obj.property.images.first()
        return first_image.image_url if first_image else None


# ──────────────────────────────────────────
# Notification Management Serializers
# ──────────────────────────────────────────
class AdminNotificationSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.full_name')
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_name', 'user_email',
            'title', 'body', 'notification_type',
            'data', 'is_read', 'created_at'
        ]


class SendNotificationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    title = serializers.CharField(max_length=255)
    body = serializers.CharField()
    notification_type = serializers.ChoiceField(
        choices=[
            ('PRICE_DROP', 'Price Drop'),
            ('BOOKING_CONFIRMATION', 'Booking Confirmation'),
            ('BOOKING_REQUEST', 'Booking Request'),
            ('NEW_LEAD', 'New Lead'),
            ('PROPERTY_VIEWED', 'Property Viewed'),
            ('NEW_PROPERTY', 'New Property'),
            ('NEW_MESSAGE', 'New Message'),
        ],
        default='NEW_LEAD'
    )


class BroadcastNotificationSerializer(serializers.Serializer):
    ROLE_CHOICES = [
        ('ALL', 'All Users'),
        ('USER', 'Users Only'),
        ('AGENT', 'Agents Only'),
    ]
    title = serializers.CharField(max_length=255)
    body = serializers.CharField()
    target_role = serializers.ChoiceField(choices=ROLE_CHOICES, default='ALL')
    notification_type = serializers.ChoiceField(
        choices=[
            ('PRICE_DROP', 'Price Drop'),
            ('BOOKING_CONFIRMATION', 'Booking Confirmation'),
            ('BOOKING_REQUEST', 'Booking Request'),
            ('NEW_LEAD', 'New Lead'),
            ('PROPERTY_VIEWED', 'Property Viewed'),
            ('NEW_PROPERTY', 'New Property'),
            ('NEW_MESSAGE', 'New Message'),
        ],
        default='NEW_LEAD'
    )


# ──────────────────────────────────────────
# Chat Management Serializers
# ──────────────────────────────────────────
class AdminChatRoomSerializer(serializers.ModelSerializer):
    buyer_name = serializers.ReadOnlyField(source='buyer.full_name')
    buyer_email = serializers.ReadOnlyField(source='buyer.email')
    agent_name = serializers.ReadOnlyField(source='agent.full_name')
    agent_email = serializers.ReadOnlyField(source='agent.email')
    property_title = serializers.SerializerMethodField()
    messages_count = serializers.SerializerMethodField()
    reports_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id', 'buyer', 'buyer_name', 'buyer_email',
            'agent', 'agent_name', 'agent_email',
            'property', 'property_title',
            'messages_count', 'reports_count', 'last_message',
            'created_at', 'updated_at'
        ]

    def get_property_title(self, obj):
        return obj.property.title if obj.property else None

    def get_messages_count(self, obj):
        return obj.messages.count()

    def get_reports_count(self, obj):
        return obj.reports.count()

    def get_last_message(self, obj):
        msg = obj.messages.order_by('-created_at').first()
        if msg:
            return {
                'sender': msg.sender.full_name or msg.sender.username,
                'content': msg.content[:100],
                'message_type': msg.message_type,
                'created_at': msg.created_at.isoformat()
            }
        return None


class AdminChatMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.ReadOnlyField(source='sender.full_name')
    sender_email = serializers.ReadOnlyField(source='sender.email')

    class Meta:
        model = ChatMessage
        fields = [
            'id', 'room', 'sender', 'sender_name', 'sender_email',
            'message_type', 'content', 'attachment_url',
            'offered_price', 'is_read', 'created_at'
        ]


class ChatReportSerializer(serializers.ModelSerializer):
    reporter_name = serializers.ReadOnlyField(source='reporter.full_name')
    reporter_email = serializers.ReadOnlyField(source='reporter.email')
    resolved_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ChatReport
        fields = [
            'id', 'reporter', 'reporter_name', 'reporter_email',
            'room', 'message', 'reason', 'description',
            'status', 'admin_notes', 'resolved_by', 'resolved_by_name',
            'created_at', 'updated_at'
        ]

    def get_resolved_by_name(self, obj):
        return obj.resolved_by.full_name if obj.resolved_by else None


class ChatReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatReport
        fields = ['room', 'message', 'reason', 'description']


# ──────────────────────────────────────────
# Settings Serializers
# ──────────────────────────────────────────
class PlatformSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformSettings
        fields = ['id', 'key', 'value', 'description', 'is_active', 'updated_at', 'created_at']


class SupportedCountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportedCountry
        fields = ['id', 'name', 'code', 'phone_code', 'currency_code', 'flag_emoji', 'is_active', 'created_at']


class SupportedCurrencySerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportedCurrency
        fields = ['id', 'name', 'code', 'symbol', 'exchange_rate_to_npr', 'is_active', 'created_at', 'updated_at']


# ──────────────────────────────────────────
# Admin Activity Log Serializer
# ──────────────────────────────────────────
class AdminActivityLogSerializer(serializers.ModelSerializer):
    admin_name = serializers.ReadOnlyField(source='admin.full_name')

    class Meta:
        model = AdminActivityLog
        fields = [
            'id', 'admin', 'admin_name', 'action',
            'target_type', 'target_id', 'description',
            'created_at'
        ]


# ──────────────────────────────────────────
# Phase 3: AI Recommendations Serializer
# ──────────────────────────────────────────
class AIRecommendationSerializer(serializers.Serializer):
    property_id = serializers.IntegerField()
    title = serializers.CharField()
    price = serializers.DecimalField(max_digits=15, decimal_places=2)
    match_score = serializers.FloatField()
    match_reasons = serializers.ListField(child=serializers.CharField())
    image = serializers.URLField(allow_null=True)
