#!/usr/bin/env python3
"""
Frontend build script for Past Tense Flashcards.
This script builds the React frontend using Vite.
"""

import os
import subprocess
import sys
import time
from pathlib import Path


def run_command(command, cwd=None):
    """Run a shell command and print output with timing."""
    print(f"Executing: {command}")
    start_time = time.time()
    result = subprocess.run(command, shell=True, cwd=cwd)
    elapsed = time.time() - start_time

    if result.returncode != 0:
        print(f"❌ Error executing command after {elapsed:.2f}s. Exiting.")
        sys.exit(1)
    else:
        print(f"✓ Completed in {elapsed:.2f}s")
    return result


def build_frontend():
    """Build the React frontend."""
    project_root = Path(__file__).parent.parent
    frontend_dir = project_root / "frontend"

    print("=" * 60)
    print("Building Frontend (React + Vite)")
    print("=" * 60)

    # Check if frontend directory exists
    if not frontend_dir.exists():
        print(f"❌ Frontend directory not found: {frontend_dir}")
        sys.exit(1)

    # Install dependencies
    print("\n[Step 1/2] Installing npm dependencies...")
    print("(Using verbose mode to show detailed progress)")
    run_command("npm install --verbose", cwd=frontend_dir)

    # Build frontend
    print("\n[Step 2/2] Building frontend...")
    run_command("npm run build", cwd=frontend_dir)

    # Verify build output
    dist_dir = frontend_dir / "dist"
    if not dist_dir.exists():
        print(f"❌ Build failed: dist directory not created")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("✅ Frontend build complete!")
    print(f"Output: {dist_dir}")
    print("=" * 60)


def main():
    """Main function."""
    build_frontend()


if __name__ == "__main__":
    main()
