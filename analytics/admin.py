from django.contrib import admin
from .models import Theater, Movie, Showtime, Booking


@admin.register(Theater)
class TheaterAdmin(admin.ModelAdmin):
    list_display = ["name", "location", "total_seats"]
    search_fields = ["name", "location"]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "genre", "duration_minutes", "release_date"]
    search_fields = ["title", "genre"]
    list_filter = ["genre"]


@admin.register(Showtime)
class ShowtimeAdmin(admin.ModelAdmin):
    list_display = ["movie", "theater", "show_datetime", "price", "available_seats"]
    list_filter = ["theater", "movie"]
    search_fields = ["movie__title", "theater__name"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "showtime", "seats_booked", "total_amount", "status", "booked_at"]
    list_filter = ["status"]
    search_fields = ["user__username"]
    readonly_fields = ["booked_at"]
