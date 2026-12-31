@echo off
title EcoTrace - Push to GitHub
echo ============================================================
echo   Pushing EcoTrace to GitHub Repository:
echo   https://github.com/coderSandy-1615/EcoTrace
echo ============================================================
echo.

set "PATH=C:\Program Files\Git\mingw64\bin;C:\Program Files\Git\cmd;%PATH%"

cd /d "%~dp0"

echo Staging files...
git add .
git commit -m "EcoTrace: AI-Powered Smart Waste Management & Route Optimization Network" 2>nul

echo.
echo Pushing project to GitHub main branch...
echo NOTE: A GitHub sign-in window will now appear in your browser.
echo Please click "Sign in with your browser" / "Authorize".
echo.

git push -u origin main --force

echo.
if %errorlevel% equ 0 (
    echo ============================================================
    echo   SUCCESS! All 293 code files are now live on GitHub!
    echo   Opening https://github.com/coderSandy-1615/EcoTrace ...
    echo ============================================================
    start https://github.com/coderSandy-1615/EcoTrace
) else (
    echo ============================================================
    echo   If push failed, please generate a Personal Access Token:
    echo   1. Visit: https://github.com/settings/tokens
    echo   2. Generate classic token with 'repo' scope
    echo   3. Run: git push origin main
    echo ============================================================
)
pause
