@echo off
echo ========================================
echo        CORS CHECK AND FIX SCRIPT
echo ========================================
echo.

cd backend
call venv\Scripts\activate.bat

echo Checking django-cors-headers installation...
pip show django-cors-headers
if %errorlevel% neq 0 (
    echo Installing django-cors-headers...
    pip install django-cors-headers
) else (
    echo ✅ django-cors-headers is installed
)

echo.
echo Checking Django settings...
python -c "
import django
import os
import sys
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nutrition_backend.settings')
django.setup()

from django.conf import settings

print('✅ CORS Check:')
print(f'CORS_ALLOW_ALL_ORIGINS: {getattr(settings, \"CORS_ALLOW_ALL_ORIGINS\", \"Not set\")}')
print(f'CORS_ALLOWED_ORIGINS: {getattr(settings, \"CORS_ALLOWED_ORIGINS\", \"Not set\")}')
print(f'MIDDLEWARE: corsheaders in middleware: {\"corsheaders.middleware.CorsMiddleware\" in settings.MIDDLEWARE}')
print(f'INSTALLED_APPS: corsheaders in apps: {\"corsheaders\" in settings.INSTALLED_APPS}')
"

echo.
echo Testing API endpoint...
python -c "
import django
import os
import sys
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nutrition_backend.settings')
django.setup()

from django.test import Client
client = Client()

try:
    response = client.get('/api/health/')
    print(f'✅ API Health Check: Status {response.status_code}')
    if hasattr(response, 'json'):
        print(f'Response: {response.json()}')
except Exception as e:
    print(f'❌ API Error: {e}')
"

echo.
echo Testing CORS headers...
python manage.py shell -c "
from django.http import HttpResponse
from django.test import RequestFactory
from corsheaders.middleware import CorsMiddleware

def dummy_view(request):
    return HttpResponse('OK')

# Test CORS middleware
factory = RequestFactory()
request = factory.options('/api/analyze/', HTTP_ORIGIN='http://localhost:3000')
middleware = CorsMiddleware(dummy_view)
response = middleware(request)

print('CORS Headers in response:')
for header, value in response.items():
    if 'cors' in header.lower() or 'access-control' in header.lower():
        print(f'{header}: {value}')
"

echo.
echo ========================================
echo CORS Fix Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Restart Django server: python manage.py runserver
echo 2. Test frontend connection again
echo 3. Check browser console for any remaining errors
echo.
pause