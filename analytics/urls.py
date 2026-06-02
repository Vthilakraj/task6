from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("api/revenue/", views.api_revenue, name="api_revenue"),
    path("api/popular-movies/", views.api_popular_movies, name="api_popular_movies"),
    path("api/busiest-theaters/", views.api_busiest_theaters, name="api_busiest_theaters"),
    path("api/peak-hours/", views.api_peak_hours, name="api_peak_hours"),
    path("api/cancellation/", views.api_cancellation, name="api_cancellation"),
    path("api/invalidate-cache/", views.api_invalidate_cache, name="api_invalidate_cache"),
]
