#!/usr/bin/env python3
"""
Main build orchestrator for Past Tense Flashcards.
This script coordinates the complete build process:
1. Build frontend (React + Vite)
2. Build backend (FastAPI + Nuitka)
3. Package everything into a single executable for macOS

Usage:
  python scripts/build.py              # Incremental build (skip frontend if already built)
  python scripts/build.py --clean      # Clean build (rebuild everything)
  python scripts/build.py --rebuild-frontend  # Force rebuild frontend only
  python scripts/build.py --skip-frontend     # Skip frontend build
  python scripts/build.py --frontend-only     # Build frontend only
  python scripts/build.py --backend-only      # Build backend only (requires frontend)
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path


def run_script(script_name):
    """Run a Python script and handle errors."""
    script_path = Path(__file__).parent / script_name

    if not script_path.exists():
        print(f"❌ Script not found: {script_path}")
        sys.exit(1)

    print(f"\n{'=' * 70}")
    print(f"Running: {script_name}")
    print('=' * 70)

    start_time = time.time()
    result = subprocess.run([sys.executable, str(script_path)])
    elapsed = time.time() - start_time

    if result.returncode != 0:
        print(f"\n❌ {script_name} failed with exit code {result.returncode}")
        sys.exit(result.returncode)

    print(f"\n✅ {script_name} completed in {elapsed:.2f} seconds")
    return result


def check_frontend_built():
    """Check if frontend has already been built."""
    project_root = Path(__file__).parent.parent
    dist_dir = project_root / "frontend" / "dist"

    if not dist_dir.exists():
        return False

    # Check if dist has any files
    if not any(dist_dir.iterdir()):
        return False

    return True


def print_header(args):
    """Print build header."""
    print("\n" + "=" * 70)
    print(" " * 15 + "Past Tense Flashcards - Build")
    print("=" * 70)

    if args.frontend_only:
        print("\nMode: Frontend only")
    elif args.backend_only:
        print("\nMode: Backend only")
    elif args.clean:
        print("\nMode: Clean build (rebuild everything)")
    elif args.rebuild_frontend:
        print("\nMode: Rebuild frontend + build backend")
    elif args.skip_frontend:
        print("\nMode: Skip frontend, build backend only")
    else:
        print("\nMode: Incremental build (smart)")

    print("=" * 70 + "\n")


def print_summary(total_time):
    """Print build summary."""
    project_root = Path(__file__).parent.parent
    dist_dir = project_root / "dist"
    executable = dist_dir / "VerbMaster"

    print("\n" + "=" * 70)
    print(" " * 20 + "BUILD COMPLETE!")
    print("=" * 70)
    print(f"\n✅ Total build time: {total_time:.2f} seconds")
    print(f"\n📦 Output location:")
    print(f"   {dist_dir}")
    print(f"\n🚀 Executable:")
    print(f"   {executable}")
    print(f"\nTo run the application:")
    print(f"   ./{executable.relative_to(project_root)}")
    print("\nOr double-click the executable in Finder.")
    print("=" * 70 + "\n")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Build Past Tense Flashcards application',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s                    # Incremental build (skip frontend if exists)
  %(prog)s --clean            # Clean build (rebuild everything)
  %(prog)s --rebuild-frontend # Force rebuild frontend
  %(prog)s --frontend-only    # Build frontend only
  %(prog)s --backend-only     # Build backend only
        '''
    )

    # Build mode options (mutually exclusive)
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        '--clean',
        action='store_true',
        help='Clean build - rebuild both frontend and backend from scratch'
    )
    mode_group.add_argument(
        '--rebuild-frontend',
        action='store_true',
        help='Force rebuild frontend even if already built'
    )
    mode_group.add_argument(
        '--skip-frontend',
        action='store_true',
        help='Skip frontend build (use existing build)'
    )
    mode_group.add_argument(
        '--frontend-only',
        action='store_true',
        help='Build frontend only, skip backend'
    )
    mode_group.add_argument(
        '--backend-only',
        action='store_true',
        help='Build backend only, skip frontend (requires frontend already built)'
    )

    return parser.parse_args()


def main():
    """Main build orchestrator."""
    args = parse_args()
    start_time = time.time()

    print_header(args)

    # Determine what to build
    should_build_frontend = True
    should_build_backend = True

    if args.frontend_only:
        should_build_backend = False
    elif args.backend_only:
        should_build_frontend = False
    elif args.skip_frontend:
        should_build_frontend = False
    elif not args.clean and not args.rebuild_frontend:
        # Incremental build: check if frontend already exists
        if check_frontend_built():
            print("✓ Frontend already built (frontend/dist exists)")
            print("  Use --clean or --rebuild-frontend to force rebuild")
            should_build_frontend = False

    # Build frontend if needed
    if should_build_frontend:
        print("\n[STEP 1/2] Building Frontend...")
        run_script("frontend_build.py")
    else:
        print("\n[STEP 1/2] Skipping frontend build...")

    # Build backend if needed
    if should_build_backend:
        step_num = "2/2" if should_build_frontend else "1/1"
        print(f"\n[STEP {step_num}] Building Backend...")

        # Check if frontend exists when building backend
        if not check_frontend_built():
            print("❌ Error: Frontend not built")
            print("Please build frontend first or run without --backend-only")
            sys.exit(1)

        run_script("backend_build.py")

    # Calculate total time
    total_time = time.time() - start_time

    # Print summary
    if should_build_backend:
        print_summary(total_time)
    else:
        print("\n" + "=" * 70)
        print(" " * 20 + "FRONTEND BUILD COMPLETE!")
        print("=" * 70)
        print(f"\n✅ Build time: {total_time:.2f} seconds")
        print(f"\nOutput: frontend/dist/")
        print("\nTo build the full application, run:")
        print("  python scripts/build.py")
        print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Build cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Build failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
