@echo off
echo Starting React Frontend for mobile access...
echo.
echo Finding your IP address...
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /c:"IPv4 Address"') do (
    set "ip=%%i"
    set "ip=!ip: =!"
    echo Your IP: !ip!
    echo Access from mobile: http://!ip!:3000
    echo.
)

cd frontend\nutrition-frontend
set BROWSER=none
set HOST=0.0.0.0
npm start
pause