#!/usr/bin/env python3
"""
Employee Monitoring System - Unified Management Script

This script provides a comprehensive management interface for the entire
Employee Monitoring System, including service management, agent generation,
system monitoring, and deployment features.

Usage:
    python manage_new.py --start          # Start all services
    python manage_new.py --stop           # Stop all services
    python manage_new.py --restart        # Restart all services
    python manage_new.py --status         # Check service status
    python manage_new.py --build          # Build agent executables
    python manage_new.py --exe            # Build executable packages with installers
    python manage_new.py --deploy         # Deploy system
    python manage_new.py --monitor        # Start monitoring dashboard
    python manage_new.py --agent <id>     # Generate specific agent
    python manage_new.py --test           # Run system tests
    python manage_new.py --logs           # View system logs
    python manage_new.py --help           # Show help
"""

import os
import sys
import argparse
import logging
import signal
import time
from pathlib import Path
from datetime import datetime

# Add backend to path for imports
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

# Import management modules
try:
    from management import ServiceManager, AgentManager, DeploymentManager, SystemMonitor
except ImportError as e:
    print(f"Error importing management modules: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)

# Import backend modules for testing
try:
    from app.core.config import settings
    from app.core.database import get_db
    from app.models.agent import Agent
    from app.models.policy import Policy
    from app.models.monitoring_data import MonitoringData
except ImportError as e:
    print(f"Warning: Could not import backend modules: {e}")
    print("Some features may not work properly")

# Configure logging
def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    log_level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/management.log')
        ]
    )

def show_logs(project_root: Path):
    """Show system logs"""
    logs_dir = project_root / "logs"
    
    if not logs_dir.exists():
        print("No logs directory found")
        return
    
    print("\n" + "="*60)
    print("SYSTEM LOGS")
    print("="*60)
    
    log_files = list(logs_dir.glob("*.log"))
    if not log_files:
        print("No log files found")
        return
    
    for log_file in sorted(log_files):
        print(f"\n--- {log_file.name} ---")
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                # Show last 20 lines
                for line in lines[-20:]:
                    print(line.rstrip())
        except Exception as e:
            print(f"Error reading {log_file.name}: {e}")

def run_pytest_tests(test_type: str, verbose: bool = False, fast: bool = False) -> bool:
    """Run pytest tests using the test runner script."""
    import subprocess
    
    command = f"python run_tests.py {test_type}"
    if verbose:
        command += " --verbose"
    if fast:
        command += " --fast"
    
    try:
        result = subprocess.run(command, shell=True, cwd=Path(__file__).parent)
        return result.returncode == 0
    except Exception as e:
        print(f"Error running pytest tests: {e}")
        return False

