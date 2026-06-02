from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.cache import cache_page

from . import services

CACHE_SECONDS = 300


def is_admin(user):
    return user.is_authenticated and user.is_staff


def admin_required(view_func):
    decorated = login_required(
        user_passes_test(is_admin, login_url="/login/")(view_func),
        login_url="/login/",
    )
    return decorated


# ── Auth ──────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("dashboard")
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("dashboard")
        error = "Invalid credentials or insufficient privileges."
    return render(request, "analytics/login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect("login")


# ── Dashboard ─────────────────────────────────────────────────────────────────

@admin_required
def dashboard(request):
    return render(request, "analytics/dashboard.html")


# ── API endpoints (JSON) ──────────────────────────────────────────────────────

@admin_required
def api_revenue(request):
    data = services.get_revenue_summary()
    trend = services.get_revenue_trend(days=30)
    return JsonResponse({"summary": data, "trend": trend})


@admin_required
def api_popular_movies(request):
    limit = min(int(request.GET.get("limit", 10)), 50)
    return JsonResponse({"movies": services.get_popular_movies(limit=limit)})


@admin_required
def api_busiest_theaters(request):
    limit = min(int(request.GET.get("limit", 10)), 50)
    return JsonResponse({"theaters": services.get_busiest_theaters(limit=limit)})


@admin_required
def api_peak_hours(request):
    return JsonResponse({"hours": services.get_peak_booking_hours()})


@admin_required
def api_cancellation(request):
    days = min(int(request.GET.get("days", 30)), 365)
    return JsonResponse({
        "summary": services.get_cancellation_rate(days=days),
        "trend": services.get_cancellation_trend(days=days),
    })


@admin_required
@require_POST
def api_invalidate_cache(request):
    services.invalidate_all_caches()
    return JsonResponse({"status": "cache cleared"})
