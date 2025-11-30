#!/usr/bin/env python3
"""
Setup script to install uv and create a Python 3.12 virtual environment.
This script will:
1. Check if uv is installed, and install it if not
2. Create a virtual environment with Python 3.12
3. Install dependencies from pyproject.toml
"""

import os
import subprocess
import sys
import shutil
from pathlib import Path


def run_command(command, check=True, shell=True, verbose=True):
    """Run a shell command and print output."""
    print(f"Running: {command}")

    try:
        result = subprocess.run(
            command,
            shell=shell,
            check=False,  # We'll handle the check manually
            text=True,
            capture_output=True
        )

        # Always show output if verbose or if there was an error
        if verbose or result.returncode != 0:
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(result.stderr, file=sys.stderr)

        # Now check the return code if requested
        if check and result.returncode != 0:
            print(f"\n❌ Command failed with exit code {result.returncode}")
            raise subprocess.CalledProcessError(result.returncode, command)

        return result

    except subprocess.CalledProcessError as e:
        # Re-raise with more context
        raise


def check_uv_installed():
    """Check if uv is installed."""
    return shutil.which("uv") is not None


def install_uv():
    """Install uv package manager."""
    print("Installing uv...")

    # Try using curl to install uv (official method)
    try:
        if sys.platform == "darwin" or sys.platform.startswith("linux"):
            run_command("curl -LsSf https://astral.sh/uv/install.sh | sh")
            print("✅ uv installed successfully")
            print("Note: You may need to restart your terminal or run: source $HOME/.cargo/env")
            return True
        else:
            print("❌ Automatic installation is only supported on macOS and Linux")
            print("Please install uv manually from: https://github.com/astral-sh/uv")
            return False
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install uv: {e}")
        print("Please install uv manually from: https://github.com/astral-sh/uv")
        return False


def create_virtualenv():
    """Create a Python 3.12 virtual environment using uv."""
    project_root = Path(__file__).parent.parent
    venv_path = project_root / ".venv"

    print(f"\nCreating virtual environment at: {venv_path}")

    # Check available Python versions
    print("\nChecking for Python 3.12...")
    try:
        # Check if python3.12 is available
        result = run_command("python3.12 --version", check=False, verbose=False)
        if result.returncode == 0:
            print(f"✓ Found: {result.stdout.strip()}")
        else:
            print("⚠️  python3.12 not found in PATH")
            print("\nChecking what Python versions are available:")
            run_command("which -a python python3 python3.11 python3.12 python3.13 2>/dev/null || true", check=False)
    except Exception as e:
        print(f"Note: Could not check Python version: {e}")

    # Remove existing .venv if it exists
    if venv_path.exists():
        print(f"\nRemoving existing virtual environment at {venv_path}")
        shutil.rmtree(venv_path)

    # Create new virtual environment with Python 3.12
    print("\nAttempting to create virtual environment with Python 3.12...")
    try:
        os.chdir(project_root)
        run_command("uv venv --python 3.12 .venv")
        print("✅ Virtual environment created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Failed to create virtual environment")
        print("\nPossible solutions:")
        print("  1. Install Python 3.12:")
        print("     brew install python@3.12")
        print("\n  2. Or use a different Python version by editing pyproject.toml")
        print("     Change 'requires-python = \">=3.12\"' to your version")
        print("\n  3. Or try creating venv with available Python:")
        print("     uv venv --python 3.11 .venv  # or 3.10, etc.")
        return False


def install_dependencies():
    """Install dependencies from pyproject.toml using uv."""
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)

    print("\nInstalling dependencies from pyproject.toml...")

    try:
        # Read dependencies from pyproject.toml and install them directly
        # This avoids the "editable install" issue with the project structure

        print("\n[1/3] Installing main dependencies...")
        main_deps = [
            "fastapi>=0.104.0",
            "uvicorn[standard]>=0.24.0",
            "tinydb>=4.8.0",
            "pydantic>=2.5.0",
        ]
        run_command(f"uv pip install {' '.join(main_deps)}")

        print("\n[2/3] Installing dev dependencies...")
        dev_deps = [
            "pytest>=7.4.0",
            "httpx>=0.25.0",
            "pre-commit>=3.6.0",
            "black>=24.3.0",
            "isort>=5.13.0",
            "flake8>=7.0.0",
        ]
        run_command(f"uv pip install {' '.join(dev_deps)}")

        print("\n[3/3] Installing build dependencies...")
        build_deps = [
            "nuitka>=1.9.0",
        ]
        run_command(f"uv pip install {' '.join(build_deps)}")

        print("\n✅ All dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def main():
    """Main setup function."""
    print("=" * 60)
    print("Past Tense Flashcards - Environment Setup")
    print("=" * 60)

    # Step 1: Check/Install uv
    print("\n[Step 1/3] Checking uv installation...")
    if not check_uv_installed():
        print("uv is not installed.")
        response = input("Would you like to install uv now? (y/n): ").strip().lower()
        if response == 'y':
            if not install_uv():
                print("\n❌ Setup failed. Please install uv manually and try again.")
                sys.exit(1)

            # Check again after installation
            if not check_uv_installed():
                print("\n⚠️  uv was installed but is not in PATH.")
                print("Please restart your terminal or run: source $HOME/.cargo/env")
                print("Then run this script again.")
                sys.exit(1)
        else:
            print("❌ uv is required. Please install it and try again.")
            sys.exit(1)
    else:
        print("✅ uv is already installed")

    # Step 2: Create virtual environment
    print("\n[Step 2/3] Creating virtual environment...")
    if not create_virtualenv():
        print("\n❌ Setup failed.")
        sys.exit(1)

    # Step 3: Install dependencies
    print("\n[Step 3/3] Installing dependencies...")
    if not install_dependencies():
        print("\n❌ Setup failed.")
        sys.exit(1)

    # Success message
    print("\n" + "=" * 60)
    print("✅ Environment setup complete!")
    print("=" * 60)
    print("\nTo activate the virtual environment, run:")
    print("  source .venv/bin/activate")
    print("\nTo deactivate, run:")
    print("  deactivate")
    print("")


if __name__ == "__main__":
    main()
