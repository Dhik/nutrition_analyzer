@echo off
echo ========================================
echo        DIABETCARE SETUP SCRIPT
echo     Asisten Digital untuk Diabetes
echo ========================================
echo.

REM Check if Python and Node.js are installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python tidak terinstall atau tidak ada di PATH
    echo Silakan install Python dari https://www.python.org/downloads/
    pause
    exit /b 1
)

node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js tidak terinstall atau tidak ada di PATH
    echo Silakan install Node.js dari https://nodejs.org/
    pause
    exit /b 1
)

echo ✅ Python dan Node.js sudah terinstall
echo.

REM Create project structure if it doesn't exist
if not exist diabetcare mkdir diabetcare
cd diabetcare

if not exist backend mkdir backend
if not exist frontend mkdir frontend

echo 📁 Struktur project DiabetCare dibuat
echo.

REM Setup Django Backend
echo 🐍 Setting up Django backend untuk DiabetCare...
cd backend

REM Create virtual environment
if not exist venv (
    echo Membuat virtual environment...
    python -m venv venv
)

echo Mengaktifkan virtual environment...
call venv\Scripts\activate.bat

REM Install Python packages
echo Installing Python packages untuk DiabetCare...
pip install django djangorestframework django-cors-headers
pip install pillow pytesseract opencv-python
pip install openai python-decouple requests

REM Create Django project if it doesn't exist
if not exist manage.py (
    echo Membuat Django project...
    django-admin startproject nutrition_backend .
)

REM Create analyzer app if it doesn't exist
if not exist analyzer (
    cd nutrition_backend
    python manage.py startapp analyzer
    cd ..
)

echo ✅ Django backend DiabetCare setup lengkap
echo.

REM Setup React Frontend
echo ⚛️ Setting up React frontend untuk DiabetCare...
cd ..\frontend

if not exist diabetcare-frontend (
    echo Membuat React app DiabetCare...
    npx create-react-app diabetcare-frontend
)

cd diabetcare-frontend

echo Installing packages untuk DiabetCare...
npm install axios react-router-dom react-webcam

echo ✅ React frontend DiabetCare setup lengkap
echo.

REM Create environment files
echo 🔑 Membuat file konfigurasi...
cd ..\..\backend

echo # DiabetCare Environment Configuration > .env
echo OPENAI_API_KEY=your_openai_api_key_here >> .env
echo DEBUG=True >> .env
echo SECRET_KEY=diabetcare-secret-key-change-in-production >> .env

echo ✅ File environment dibuat (.env)
echo.

REM Create PWA manifest
echo 📱 Membuat Progressive Web App configuration...
cd ..\frontend\diabetcare-frontend\public

echo { > manifest.json
echo   "short_name": "DiabetCare", >> manifest.json
echo   "name": "DiabetCare - Asisten Diabetes", >> manifest.json
echo   "description": "Aplikasi asisten digital untuk penderita diabetes", >> manifest.json
echo   "icons": [ >> manifest.json
echo     { >> manifest.json
echo       "src": "favicon.ico", >> manifest.json
echo       "sizes": "64x64 32x32 24x24 16x16", >> manifest.json
echo       "type": "image/x-icon" >> manifest.json
echo     } >> manifest.json
echo   ], >> manifest.json
echo   "start_url": ".", >> manifest.json
echo   "display": "standalone", >> manifest.json
echo   "theme_color": "#006B61", >> manifest.json
echo   "background_color": "#FFECBD", >> manifest.json
echo   "orientation": "portrait" >> manifest.json
echo } >> manifest.json

echo ✅ PWA manifest dibuat
echo.

REM Create start scripts
echo 📝 Membuat script untuk menjalankan aplikasi...
cd ..\..\..

echo @echo off > start-diabetcare-backend.bat
echo echo Starting DiabetCare Backend... >> start-diabetcare-backend.bat
echo cd backend >> start-diabetcare-backend.bat
echo call venv\Scripts\activate.bat >> start-diabetcare-backend.bat
echo python manage.py makemigrations >> start-diabetcare-backend.bat
echo python manage.py makemigrations analyzer >> start-diabetcare-backend.bat
echo python manage.py migrate >> start-diabetcare-backend.bat
echo echo. >> start-diabetcare-backend.bat
echo echo ========================================= >> start-diabetcare-backend.bat
echo echo    DIABETCARE API SERVER RUNNING >> start-diabetcare-backend.bat
echo echo    http://localhost:8000/api/health-check/ >> start-diabetcare-backend.bat
echo echo ========================================= >> start-diabetcare-backend.bat
echo python manage.py runserver >> start-diabetcare-backend.bat
echo pause >> start-diabetcare-backend.bat

