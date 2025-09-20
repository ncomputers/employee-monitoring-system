#!/usr/bin/env python3
"""
Test runner script for Employee Monitoring System.

This script provides a comprehensive test runner with various options for running
different types of tests, generating coverage reports, and managing test execution.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py --unit             # Run only unit tests
    python run_tests.py --integration      # Run only integration tests
    python run_tests.py --coverage         # Run tests with coverage
    python run_tests.py --specific test_database.py  # Run specific test file
    python run_tests.py --fast             # Skip slow tests
    python run_tests.py --verbose          # Verbose output
"""

import os
import sys
import argparse
import subprocess
import time
from pathlib import Path
from datetime import datetime


class TestRunner:
    """Test runner for Employee Monitoring System."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.tests_dir = self.project_root / "tests"
        self.backend_dir = self.project_root / "backend"
        self.htmlcov_dir = self.project_root / "htmlcov"
        self.coverage_xml = self.project_root / "coverage.xml"
        
    def run_command(self, command, capture_output=False):
        """Run a command and return the result."""
        try:
            if capture_output:
                result = subprocess.run(
                    command, 
                    shell=True, 
                    capture_output=True, 
                    text=True, 
                    cwd=self.project_root
                )
                return result.returncode, result.stdout, result.stderr
            else:
                result = subprocess.run(command, shell=True, cwd=self.project_root)
                return result.returncode, "", ""
        except Exception as e:
            print(f"Error running command: {e}")
            return 1, "", str(e)
    
    def check_dependencies(self):
        """Check if required dependencies are installed."""
        print("🔍 Checking dependencies...")
        
        required_packages = [
            "pytest",
            "pytest-cov",
            "pytest-asyncio",
            "pytest-mock"
        ]
        
        missing_packages = []
        for package in required_packages:
            returncode, _, _ = self.run_command(f"python -c 'import {package.replace('-', '_')}'", capture_output=True)
            if returncode != 0:
                missing_packages.append(package)
        
        if missing_packages:
            print(f"❌ Missing packages: {', '.join(missing_packages)}")
            print("Install them with: pip install " + " ".join(missing_packages))
            return False
        
        print("✅ All dependencies are installed")
        return True
    
    def run_all_tests(self, verbose=False, fast=False):
        """Run all tests."""
        print("🧪 Running all tests...")
        
        command = "python -m pytest tests/"
        if verbose:
            command += " -v"
        if fast:
            command += " -m 'not slow'"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_unit_tests(self, verbose=False):
        """Run only unit tests."""
        print("🧪 Running unit tests...")
        
        command = "python -m pytest tests/ -m unit"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Unit tests passed!")
        else:
            print("❌ Unit tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_integration_tests(self, verbose=False):
        """Run only integration tests."""
        print("🧪 Running integration tests...")
        
        command = "python -m pytest tests/ -m integration"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Integration tests passed!")
        else:
            print("❌ Integration tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_api_tests(self, verbose=False):
        """Run only API tests."""
        print("🧪 Running API tests...")
        
        command = "python -m pytest tests/ -m api"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ API tests passed!")
        else:
            print("❌ API tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_websocket_tests(self, verbose=False):
        """Run only WebSocket tests."""
        print("🧪 Running WebSocket tests...")
        
        command = "python -m pytest tests/ -m websocket"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ WebSocket tests passed!")
        else:
            print("❌ WebSocket tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_agent_tests(self, verbose=False):
        """Run only agent tests."""
        print("🧪 Running agent tests...")
        
        command = "python -m pytest tests/ -m agent"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Agent tests passed!")
        else:
            print("❌ Agent tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_specific_test(self, test_file, verbose=False):
        """Run a specific test file."""
        print(f"🧪 Running specific test: {test_file}")
        
        command = f"python -m pytest tests/{test_file}"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print(f"✅ {test_file} passed!")
        else:
            print(f"❌ {test_file} failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_with_coverage(self, verbose=False, fast=False):
        """Run tests with coverage reporting."""
        print("🧪 Running tests with coverage...")
        
        command = "python -m pytest tests/ --cov=backend/app --cov-report=html --cov-report=term-missing --cov-report=xml"
        if verbose:
            command += " -v"
        if fast:
            command += " -m 'not slow'"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Tests with coverage completed!")
            if self.htmlcov_dir.exists():
                print(f"📊 Coverage report available at: {self.htmlcov_dir}/index.html")
            if self.coverage_xml.exists():
                print(f"📊 Coverage XML available at: {self.coverage_xml}")
        else:
            print("❌ Tests with coverage failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_performance_tests(self, verbose=False):
        """Run performance tests."""
        print("🧪 Running performance tests...")
        
        command = "python -m pytest tests/ -m performance"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Performance tests passed!")
        else:
            print("❌ Performance tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def run_database_tests(self, verbose=False):
        """Run database tests."""
        print("🧪 Running database tests...")
        
        command = "python -m pytest tests/ -m database"
        if verbose:
            command += " -v"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print("✅ Database tests passed!")
        else:
            print("❌ Database tests failed!")
            print(stdout)
            print(stderr)
        
        return returncode == 0
    
    def clean_coverage_files(self):
        """Clean coverage files."""
        print("🧹 Cleaning coverage files...")
        
        coverage_files = [
            ".coverage",
            "coverage.xml",
            "htmlcov"
        ]
        
        for file_path in coverage_files:
            path = self.project_root / file_path
            if path.exists():
                if path.is_file():
                    path.unlink()
                else:
                    import shutil
                    shutil.rmtree(path)
                print(f"   Removed: {file_path}")
        
        print("✅ Coverage files cleaned")
    
    def generate_test_report(self, test_type="all"):
        """Generate a test report."""
        print(f"📊 Generating test report for {test_type} tests...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.project_root / f"test_report_{test_type}_{timestamp}.txt"
        
        command = f"python -m pytest tests/ --tb=short -v"
        if test_type != "all":
            command += f" -m {test_type}"
        
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        with open(report_file, 'w') as f:
            f.write(f"Test Report - {test_type.upper()}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            f.write("STDOUT:\n")
            f.write(stdout)
            f.write("\n\nSTDERR:\n")
            f.write(stderr)
            f.write(f"\n\nExit Code: {returncode}\n")
        
        print(f"📊 Test report saved to: {report_file}")
        return returncode == 0
    
    def list_available_tests(self):
        """List all available tests."""
        print("📋 Available tests:")
        
        command = "python -m pytest tests/ --collect-only -q"
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            print(stdout)
        else:
            print("❌ Failed to list tests")
            print(stderr)
    
    def show_test_summary(self):
        """Show test summary."""
        print("📊 Test Summary:")
        print("=" * 50)
        
        # Count test files
        test_files = list(self.tests_dir.glob("test_*.py"))
        print(f"Test files: {len(test_files)}")
        
        # Count test classes and functions
        command = "python -m pytest tests/ --collect-only -q"
        returncode, stdout, stderr = self.run_command(command, capture_output=True)
        
        if returncode == 0:
            lines = stdout.split('\n')
            test_count = len([line for line in lines if 'test' in line and '::' in line])
            print(f"Total tests: {test_count}")
        
        print("=" * 50)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Employee Monitoring System Test Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Test type arguments
    parser.add_argument("--all", action="store_true", help="Run all tests (default)")
    parser.add_argument("--unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--api", action="store_true", help="Run only API tests")
    parser.add_argument("--websocket", action="store_true", help="Run only WebSocket tests")
    parser.add_argument("--agent", action="store_true", help="Run only agent tests")
    parser.add_argument("--performance", action="store_true", help="Run only performance tests")
    parser.add_argument("--database", action="store_true", help="Run only database tests")
    
    # Test execution arguments
    parser.add_argument("--coverage", action="store_true", help="Run tests with coverage")
    parser.add_argument("--fast", action="store_true", help="Skip slow tests")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--specific", type=str, help="Run specific test file")
    
    # Utility arguments
    parser.add_argument("--clean", action="store_true", help="Clean coverage files")
    parser.add_argument("--report", type=str, choices=["all", "unit", "integration", "api", "websocket", "agent", "performance", "database"], help="Generate test report")
    parser.add_argument("--list", action="store_true", help="List available tests")
    parser.add_argument("--summary", action="store_true", help="Show test summary")
    parser.add_argument("--check-deps", action="store_true", help="Check dependencies")
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    # Handle utility commands first
    if args.check_deps:
        success = runner.check_dependencies()
        sys.exit(0 if success else 1)
    
    if args.clean:
        runner.clean_coverage_files()
        sys.exit(0)
    
    if args.list:
        runner.list_available_tests()
        sys.exit(0)
    
    if args.summary:
        runner.show_test_summary()
        sys.exit(0)
    
    if args.report:
        success = runner.generate_test_report(args.report)
        sys.exit(0 if success else 1)
    
    # Run tests
    success = True
    
    if args.specific:
        success = runner.run_specific_test(args.specific, args.verbose)
    elif args.coverage:
        success = runner.run_with_coverage(args.verbose, args.fast)
    elif args.unit:
        success = runner.run_unit_tests(args.verbose)
    elif args.integration:
        success = runner.run_integration_tests(args.verbose)
    elif args.api:
        success = runner.run_api_tests(args.verbose)
    elif args.websocket:
        success = runner.run_websocket_tests(args.verbose)
    elif args.agent:
        success = runner.run_agent_tests(args.verbose)
    elif args.performance:
        success = runner.run_performance_tests(args.verbose)
    elif args.database:
        success = runner.run_database_tests(args.verbose)
    else:
        # Default: run all tests
        success = runner.run_all_tests(args.verbose, args.fast)
    
    if success:
        print("\n🎉 All tests completed successfully!")
    else:
        print("\n❌ Some tests failed!")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
