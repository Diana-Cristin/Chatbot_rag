@echo off

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please edit .env file and add your GROQ_API_KEY, then run this script again.
    pause
    exit /b 1
)

REM Check if GROQ_API_KEY is set (basic check)
findstr /C:"GROQ_API_KEY=" .env | findstr /V /C:"GROQ_API_KEY=$" | findstr /V /C:"GROQ_API_KEY= " >nul
if errorlevel 1 (
    echo Please set your GROQ_API_KEY in the .env file
    pause
    exit /b 1
)

echo Starting PDF Chat Application...
echo Backend will be available at: http://localhost:8080
echo Frontend will be available at: http://localhost:7860
echo.

docker-compose up --build