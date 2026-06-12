import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'realstatebackend.settings')
django.setup()

from properties.models import PropertyFeature

features = [
    {"name": "Swimming Pool", "icon": "pool"},
    {"name": "Parking", "icon": "local_parking"},
    {"name": "Gym", "icon": "fitness_center"},
    {"name": "WiFi", "icon": "wifi"},
    {"name": "Garden", "icon": "park"},
    {"name": "Security", "icon": "security"},
    {"name": "Air Conditioning", "icon": "ac_unit"},
    {"name": "Backup Generator", "icon": "power"},
]

for f in features:
    obj, created = PropertyFeature.objects.get_or_create(name=f['name'], defaults={'icon': f['icon']})
    if created:
        print(f"Created feature: {f['name']}")
    else:
        print(f"Feature already exists: {f['name']}")

print("Seed completed successfully!")
