@echo off
REM ============================================================
REM SKE Monitor - Windows Installation Script
REM For office network / developer machine setup
REM ============================================================

echo ============================================
echo  SKE Monitor - Installation (Windows)
echo ============================================
echo.

SET SCRIPT_DIR=%~dp0
SET PROJECT_DIR=%SCRIPT_DIR%..
SET VENV_DIR=%PROJECT_DIR%\.venv

REM Check Python
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found. Install from https://www.python.org/
    echo Make sure Python is added to PATH during installation.
    pause
    exit /b 1
)

FOR /F "tokens=*" %%G IN ('python --version 2^>^&1') DO SET PYVER=%%G
echo Using: %PYVER%
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv "%VENV_DIR%"
IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo Virtual environment created at %VENV_DIR%
echo.

REM Install dependencies
echo Upgrading pip...
"%VENV_DIR%\Scripts\pip.exe" install --upgrade pip --quiet

echo Installing dependencies...
"%VENV_DIR%\Scripts\pip.exe" install -r "%PROJECT_DIR%\requirements.txt"
IF %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Copy .env if not present
IF NOT EXIST "%PROJECT_DIR%\.env" (
    copy "%PROJECT_DIR%\.env.example" "%PROJECT_DIR%\.env"
    echo Created .env from .env.example
    echo !! IMPORTANT: Edit .env with your credentials before running !!
    echo.
)

echo ============================================
echo  Installation Complete!
echo ============================================
echo.
echo Next steps:
echo   1. Edit .env with your credentials
echo   2. Run: run.bat
echo.
pause
