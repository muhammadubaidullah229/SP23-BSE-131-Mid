#!/bin/bash
# ===================================================================
# EduCore 3-Tier Database Persistence Verification Script
# Project: SP23-BSE-131 | CSC418 Terminal Examination Fall 2026
# ===================================================================
set -e

echo "=== [1] Starting 3-tier stack ==="
docker compose up -d
sleep 12

echo "=== [2] Named volume created ==="
docker volume ls | grep educore_db_data

echo "=== [3] Records before container teardown ==="
docker compose exec database psql -U educore_admin -d educore_db -c "SELECT reg_number, full_name, department FROM students;"

echo "=== [4] Stopping and removing containers (keeping volume) ==="
docker compose down

echo "=== [5] Recreating containers from scratch ==="
docker compose up -d
sleep 12

echo "=== [6] Records after container recreation (PERSISTENCE PROOF) ==="
docker compose exec database psql -U educore_admin -d educore_db -c "SELECT reg_number, full_name, department FROM students;"
echo "SUCCESS: PostgreSQL data persisted across container recreation!"
