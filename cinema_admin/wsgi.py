import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cinema_admin.settings")

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()

# Auto-setup on first cold start (Vercel serverless)
try:
    from django.core.management import call_command
    from django.contrib.auth.models import User

    call_command("migrate", "--run-syncdb", verbosity=0)

    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser(
            username="admin",
            email="admin@cinemaadmin.com",
            password="Admin@123Secure",
        )

    # Seed a small dataset if empty
    from analytics.models import Booking
    if Booking.objects.count() == 0:
        call_command("seed_data", "--bookings", "2000", verbosity=0)

except Exception:
    pass
