from django.urls import path
from .views import (
    # Dashboard
    AdminDashboardStatsView,
    # User Management
    AdminUserListView, AdminUserDetailView, AdminUserBlockToggleView, AdminAgentApproveView, AdminAgentRejectView,
    # Property Management
    AdminPropertyListView, AdminPropertyApproveView, AdminPropertyRejectView, AdminPropertyFeatureToggleView, AdminPropertyStatusUpdateView, AdminPropertyDeleteView,
    # Category Management
    AdminCategoryListCreateView, AdminCategoryDetailUpdateDeleteView, AdminSubcategoryListCreateView, AdminSubcategoryDetailUpdateDeleteView, AdminFeatureListCreateView, AdminFeatureDetailUpdateDeleteView,
    # Booking Management
    AdminBookingListView, AdminBookingStatusUpdateView,
    # Notification Management
    AdminNotificationListView, AdminNotificationSendView, AdminNotificationBroadcastView,
    # Chat Management
    AdminChatRoomListView, AdminChatMessageListView, AdminChatReportListView, AdminChatReportResolveView, UserChatReportCreateView,
    # Settings Management
    AdminPlatformSettingsListCreateView, AdminPlatformSettingsDetailUpdateDeleteView, AdminSupportedCountryListCreateView, AdminSupportedCountryDetailUpdateDeleteView, AdminSupportedCurrencyListCreateView, AdminSupportedCurrencyDetailUpdateDeleteView,
    # Phase 3
    PublicSupportedCountryListView, AIRecommendationsView
)

urlpatterns = [
    # Dashboard
    path('dashboard/stats/', AdminDashboardStatsView.as_view(), name='admin-dashboard-stats'),

    # User Management
    path('users/', AdminUserListView.as_view(), name='admin-users-list'),
    path('users/<int:id>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('users/<int:id>/block/', AdminUserBlockToggleView.as_view(), name='admin-user-block-toggle'),
    path('users/<int:id>/approve-agent/', AdminAgentApproveView.as_view(), name='admin-agent-approve'),
    path('users/<int:id>/reject-agent/', AdminAgentRejectView.as_view(), name='admin-agent-reject'),

    # Property Management
    path('properties/', AdminPropertyListView.as_view(), name='admin-properties-list'),
    path('properties/<int:id>/approve/', AdminPropertyApproveView.as_view(), name='admin-property-approve'),
    path('properties/<int:id>/reject/', AdminPropertyRejectView.as_view(), name='admin-property-reject'),
    path('properties/<int:id>/feature/', AdminPropertyFeatureToggleView.as_view(), name='admin-property-feature-toggle'),
    path('properties/<int:id>/status/', AdminPropertyStatusUpdateView.as_view(), name='admin-property-status-update'),
    path('properties/<int:id>/delete/', AdminPropertyDeleteView.as_view(), name='admin-property-delete'),

    # Category Management
    path('categories/', AdminCategoryListCreateView.as_view(), name='admin-categories-list'),
    path('categories/<int:id>/', AdminCategoryDetailUpdateDeleteView.as_view(), name='admin-category-detail'),
    path('subcategories/', AdminSubcategoryListCreateView.as_view(), name='admin-subcategories-list'),
    path('subcategories/<int:id>/', AdminSubcategoryDetailUpdateDeleteView.as_view(), name='admin-subcategory-detail'),
    path('features/', AdminFeatureListCreateView.as_view(), name='admin-features-list'),
    path('features/<int:id>/', AdminFeatureDetailUpdateDeleteView.as_view(), name='admin-feature-detail'),

    # Booking Management
    path('bookings/', AdminBookingListView.as_view(), name='admin-bookings-list'),
    path('bookings/<int:id>/status/', AdminBookingStatusUpdateView.as_view(), name='admin-booking-status-update'),

    # Notification Management
    path('notifications/', AdminNotificationListView.as_view(), name='admin-notifications-list'),
    path('notifications/send/', AdminNotificationSendView.as_view(), name='admin-notification-send'),
    path('notifications/broadcast/', AdminNotificationBroadcastView.as_view(), name='admin-notification-broadcast'),

    # Chat Management
    path('chat/rooms/', AdminChatRoomListView.as_view(), name='admin-chat-rooms-list'),
    path('chat/rooms/<int:room_id>/messages/', AdminChatMessageListView.as_view(), name='admin-chat-messages-list'),
    path('chat/reports/', AdminChatReportListView.as_view(), name='admin-chat-reports-list'),
    path('chat/reports/<int:report_id>/resolve/', AdminChatReportResolveView.as_view(), name='admin-chat-report-resolve'),
    path('chat/reports/create/', UserChatReportCreateView.as_view(), name='user-chat-report-create'),

    # Settings Management
    path('settings/platform/', AdminPlatformSettingsListCreateView.as_view(), name='admin-platform-settings-list'),
    path('settings/platform/<int:id>/', AdminPlatformSettingsDetailUpdateDeleteView.as_view(), name='admin-platform-setting-detail'),
    path('settings/countries/', AdminSupportedCountryListCreateView.as_view(), name='admin-supported-countries-list'),
    path('settings/countries/<int:id>/', AdminSupportedCountryDetailUpdateDeleteView.as_view(), name='admin-supported-country-detail'),
    path('settings/currencies/', AdminSupportedCurrencyListCreateView.as_view(), name='admin-supported-currencies-list'),
    path('settings/currencies/<int:id>/', AdminSupportedCurrencyDetailUpdateDeleteView.as_view(), name='admin-supported-currency-detail'),

    # Phase 3 Public
    path('public/countries/', PublicSupportedCountryListView.as_view(), name='public-countries-list'),
    path('ai/recommendations/', AIRecommendationsView.as_view(), name='ai-recommendations'),
]
