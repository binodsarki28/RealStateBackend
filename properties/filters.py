import django_filters
from .models import Property

class PropertyFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    
    city = django_filters.CharFilter(field_name="location__city", lookup_expr='icontains')
    area = django_filters.CharFilter(field_name="location__area", lookup_expr='icontains')
    
    bedrooms = django_filters.NumberFilter(field_name="specification__bedrooms", lookup_expr='exact')
    bathrooms = django_filters.NumberFilter(field_name="specification__bathrooms", lookup_expr='exact')
    
    property_type = django_filters.CharFilter(field_name="property_type", lookup_expr='exact')
    listing_type = django_filters.CharFilter(field_name="listing_type", lookup_expr='exact')
    
    # Filter for multiple features
    feature_ids = django_filters.BaseInFilter(field_name="features__id", lookup_expr='in')

    class Meta:
        model = Property
        fields = [
            'property_type', 'listing_type', 'status', 'negotiable',
            'city', 'area', 'bedrooms', 'bathrooms', 'min_price', 'max_price', 'feature_ids'
        ]
