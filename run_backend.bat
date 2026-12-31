@echo off
title EcoTrace - Backend Server
cd /d "%~dp0backend"
echo ============================================================
echo Starting EcoTrace Flask REST API and Socket.IO Server...
echo ============================================================
call venv\Scripts\activate.bat
set PYTHONPATH=%cd%
python run.py
pause
