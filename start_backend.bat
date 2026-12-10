@echo off
title MF Analyzer - Backend (Port 8000)
set "ROOT=%~dp0"
set "PYTHON=python"

%PYTHON% -c "import fastapi, uvicorn, pandas" >nul 2>&1
if errorlevel 1 set "PYTHON=py -3.13"

%PYTHON% -c "import fastapi, uvicorn, pandas" >nul 2>&1
if errorlevel 1 (
    echo Backend dependencies are missing from the available Python environments.
    echo Install FastAPI, Uvicorn, pandas, numpy, requests, and python-multipart, then retry.
    pause
    exit /b 1
)

cd /d "%ROOT%"
echo Starting FastAPI backend on http://localhost:8000
%PYTHON% -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause
