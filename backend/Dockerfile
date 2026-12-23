# ===================================================================
# Backend API Dockerfile — EduCore Student Management System
# Project: SP23-BSE-131 | CSC418 DevOps for Cloud Computing
# Tier 2: Python Flask REST API + Gunicorn
# ===================================================================

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

WORKDIR /app

# Install curl for container healthcheck and libpq for PostgreSQL driver
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Create non-root runtime user (Principle of Least Privilege)
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app

# Copy backend source code
COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "run:app"]
