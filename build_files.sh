#!/bin/bash
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py create_admin 2>/dev/null || true
python manage.py seed_data --bookings 1000 2>/dev/null || true
