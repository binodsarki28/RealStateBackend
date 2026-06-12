from rest_framework import serializers
from .models import Booking

class BookingSerializer(serializers.ModelSerializer):
    user_name = serializers.ReadOnlyField(source='user.full_name')
    property_title = serializers.ReadOnlyField(source='property.title')
    property_image = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'user_name', 'property', 'property_title', 'property_image',
            'visit_date', 'visit_time', 'status', 'message', 'created_at'
        ]
    
    def get_property_image(self, obj):
        main_image = obj.property.images.filter(is_main=True).first()
        if main_image:
            return main_image.image_url
        first_image = obj.property.images.first()
        return first_image.image_url if first_image else None

class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['property', 'visit_date', 'visit_time', 'message']
