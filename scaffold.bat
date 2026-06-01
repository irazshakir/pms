@echo off
REM Run from project root: double-click or `scaffold.bat`
cd /d "%~dp0"
python scripts\scaffold_structure.py %*
if errorlevel 1 (
    echo.
    echo Failed. Ensure Python is installed and on PATH.
    pause
    exit /b 1
)
pause
