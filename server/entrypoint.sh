#!/bin/bash
# Prepares the database and the static files, then starts the server
set -e
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec "$@"
