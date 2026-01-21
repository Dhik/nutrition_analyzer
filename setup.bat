@echo off
echo ========================================
echo   NUTRITION ANALYZER SETUP SCRIPT
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo ✅ Python and Node.js are installed
echo.

REM Create project structure
echo 📁 Creating project structure...
if not exist nutrition-analyzer mkdir nutrition-analyzer
cd nutrition-analyzer

if not exist backend mkdir backend
if not exist frontend mkdir frontend

echo ✅ Project folders created
echo.

REM Setup Backend
echo 🐍 Setting up Django backend...
cd backend

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install Python packages
echo Installing Python packages...
pip install django djangorestframework django-cors-headers pillow pytesseract openai python-decouple requests

if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python packages
    pause
    exit /b 1
)

REM Create Django project
echo Creating Django project...
django-admin startproject nutrition_backend .
cd nutrition_backend
python manage.py startapp analyzer

echo ✅ Django backend setup complete
echo.

REM Setup Frontend
echo ⚛️ Setting up React frontend...
cd ..\..\frontend

echo Creating React app...
npx create-react-app nutrition-frontend
if %errorlevel% neq 0 (
    echo ERROR: Failed to create React app
    pause
    exit /b 1
)

cd nutrition-frontend

echo Installing additional packages...
npm install axios react-webcam styled-components
if %errorlevel% neq 0 (
    echo ERROR: Failed to install npm packages
    pause
    exit /b 1
)

echo ✅ React frontend setup complete
echo.

REM Create environment file template
echo 🔑 Creating environment configuration...
cd ..\..\backend

echo OPENAI_API_KEY=your_openai_api_key_here > .env
echo DEBUG=True >> .env
echo SECRET_KEY=django-insecure-change-this-key-in-production >> .env

echo ✅ Environment file created (.env)
echo.

echo ========================================
echo           SETUP COMPLETE! 
echo ========================================
echo.
echo Next steps:
echo 1. Get OpenAI API key from https://platform.openai.com/
echo 2. Edit backend\.env file and add your API key
echo 3. Install Tesseract OCR:
echo    - Download from: https://github.com/UB-Mannheim/tesseract/wiki
echo    - Install to default location
echo 4. Copy the provided code files to their respective locations
echo 5. Run the application using the provided start scripts
echo.
echo Project structure created at: %cd%
echo.
pause