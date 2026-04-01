@echo off
setlocal
cd /d %~dp0

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: .venv is missing. Run dev_setup_windows.bat first.
    pause
    exit /b 1
)

call .venv\Scripts\activate

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

pyinstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --name OfflineVideoToSRT ^
  --paths src ^
  --add-data "models;models" ^
  --add-data "tools;tools" ^
  --add-data "assets;assets" ^
  src\main.py

echo.
echo Build complete.
echo Deliver this folder:
echo dist\OfflineVideoToSRT\
pause