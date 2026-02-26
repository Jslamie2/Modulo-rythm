@echo off
REM Build script for Windows

echo Building PolyTrig Synthesizer for Windows...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.8+
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

REM Build executable
echo Building executable...
pyinstaller --onefile --name polytrig ^
    --add-data "src\resources;resources" ^
    --icon=NONE ^
    cli.py

echo.
echo Build complete! Executable in dist/polytrig.exe
echo.
pause
