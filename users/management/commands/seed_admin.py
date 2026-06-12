from django.core.management.base import BaseCommand
from users.models import User


class Command(BaseCommand):
    help = 'Seed the database with an admin user'

    def handle(self, *args, **options):
        email = 'admin@realestate.com'

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'Admin user with email "{email}" already exists. Skipping...'))
            return

        user = User.objects.create_user(
            email=email,
            username='admin',
            password='admin123',
            full_name='System Admin',
            role='ADMIN',
            phone_number='9800000000',
            is_verified=True,
        )
        user.is_staff = True
        user.is_superuser = True
        user.save()

        self.stdout.write(self.style.SUCCESS('Admin user seeded successfully!'))
        self.stdout.write(self.style.SUCCESS(f'  Email:    {email}'))
        self.stdout.write(self.style.SUCCESS(f'  Password: admin123'))
