@echo off
title MF Analyzer - Frontend (Port 5173)
cls
echo =====================================================
echo   MF ANALYZER - React Frontend
echo   Opening at: http://localhost:5173
echo   Start backend first with start_backend.bat, or use run.bat for both.
echo   Press Ctrl+C to stop.
echo =====================================================
echo.
cd /d "%~dp0frontend"
if errorlevel 1 (
    echo Could not find the frontend folder.
    pause
    exit /b 1
)
npm.cmd run dev
pause
