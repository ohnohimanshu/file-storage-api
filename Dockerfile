# Use slim Python image — smaller size, faster to pull
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first — Docker caches this layer
# So if only your code changes, pip install is skipped (faster builds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Collect static files into /staticfiles/ folder
RUN python manage.py collectstatic --noinput

# Run migrations first, then start Gunicorn
# Gunicorn handles multiple requests simultaneously (unlike Django dev server)
CMD ["sh", "-c", "python manage.py migrate && gunicorn filestorage.wsgi:application --bind 0.0.0.0:8000 --workers 3"]
