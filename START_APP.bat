@echo off
cd /d "%~dp0"
echo Checking port 3000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000 ^| findstr LISTENING') do taskkill /F /PID %%a >nul 2>&1
echo Starting Smart Manufacturing IoT Demo Warehouse...
start "" http://localhost:3000
node src/server.js
pause
