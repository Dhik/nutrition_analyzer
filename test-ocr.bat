@echo off
echo ========================================
echo    TESSERACT OCR SETUP AND TEST
echo ========================================
echo.

REM Check if Tesseract is installed
echo Checking Tesseract installation...
tesseract --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Tesseract not found in PATH
    echo.
    echo Please install Tesseract OCR:
    echo 1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
    echo 2. Install to default location: C:\Program Files\Tesseract-OCR\
    echo 3. Add to Windows PATH or use the path in Django settings
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Tesseract found in PATH
    tesseract --version
)

echo.
echo Testing Tesseract with Python...
cd backend
call venv\Scripts\activate.bat

echo.
echo Installing/checking pytesseract...
pip install pytesseract Pillow

echo.
echo Testing OCR functionality...
python -c "
import pytesseract
from PIL import Image
import os

# Try to find tesseract
try:
    version = pytesseract.get_tesseract_version()
    print(f'✅ Pytesseract working! Version: {version}')
except Exception as e:
    print(f'❌ Pytesseract error: {e}')
    print('Setting tesseract path manually...')
    
    # Common installation paths
    paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Users\%USERNAME%\AppData\Local\Tesseract-OCR\tesseract.exe'
    ]
    
    for path in paths:
        if os.path.exists(path):
            print(f'Found tesseract at: {path}')
            pytesseract.pytesseract.tesseract_cmd = path
            try:
                version = pytesseract.get_tesseract_version()
                print(f'✅ Tesseract working with manual path! Version: {version}')
                print(f'Add this to your OCR service:')
                print(f'pytesseract.pytesseract.tesseract_cmd = r\'{path}\'')
                break
            except:
                continue
    else:
        print('❌ Could not find working tesseract installation')
"

echo.
echo ========================================
echo OCR Test Complete
echo ========================================
pause