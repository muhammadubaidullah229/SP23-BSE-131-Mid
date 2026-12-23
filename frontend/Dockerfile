# ===================================================================
# Frontend Dockerfile — EduCore Student Management System
# Project: SP23-BSE-131 | CSC418 DevOps for Cloud Computing
# Tier 1: Nginx Serving Modular Multi-Page UI + Reverse Proxy to API
# ===================================================================

FROM nginx:1.27-alpine

LABEL maintainer="muhammadubaidullah229"
LABEL project="SP23-BSE-131-EduCore"
LABEL tier="frontend"

# Default backend service URL (overridden to backend-service in Kubernetes)
ENV BACKEND_URL=http://backend:5000

# Use official Nginx envsubst template directory
COPY default.conf.template /etc/nginx/templates/default.conf.template

# Copy modular HTML pages, CSS stylesheets, and JS modules
COPY index.html login.html register.html dashboard.html students.html courses.html /usr/share/nginx/html/
COPY css/ /usr/share/nginx/html/css/
COPY js/ /usr/share/nginx/html/js/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://127.0.0.1/ || exit 1
