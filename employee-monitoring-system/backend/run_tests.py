#!/usr/bin/env python3
"""
Test runner script for Employee Monitoring System.

This script provides an easy way to run all tests with various options and generate reports.
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def run_command(command, description):
    """Run a command and return the result."""
    print(f"\n{'='*60}")
    print(f"RUNNING: {description}")
    print(f"COMMAND: {command}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Command failed with exit code {e.returncode}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False

def main():
    """Main function to run tests."""
    parser = argparse.ArgumentParser(description="Run Employee Monitoring System tests")
    parser.add_argument("--unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--slow", action="store_true", help="Include slow tests")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    parser.add_argument("--html", action="store_true", help="Generate HTML coverage report")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--file", help="Run tests from specific file")
    parser.add_argument("--class", dest="test_class", help="Run tests from specific class")
    parser.add_argument("--function", help="Run specific test function")
    parser.add_argument("--markers", help="Run tests with specific markers")
    
    args = parser.parse_args()
    
    # Change to backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    print("Employee Monitoring System - Test Runner")
    print("=" * 50)
    print(f"Working directory: {os.getcwd()}")
    print(f"Python version: {sys.version}")
    print()
    
    # Build pytest command
    pytest_cmd = ["python", "-m", "pytest"]
    
    # Add test path
    if args.file:
        pytest_cmd.append(args.file)
    else:
        pytest_cmd.append("tests/")
    
    # Add markers
    markers = []
    if args.unit and not args.integration:
        markers.append("unit")
    elif args.integration and not args.unit:
        markers.append("integration")
    
    if not args.slow:
        markers.append("not slow")
    
    if args.markers:
        markers.append(args.markers)
    
    if markers:
        pytest_cmd.extend(["-m", " and ".join(markers)])
    
    # Add specific test selection
    if args.test_class:
        pytest_cmd.extend(["-k", f"class {args.test_class}"])
    elif args.function:
        pytest_cmd.extend(["-k", args.function])
    
    # Add options
    if args.verbose:
        pytest_cmd.append("-v")
    
    if args.parallel:
        pytest_cmd.extend(["-n", "auto"])
    
    if args.coverage:
        pytest_cmd.extend([
            "--cov=app",
            "--cov-report=term-missing",
            "--cov-report=xml"
        ])
    
    if args.html and args.coverage:
        pytest_cmd.append("--cov-report=html")
    
    # Convert to string for subprocess
    command = " ".join(pytest_cmd)
    
    # Run tests
    success = run_command(command, "Running tests")
    
    if success:
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        
        if args.coverage:
            print("\nCoverage report generated:")
            if args.html:
                print("  - HTML: htmlcov/index.html")
            print("  - XML: coverage.xml")
            print("  - Terminal: See output above")
    else:
        print("\n" + "="*60)
        print("❌ SOME TESTS FAILED!")
        print("="*60)
        sys.exit(1)

def run_quick_tests():
    """Run quick tests (unit tests only, no slow tests)."""
    print("Running quick tests (unit tests only)...")
    cmd = "python -m pytest tests/test_models.py -v -m 'unit and not slow'"
    return run_command(cmd, "Quick tests")

def run_full_tests():
    """Run all tests including slow ones."""
    print("Running full test suite...")
    cmd = "python -m pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html"
    return run_command(cmd, "Full test suite")

def run_integration_tests():
    """Run integration tests only."""
    print("Running integration tests...")
    cmd = "python -m pytest tests/test_database.py -v -m integration"
    return run_command(cmd, "Integration tests")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments provided, show help and run quick tests
        print("No arguments provided. Running quick tests...")
        print("Use --help for more options.")
        print()
        success = run_quick_tests()
        sys.exit(0 if success else 1)
    else:
        main()
