#!/bin/bash
# Build executable for macOS (App Bundle)
# Run from project root: ./build_mac.sh

set -e

echo "🔧 Building FertCalc for macOS..."

# Check if python3.11 is available
if ! command -v python3.11 &> /dev/null; then
    echo "❌ Error: python3.11 not found."
    echo "Install with: brew install python-tk@3.11"
    exit 1
fi

# Install PyInstaller if not present
echo "📦 Ensuring PyInstaller is installed..."
python3.11 -m pip install --upgrade pyinstaller -q

# Build the executable
echo "🏗️  Building macOS app bundle..."
python3.11 -m PyInstaller \
    --windowed \
    --name "FertCalc" \
    --osx-bundle-identifier "com.fertcalc.app" \
    --icon=icon.icns \
    --add-data "salt_db.py:." \
    --add-data "calculator.py:." \
    --add-data "models.py:." \
    --add-data "gui.py:." \
    main.py

echo "✅ Build complete!"
echo "📁 Output: dist/FertCalc.app"
echo "🚀 To run: open dist/FertCalc.app"
