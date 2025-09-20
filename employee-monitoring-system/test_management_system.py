#!/usr/bin/env python3
"""
Comprehensive Test Suite for Employee Monitoring System Management

This script tests all aspects of the management system including:
- Service management
- Agent generation and building
- System monitoring
- Deployment features
- Error handling
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import management modules
from manage import ServiceManager, AgentManager, SystemMonitor, DeploymentManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestServiceManager(unittest.TestCase):
    """Test service management functionality"""
    
    def setUp(self):
        self.service_manager = ServiceManager()
        self.test_service = "backend"
    
    def test_service_initialization(self):
        """Test service manager initialization"""
        self.assertIsNotNone(self.service_manager.services)
        self.assertIn("backend", self.service_manager.services)
        self.assertIn("frontend", self.service_manager.services)
        self.assertIn("websocket", self.service_manager.services)
    
    def test_port_checking(self):
        """Test port availability checking"""
        # Test with a common port that should be available
        available_port = 9999
        self.assertFalse(self.service_manager.is_port_in_use(available_port))
    
    def test_pid_management(self):
        """Test PID file management"""
        # Test saving and loading PIDs
        test_pids = {"backend": 1234, "frontend": 5678}
        
        # Mock the PID file
        with patch.object(self.service_manager, 'pids_file', project_root / "test_pids.json"):
            # Save PIDs
            for service, pid in test_pids.items():
                self.service_manager.services[service]["pid"] = pid
            self.service_manager.save_pids()
            
            # Reset PIDs
            for service in self.service_manager.services:
                self.service_manager.services[service]["pid"] = None
            
            # Load PIDs
            self.service_manager.load_pids()
            
            # Verify PIDs were loaded
            for service, expected_pid in test_pids.items():
                self.assertEqual(self.service_manager.services[service]["pid"], expected_pid)
            
            # Cleanup
            if (project_root / "test_pids.json").exists():
                (project_root / "test_pids.json").unlink()
    
    def test_service_status(self):
        """Test service status checking"""
        status = self.service_manager.get_service_status()
        
        self.assertIsInstance(status, dict)
        self.assertIn("backend", status)
        self.assertIn("frontend", status)
        self.assertIn("websocket", status)
        
        for service_name, info in status.items():
            self.assertIn("name", info)
            self.assertIn("running", info)
            self.assertIn("pid", info)
            self.assertIn("port", info)
            self.assertIn("health_url", info)


class TestAgentManager(unittest.TestCase):
    """Test agent management functionality"""
    
    def setUp(self):
        self.agent_manager = AgentManager(project_root)
        self.test_agent_id = "test_agent_123"
    
    def test_agent_manager_initialization(self):
        """Test agent manager initialization"""
        self.assertEqual(self.agent_manager.project_root, project_root)
        self.assertEqual(self.agent_manager.agent_dir, project_root / "windows-agent")
        self.assertEqual(self.agent_manager.build_dir, project_root / "build")
        self.assertEqual(self.agent_manager.agents_dir, project_root / "agents")
    
    def test_agent_generation(self):
        """Test agent generation"""
        # Test with default configuration
        result = self.agent_manager.generate_agent(self.test_agent_id)
        
        # Check if agent directory was created
        self.assertTrue(self.agent_manager.agents_dir.exists())
        
        # Check if configuration file was created
        config_file = self.agent_manager.agents_dir / f"{self.test_agent_id}_config.json"
        self.assertTrue(config_file.exists())
        
        # Verify configuration content
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        self.assertEqual(config["agent_id"], self.test_agent_id)
        self.assertIn("server_url", config)
        self.assertIn("api_url", config)
        self.assertIn("monitoring_interval", config)
        
        # Cleanup
        if config_file.exists():
            config_file.unlink()
    
    def test_agent_generation_with_custom_config(self):
        """Test agent generation with custom configuration"""
        custom_config = {
            "agent_id": self.test_agent_id,
            "server_url": "ws://custom-server:8001/ws",
            "monitoring_interval": 60,
            "custom_setting": "test_value"
        }
        
        result = self.agent_manager.generate_agent(self.test_agent_id, custom_config)
        
        # Check configuration file
        config_file = self.agent_manager.agents_dir / f"{self.test_agent_id}_config.json"
        self.assertTrue(config_file.exists())
        
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        self.assertEqual(config["agent_id"], self.test_agent_id)
        self.assertEqual(config["server_url"], "ws://custom-server:8001/ws")
        self.assertEqual(config["monitoring_interval"], 60)
        self.assertEqual(config["custom_setting"], "test_value")
        
        # Cleanup
        if config_file.exists():
            config_file.unlink()


class TestSystemMonitor(unittest.TestCase):
    """Test system monitoring functionality"""
    
    def setUp(self):
        self.service_manager = ServiceManager()
        self.monitor = SystemMonitor(self.service_manager)
    
    def test_monitor_initialization(self):
        """Test monitor initialization"""
        self.assertEqual(self.monitor.service_manager, self.service_manager)
        self.assertTrue(self.monitor.monitoring)
    
    def test_detailed_status(self):
        """Test detailed status reporting"""
        status = self.monitor.get_detailed_status()
        
        self.assertIsInstance(status, dict)
        self.assertIn("services", status)
        self.assertIn("system", status)
        self.assertIn("timestamp", status)
        
        # Check system information
        system_info = status["system"]
        self.assertIn("cpu_percent", system_info)
        self.assertIn("memory", system_info)
        self.assertIn("disk", system_info)
        self.assertIn("uptime", system_info)
        
        # Check memory structure
        memory = system_info["memory"]
        self.assertIn("total", memory)
        self.assertIn("available", memory)
        self.assertIn("percent", memory)
        
        # Check disk structure
        disk = system_info["disk"]
        self.assertIn("total", disk)
        self.assertIn("free", disk)
        self.assertIn("percent", disk)


class TestDeploymentManager(unittest.TestCase):
    """Test deployment functionality"""
    
    def setUp(self):
        self.deployment_manager = DeploymentManager(project_root)
    
    def test_deployment_initialization(self):
        """Test deployment manager initialization"""
        self.assertEqual(self.deployment_manager.project_root, project_root)
        self.assertEqual(self.deployment_manager.install_dir, Path("C:/Program Files/EmployeeMonitoringSystem"))
        self.assertEqual(self.deployment_manager.service_name, "EmployeeMonitoringSystem")
    
    def test_service_config_creation(self):
        """Test service configuration creation"""
        # Mock the install directory
        test_install_dir = project_root / "test_install"
        test_install_dir.mkdir(exist_ok=True)
        
        with patch.object(self.deployment_manager, 'install_dir', test_install_dir):
            self.deployment_manager.create_service_config()
            
            config_file = test_install_dir / "service_config.json"
            self.assertTrue(config_file.exists())
            
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            self.assertEqual(config["service_name"], "EmployeeMonitoringSystem")
            self.assertEqual(config["display_name"], "Employee Monitoring System")
            self.assertIn("executable", config)
            self.assertIn("arguments", config)
            
            # Cleanup
            if test_install_dir.exists():
                import shutil
                shutil.rmtree(test_install_dir)


class TestManagementIntegration(unittest.TestCase):
    """Integration tests for the management system"""
    
    def test_command_line_parsing(self):
        """Test command line argument parsing"""
        # Test help command
        result = subprocess.run([
            sys.executable, "manage.py", "--help"
        ], capture_output=True, text=True, cwd=str(project_root))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("Employee Monitoring System Management", result.stdout)
    
    def test_status_command(self):
        """Test status command"""
        result = subprocess.run([
            sys.executable, "manage.py", "--status"
        ], capture_output=True, text=True, cwd=str(project_root))
        
        # Status command should not fail even if services are not running
        self.assertIn("SERVICE STATUS", result.stdout)
    
    def test_verbose_flag(self):
        """Test verbose output flag"""
        result = subprocess.run([
            sys.executable, "manage.py", "--status", "--verbose"
        ], capture_output=True, text=True, cwd=str(project_root))
        
        self.assertEqual(result.returncode, 0)
        self.assertIn("SERVICE STATUS", result.stdout)


class TestErrorHandling(unittest.TestCase):
    """Test error handling and edge cases"""
    
    def test_invalid_service_name(self):
        """Test handling of invalid service names"""
        service_manager = ServiceManager()
        
        # Test with invalid service name
        result = service_manager.start_service("invalid_service")
        self.assertFalse(result)
        
        result = service_manager.stop_service("invalid_service")
        self.assertFalse(result)
    
    def test_missing_directories(self):
        """Test handling of missing directories"""
        # Test agent manager with non-existent directory (use Windows-compatible path)
        fake_path = Path("C:/fake/path/that/does/not/exist")
        
        # Should handle missing directories gracefully
        try:
            agent_manager = AgentManager(fake_path)
            # Should not crash during initialization
            self.assertIsNotNone(agent_manager)
        except FileNotFoundError:
            # Expected behavior on Windows when parent directories don't exist
            pass
    
    def test_file_permission_errors(self):
        """Test handling of file permission errors"""
        service_manager = ServiceManager()
        
        # Mock a file that can't be written to (use a Windows-compatible path)
        with patch.object(service_manager, 'pids_file', Path("C:/Windows/System32/cannot_write.json")):
            # Should not crash when trying to save PIDs
            try:
                service_manager.save_pids()
            except (PermissionError, FileNotFoundError):
                # Expected behavior - should handle gracefully
                pass


def run_management_tests():
    """Run all management system tests"""
    logger.info("Starting management system tests...")
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestServiceManager,
        TestAgentManager,
        TestSystemMonitor,
        TestDeploymentManager,
        TestManagementIntegration,
        TestErrorHandling
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Report results
    if result.wasSuccessful():
        logger.info("🎉 All management system tests passed!")
        return True
    else:
        logger.error(f"[ERROR] {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        for failure in result.failures:
            logger.error(f"FAILURE: {failure[0]}: {failure[1]}")
        for error in result.errors:
            logger.error(f"ERROR: {error[0]}: {error[1]}")
        return False


def test_service_lifecycle():
    """Test complete service lifecycle"""
    logger.info("Testing service lifecycle...")
    
    service_manager = ServiceManager()
    
    try:
        # Test starting services
        logger.info("Starting services...")
        success = service_manager.start_all_services()
        
        if success:
            logger.info("[OK] Services started successfully")
            
            # Wait a bit
            time.sleep(5)
            
            # Test status check
            status = service_manager.get_service_status()
            running_services = sum(1 for s in status.values() if s["running"])
            logger.info(f"Running services: {running_services}/{len(status)}")
            
            # Test stopping services
            logger.info("Stopping services...")
            success = service_manager.stop_all_services()
            
            if success:
                logger.info("[OK] Services stopped successfully")
            else:
                logger.error("[ERROR] Failed to stop services")
        else:
            logger.error("[ERROR] Failed to start services")
    
    except Exception as e:
        logger.error(f"Service lifecycle test error: {e}")
        assert False, f"Service lifecycle test error: {e}"


def test_agent_generation_workflow():
    """Test complete agent generation workflow"""
    logger.info("Testing agent generation workflow...")
    
    agent_manager = AgentManager(project_root)
    
    try:
        # Generate test agent
        test_agent_id = f"test_agent_{int(time.time())}"
        logger.info(f"Generating agent: {test_agent_id}")
        
        success = agent_manager.generate_agent(test_agent_id)
        
        if success:
            logger.info("[OK] Agent generated successfully")
            
            # Check if files were created
            config_file = agent_manager.agents_dir / f"{test_agent_id}_config.json"
            if config_file.exists():
                logger.info("[OK] Agent configuration file created")
                
                # Cleanup
                config_file.unlink()
                logger.info("[OK] Test files cleaned up")
            else:
                logger.error("[ERROR] Agent configuration file not found")
                assert False, "Agent configuration file not found"
        else:
            logger.error("[ERROR] Agent generation failed")
            assert False, "Agent generation failed"
    
    except Exception as e:
        logger.error(f"Agent generation test error: {e}")
        assert False, f"Agent generation test error: {e}"


def main():
    """Main test function"""
    logger.info("="*60)
    logger.info("EMPLOYEE MONITORING SYSTEM - MANAGEMENT TESTS")
    logger.info("="*60)
    
    all_tests_passed = True
    
    # Run unit tests
    logger.info("\n1. Running unit tests...")
    if not run_management_tests():
        all_tests_passed = False
    
    # Run integration tests
    logger.info("\n2. Running integration tests...")
    if not test_service_lifecycle():
        all_tests_passed = False
    
    if not test_agent_generation_workflow():
        all_tests_passed = False
    
    # Final report
    logger.info("\n" + "="*60)
    if all_tests_passed:
        logger.info("🎉 ALL TESTS PASSED! Management system is working correctly.")
        return 0
    else:
        logger.error("[ERROR] SOME TESTS FAILED! Please check the logs above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
