# FertCalc — Executable Build & Distribution Guide

## Quick Start

### macOS
```bash
# Make the build script executable
chmod +x build_mac.sh

# Run the build
./build_mac.sh
```

**Output:** `dist/FertCalc.app` — **Double-click to run (no terminal needed)**

---

### Windows

1. **Install Python 3.9+** from [python.org](https://www.python.org/downloads/)
   - ✅ Check "Add Python to PATH" during installation
   
2. **Run the build script:**
   ```cmd
   build_windows.bat
   ```

**Output:** `dist\FertCalc.exe` — **Double-click to run (no terminal needed)**

---

## What You Get

### macOS
- **FertCalc.app** — Native macOS application bundle
- Single click to launch from Applications folder or by double-clicking
- No terminal window visible
- Gatekeeper-signed for secure execution

### Windows
- **FertCalc.exe** — Standalone Windows executable
- Single click to launch from File Explorer or desktop shortcut
- No terminal window visible
- No Python installation required on end users' machines

---

## Distribution

### Sharing macOS Version
1. Build: `./build_mac.sh`
2. Drag `dist/FertCalc.app` to a ZIP file 
3. Share the ZIP (users extract and double-click FertCalc.app)

### Sharing Windows Version
1. Build: `build_windows.bat`
2. Drag `dist/FertCalc.exe` to a ZIP file
3. Share the ZIP (users extract and double-click FertCalc.exe)

---

## For End Users (No Dev Knowledge Required)

**macOS Users:**
1. Download and extract the ZIP
2. Double-click `FertCalc.app` or drag it to `Applications` folder
3. App launches immediately

**Windows Users:**
1. Download and extract the ZIP
2. Double-click `FertCalc.exe`
3. App launches immediately

---

## Prerequisites for Developers

### macOS
```bash
# Install Python 3.11 with tkinter (required once)
brew install python-tk@3.11

# Make build script executable (required once)
chmod +x build_mac.sh
```

### Windows
- Python 3.9+ from [python.org](https://www.python.org/downloads/)
- Ensure `python3` is in PATH

---

## Build Customization

Edit the build scripts to change:
- **Icon:** Replace `icon.icns` (Mac) or `icon.ico` (Windows) with your own
- **App name:** Change `--name "FertCalc"` parameter
- **Bundle ID (Mac):** Change `--osx-bundle-identifier` value

---

## Troubleshooting

<details>
<summary><b>macOS: "FertCalc.app can't be opened"</b></summary>

Right-click → Open → Open to bypass Gatekeeper on first run.
</details>

<details>
<summary><b>Windows: "python3 is not recognized"</b></summary>

1. Reinstall Python from [python.org](https://www.python.org/downloads/)
2. ✅ Check "Add Python to PATH" during installation
3. Restart Command Prompt and retry
</details>

<details>
<summary><b>Either platform: Build fails with PyInstaller error</b></summary>

```bash
# Clean and rebuild
rm -rf build/ dist/    # macOS/Linux
rmdir /s build dist    # Windows

# Reinstall dependencies
python3.11 -m pip install --upgrade pyinstaller
# Then rebuild
./build_mac.sh    # macOS
build_windows.bat # Windows
```
</details>

---

## File Structure After Build

```
FertCalc/
├── dist/
│   ├── FertCalc.app/        ← macOS (double-click to run)
│   ├── FertCalc              ← macOS binary (don't use this)
│   └── FertCalc.exe          ← Windows (double-click to run)
├── build/                    ← Temporary build files (can delete)
├── main.py
├── gui.py
├── calculator.py
├── models.py
├── salt_db.py
├── build_mac.sh
└── build_windows.bat
```

---

## Notes

- **No Python required!** End users don't need Python installed
- **Standalone:** Each executable is fully self-contained
- **Size:** ~9 MB (macOS), ~40-50 MB (Windows after compression)
- **Zero dependencies:** Uses only Python standard library (tkinter, dataclasses)
