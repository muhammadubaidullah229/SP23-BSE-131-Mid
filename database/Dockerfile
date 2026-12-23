# ===================================================================
# Database Dockerfile — EduCore Student Management System
# Project: SP23-BSE-131 | CSC418 DevOps for Cloud Computing
# Tier 3: PostgreSQL 15 Alpine with Automated Schema & Seed Script
# ===================================================================

FROM postgres:15-alpine

LABEL maintainer="muhammadubaidullah229"
LABEL project="SP23-BSE-131-EduCore"
LABEL tier="database"

ENV POSTGRES_DB=educore_db \
    POSTGRES_USER=educore_admin \
    POSTGRES_PASSWORD=educore_pass_131

# Automatically executes on first startup when volume is empty
COPY init.sql /docker-entrypoint-initdb.d/01-init.sql

EXPOSE 5432

HEALTHCHECK --interval=10s --timeout=5s --retries=5 --start-period=10s \
    CMD pg_isready -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" || exit 1
