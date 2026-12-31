@echo off
title EcoTrace - Master System Launcher
cd /d "%~dp0"
echo ============================================================
echo   Starting EcoTrace AI Waste & Route Optimization Network
echo   Intelligent Municipal Waste Management Platform
echo ============================================================

echo.
echo [1/2] Starting Flask Backend Server (Port 5000)...
start "EcoTrace - Backend API" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && python run.py"

echo [2/2] Starting React + Vite Frontend (Port 5173)...
start "EcoTrace - Web Client" cmd /k "cd /d "%~dp0web" && npm run dev"

echo.
echo Waiting 5 seconds for servers to start...
timeout /t 5 /nobreak >nul

echo Launching browser to http://localhost:5173/ ...
start http://localhost:5173/

echo.
echo ============================================================
echo   EcoTrace is now running!
echo   Frontend : http://localhost:5173/
echo   Backend  : http://127.0.0.1:5000/api/v1/health
echo.
echo   NOTE: Keep the two server terminal windows open while
echo   using the application. Close them to stop the project.
echo ============================================================
pause
