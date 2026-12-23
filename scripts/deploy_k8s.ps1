$ErrorActionPreference = "Stop"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Deploying EduCore 3-Tier Application to Kubernetes" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

Write-Host "`n[1/4] Checking cluster connectivity..." -ForegroundColor Yellow
kubectl cluster-info
kubectl get nodes

Write-Host "`n[2/4] Applying Kubernetes manifests from k8s/..." -ForegroundColor Yellow
kubectl apply -k k8s/

Write-Host "`n[3/4] Waiting for deployments to become Ready..." -ForegroundColor Yellow
kubectl rollout status deployment/database-deployment --timeout=180s
kubectl rollout status deployment/backend-deployment --timeout=180s
kubectl rollout status deployment/frontend-deployment --timeout=180s

Write-Host "`n[4/4] Deployment Status:" -ForegroundColor Green
kubectl get pods -o wide
Write-Host ""
kubectl get svc
Write-Host ""
kubectl get pvc

Write-Host "`nReachable URLs:" -ForegroundColor Cyan
Write-Host "  LoadBalancer : http://localhost:8080"
Write-Host "  NodePort     : http://localhost:30080"
Write-Host "  Health Check : http://localhost:8080/api/health"
