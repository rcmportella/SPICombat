# Building Distributables

This document explains how to create standalone executables for Windows and Linux.

## Prerequisites

Install PyInstaller:
```bash
pip install pyinstaller
```

## Quick Build

Run the automated build script:

```bash
python3 build_distributables.py
```

This will:
1. Clean previous build directories
2. Build standalone executables for both the game and map editor
3. Package everything into a distributable .zip file
4. Include all necessary resources (images, maps, documentation)

## Output

The build process creates:

- `dist/SPICombat-Windows.zip` (on Windows)
- `dist/SPICombat-Linux.zip` (on Linux)

Each package contains:
- Game executable
- Map editor executable
- Images and maps
- Documentation
- QUICKSTART.txt guide

## Manual Build

If you prefer to build manually:

### Build Game Executable
```bash
pyinstaller --onefile --name SPICombat \
    --add-data "images:images" \
    --add-data "maps:maps" \
    main.py
```

### Build Map Editor
```bash
pyinstaller --onefile --name SPICombat-MapEditor \
    --add-data "images:images" \
    --add-data "maps:maps" \
    map_editor.py
```

### Windows Note
On Windows, use semicolon (`;`) instead of colon (`:`) in `--add-data`:
```cmd
--add-data "images;images"
```

## Distribution

Users can extract the .zip file and run the executables directly without installing Python or any dependencies.

### Windows
- Double-click `SPICombat.exe` or `SPICombat-MapEditor.exe`

### Linux
- Make executable: `chmod +x SPICombat SPICombat-MapEditor`
- Run: `./SPICombat` or `./SPICombat-MapEditor`

## Troubleshooting

### Large Executable Size
PyInstaller bundles Python and all dependencies. Expect 20-50 MB per executable.

### Missing Resources
Ensure the build script runs from the project root directory where `images/` and `maps/` folders exist.

### Antivirus Warnings
Some antivirus software flags PyInstaller executables as suspicious. This is a false positive. Users may need to add an exception.

## Cross-Platform Building

To build for a different platform, you need to run the build script on that platform:
- Build Windows executables on Windows
- Build Linux executables on Linux

Cross-compilation is possible but complex. Consider using:
- Wine on Linux to build Windows executables
- Virtual machines or containers
- GitHub Actions for automated multi-platform builds
