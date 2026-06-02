"""
Management command to seed 50,000+ bookings for performance testing.
Usage: python manage.py seed_data
"""
import random
from datetime import timedelta, date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction

from analytics.models import Theater, Movie, Showtime, Booking

MOVIES = [
    ("Inception", "Sci-Fi", 148),
    ("The Dark Knight", "Action", 152),
    ("Interstellar", "Sci-Fi", 169),
    ("Parasite", "Thriller", 132),
    ("Avengers: Endgame", "Action", 181),
    ("The Godfather", "Drama", 175),
    ("Pulp Fiction", "Crime", 154),
    ("The Matrix", "Sci-Fi", 136),
    ("Forrest Gump", "Drama", 142),
    ("The Shawshank Redemption", "Drama", 142),
]

THEATERS = [
    ("Cineplex Downtown", "123 Main St", 250),
    ("Megaplex North", "456 North Ave", 300),
    ("Star Cinema East", "789 East Blvd", 200),
    ("Galaxy West", "321 West Rd", 350),
    ("Premiere South", "654 South Lane", 180),
]


class Command(BaseCommand):
    help = "Seed database with sample data (50,000+ bookings)"

    def add_arguments(self, parser):
        parser.add_argument("--bookings", type=int, default=55000)

    def handle(self, *args, **options):
        target = options["bookings"]
        self.stdout.write("Creating theaters and movies...")

        theaters = []
        for name, loc, seats in THEATERS:
            t, _ = Theater.objects.get_or_create(name=name, defaults={"location": loc, "total_seats": seats})
            theaters.append(t)

        movies = []
        for title, genre, dur in MOVIES:
            m, _ = Movie.objects.get_or_create(
                title=title,
                defaults={"genre": genre, "duration_minutes": dur, "release_date": date(2023, 1, 1)},
            )
            movies.append(m)

        self.stdout.write("Creating showtimes...")
        showtimes = []
        base_date = timezone.now() - timedelta(days=90)
        for i in range(200):
            dt = base_date + timedelta(hours=i * 10)
            st, _ = Showtime.objects.get_or_create(
                movie=random.choice(movies),
                theater=random.choice(theaters),
                show_datetime=dt,
                defaults={"price": Decimal(random.choice([8, 10, 12, 15])), "available_seats": 50},
            )
            showtimes.append(st)

        # create regular users
        self.stdout.write("Creating users...")
        users = []
        for i in range(100):
            u, _ = User.objects.get_or_create(username=f"user{i}", defaults={"email": f"user{i}@example.com"})
            users.append(u)

        self.stdout.write(f"Creating {target} bookings in batches...")
        statuses = [Booking.STATUS_CONFIRMED] * 80 + [Booking.STATUS_CANCELLED] * 15 + [Booking.STATUS_PENDING] * 5
        batch_size = 1000
        created = 0
        base_now = timezone.now()

        while created < target:
            batch = []
            for _ in range(min(batch_size, target - created)):
                offset_hours = random.randint(0, 90 * 24)
                booked_at = base_now - timedelta(hours=offset_hours)
                status = random.choice(statuses)
                seats = random.randint(1, 4)
                showtime = random.choice(showtimes)
                amount = showtime.price * seats
                batch.append(Booking(
                    user=random.choice(users),
                    showtime=showtime,
                    seats_booked=seats,
                    total_amount=amount,
                    status=status,
                    booked_at=booked_at,
                    cancelled_at=booked_at + timedelta(hours=1) if status == Booking.STATUS_CANCELLED else None,
                ))
            with transaction.atomic():
                Booking.objects.bulk_create(batch, ignore_conflicts=True)
            created += len(batch)
            self.stdout.write(f"  {created}/{target} bookings created")

        self.stdout.write(self.style.SUCCESS(f"Done! {Booking.objects.count()} total bookings."))
