"""
Creates the admin user with a hashed password.
Admin credentials: username=admin, password=Admin@123Secure
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = "Create admin user with hashed password"

    def handle(self, *args, **options):
        username = "admin"
        password = "Admin@123Secure"
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING("Admin user already exists."))
            return
        user = User.objects.create_superuser(
            username=username,
            email="admin@cinemaadmin.com",
            password=password,
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Admin user created.\n"
                f"  Username : {username}\n"
                f"  Password : {password}\n"
                f"  Password hash : {user.password}"
            )
        )
