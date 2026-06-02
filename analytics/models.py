from django.db import models
from django.contrib.auth.models import User


class Theater(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300)
    total_seats = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["name"])]

    def __str__(self):
        return self.name


class Movie(models.Model):
    title = models.CharField(max_length=300)
    genre = models.CharField(max_length=100)
    duration_minutes = models.PositiveIntegerField()
    release_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["title"]), models.Index(fields=["genre"])]

    def __str__(self):
        return self.title


class Showtime(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="showtimes")
    theater = models.ForeignKey(Theater, on_delete=models.CASCADE, related_name="showtimes")
    show_datetime = models.DateTimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available_seats = models.PositiveIntegerField()

    class Meta:
        indexes = [
            models.Index(fields=["show_datetime"]),
            models.Index(fields=["movie", "theater"]),
        ]

    def __str__(self):
        return f"{self.movie.title} @ {self.theater.name} {self.show_datetime}"


class Booking(models.Model):
    STATUS_CONFIRMED = "confirmed"
    STATUS_CANCELLED = "cancelled"
    STATUS_PENDING = "pending"
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_PENDING, "Pending"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="bookings")
    showtime = models.ForeignKey(Showtime, on_delete=models.CASCADE, related_name="bookings")
    seats_booked = models.PositiveIntegerField(default=1)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    booked_at = models.DateTimeField()
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["booked_at"]),
            models.Index(fields=["showtime", "status"]),
            models.Index(fields=["booked_at", "status"]),
        ]

    def __str__(self):
        return f"Booking #{self.pk} - {self.status}"
