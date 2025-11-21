@echo off
REM Medical Image Enhancer - Frontend Startup Script

echo.
echo ========================================
echo  Medical Image Enhancer - Frontend
echo ========================================
echo.

cd /d "%~dp0frontend"

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
)

REM Start React development server
echo.
echo ========================================
echo  Starting React Development Server...
echo  Frontend: http://localhost:3000
echo ========================================
echo.

call npm start

pause
