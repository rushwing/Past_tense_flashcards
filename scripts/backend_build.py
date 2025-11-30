#!/usr/bin/env python3
"""
Backend build script for Past Tense Flashcards.
This script compiles the Python backend using Nuitka for macOS.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def run_command(command, cwd=None):
    """Run a shell command and print output."""
    print(f"Executing: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd)
    if result.returncode != 0:
        print(f"❌ Error executing command. Exiting.")
        sys.exit(1)
    return result


def prepare_static_files():
    """Copy frontend dist files to backend directory."""
    project_root = Path(__file__).parent.parent
    frontend_dist = project_root / "frontend" / "dist"
    backend_static = project_root / "backend" / "static_dist"

    print("\n[Preparation] Copying frontend assets to backend...")

    if not frontend_dist.exists():
        print(f"❌ Frontend dist not found: {frontend_dist}")
        print("Please run frontend_build.py first!")
        sys.exit(1)

    # Remove existing static_dist if it exists
    if backend_static.exists():
        shutil.rmtree(backend_static)

    # Copy dist to backend
    shutil.copytree(frontend_dist, backend_static)
    print(f"✅ Copied {frontend_dist} -> {backend_static}")

    return backend_static


def check_environment():
    """Check if running in virtual environment with required packages."""
    # Check if in virtual environment
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )

    if not in_venv:
        print("❌ Error: Not running in a virtual environment")
        print("\nThis build requires a virtual environment to ensure correct dependencies.")
        print("\nPlease activate the virtual environment first:")
        print("  source .venv/bin/activate")
        print("\nThen run the build again:")
        print("  python scripts/build.py")
        sys.exit(1)

    # Check if nuitka is installed
    try:
        import nuitka
        print(f"✓ Using Python: {sys.executable}")

        # Try to get Nuitka version
        try:
            from nuitka.Version import getNuitkaVersion
            version = getNuitkaVersion()
            print(f"✓ Nuitka version: {version}")
        except (ImportError, AttributeError):
            print(f"✓ Nuitka is installed")
    except ImportError:
        print("❌ Error: Nuitka is not installed in the virtual environment")
        print("\nPlease install build dependencies:")
        print("  uv pip install nuitka")
        print("\nOr run the full setup:")
        print("  python scripts/setup_env.py")
        sys.exit(1)


def build_with_nuitka():
    """Build the backend using Nuitka."""
    project_root = Path(__file__).parent.parent
    backend_dir = project_root / "backend"
    output_dir = project_root / "dist"

    print("\n" + "=" * 60)
    print("Building Backend with Nuitka")
    print("=" * 60)

    # Check environment
    check_environment()

    # Prepare static files
    static_path = prepare_static_files()

    # Create output directory
    output_dir.mkdir(exist_ok=True)

    print("\n[Step 1/2] Compiling with Nuitka...")

    # Nuitka command for macOS
    # --standalone: Create standalone distribution
    # --onefile: Create single executable
    # --enable-plugin=pydantic: Support for Pydantic
    # --include-data-dir: Include frontend static files
    # --output-dir: Output directory
    # --macos-create-app-bundle: Create macOS .app bundle (optional)

    # Use the current Python interpreter (from venv if activated)
    python_exec = sys.executable

    # Prepare config and data files
    config_file = project_root / "backend" / "config.json"
    data_dir = project_root / "backend" / "data"
    icon_file = project_root / "res" / "icons" / "VerbMaster.icns"

    # Build Nuitka command with all necessary data files
    nuitka_cmd = (
        f"{python_exec} -m nuitka "
        "--standalone "
        "--onefile "
        # macOS app bundle with icon
        "--macos-create-app-bundle "
        f"--macos-app-icon={icon_file} "
        "--macos-app-name=VerbMaster "
        # Include frontend static files
        f"--include-data-dir={static_path}=static_dist "
        # Include config file
        f"--include-data-file={config_file}=config.json "
        # Include data directory
        f"--include-data-dir={data_dir}=data "
        f"--output-dir={output_dir} "
        "--output-filename=VerbMaster "
        "--assume-yes-for-downloads "
        "--follow-imports "
        "src/main.py"
    )

    print(f"\nIncluding data files:")
    print(f"  - Config: {config_file}")
    print(f"  - Data dir: {data_dir}")
    print(f"  - Static: {static_path}")
    print(f"  - Icon: {icon_file}")

    run_command(nuitka_cmd, cwd=backend_dir)

    print("\n[Step 2/2] Verifying build...")

    # Check for the macOS .app bundle
    app_bundle = output_dir / "VerbMaster.app"
    executable_path = app_bundle / "Contents" / "MacOS" / "VerbMaster"

    if not app_bundle.exists():
        # Fallback: check for standalone executable
        executable_path = output_dir / "VerbMaster"
        if not executable_path.exists():
            executable_path = output_dir / "VerbMaster.dist" / "VerbMaster"

    if not executable_path.exists() and not app_bundle.exists():
        print("❌ Build verification failed: executable/app bundle not found")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("✅ Backend build complete!")
    if app_bundle.exists():
        print(f"App Bundle: {app_bundle}")
        print(f"Executable: {executable_path}")
        print("\n💡 To run: open {app_bundle}")
        print("   Or double-click VerbMaster.app in Finder")
    else:
        print(f"Executable: {executable_path}")
    print("=" * 60)

    return executable_path


def main():
    """Main function."""
    build_with_nuitka()


if __name__ == "__main__":
    main()
