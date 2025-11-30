#!/usr/bin/env python3
"""
Code formatting and linting script.
Runs black, isort, and flake8 on all Python files in the project.
"""

import subprocess
import sys
from pathlib import Path


def run_command(command, check=False):
    """Run a command and print output."""
    print(f"\n{'='*60}")
    print(f"Running: {command}")
    print('='*60)
    result = subprocess.run(command, shell=True, check=check)
    return result.returncode


def main():
    """Run all formatters and linters."""
    project_root = Path(__file__).parent.parent

    # Directories to format/lint
    targets = ["backend/", "scripts/"]
    targets_str = " ".join(targets)

    print("\n" + "="*60)
    print("Python Code Formatting & Linting")
    print("="*60)

    # Step 1: Black (auto-format)
    print("\n[Step 1/3] Formatting code with Black...")
    black_result = run_command(f"black {targets_str}")

    # Step 2: isort (sort imports)
    print("\n[Step 2/3] Sorting imports with isort...")
    isort_result = run_command(f"isort {targets_str}")

    # Step 3: flake8 (linting)
    print("\n[Step 3/3] Checking code with flake8...")
    flake8_result = run_command(f"flake8 {targets_str}", check=False)

    # Summary
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    print(f"Black:  {'✅ Passed' if black_result == 0 else '❌ Failed'}")
    print(f"isort:  {'✅ Passed' if isort_result == 0 else '❌ Failed'}")
    print(f"flake8: {'✅ Passed' if flake8_result == 0 else '⚠️  Issues found'}")
    print("="*60)

    if flake8_result != 0:
        print("\n⚠️  Flake8 found issues. Please review and fix them.")
        print("You can commit anyway, or fix the issues first.\n")
        return 1

    print("\n✅ All checks passed!\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
