@echo off
echo ========================================
echo      NUTRITION ANALYZER - HEALTH CHECK
echo ========================================
echo.

echo Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python not found
) else (
    echo ✅ Python installed
)

echo.
echo Checking Node.js...
node --version
if %errorlevel% neq 0 (
    echo ❌ Node.js not found
) else (
    echo ✅ Node.js installed
)

echo.
echo Checking npm...
npm --version
if %errorlevel% neq 0 (
    echo ❌ npm not found
) else (
    echo ✅ npm installed
)

echo.
echo Checking project structure...
if exist backend (
    echo ✅ Backend folder exists
) else (
    echo ❌ Backend folder missing
)

if exist frontend\nutrition-frontend (
    echo ✅ Frontend folder exists
) else (
    echo ❌ Frontend folder missing
)

if exist backend\.env (
    echo ✅ Environment file exists
) else (
    echo ❌ Environment file missing
)

echo.
echo Checking Python packages...
cd backend
if exist venv (
    echo ✅ Virtual environment exists
    call venv\Scripts\activate.bat
    pip show django >nul 2>&1
    if %errorlevel% neq 0 (
        echo ❌ Django not installed
    ) else (
        echo ✅ Django installed
    )
) else (
    echo ❌ Virtual environment missing
)

echo.
echo ========================================
echo Health check complete!
echo ========================================
pause