import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'realstatebackend.settings')
django.setup()

with connection.cursor() as cursor:
    # Drop all property related tables
    tables = [
        'properties_viewtracking',
        'properties_favorite',
        'properties_propertyimage',
        'properties_propertyspecification',
        'properties_propertylocation',
        'properties_propertyanalytics',
        'properties_property_features',
        'properties_property',
        'properties_propertyfeature',
    ]
    for table in tables:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            print(f"Dropped {table}")
        except Exception as e:
            print(f"Error dropping {table}: {e}")
    
    # Remove from migrations table
    cursor.execute("DELETE FROM django_migrations WHERE app='properties'")
    print("Cleared properties migrations history")
