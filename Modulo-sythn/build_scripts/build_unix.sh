#!/bin/bash
# Build script for macOS and Linux

set -e

echo "Building PolyTrig Synthesizer..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found"
    exit 1
fi

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)     PLATFORM=Linux;;
    Darwin*)    PLATFORM=Mac;;
    CYGWIN*)    PLATFORM=Cygwin;;
    MINGW*)     PLATFORM=MinGw;;
    *)          PLATFORM="UNKNOWN:${OS}"
esac

echo "Detected platform: ${PLATFORM}"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Install PyInstaller
pip install pyinstaller

# Build based on platform
if [ "${PLATFORM}" = "Mac" ]; then
    echo "Building macOS app..."
    pyinstaller --onefile --windowed --name polytrig \
        --add-data "src/resources:resources" \
        cli.py

    # Create macOS app bundle structure
    mkdir -p "dist/PolyTrig Synth.app/Contents/MacOS"
    mkdir -p "dist/PolyTrig Synth.app/Contents/Resources"

    cat > "dist/PolyTrig Synth.app/Contents/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>polytrig</string>
    <key>CFBundleIdentifier</key>
    <string>com.yourcompany.polytrig</string>
    <key>CFBundleName</key>
    <string>PolyTrig Synth</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
</dict>
</plist>
EOF

    mv dist/polytrig "dist/PolyTrig Synth.app/Contents/MacOS/"
    echo "macOS app bundle created!"

elif [ "${PLATFORM}" = "Linux" ]; then
    echo "Building Linux executable..."
    pyinstaller --onefile --name polytrig \
        --add-data "src/resources:resources" \
        cli.py

    # Create AppImage structure (optional)
    mkdir -p dist/polytrig-appimage/usr/bin
    mkdir -p dist/polytrig-appimage/usr/share/applications

    cp dist/polytrig dist/polytrig-appimage/usr/bin/

    cat > dist/polytrig-appimage/usr/share/applications/polytrig.desktop << EOF
[Desktop Entry]
Name=PolyTrig Synth
Exec=polytrig
Type=Application
Terminal=true
Categories=AudioVideo;Audio;
EOF

    echo "Linux executable created!"
fi

echo ""
echo "Build complete!"
echo "Output in dist/"
