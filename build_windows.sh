#!/bin/bash
# Build script for Windows executable (run on Windows with Git Bash or WSL)
#
# Usage:
#   ./build_windows.sh              # Build without custom icon
#   ./build_windows.sh icon.ico      # Build with custom icon

echo "Building quikTMX for Windows..."

# Check for custom icon
ICON_FILE="$1"
ICON_FLAG=""

if [ -n "$ICON_FILE" ]; then
    if [ -f "$ICON_FILE" ]; then
        echo "Using custom icon: $ICON_FILE"
        ICON_FLAG="--icon=$ICON_FILE"
    else
        echo "Warning: Icon file '$ICON_FILE' not found. Building without custom icon."
    fi
fi

# Clean previous builds
rm -rf build dist "quikTMX.spec"

# Build with PyInstaller
# Using --onefile creates a single .exe file (easier to distribute)
python3 -m PyInstaller --clean \
    --name "quikTMX" \
    --windowed \
    --onefile \
    $ICON_FLAG \
    --add-data "src;src" \
    --add-data "ui;ui" \
    --add-data "utils;utils" \
    --hidden-import=PyQt6.QtCore \
    --hidden-import=PyQt6.QtGui \
    --hidden-import=PyQt6.QtWidgets \
    --hidden-import=openpyxl \
    --hidden-import=openpyxl.cell \
    --hidden-import=openpyxl.workbook \
    --hidden-import=openpyxl.worksheet \
    --hidden-import=xml.etree.ElementTree \
    --collect-all openpyxl \
    main_qt.py

# Check if build was successful
if [ -f "dist/quikTMX.exe" ]; then
    echo ""
    echo "✓ Build successful!"
    echo "Executable: dist/quikTMX.exe"
else
    echo "✗ Build failed!"
    exit 1
fi
