"""
Analytics service layer — all aggregation done at DB level, no full dataset loading.
Results are cached to avoid repeated heavy queries.
"""
from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Avg, F, Q, ExpressionWrapper, FloatField
from django.db.models.functions import ExtractHour, TruncDay, TruncWeek, TruncMonth
from django.core.cache import cache

from .models import Booking, Movie, Theater, Showtime

CACHE_TTL = 300  # 5 minutes


def _cache(key, fn, ttl=CACHE_TTL):
    value = cache.get(key)
    if value is None:
        value = fn()
        cache.set(key, value, ttl)
    return value


# ── Revenue ──────────────────────────────────────────────────────────────────

def get_revenue_summary():
    def compute():
        now = timezone.now()
        base = Booking.objects.filter(status=Booking.STATUS_CONFIRMED)

        daily = base.filter(booked_at__date=now.date()).aggregate(
            total=Sum("total_amount")
        )["total"] or 0

        week_start = now - timedelta(days=now.weekday())
        weekly = base.filter(booked_at__date__gte=week_start.date()).aggregate(
            total=Sum("total_amount")
        )["total"] or 0

        monthly = base.filter(
            booked_at__year=now.year, booked_at__month=now.month
        ).aggregate(total=Sum("total_amount"))["total"] or 0

        return {
            "daily": float(daily),
            "weekly": float(weekly),
            "monthly": float(monthly),
        }

    return _cache("revenue_summary", compute)


def get_revenue_trend(days=30):
    def compute():
        since = timezone.now() - timedelta(days=days)
        rows = (
            Booking.objects.filter(status=Booking.STATUS_CONFIRMED, booked_at__gte=since)
            .annotate(day=TruncDay("booked_at"))
            .values("day")
            .annotate(revenue=Sum("total_amount"))
            .order_by("day")
        )
        return [{"day": r["day"].strftime("%Y-%m-%d"), "revenue": float(r["revenue"])} for r in rows]

    return _cache(f"revenue_trend_{days}", compute)


# ── Popular Movies ────────────────────────────────────────────────────────────

def get_popular_movies(limit=10):
    def compute():
        rows = (
            Booking.objects.filter(status=Booking.STATUS_CONFIRMED)
            .values(movie_title=F("showtime__movie__title"), movie_id=F("showtime__movie__id"))
            .annotate(booking_count=Count("id"), revenue=Sum("total_amount"))
            .order_by("-booking_count")[:limit]
        )
        return [
            {
                "movie_id": r["movie_id"],
                "title": r["movie_title"],
                "bookings": r["booking_count"],
                "revenue": float(r["revenue"] or 0),
            }
            for r in rows
        ]

    return _cache(f"popular_movies_{limit}", compute)


# ── Busiest Theaters ──────────────────────────────────────────────────────────

def get_busiest_theaters(limit=10):
    def compute():
        rows = (
            Booking.objects.filter(status=Booking.STATUS_CONFIRMED)
            .values(
                theater_id=F("showtime__theater__id"),
                theater_name=F("showtime__theater__name"),
                total_seats=F("showtime__theater__total_seats"),
            )
            .annotate(seats_sold=Sum("seats_booked"))
            .order_by("-seats_sold")[:limit]
        )
        result = []
        for r in rows:
            occupancy = (
                (r["seats_sold"] / r["total_seats"] * 100) if r["total_seats"] else 0
            )
            result.append({
                "theater_id": r["theater_id"],
                "name": r["theater_name"],
                "seats_sold": r["seats_sold"],
                "total_seats": r["total_seats"],
                "occupancy_rate": round(occupancy, 2),
            })
        return result

    return _cache(f"busiest_theaters_{limit}", compute)


# ── Peak Booking Hours ────────────────────────────────────────────────────────

def get_peak_booking_hours():
    def compute():
        rows = (
            Booking.objects.filter(status__in=[Booking.STATUS_CONFIRMED, Booking.STATUS_PENDING])
            .annotate(hour=ExtractHour("booked_at"))
            .values("hour")
            .annotate(bookings=Count("id"))
            .order_by("-bookings")
        )
        return [{"hour": r["hour"], "bookings": r["bookings"]} for r in rows]

    return _cache("peak_hours", compute)


# ── Cancellation Rate ─────────────────────────────────────────────────────────

def get_cancellation_rate(days=30):
    def compute():
        since = timezone.now() - timedelta(days=days)
        qs = Booking.objects.filter(booked_at__gte=since)
        total = qs.count()
        if total == 0:
            return {"total": 0, "cancelled": 0, "rate": 0.0}
        cancelled = qs.filter(status=Booking.STATUS_CANCELLED).count()
        return {
            "total": total,
            "cancelled": cancelled,
            "rate": round(cancelled / total * 100, 2),
        }

    return _cache(f"cancellation_rate_{days}", compute)


def get_cancellation_trend(days=30):
    def compute():
        since = timezone.now() - timedelta(days=days)
        rows = (
            Booking.objects.filter(booked_at__gte=since)
            .annotate(day=TruncDay("booked_at"))
            .values("day")
            .annotate(
                total=Count("id"),
                cancelled=Count("id", filter=Q(status=Booking.STATUS_CANCELLED)),
            )
            .order_by("day")
        )
        result = []
        for r in rows:
            rate = round(r["cancelled"] / r["total"] * 100, 2) if r["total"] else 0
            result.append({
                "day": r["day"].strftime("%Y-%m-%d"),
                "total": r["total"],
                "cancelled": r["cancelled"],
                "rate": rate,
            })
        return result

    return _cache(f"cancellation_trend_{days}", compute)


def invalidate_all_caches():
    keys = [
        "revenue_summary", "peak_hours",
        "popular_movies_10", "busiest_theaters_10",
        "cancellation_rate_30", "cancellation_trend_30",
        "revenue_trend_30",
    ]
    cache.delete_many(keys)
