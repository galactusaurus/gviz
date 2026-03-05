@echo off
REM Audio Visualizer Setup and Execution Script
REM This script verifies Python, pip, and all required packages, then runs the audio visualizer

setlocal enabledelayedexpansion

REM Set the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d %SCRIPT_DIR%

echo.
echo ====================================================
echo Audio Visualizer - Setup and Execution
echo ====================================================
echo.

REM Check if Python is installed
echo [1/5] Checking if Python is installed...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo   Found: %PYTHON_VERSION%

REM Check if pip is installed
echo.
echo [2/5] Checking if pip is installed...
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not installed
    echo Please install pip or reinstall Python with pip enabled
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python -m pip --version') do set PIP_VERSION=%%i
echo   Found: %PIP_VERSION%

REM Check if venv exists, if not create it
echo.
echo [3/5] Checking virtual environment...
if not exist "venv" (
    echo   Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo   Virtual environment created successfully
) else (
    echo   Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [4/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo   Virtual environment activated

REM Install required packages
echo.
echo [5/5] Installing required packages...
echo   Installing: sounddevice, numpy, matplotlib
python -m pip install --upgrade pip >nul 2>&1
python -m pip install sounddevice numpy matplotlib
if errorlevel 1 (
    echo ERROR: Failed to install required packages
    pause
    exit /b 1
)
echo   Packages installed successfully

REM Verify packages are installed
echo.
echo ====================================================
echo Verifying installation...
echo ====================================================
echo.

python -c "import sounddevice; print('  sounddevice: OK')" 2>nul || (echo ERROR: sounddevice import failed & pause & exit /b 1)
python -c "import numpy; print('  numpy: OK')" 2>nul || (echo ERROR: numpy import failed & pause & exit /b 1)
python -c "import matplotlib; print('  matplotlib: OK')" 2>nul || (echo ERROR: matplotlib import failed & pause & exit /b 1)

echo.
echo ====================================================
echo All dependencies verified! Starting Audio Visualizer...
echo ====================================================
echo.
echo Press Ctrl+C to stop the visualizer
echo.

REM Run the audio visualizer
python audio_visualizer.py

pause
