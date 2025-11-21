@echo off
REM Medical Image Enhancer - Backend Startup Script

echo.
echo ========================================
echo  Medical Image Enhancer - Backend
echo ========================================
echo.

cd /d "%~dp0backend"

REM Check if venv exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies if needed
echo Checking dependencies...
pip install -q -r requirements.txt

REM Run migrations
echo Running migrations...
python manage.py migrate

REM Start server
echo.
echo ========================================
echo  Starting Django Server...
echo  Backend: http://localhost:8000
echo  API: http://localhost:8000/api/
echo ========================================
echo.

python manage.py runserver

pause
