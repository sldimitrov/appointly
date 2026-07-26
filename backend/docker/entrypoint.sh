#!/bin/sh
# Entrypoint: the API container (RUN_MIGRATIONS=1) migrates and collects
# static files before starting; worker/beat containers skip straight to exec.
set -e

if [ "$RUN_MIGRATIONS" = "1" ]; then
  echo "Applying database migrations..."
  python manage.py migrate --noinput
  echo "Collecting static files..."
  python manage.py collectstatic --noinput
fi

exec "$@"
