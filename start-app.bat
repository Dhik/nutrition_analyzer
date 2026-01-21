@echo off
echo ========================================
echo    NUTRITION ANALYZER - STARTING
echo ========================================
echo.
echo This will start:
echo 1. Django Backend (http://localhost:8000)
echo 2. React Frontend (http://localhost:3000)
echo.
echo For mobile access, use start-frontend-mobile.bat instead
echo.
pause

echo Starting Django Backend...
start "Django Backend" cmd /k "cd backend && call venv\Scripts\activate.bat && python manage.py migrate && python manage.py runserver"

echo Waiting for backend to start...
timeout /t 8 /nobreak

echo Starting React Frontend...
start "React Frontend" cmd /k "cd frontend\nutrition-frontend && set HOST=localhost && npm start"

echo.
echo ✅ Servers are starting...
echo ✅ Backend API: http://localhost:8000/api/health/
echo ✅ Frontend App: http://localhost:3000
echo.
echo Keep this window open. Close it when done with development.
echo.
pause