from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsAdmin
from administration.models import PlatformSettings, SupportedCountry, SupportedCurrency
from administration.serializers import (
    PlatformSettingsSerializer, SupportedCountrySerializer, SupportedCurrencySerializer
)

# Platform Settings CRUD
class AdminPlatformSettingsListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PlatformSettingsSerializer
    queryset = PlatformSettings.objects.all().order_by('key')

class AdminPlatformSettingsDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = PlatformSettingsSerializer
    queryset = PlatformSettings.objects.all()
    lookup_field = 'id'

# Supported Countries CRUD
class AdminSupportedCountryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = SupportedCountrySerializer
    queryset = SupportedCountry.objects.all().order_by('name')

class AdminSupportedCountryDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = SupportedCountrySerializer
    queryset = SupportedCountry.objects.all()
    lookup_field = 'id'

# Supported Currencies CRUD
class AdminSupportedCurrencyListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = SupportedCurrencySerializer
    queryset = SupportedCurrency.objects.all().order_by('code')

class AdminSupportedCurrencyDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = SupportedCurrencySerializer
    queryset = SupportedCurrency.objects.all()
    lookup_field = 'id'
