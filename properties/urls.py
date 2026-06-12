from django.urls import path
from .views import (
    PropertyListView, PropertyCreateView, PropertyDetailView, 
    PropertyUpdateView, PropertyDeleteView, PropertyFeatureListView,
    AgentPropertyListView, SearchSuggestionsView,
    ToggleFavoriteView, FavoriteListView, PropertyInsightsView
)

urlpatterns = [
    # Favorites
    path('favorites/toggle/<int:property_id>/', ToggleFavoriteView.as_view(), name='toggle-favorite'),
    path('favorites/my-list/', FavoriteListView.as_view(), name='favorite-list'),

    # Search and suggestions
    path('search/suggestions/', SearchSuggestionsView.as_view(), name='search-suggestions'),
    path('insights/<int:property_id>/', PropertyInsightsView.as_view(), name='property-insights'),
    
    # List and Create
    path('list/', PropertyListView.as_view(), name='property-list'),
    path('my-properties/', AgentPropertyListView.as_view(), name='agent-property-list'),
    path('create/', PropertyCreateView.as_view(), name='property-create'),
    
    # Details, Update, Delete
    path('details/<int:property_id>/', PropertyDetailView.as_view(), name='property-detail'),
    path('update/<int:property_id>/', PropertyUpdateView.as_view(), name='property-update'),
    path('delete/<int:property_id>/', PropertyDeleteView.as_view(), name='property-delete'),
    
    # Features
    path('features/', PropertyFeatureListView.as_view(), name='property-features'),
]