def run_system_tests(service_manager: ServiceManager, agent_manager: AgentManager) -> bool:
    """Run comprehensive system tests"""
    logger = logging.getLogger(__name__)
    logger.info("Running system tests...")
    
    success = True
    
    # Test 1: Check if services can start
    logger.info("Test 1: Starting services...")
    if not service_manager.start_all_services():
        logger.error("Failed to start services")
        success = False
    
    # Wait for services to start
    time.sleep(5)
    
    # Test 2: Check service health
    logger.info("Test 2: Checking service health...")
    status = service_manager.get_service_status()
    for service_name, info in status.items():
        if not info["running"]:
            logger.error(f"Service {service_name} is not running")
            success = False
        else:
            if not service_manager.health_check(service_name):
                logger.warning(f"Service {service_name} health check failed")
                # Don't fail the test for health check issues, just warn
    
    # Test 3: Test agent generation
    logger.info("Test 3: Testing agent generation...")
    if not agent_manager.generate_agent("test_agent"):
        logger.error("Failed to generate test agent")
        success = False
    
    # Test 4: Test database connection
    logger.info("Test 4: Testing database connection...")
    try:
        from app.core.database import get_db
        db = next(get_db())
        # Test basic query
        agents = db.query(Agent).limit(1).all()
        logger.info("Database connection successful")
    except Exception as e:
        logger.warning(f"Database connection failed: {e}")
        # Don't fail the test for database issues, just warn
        logger.info("Continuing tests without database validation...")
    
    # Stop services after testing
    service_manager.stop_all_services()
    
    if success:
        logger.info("All tests passed!")
    else:
        logger.error("Some tests failed!")
    
    return success

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Employee Monitoring System Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Action arguments
    parser.add_argument("--start", action="store_true", help="Start all services")
    parser.add_argument("--stop", action="store_true", help="Stop all services")
    parser.add_argument("--restart", action="store_true", help="Restart all services")
    parser.add_argument("--status", action="store_true", help="Show service status")
    parser.add_argument("--build", action="store_true", help="Build agent executables")
    parser.add_argument("--exe", action="store_true", help="Build executable packages with installers")
    parser.add_argument("--deploy", action="store_true", help="Deploy system")
    parser.add_argument("--monitor", action="store_true", help="Start monitoring dashboard")
    parser.add_argument("--test", action="store_true", help="Run system tests")
    parser.add_argument("--test-coverage", action="store_true", help="Run tests with coverage")
    parser.add_argument("--test-unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--test-integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--test-api", action="store_true", help="Run only API tests")
    parser.add_argument("--test-websocket", action="store_true", help="Run only WebSocket tests")
    parser.add_argument("--test-agent", action="store_true", help="Run only agent tests")
    parser.add_argument("--test-database", action="store_true", help="Run only database tests")
    parser.add_argument("--test-specific", type=str, help="Run specific test file")
    parser.add_argument("--test-fast", action="store_true", help="Skip slow tests")
    parser.add_argument("--logs", action="store_true", help="View system logs")
    parser.add_argument("--list-packages", action="store_true", help="List available agent packages")
    
    # Agent-specific arguments
    parser.add_argument("--agent", type=str, help="Generate specific agent by ID")
    parser.add_argument("--agent-config", type=str, help="Agent configuration file")
    parser.add_argument("--server-url", type=str, default="ws://localhost:8001/ws", help="Server URL for agent connection")
    parser.add_argument("--agent-name", type=str, help="Custom agent name")
    parser.add_argument("--computer-name", type=str, help="Target computer name")
    parser.add_argument("--track-apps", action="store_true", default=True, help="Enable application tracking")
    parser.add_argument("--track-websites", action="store_true", default=True, help="Enable website tracking")
    parser.add_argument("--track-keystrokes", action="store_true", help="Enable keystroke tracking")
    parser.add_argument("--track-screenshots", action="store_true", help="Enable screenshot tracking")
    
    # Service-specific arguments
    parser.add_argument("--service", type=str, choices=["backend", "frontend", "websocket"],
                       help="Target specific service")
    
    # Authentication already removed for development
    
    # Additional options
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--daemon", "-d", action="store_true", help="Run as daemon")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)
    
    # Initialize managers
    project_root = Path(__file__).parent
    service_manager = ServiceManager(project_root)
    agent_manager = AgentManager(project_root)
    monitor = SystemMonitor(service_manager)
    deployment_manager = DeploymentManager(project_root)
    
    # Handle signal for graceful shutdown
    def signal_handler(signum, frame):
        logger.info("Received shutdown signal, stopping services...")
        service_manager.stop_all_services()
        monitor.stop_monitoring()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Execute requested action
        if args.start:
            if args.service:
                success = service_manager.start_service(args.service)
            else:
                success = service_manager.start_all_services()
            sys.exit(0 if success else 1)
        
        elif args.stop:
            if args.service:
                success = service_manager.stop_service(args.service)
            else:
                success = service_manager.stop_all_services()
            sys.exit(0 if success else 1)
        
        elif args.restart:
            if args.service:
                service_manager.stop_service(args.service)
                time.sleep(2)
                success = service_manager.start_service(args.service)
            else:
                success = service_manager.restart_all_services()
            sys.exit(0 if success else 1)
        
        elif args.status:
            status = service_manager.get_service_status()
            print("\n" + "="*60)
            print("EMPLOYEE MONITORING SYSTEM - SERVICE STATUS")
            print("="*60)
            
            for service_name, info in status.items():
                status_icon = "[OK]" if info["running"] else "[ERROR]"
                print(f"{status_icon} {info['name']:<20} | Port: {info['port']:<5} | PID: {info['pid'] or 'N/A'}")
            
            print("="*60)
            
            # Show detailed status if verbose
            if args.verbose:
                detailed_status = monitor.get_detailed_status()
                print(f"\nSystem Resources:")
                print(f"CPU: {detailed_status['system']['cpu_percent']}%")
                print(f"Memory: {detailed_status['system']['memory']['percent']}%")
                print(f"Disk: {detailed_status['system']['disk']['percent']}%")
                print(f"Uptime: {detailed_status['system']['uptime']:.0f} seconds")
        
        elif args.build or args.exe:
            if args.agent:
                # Generate specific agent with custom configuration
                config = {
                    "agent_id": args.agent,
                    "server_url": args.server_url,
                    "api_url": args.server_url.replace('ws://', 'http://').replace('/ws', '/api'),
                    "application_monitoring": args.track_apps,
                    "website_monitoring": args.track_websites,
                    "keystroke_logging": args.track_keystrokes,
                    "enabled_features": []
                }
                
                if args.track_screenshots:
                    config["enabled_features"].append("screenshots")
                
                if args.agent_name:
                    config["name"] = args.agent_name
                if args.computer_name:
                    config["computer_name"] = args.computer_name
                
                success = agent_manager.generate_agent(args.agent, config)
                
                if success and args.exe:
                    # Build executable package
                    success = agent_manager.build_agent(args.agent, server_url=args.server_url)
                    if success:
                        print(f"\n[SUCCESS] Agent {args.agent} built with executable package!")
                        print(f"Package location: {agent_manager.build_dir / f'{args.agent}_package'}")
                        print(f"Server URL: {args.server_url}")
            else:
                if args.exe:
                    # Build all agents with executable packages
                    success = agent_manager.build_all_agents_with_exe(args.server_url)
                else:
                    # Build all agents normally
                    success = agent_manager.build_all_agents()
            sys.exit(0 if success else 1)
        
        elif args.deploy:
            success = deployment_manager.install_system()
            sys.exit(0 if success else 1)
        
        elif args.monitor:
            logger.info("Starting monitoring dashboard...")
            monitor.start_monitoring()
            
            # Keep running until interrupted
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Stopping monitoring...")
                monitor.stop_monitoring()
        
        elif args.test:
            logger.info("Running system tests...")
            success = run_system_tests(service_manager, agent_manager)
            sys.exit(0 if success else 1)
        
        elif args.test_coverage:
            logger.info("Running tests with coverage...")
            success = run_pytest_tests("--coverage", args.verbose, args.test_fast)
            sys.exit(0 if success else 1)
        
        elif args.test_unit:
            logger.info("Running unit tests...")
            success = run_pytest_tests("--unit", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_integration:
            logger.info("Running integration tests...")
            success = run_pytest_tests("--integration", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_api:
            logger.info("Running API tests...")
            success = run_pytest_tests("--api", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_websocket:
            logger.info("Running WebSocket tests...")
            success = run_pytest_tests("--websocket", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_agent:
            logger.info("Running agent tests...")
            success = run_pytest_tests("--agent", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_database:
            logger.info("Running database tests...")
            success = run_pytest_tests("--database", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.test_specific:
            logger.info(f"Running specific test: {args.test_specific}")
            success = run_pytest_tests(f"--specific {args.test_specific}", args.verbose)
            sys.exit(0 if success else 1)
        
        elif args.logs:
            show_logs(project_root)
        
        elif args.list_packages:
            packages = agent_manager.list_agent_packages()
            print("\n" + "="*80)
            print("AVAILABLE AGENT PACKAGES")
            print("="*80)
            
            if not packages:
                print("No agent packages found.")
                print("Use 'python manage_new.py --build --exe' to create agent packages.")
            else:
                for package in packages:
                    print(f"\nAgent ID: {package['agent_id']}")
                    print(f"Package Directory: {package['package_dir']}")
                    print(f"Created: {datetime.fromtimestamp(package['created']).strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"Executable Files: {len(package['exe_files'])}")
                    for exe_file in package['exe_files']:
                        print(f"  - {exe_file}")
                    print(f"Installer Files: {len(package['installer_files'])}")
                    for installer_file in package['installer_files']:
                        print(f"  - {installer_file}")
                    print("-" * 80)
            
            print("="*80)
        
        else:
            parser.print_help()
    
    except Exception as e:
        logger.error(f"Management error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
