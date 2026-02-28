@echo off
REM ============================================================
REM SKE Monitor - Run Script (Windows)
REM ============================================================
SET PROJECT_DIR=%~dp0..
SET VENV_PYTHON=%PROJECT_DIR%\.venv\Scripts\python.exe

IF NOT EXIST "%VENV_PYTHON%" (
    echo Virtual environment not found. Run install.bat first.
    pause
    exit /b 1
)

IF NOT EXIST "%PROJECT_DIR%\.env" (
    echo .env file not found. Copy .env.example to .env and fill in credentials.
    pause
    exit /b 1
)

echo Starting SKE Monitor...
cd /d "%PROJECT_DIR%"
"%VENV_PYTHON%" main.py %*
