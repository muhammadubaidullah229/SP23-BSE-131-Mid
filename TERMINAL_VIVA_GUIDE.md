# Terminal Examination Viva Guide — CSC418 DevOps for Cloud Computing

**Student Registration:** `SP23-BSE-131`  
**Course Instructor:** Dr. M. Hasanain Ch  
**Exam:** Terminal Examination Fall 2026 (50 Marks)  
**Viva Date:** 23 December 2026  
**Project:** EduCore — 3-Tier Student Management System  

---

## 1. Architecture Overview (Quick 30-Second Pitch)
> "My project **EduCore** is an upgraded 3-tier version of my mid-term Student Management System.  
> - **Tier 1 (Frontend):** Nginx serving separated HTML pages, modular CSS, and vanilla JS modules. It also reverse-proxies `/api/*` calls to the backend via the configurable `BACKEND_URL` environment variable.  
> - **Tier 2 (Backend/API):** Python Flask REST API running under Gunicorn with token-based authentication (`itsdangerous`), password hashing (`werkzeug`), SQLAlchemy ORM, and full CRUD endpoints for users, students, courses, and enrollments.  
> - **Tier 3 (Database):** PostgreSQL 15 Alpine initialized by `init.sql` with persistent storage via a Docker named volume (`educore_db_data`) in Compose and a `PersistentVolumeClaim` (`database-pvc`) in Kubernetes."

---

## 2. Section A: Containerization & Docker Compose (10 Marks)

**Q: Why separate Dockerfiles for frontend, backend, and database?**
- Separation of concerns: each tier scales, rebuilds, updates, and patches independently.
- Smaller attack surface and optimized image sizes (`nginx:1.27-alpine`, `python:3.11-slim`, `postgres:15-alpine`).
- Better layer caching (copying `requirements.txt` before source code in `backend/Dockerfile`).

**Q: How does `frontend` communicate with `backend` and `database`?**
- All 3 containers join the shared user-defined bridge network `educore_network`.
- Docker's embedded DNS resolves service names: `frontend` proxies `/api/` to `http://backend:5000`, and `backend` connects to `database:5432`.

**Q: How is database persistence guaranteed?**
- `educore_db_data:/var/lib/postgresql/data` named volume lives on the host outside the container filesystem. Running `docker compose down` and `docker compose up -d` preserves all rows.

**Q: Why `depends_on` with `condition: service_healthy`?**
- Prevents race conditions where backend starts before PostgreSQL finishes initializing or frontend starts before Gunicorn binds port 5000.

**Q: Why run backend as non-root `appuser`?**
- Principle of Least Privilege: reduces blast radius if the API container is compromised.

---

## 3. Section B: CI/CD Automation with GitHub Actions (10 Marks)

**Q: Where is your pipeline defined and what triggers it?**
- `.github/workflows/ci-cd.yml`, triggered automatically on every `push` and `pull_request` to the `main` branch.

**Q: Name the 4 stages in your pipeline.**
1. **Build:** Installs backend dependencies, compiles Python bytecode, validates JS syntax with `node --check`, checks all HTML pages, Dockerfiles, and `docker compose config`.
2. **Automated Tests:** Runs `pytest tests/test_backend_api.py` (6 API tests), launches the live 3-tier Compose stack, runs `tests/test_selenium.py` (10 E2E browser tests), uploads `test_results.log` artifact, and tears down cleanly.
3. **Docker Build & Push:** Builds & tags all 3 images (`latest` + commit SHA) and pushes them to Docker Hub using encrypted GitHub Secrets (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`).
4. **Deploy to Kubernetes:** Spins up a real `kind` Kubernetes cluster inside the runner, loads the images, applies `k8s/`, waits for `kubectl rollout status` of all 3 deployments, displays `kubectl get pods` / `kubectl get svc`, and probes `/api/health`.

---

## 4. Section C: Kubernetes on Docker (10 Marks)

**Q: Explain your Kubernetes objects in `k8s/`.**
- **ConfigMap (`educore-config`):** Non-sensitive config (`DB_HOST=database-service`, `BACKEND_URL=http://backend-service:5000`, `PORT=5000`).
- **Secret (`educore-secret`):** Credentials (`DB_USER`, `DB_PASSWORD`, `SECRET_KEY`, `DATABASE_URL`).
- **PersistentVolumeClaim (`database-pvc`):** 1Gi persistent volume mounted at `/var/lib/postgresql/data` so DB survives pod restarts.
- **Deployments:** `database-deployment` (1 replica), `backend-deployment` (2 replicas), `frontend-deployment` (2 replicas) with readiness & liveness probes.
- **Services:**
  - `database-service` (`ClusterIP`, port `5432`) — internal only, unreachable from outside.
  - `backend-service` (`ClusterIP`, port `5000`) — internal only, accessed by frontend proxy.
  - `frontend-service` (`LoadBalancer`, port `8080`, `nodePort: 30080`) — exposes the app locally on `http://localhost:8080` and `http://localhost:30080`.

**Q: Difference between `ClusterIP`, `NodePort`, and `LoadBalancer`?**
- `ClusterIP`: Internal cluster-only IP (used for DB and backend).
- `NodePort`: Opens a fixed port (`30000–32767`, here `30080`) on every cluster node.
- `LoadBalancer`: Provisions an external IP (on Docker Desktop K8s it binds directly to `localhost:8080`).

**Q: How did you verify frontend → backend → database connectivity in K8s?**
- `kubectl get pods` shows all pods `Running` and `READY 1/1`.
- `kubectl get svc` shows all 3 services created.
- Opening `http://localhost:8080` shows the live **3-Tier Architecture Status** strip turning green for Frontend, Backend API, and Database (fetched via `/api/health`).

---

## 5. Section D: Selenium Automated Testing (5 Marks)

**Q: How many test cases do you have and what do they verify?**
- **10 Selenium WebDriver E2E test cases** (`tests/test_selenium.py`) with externalized test data (`tests/test_data.py`) and timestamped logging (`tests/test_results.log`), PLUS **6 pytest backend API tests** (`tests/test_backend_api.py`).
- Covers: homepage load + 3-tier health pills (`TC-01`), registration (`TC-02`), duplicate prevention (`TC-03`), password mismatch (`TC-04`), invalid login rejection (`TC-05`), valid login & dashboard redirect (`TC-06`), dashboard KPIs & Honor Roll (`TC-07`), enrolling student modal (`TC-08`), real-time search & filter (`TC-09`), and Course Catalog navigation + `/api/health` JSON check (`TC-10`).
