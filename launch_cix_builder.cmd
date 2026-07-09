@echo off
setlocal
cd /d "%~dp0"
py "%~dp0app.py"
if errorlevel 1 (
  echo.
  echo Application failed to start.
  pause
)
