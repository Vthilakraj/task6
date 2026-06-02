# Cinema Admin Analytics Dashboard

A secure Django admin dashboard with real-time analytics for a cinema booking system.

## Features

- **Role-based authentication** — only `is_staff` users can access the dashboard and all API endpoints
- **Revenue analytics** — daily, weekly, and monthly revenue computed via DB-level `SUM` aggregation
- **Popular movies** — ranked by total confirmed bookings using DB `COUNT` + `GROUP BY`
- **Busiest theaters** — ranked by seat occupancy rate, computed in the database
- **Peak booking hours** — DB `ExtractHour` aggregation over `booked_at`
- **Cancellation rates** — 30-day cancellation summary and per-day trend
- **Caching** — Redis (with in-memory fallback) caches every query for 5 minutes; a "Refresh Cache" button manually invalidates
- **Optimized indexes** — composite indexes on `(booked_at, status)`, `(showtime, status)`, `show_datetime`, etc.
- **No full-dataset loading** — all analytics use Django ORM aggregation; no Python-side iteration over rows

## Admin Credentials

| Field    | Value              |
|----------|--------------------|
| Username | `admin`            |
| Password | `Admin@123Secure`  |

> Passwords are stored as PBKDF2-SHA256 hashed values via Django's `create_superuser`.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py create_admin
python manage.py seed_data --bookings 55000   # optional: loads 55k test bookings
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in with the admin credentials above.

## Project Structure

```
cinema_admin/       Django project settings & URLs
analytics/
  models.py         Theater, Movie, Showtime, Booking (with DB indexes)
  services.py       All aggregation logic + cache layer
  views.py          Auth views + JSON API endpoints
  urls.py           URL routing
  admin.py          Django admin registrations
  management/commands/
    create_admin.py Create hashed admin user
    seed_data.py    Seed 55,000+ bookings for testing
templates/analytics/
  login.html        Secure login page
  base.html         Shared layout
  dashboard.html    Interactive dashboard with Chart.js
```

## API Endpoints (admin session required)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/revenue/` | Revenue summary + 30-day trend |
| GET | `/api/popular-movies/?limit=10` | Top movies by bookings |
| GET | `/api/busiest-theaters/?limit=10` | Top theaters by occupancy |
| GET | `/api/peak-hours/` | Bookings per hour of day |
| GET | `/api/cancellation/?days=30` | Cancellation rate + trend |
| POST | `/api/invalidate-cache/` | Clear all cached analytics |
