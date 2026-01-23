#!/usr/bin/env python3
"""
Build script to create distributables for Windows and Linux.
Requires PyInstaller: pip install pyinstaller
"""

import os
import sys
import shutil
import subprocess
import platform


def clean_build_dirs():
    """Remove previous build directories."""
    print("Cleaning previous build directories...")
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"  Removed {dir_name}/")
    
    # Remove spec files
    for spec_file in ['SPICombat.spec', 'SPICombat-MapEditor.spec']:
        if os.path.exists(spec_file):
            os.remove(spec_file)
            print(f"  Removed {spec_file}")


def check_pyinstaller():
    """Check if PyInstaller is installed."""
    try:
        subprocess.run(['pyinstaller', '--version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def build_executable(script_name, output_name, icon=None):
    """Build a single executable using PyInstaller."""
    print(f"\nBuilding {output_name}...")
    
    cmd = [
        'pyinstaller',
        '--onefile',
        '--name', output_name,
        '--add-data', f'images{os.pathsep}images',
        '--add-data', f'maps{os.pathsep}maps',
    ]
    
    # Add windowed mode (no console) for GUI applications
    if platform.system() != 'Linux':
        cmd.append('--windowed')
    
    # Add icon if provided
    if icon and os.path.exists(icon):
        cmd.extend(['--icon', icon])
    
    cmd.append(script_name)
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"  ✓ {output_name} built successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Error building {output_name}")
        print(e.stderr)
        return False


def create_distribution_package():
    """Create a distribution package with executables and resources."""
    print("\nCreating distribution package...")
    
    system = platform.system()
    if system == 'Windows':
        package_name = 'SPICombat-Windows'
    elif system == 'Linux':
        package_name = 'SPICombat-Linux'
    else:
        package_name = 'SPICombat-Other'
    
    package_dir = os.path.join('dist', package_name)
    
    # Create package directory
    os.makedirs(package_dir, exist_ok=True)
    
    # Copy executables
    if system == 'Windows':
        exe_ext = '.exe'
    else:
        exe_ext = ''
    
    executables = [
        f'SPICombat{exe_ext}',
        f'SPICombat-MapEditor{exe_ext}'
    ]
    
    for exe in executables:
        src = os.path.join('dist', exe)
        if os.path.exists(src):
            shutil.copy2(src, package_dir)
            print(f"  Copied {exe}")
    
    # Copy resources
    resources_to_copy = [
        ('images', 'images'),
        ('maps', 'maps'),
        ('README.md', 'README.md'),
        ('MAP_EDITOR.md', 'MAP_EDITOR.md'),
    ]
    
    for src, dst in resources_to_copy:
        src_path = src
        dst_path = os.path.join(package_dir, dst)
        
        if os.path.isdir(src_path):
            if os.path.exists(dst_path):
                shutil.rmtree(dst_path)
            shutil.copytree(src_path, dst_path)
            print(f"  Copied {src}/ directory")
        elif os.path.isfile(src_path):
            shutil.copy2(src_path, dst_path)
            print(f"  Copied {src}")
    
    # Create README for the package
    readme_content = f"""# SPICombat - Distribution Package

This package contains standalone executables for SPICombat.

## Contents

- SPICombat{exe_ext} - Main game executable
- SPICombat-MapEditor{exe_ext} - Map editor executable
- images/ - Unit images
- maps/ - Custom map files
- README.md - Full documentation
- MAP_EDITOR.md - Map editor documentation

## Running the Game

### Main Game
Double-click `SPICombat{exe_ext}` or run from command line:

"""
    
    if system == 'Windows':
        readme_content += """```cmd
SPICombat.exe
SPICombat.exe --map maps\\custom_map.json
```

### Map Editor
Double-click `SPICombat-MapEditor.exe` or:

```cmd
SPICombat-MapEditor.exe
```
"""
    else:
        readme_content += """```bash
./SPICombat
./SPICombat --map maps/custom_map.json
```

### Map Editor
```bash
./SPICombat-MapEditor
```

Note: You may need to make the files executable:
```bash
chmod +x SPICombat SPICombat-MapEditor
```
"""
    
    readme_content += """
## Controls

See README.md for complete game controls and documentation.

## Creating Custom Maps

Use the Map Editor to create custom battle maps. See MAP_EDITOR.md for details.
"""
    
    with open(os.path.join(package_dir, 'QUICKSTART.txt'), 'w') as f:
        f.write(readme_content)
    print("  Created QUICKSTART.txt")
    
    # Create archive
    print(f"\nCreating archive...")
    archive_name = shutil.make_archive(
        os.path.join('dist', package_name),
        'zip',
        'dist',
        package_name
    )
    print(f"  ✓ Created {archive_name}")
    
    return package_name


def main():
    """Main build process."""
    print("=" * 60)
    print("SPICombat - Build Distributables")
    print("=" * 60)
    print(f"Platform: {platform.system()}")
    print(f"Python: {sys.version.split()[0]}")
    
    # Check PyInstaller
    if not check_pyinstaller():
        print("\n✗ PyInstaller is not installed!")
        print("  Install it with: pip install pyinstaller")
        sys.exit(1)
    
    print("✓ PyInstaller found")
    
    # Clean previous builds
    clean_build_dirs()
    
    # Build executables
    success = True
    success &= build_executable('main.py', 'SPICombat')
    success &= build_executable('map_editor.py', 'SPICombat-MapEditor')
    
    if not success:
        print("\n✗ Build failed!")
        sys.exit(1)
    
    # Create distribution package
    package_name = create_distribution_package()
    
    print("\n" + "=" * 60)
    print("✓ Build completed successfully!")
    print("=" * 60)
    print(f"\nDistribution package: dist/{package_name}.zip")
    print(f"Executables in: dist/{package_name}/")
    print("\nYou can now distribute the .zip file to users.")
    print("They can extract and run the executables without installing Python.")


if __name__ == '__main__':
    main()
