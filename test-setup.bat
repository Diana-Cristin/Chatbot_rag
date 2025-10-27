@echo off
echo Testing PDF Chat Application Setup...

echo Testing backend health endpoint...
curl -s -o nul -w "%%{http_code}" http://localhost:8080/health > temp_response.txt
set /p response=<temp_response.txt
del temp_response.txt

if "%response%"=="200" (
    echo ✅ Backend is healthy
) else (
    echo ❌ Backend health check failed (HTTP %response%^)
)

echo Testing frontend accessibility...
curl -s -o nul -w "%%{http_code}" http://localhost:7860 > temp_response.txt
set /p response=<temp_response.txt
del temp_response.txt

if "%response%"=="200" (
    echo ✅ Frontend is accessible
) else (
    echo ❌ Frontend accessibility check failed (HTTP %response%^)
)

echo.
echo If both tests pass, your application is ready!
echo Frontend: http://localhost:7860
echo Backend API: http://localhost:8080/docs
pause