echo @echo off > start-diabetcare-frontend.bat
echo echo Starting DiabetCare Frontend... >> start-diabetcare-frontend.bat
echo cd frontend\diabetcare-frontend >> start-diabetcare-frontend.bat
echo echo. >> start-diabetcare-frontend.bat
echo echo ========================================= >> start-diabetcare-frontend.bat
echo echo    DIABETCARE APP RUNNING >> start-diabetcare-frontend.bat
echo echo    http://localhost:3000 >> start-diabetcare-frontend.bat
echo echo ========================================= >> start-diabetcare-frontend.bat
echo npm start >> start-diabetcare-frontend.bat
echo pause >> start-diabetcare-frontend.bat

echo @echo off > start-diabetcare.bat
echo echo ========================================= >> start-diabetcare.bat
echo echo        STARTING DIABETCARE APP >> start-diabetcare.bat
echo echo   Asisten Digital untuk Diabetes >> start-diabetcare.bat
echo echo ========================================= >> start-diabetcare.bat
echo echo. >> start-diabetcare.bat
echo echo Memulai Backend dan Frontend... >> start-diabetcare.bat
echo echo Backend: http://localhost:8000 >> start-diabetcare.bat
echo echo Frontend: http://localhost:3000 >> start-diabetcare.bat
echo echo. >> start-diabetcare.bat
echo pause >> start-diabetcare.bat
echo. >> start-diabetcare.bat
echo start "DiabetCare Backend" cmd /k "cd backend && call venv\Scripts\activate.bat && python manage.py makemigrations && python manage.py migrate && python manage.py runserver" >> start-diabetcare.bat
echo. >> start-diabetcare.bat
echo timeout /t 8 /nobreak >> start-diabetcare.bat
echo. >> start-diabetcare.bat
echo start "DiabetCare Frontend" cmd /k "cd frontend\diabetcare-frontend && npm start" >> start-diabetcare.bat
echo. >> start-diabetcare.bat
echo echo ✅ DiabetCare sedang berjalan! >> start-diabetcare.bat
echo echo 📱 Akses aplikasi di: http://localhost:3000 >> start-diabetcare.bat
echo pause >> start-diabetcare.bat

echo ✅ Script startup dibuat
echo.

