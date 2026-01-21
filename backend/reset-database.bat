@echo off
echo ==========================================
echo    RESET DIABETCARE DATABASE
echo ==========================================
echo.
echo ⚠️ This will delete all existing data!
set /p confirm="Are you sure? Type 'YES' to continue: "

if /i "%confirm%" neq "YES" (
    echo Cancelled.
    pause
    exit /b 0
)

echo.
echo 🗑️ Deleting old database and migrations...

REM Navigate to backend
cd backend
call venv\Scripts\activate.bat

REM Delete database file
if exist db.sqlite3 del db.sqlite3

REM Delete old migrations (keep __init__.py)
if exist analyzer\migrations (
    cd analyzer\migrations
    for %%f in (*) do if not "%%f"=="__init__.py" del "%%f"
    cd ..\..
)

echo.
echo 📊 Creating fresh database...

REM Create new migrations
python manage.py makemigrations analyzer
python manage.py makemigrations
python manage.py migrate

echo.
echo 👤 Creating admin user...
echo Default admin credentials:
echo Username: admin
echo Password: diabetcare123
echo Email: admin@diabetcare.com

python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_superuser('admin', 'admin@diabetcare.com', 'diabetcare123') if not User.objects.filter(username='admin').exists() else print('Admin already exists')"

echo.
echo ✅ Database reset complete!
echo.
echo 🔗 Access points:
echo   • Admin: http://localhost:8000/admin/
echo   • Username: admin
echo   • Password: diabetcare123
echo.
echo Ready to start: python manage.py runserver
pause