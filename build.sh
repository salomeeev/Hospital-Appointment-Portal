#!/usr/bin/env bash

set -o errexit

echo "Installing project dependencies..."
pip install -r requirements.txt

echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

echo "Creating superuser (if not exists)..."
python create_superuser.py

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Build process completed successfully!"
