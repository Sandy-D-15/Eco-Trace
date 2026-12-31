# ==============================================================================
# EcoTrace Backend Production Dockerfile
# ==============================================================================
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and database assets
COPY . .

# Expose backend port
EXPOSE 5000

# Start server using Gunicorn WSGI
CMD ["gunicorn", "--worker-class", "gthread", "--threads", "4", "--workers", "2", "-b", "0.0.0.0:5000", "run:app"]
