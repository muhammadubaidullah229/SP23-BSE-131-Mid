param(
    [string]$DockerHubUser = "muhammadubaidullah229",
    [string]$Tag = "latest"
)

$ErrorActionPreference = "Stop"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Building & Pushing EduCore 3-Tier Images to Docker Hub" -ForegroundColor Cyan
Write-Host " Docker Hub User: $DockerHubUser" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Ensure user is logged in to Docker Hub
docker login

Write-Host "`n[1/3] Building & pushing DATABASE image..." -ForegroundColor Yellow
docker build -t "${DockerHubUser}/educore-database:${Tag}" ./database
docker push "${DockerHubUser}/educore-database:${Tag}"

Write-Host "`n[2/3] Building & pushing BACKEND image..." -ForegroundColor Yellow
docker build -t "${DockerHubUser}/educore-backend:${Tag}" ./backend
docker push "${DockerHubUser}/educore-backend:${Tag}"

Write-Host "`n[3/3] Building & pushing FRONTEND image..." -ForegroundColor Yellow
docker build -t "${DockerHubUser}/educore-frontend:${Tag}" ./frontend
docker push "${DockerHubUser}/educore-frontend:${Tag}"

Write-Host "`nAll 3 images pushed successfully to Docker Hub!" -ForegroundColor Green
docker images | Select-String "educore"
