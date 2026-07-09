@echo off
setlocal
cd /d "%~dp0"

echo Installing build dependencies...
py -m pip install -r requirements.txt
if errorlevel 1 goto fail

echo Building 3DS Packaging Studio executable...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name 3DS-Packaging-Studio app.py
if errorlevel 1 goto fail

echo.
echo Build completed:
echo %~dp0dist\3DS-Packaging-Studio.exe
pause
exit /b 0

:fail
echo.
echo Build failed.
pause
exit /b 1
