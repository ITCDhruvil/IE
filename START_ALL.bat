@echo off
REM Medical Image Enhancer - Start Both Backend and Frontend

echo.
echo ================================================
echo  Medical Image Enhancer - Complete System
echo ================================================
echo.
echo This script will start both backend and frontend.
echo Two new windows will open.
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
pause

REM Start backend in new window
start "Medical Image Enhancer - Backend" cmd /k "cd /d "%~dp0" && call START_BACKEND.bat"

REM Wait a moment for backend to start
timeout /t 3 /nobreak

REM Start frontend in new window
start "Medical Image Enhancer - Frontend" cmd /k "cd /d "%~dp0" && call START_FRONTEND.bat"

echo.
echo ================================================
echo  Both services are starting...
echo  Backend: http://localhost:8000
echo  Frontend: http://localhost:3000
echo ================================================
echo.
echo Waiting for services to be ready...
timeout /t 5 /nobreak

REM Try to open browser
start http://localhost:3000

echo.
echo Ready! Open http://localhost:3000 in your browser.
echo.
