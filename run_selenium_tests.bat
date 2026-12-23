@echo off
REM ===================================================================
REM Run Backend Pytest + 10 Selenium E2E Tests (SP23-BSE-131)
REM Usage: run_selenium_tests.bat [optional URL, default http://localhost:8080]
REM ===================================================================

cd /d "F:\SP23-BSE-131-Mid"
if not "%~1"=="" (
    set "APP_URL=%~1"
) else (
    set "APP_URL=http://localhost:8080"
)

echo =============================================================
echo [1/2] Running Backend REST API pytest suite...
echo =============================================================
python -m pytest tests\test_backend_api.py -v

echo.
echo =============================================================
echo [2/2] Running 10 Selenium E2E Tests against %APP_URL%...
echo =============================================================
python tests\test_selenium.py

echo.
echo Detailed Selenium log saved at: F:\SP23-BSE-131-Mid\tests\test_results.log
pause
