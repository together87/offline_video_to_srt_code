@echo off
setlocal
cd /d %~dp0

where py >nul 2>nul
if %errorlevel%==0 (
    set "PY_CMD=py -3.11"
) else (
    set "PY_CMD=python"
)

if not exist ".venv\Scripts\python.exe" (
    %PY_CMD% -m venv .venv
)

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Could not create virtual environment.
    pause
    exit /b 1
)

call .venv\Scripts\activate

python -m ensurepip --upgrade
if errorlevel 1 (
    echo ERROR: ensurepip failed.
    pause
    exit /b 1
)

python -m pip install --no-index --find-links=wheelhouse\windows-py311 -r requirements-runtime.txt
if errorlevel 1 (
    echo ERROR: Runtime dependency installation failed.
    pause
    exit /b 1
)

python -m pip install --no-index --find-links=wheelhouse\windows-py311 -r requirements-build.txt
if errorlevel 1 (
    echo ERROR: Build dependency installation failed.
    pause
    exit /b 1
)

echo.
echo Offline development environment is ready.
python --version
python -m pip --version
pause