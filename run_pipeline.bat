@echo off
echo.
echo ========================================
echo   HEALTH GUIDELINE AUTOMATION PIPELINE
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
if not exist "venv\Lib\site-packages\requests" (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if spaCy model is installed
python -c "import spacy; spacy.load('en_core_web_sm')" >nul 2>&1
if errorlevel 1 (
    echo Downloading spaCy English model...
    python -m spacy download en_core_web_sm
    if errorlevel 1 (
        echo ERROR: Failed to download spaCy model
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo   PIPELINE READY TO RUN
echo ========================================
echo.
echo Available commands:
echo.
echo 1. Quick Demo (recommended for first run):
echo    python run_pipeline.py --config quick_demo
echo.
echo 2. Show all configurations:
echo    python run_pipeline.py --list-configs
echo.
echo 3. Get help:
echo    python run_pipeline.py --help
echo.
echo 4. Process local files only:
echo    python run_pipeline.py --config development --local-files file1.pdf
echo.

REM Run quick demo by default
set /p choice="Press Enter to run Quick Demo, or type 'help' for options: "

if /i "%choice%"=="help" (
    python run_pipeline.py --help
) else (
    echo.
    echo Running Quick Demo...
    echo.
    python run_pipeline.py --config quick_demo
)

echo.
echo Pipeline completed. Check the output directory for results.
echo.
pause 