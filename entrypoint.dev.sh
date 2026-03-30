#!/usr/bin/env sh
set -e

python /app/scripts/wait_for_db.py

python manage.py migrate --noinput
python manage.py runserver 0.0.0.0:8000
