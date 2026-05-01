@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
    python -m pip install --upgrade pip
)

call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python main.py
if errorlevel 1 (
    echo.
    echo AirTouch exited with an error.
    pause
)
endlocal
