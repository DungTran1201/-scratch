@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo Object Scraper Dashboard - Development Environment Setup
echo ============================================================

cd /d "%~dp0"

REM 1. Locate Python 3.12 via Windows Python Launcher (never use global pip)
py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.12 was not found via "py -3.12".
    echo Please install Python 3.12 and re-run setup.bat.
    exit /b 1
)
for /f "delims=" %%v in ('py -3.12 --version') do echo [INFO] Found %%v

REM 2. Create isolated virtual environment .venv
if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Creating virtual environment .venv with Python 3.12...
    py -3.12 -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create .venv.
        exit /b 1
    )
) else (
    echo [INFO] Reusing existing .venv virtual environment.
)

set "VENV_PY=.venv\Scripts\python.exe"

echo [INFO] Verifying .venv Python version...
"%VENV_PY%" --version
if errorlevel 1 exit /b 1

REM 3. Upgrade pip/setuptools/wheel strictly inside .venv
echo [INFO] Upgrading pip, setuptools, and wheel inside .venv...
"%VENV_PY%" -m pip install --upgrade pip setuptools wheel
if errorlevel 1 exit /b 1

REM 4. Install runtime and development dependencies strictly inside .venv
if exist "requirements.txt" (
    echo [INFO] Installing runtime dependencies from requirements.txt...
    "%VENV_PY%" -m pip install -r requirements.txt
    if errorlevel 1 exit /b 1
) else (
    echo [ERROR] requirements.txt not found.
    exit /b 1
)

if exist "requirements-dev.txt" (
    echo [INFO] Installing development dependencies from requirements-dev.txt...
    "%VENV_PY%" -m pip install -r requirements-dev.txt
    if errorlevel 1 exit /b 1
) else (
    echo [WARN] requirements-dev.txt not found, skipping dev dependencies.
)

REM 5. Verify dependency consistency
echo [INFO] Running pip check inside .venv...
"%VENV_PY%" -m pip check
if errorlevel 1 (
    echo [ERROR] Dependency conflicts detected by pip check.
    exit /b 1
)

REM 6. Prepare isolated Playwright-managed Chromium profile directory
set "PROFILE_DIR=%LOCALAPPDATA%\ObjectScraper\BrowserProfile"
if not exist "%PROFILE_DIR%" (
    echo [INFO] Creating isolated browser profile directory: %PROFILE_DIR%
    mkdir "%PROFILE_DIR%"
    if errorlevel 1 exit /b 1
) else (
    echo [INFO] Isolated browser profile directory already exists: %PROFILE_DIR%
)

REM 7. Install Playwright Chromium browser (no personal Chrome profile touched)
echo [INFO] Installing Playwright-managed Chromium...
"%VENV_PY%" -m playwright install chromium
if errorlevel 1 (
    echo [ERROR] Playwright Chromium installation failed.
    exit /b 1
)

REM 8. Create local .env from template if absent (do not overwrite existing .env)
if not exist ".env" (
    if exist ".env.example" (
        echo [INFO] Creating local .env from .env.example...
        copy /Y ".env.example" ".env" >nul
    )
) else (
    echo [INFO] Existing .env preserved.
)

echo ============================================================
echo [DONE] Environment setup completed cleanly in .venv.
echo Browser profile: %PROFILE_DIR%
echo Activate with:   .\.venv\Scripts\Activate.ps1
echo Run tests with:  python -m pytest
echo ============================================================
exit /b 0
