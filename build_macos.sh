#!/bin/bash
# Build script for macOS .app bundle
#
# Usage:
#   ./build_macos.sh                    # Build without custom icon
#   ./build_macos.sh icon.icns          # Build with custom icon

echo "Building quikTMX for macOS..."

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
rm -rf build dist "quikTMX.app"

# Build with PyInstaller
# Using --onedir with --windowed automatically creates a proper .app bundle on macOS
python3 -m PyInstaller --clean \
    --name "quikTMX" \
    --windowed \
    --onedir \
    $ICON_FLAG \
    --add-data "src:src" \
    --add-data "ui:ui" \
    --add-data "utils:utils" \
    --hidden-import=PyQt6.QtCore \
    --hidden-import=PyQt6.QtGui \
    --hidden-import=PyQt6.QtWidgets \
    --hidden-import=openpyxl \
    --hidden-import=openpyxl.cell \
    --hidden-import=openpyxl.workbook \
    --hidden-import=openpyxl.worksheet \
    --hidden-import=xml.etree.ElementTree \
    --collect-all PyQt6 \
    --collect-all openpyxl \
    main_qt.py

# Check if build was successful
if [ -d "dist/quikTMX.app" ] && [ -f "dist/quikTMX.app/Contents/MacOS/quikTMX" ]; then
    echo ""
    echo "✓ Build successful! PyInstaller created app bundle automatically."
    
    APP_BUNDLE="dist/quikTMX.app"
    
    # Remove quarantine attribute (fixes "damaged or incomplete" error)
    echo "Removing quarantine attribute..."
    xattr -cr "$APP_BUNDLE"
    
    echo ""
    echo "✓ Application bundle: $APP_BUNDLE"
    echo ""
    echo "To create a DMG installer, you can use:"
    echo "  hdiutil create -volname 'quikTMX' -srcfolder '$APP_BUNDLE' -ov -format UDZO 'quikTMX.dmg'"
    echo ""
    echo "Note: If you still see 'damaged or incomplete' error, right-click the app"
    echo "      and select 'Open', or run: xattr -cr '$APP_BUNDLE'"
else
    echo "✗ Build failed! App bundle not found or incomplete."
    exit 1
fi
