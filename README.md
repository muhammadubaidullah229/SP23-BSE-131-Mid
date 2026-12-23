# EduCore — 3-Tier Student Management System (`SP23-BSE-131`)

**Course:** CSC418 — DevOps for Cloud Computing (Terminal Examination Fall 2026)  
**Instructor:** Dr. M. Hasanain Ch  
**Student Reg. No.:** `SP23-BSE-131`  
**GitHub Repository:** [https://github.com/muhammadubaidullah229/SP23-BSE-131-Mid](https://github.com/muhammadubaidullah229/SP23-BSE-131-Mid)

---

## Architecture (3-Tier Cloud-Native)

```text
User / Browser
   │
   ▼  (http://localhost:8080 or http://localhost:30080)
[ Tier 1: Frontend — Nginx Container (frontend/Dockerfile) ]
   │  Serves separated HTML pages, modular CSS, and JS
   │  Reverse-proxies /api/* and /health -> BACKEND_URL
   ▼  (http://backend:5000 in Compose | http://backend-service:5000 in K8s)
[ Tier 2: Backend API — Flask + Gunicorn Container (backend/Dockerfile) ]
   │  REST API: Auth tokens, Dashboard KPIs, Students CRUD, Courses, Health
   ▼  (postgresql+psycopg2://...:5432/educore_db)
[ Tier 3: Database — PostgreSQL 15 Alpine Container (database/Dockerfile) ]
   └── Persistent Volume (educore_db_data / K8s database-pvc)
```

---

## Quick Start Commands

### Section A — Docker & Docker Compose
```powershell
docker compose up -d --build
docker compose ps
# Open http://localhost:8080
```
Verify persistence:
```bash
bash scripts/demonstrate_persistence.sh
```

### Section B — GitHub Actions CI/CD
Push to `main` branch (workflow: [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)).
Optional Docker Hub push secrets in GitHub Repo Settings → Secrets and variables → Actions:
- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

### Section C — Push Images to Docker Hub & Deploy on Kubernetes
1. In **Docker Desktop → Settings → Kubernetes**, enable Kubernetes and click **Apply & restart**.
2. Build & push all 3 images:
   ```powershell
   .\scripts\build_and_push_dockerhub.ps1 -DockerHubUser muhammadubaidullah229
   ```
3. Deploy to Kubernetes:
   ```powershell
   .\scripts\deploy_k8s.ps1
   ```
4. Verify:
   ```powershell
   kubectl get pods -o wide
   kubectl get svc
   kubectl get pvc
   ```
5. Open **`http://localhost:8080`** (LoadBalancer) or **`http://localhost:30080`** (NodePort).

### Section D — Automated Tests (API + 10 Selenium E2E Cases)
```powershell
python -m pytest tests/test_backend_api.py -v
$env:APP_URL = "http://localhost:8080"
python tests/test_selenium.py
```
Detailed Selenium log: [`tests/test_results.log`](tests/test_results.log)

### Local Demo Accounts
- **Administrator:** `admin` / `admin123`
- **Student:** `student` / `student123`

### Viva Preparation
See [`TERMINAL_VIVA_GUIDE.md`](TERMINAL_VIVA_GUIDE.md) for Q&A covering all 50 marks.
