@echo off
REM Build executable for Windows
REM Run from project root: build_windows.bat

setlocal enabledelayedexpansion

echo Building FertCalc for Windows...

REM Check if python3 is available
where python3 >nul 2>nul
if errorlevel 1 (
    echo Error: Python 3 not found in PATH
    echo Install from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Install PyInstaller
echo Installing PyInstaller...
python3 -m pip install --upgrade pyinstaller -q

REM Build the executable
echo Building Windows executable...
python3 -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "FertCalc" ^
    --icon=icon.ico ^
    main.py

echo.
echo Build complete!
echo Output: dist\FertCalc.exe
echo To run: dist\FertCalc.exe
pause
