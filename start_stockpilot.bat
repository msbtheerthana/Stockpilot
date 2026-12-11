
@echo off
cd /d D:\stockpilot

start "StockPilot Server" cmd /k "cd /d D:\stockpilot && call venv\Scripts\activate.bat && python manage.py runserver 8001"

echo Waiting for StockPilot server...

:wait
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8001/login/ -TimeoutSec 1 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1

if errorlevel 1 (
    timeout /t 1 /nobreak >nul
    goto wait
)

echo StockPilot is ready!
start "" http://127.0.0.1:8001/login/
exit
