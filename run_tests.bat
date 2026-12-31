@echo off
title EcoTrace - Automated Test Suite
cd /d "%~dp0backend"
echo ============================================================
echo Running EcoTrace Pytest Automated Test Suite...
echo ============================================================
call venv\Scripts\activate.bat
set PYTHONPATH=%cd%
pytest -v tests
pause
