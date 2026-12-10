@echo off
title Mutual Fund Portfolio Intelligence System
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run.ps1"
if errorlevel 1 pause
