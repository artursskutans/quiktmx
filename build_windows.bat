@echo off
REM Build script for Windows executable
REM
REM Usage:
REM   build_windows.bat           Build without custom icon
REM   build_windows.bat icon.ico   Build with custom icon

echo Building quikTMX for Windows...

REM Check for custom icon
set ICON_FILE=%1
set ICON_FLAG=

if not "%ICON_FILE%"=="" (
    if exist "%ICON_FILE%" (
        echo Using custom icon: %ICON_FILE%
        set ICON_FLAG=--icon=%ICON_FILE%
    ) else (
        echo Warning: Icon file '%ICON_FILE%' not found. Building without custom icon.
    )
)

REM Clean previous builds
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "quikTMX.spec" del "quikTMX.spec"

REM Build with PyInstaller
REM Using --onefile creates a single .exe file (easier to distribute)
python -m PyInstaller --clean ^
    --name "quikTMX" ^
    --windowed ^
    --onefile ^
    %ICON_FLAG% ^
    --add-data "src;src" ^
    --add-data "ui;ui" ^
    --add-data "utils;utils" ^
    --hidden-import=PyQt6.QtCore ^
    --hidden-import=PyQt6.QtGui ^
    --hidden-import=PyQt6.QtWidgets ^
    --hidden-import=openpyxl ^
    --hidden-import=openpyxl.cell ^
    --hidden-import=openpyxl.workbook ^
    --hidden-import=openpyxl.worksheet ^
    --hidden-import=xml.etree.ElementTree ^
    --collect-all openpyxl ^
    main_qt.py

REM Check if build was successful
if exist "dist\quikTMX.exe" (
    echo.
    echo Build successful!
    echo Executable: dist\quikTMX.exe
) else (
    echo Build failed!
    exit /b 1
)

pause