echo ========================================
echo          SETUP SELESAI! 
echo ========================================
echo.
echo DiabetCare telah berhasil disetup dengan fitur:
echo ✅ 🔍 Analisis makanan untuk diabetes
echo ✅ 👨‍⚕️ Chatbot dokter diabetes AI
echo ✅ 🍽️ Generator resep sehat diabetes
echo ✅ 📊 Dashboard kesehatan personal
echo ✅ 📱 Progressive Web App (Mobile-friendly)
echo ✅ 🎨 Tema khusus diabetes (#FFECBD, #CDF4D3, #006B61)
echo.
echo LANGKAH SELANJUTNYA:
echo 1. 🔑 Dapatkan OpenAI API key dari: https://platform.openai.com/
echo 2. 📝 Edit backend\.env dan masukkan API key Anda
echo 3. 🖥️ Install Tesseract OCR dari: https://github.com/UB-Mannheim/tesseract/wiki
echo 4. ▶️ Jalankan: start-diabetcare.bat
echo 5. 📱 Buka http://localhost:3000 dan daftar akun baru
echo.
echo Struktur project:
echo diabetcare/
echo ├── backend/                 # Django API
echo ├── frontend/diabetcare-frontend/  # React PWA
echo ├── start-diabetcare.bat          # Start semua
echo ├── start-diabetcare-backend.bat  # Start backend saja
echo └── start-diabetcare-frontend.bat # Start frontend saja
echo.
echo 🩺 Selamat menggunakan DiabetCare!
echo    Asisten digital terpercaya untuk diabetes Anda.
echo.
pause

REM ============ Additional Setup Files ============

REM Create requirements.txt
cd backend
echo # DiabetCare Backend Requirements > requirements.txt
echo Django==5.1.3 >> requirements.txt
echo djangorestframework==3.15.2 >> requirements.txt
echo django-cors-headers==4.9.0 >> requirements.txt
echo Pillow==11.3.0 >> requirements.txt
echo pytesseract==0.3.13 >> requirements.txt
echo opencv-python==4.10.0.84 >> requirements.txt
echo openai==1.54.4 >> requirements.txt
echo python-decouple==3.8 >> requirements.txt
echo requests==2.32.3 >> requirements.txt

REM Create package.json scripts for frontend
cd ..\frontend\diabetcare-frontend
echo Updating package.json untuk DiabetCare...

REM This would be done in actual package.json editing, but showing concept:
REM Add to scripts section:
REM "start": "react-scripts start",
REM "start-mobile": "set HOST=0.0.0.0 && react-scripts start",
REM "build": "react-scripts build",
REM "pwa": "npm run build && serve -s build -l 3000"

cd ..\..\..

REM Create database initialization script
echo @echo off > init-diabetcare-db.bat
echo echo ========================================= >> init-diabetcare-db.bat
echo echo     DIABETCARE DATABASE SETUP >> init-diabetcare-db.bat
echo echo ========================================= >> init-diabetcare-db.bat
echo cd backend >> init-diabetcare-db.bat
echo call venv\Scripts\activate.bat >> init-diabetcare-db.bat
echo echo. >> init-diabetcare-db.bat
echo echo 📊 Membuat database DiabetCare... >> init-diabetcare-db.bat
echo python manage.py makemigrations >> init-diabetcare-db.bat
echo python manage.py makemigrations analyzer >> init-diabetcare-db.bat
echo python manage.py migrate >> init-diabetcare-db.bat
echo echo. >> init-diabetcare-db.bat
echo echo 👤 Membuat superuser untuk admin Django... >> init-diabetcare-db.bat
echo echo Username: admin >> init-diabetcare-db.bat
echo echo Password: diabetcare123 >> init-diabetcare-db.bat
echo echo Email: admin@diabetcare.com >> init-diabetcare-db.bat
echo python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_superuser('admin', 'admin@diabetcare.com', 'diabetcare123') if not User.objects.filter(username='admin').exists() else print('Admin user already exists')" >> init-diabetcare-db.bat
echo echo. >> init-diabetcare-db.bat
echo echo ✅ Database DiabetCare siap digunakan! >> init-diabetcare-db.bat
echo echo 🔗 Admin panel: http://localhost:8000/admin/ >> init-diabetcare-db.bat
echo echo    Username: admin >> init-diabetcare-db.bat
echo echo    Password: diabetcare123 >> init-diabetcare-db.bat
echo pause >> init-diabetcare-db.bat

REM Create health check script
echo @echo off > check-diabetcare.bat
echo echo ========================================= >> check-diabetcare.bat
echo echo        DIABETCARE HEALTH CHECK >> check-diabetcare.bat
echo echo ========================================= >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking Python... >> check-diabetcare.bat
echo python --version >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking Node.js... >> check-diabetcare.bat
echo node --version >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking npm... >> check-diabetcare.bat
echo npm --version >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking Tesseract OCR... >> check-diabetcare.bat
echo tesseract --version >> check-diabetcare.bat
echo if %errorlevel% neq 0 ( >> check-diabetcare.bat
echo   echo ❌ Tesseract OCR belum terinstall >> check-diabetcare.bat
echo   echo 📥 Download dari: https://github.com/UB-Mannheim/tesseract/wiki >> check-diabetcare.bat
echo ) else ( >> check-diabetcare.bat
echo   echo ✅ Tesseract OCR terinstall >> check-diabetcare.bat
echo ) >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking DiabetCare backend... >> check-diabetcare.bat
echo cd backend >> check-diabetcare.bat
echo if exist venv ( >> check-diabetcare.bat
echo   echo ✅ Virtual environment ada >> check-diabetcare.bat
echo   call venv\Scripts\activate.bat >> check-diabetcare.bat
echo   python -c "import django; print(f'✅ Django {django.get_version()}')" >> check-diabetcare.bat
echo   if exist .env ( >> check-diabetcare.bat
echo     echo ✅ Environment file ada >> check-diabetcare.bat
echo   ) else ( >> check-diabetcare.bat
echo     echo ❌ Environment file (.env) tidak ada >> check-diabetcare.bat
echo   ) >> check-diabetcare.bat
echo ) else ( >> check-diabetcare.bat
echo   echo ❌ Virtual environment belum dibuat >> check-diabetcare.bat
echo ) >> check-diabetcare.bat
echo cd .. >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo 🔍 Checking DiabetCare frontend... >> check-diabetcare.bat
echo cd frontend >> check-diabetcare.bat
echo if exist diabetcare-frontend ( >> check-diabetcare.bat
echo   echo ✅ React app DiabetCare ada >> check-diabetcare.bat
echo   cd diabetcare-frontend >> check-diabetcare.bat
echo   if exist package.json ( >> check-diabetcare.bat
echo     echo ✅ Package.json ada >> check-diabetcare.bat
echo   ) >> check-diabetcare.bat
echo   cd .. >> check-diabetcare.bat
echo ) else ( >> check-diabetcare.bat
echo   echo ❌ React app DiabetCare belum dibuat >> check-diabetcare.bat
echo ) >> check-diabetcare.bat
echo cd .. >> check-diabetcare.bat
echo echo. >> check-diabetcare.bat
echo echo ========================================= >> check-diabetcare.bat
echo echo Health check selesai! >> check-diabetcare.bat
echo echo ========================================= >> check-diabetcare.bat
echo pause >> check-diabetcare.bat

echo ✅ Script tambahan dibuat:
echo   - init-diabetcare-db.bat (Setup database)
echo   - check-diabetcare.bat (Health check)
echo   - requirements.txt (Python dependencies)
echo.

REM Create README file
echo # 🩺 DiabetCare - Asisten Digital untuk Diabetes > README.md
echo. >> README.md
echo Aplikasi web progressive untuk membantu penderita diabetes mengelola kesehatan mereka dengan teknologi AI. >> README.md
echo. >> README.md
echo ## ✨ Fitur Utama >> README.md
echo. >> README.md
echo - 🔍 **Analisis Makanan**: Scan dan analisis komposisi makanan untuk diabetes >> README.md
echo - 👨‍⚕️ **Dokter AI**: Chatbot konsultasi diabetes 24/7 >> README.md
echo - 🍽️ **Generator Resep**: Buat resep sehat ramah diabetes >> README.md
echo - 📊 **Dashboard Kesehatan**: Monitoring dan tracking personal >> README.md
echo - 📱 **PWA**: Mobile-friendly, bisa diinstall seperti app native >> README.md
echo - 🎨 **Tema Khusus**: Warna tema diabetes (#FFECBD, #CDF4D3, #006B61) >> README.md
echo. >> README.md
echo ## 🚀 Quick Start >> README.md
echo. >> README.md
echo 1. Jalankan setup: `diabetcare-setup.bat` >> README.md
echo 2. Setup database: `init-diabetcare-db.bat` >> README.md
echo 3. Start aplikasi: `start-diabetcare.bat` >> README.md
echo 4. Buka http://localhost:3000 >> README.md
echo. >> README.md
echo ## 📋 Prerequisites >> README.md
echo. >> README.md
echo - Python 3.9+ >> README.md
echo - Node.js 18+ >> README.md
echo - Tesseract OCR >> README.md
echo - OpenAI API Key >> README.md
echo. >> README.md
echo ## 🏗️ Arsitektur >> README.md
echo. >> README.md
echo ```
echo DiabetCare/
echo ├── backend/                 # Django REST API
echo │   ├── analyzer/             # Main app
echo │   ├── nutrition_backend/    # Django settings
echo │   └── requirements.txt      # Python dependencies
echo ├── frontend/diabetcare-frontend/  # React PWA
echo │   ├── src/components/       # React components
echo │   ├── src/styles/          # CSS themes
echo │   └── public/manifest.json  # PWA config
echo └── scripts/                 # Setup & utility scripts
echo ``` >> README.md
echo. >> README.md
echo ## 🔧 Konfigurasi >> README.md
echo. >> README.md
echo Edit `backend/.env`: >> README.md
echo ```
echo OPENAI_API_KEY=your_openai_api_key_here
echo DEBUG=True
echo SECRET_KEY=your_secret_key
echo ``` >> README.md
echo. >> README.md
echo ## 🩺 Tentang DiabetCare >> README.md
echo. >> README.md
echo DiabetCare adalah asisten digital yang dirancang khusus untuk membantu penderita diabetes >> README.md
echo mengelola kesehatan mereka dengan lebih baik menggunakan teknologi AI dan machine learning. >> README.md
echo. >> README.md
echo **Disclaimer**: Aplikasi ini adalah alat bantu dan tidak menggantikan konsultasi medis profesional. >> README.md

echo ✅ README.md dibuat
echo.

echo 🎉 SETUP DIABETCARE LENGKAP!
echo.
echo Jalankan perintah berikut untuk memulai:
echo 1. init-diabetcare-db.bat (Setup database)
echo 2. start-diabetcare.bat (Start aplikasi)
echo.
echo Atau gunakan check-diabetcare.bat untuk mengecek status sistem.
echo.
pause