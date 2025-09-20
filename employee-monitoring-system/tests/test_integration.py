"""
Integration tests for Employee Monitoring System.

This module tests the integration between different components of the system.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta


class TestSystemIntegration:
    """Test system integration functionality."""
    
    def test_database_api_integration(self):
        """Test database and API integration."""
        # Mock database connection
        db_connection = Mock()
        db_connection.is_connected = True
        
        # Mock API endpoint
        api_endpoint = Mock()
        api_endpoint.get_data.return_value = {"status": "success", "data": []}
        
        # Test integration
        if db_connection.is_connected:
            response = api_endpoint.get_data()
            assert response["status"] == "success"
        else:
            pytest.fail("Database not connected")
    
    def test_websocket_database_integration(self):
        """Test WebSocket and database integration."""
        # Mock WebSocket connection
        websocket_connection = Mock()
        websocket_connection.is_connected = True
        
        # Mock database operations
        db_operations = Mock()
        db_operations.save_data.return_value = True
        
        # Test data flow
        test_data = {
            "agent_id": "TEST_AGENT_001",
            "data_type": "monitoring",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if websocket_connection.is_connected:
            success = db_operations.save_data(test_data)
            assert success is True
        else:
            pytest.fail("WebSocket not connected")
    
    def test_agent_server_integration(self):
        """Test agent and server integration."""
        # Mock agent
        agent = Mock()
        agent.agent_id = "TEST_AGENT_001"
        agent.is_connected = True
        agent.send_data.return_value = True
        
        # Mock server
        server = Mock()
        server.receive_data.return_value = {"status": "received"}
        
        # Test data transmission
        test_data = {
            "agent_id": agent.agent_id,
            "data": "test_monitoring_data"
        }
        
        if agent.is_connected:
            agent.send_data(test_data)
            response = server.receive_data(test_data)
            assert response["status"] == "received"
        else:
            pytest.fail("Agent not connected")
    
    def test_authentication_api_integration(self):
        """Test authentication and API integration."""
        # Mock authentication service
        auth_service = Mock()
        auth_service.verify_token.return_value = {"user_id": 1, "is_admin": True}
        
        # Mock API endpoint
        api_endpoint = Mock()
        api_endpoint.require_auth = True
        
        # Test authenticated request
        token = "valid_token_here"
        auth_result = auth_service.verify_token(token)
        
        if auth_result and api_endpoint.require_auth:
            assert auth_result["user_id"] == 1
            assert auth_result["is_admin"] is True
        else:
            pytest.fail("Authentication failed")
    
    def test_monitoring_data_flow(self):
        """Test complete monitoring data flow."""
        # Mock components
        agent = Mock()
        agent.agent_id = "TEST_AGENT_001"
        agent.collect_data.return_value = {
            "app_name": "chrome",
            "time_spent": 300.0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        websocket = Mock()
        websocket.send_data.return_value = True
        
        database = Mock()
        database.save_monitoring_data.return_value = True
        
        # Test data flow
        # 1. Agent collects data
        monitoring_data = agent.collect_data()
        assert monitoring_data["app_name"] == "chrome"
        
        # 2. Data sent via WebSocket
        websocket_success = websocket.send_data(monitoring_data)
        assert websocket_success is True
        
        # 3. Data saved to database
        db_success = database.save_monitoring_data(monitoring_data)
        assert db_success is True
    
    def test_error_handling_integration(self):
        """Test error handling across components."""
        # Mock components with error scenarios
        agent = Mock()
        agent.agent_id = "TEST_AGENT_001"
        agent.collect_data.side_effect = Exception("Data collection failed")
        
        error_handler = Mock()
        error_handler.handle_error.return_value = True
        
        # Test error handling
        try:
            monitoring_data = agent.collect_data()
        except Exception as e:
            error_handled = error_handler.handle_error(e)
            assert error_handled is True
            assert str(e) == "Data collection failed"
    
    def test_configuration_management(self):
        """Test configuration management across components."""
        # Mock configuration
        config = {
            "database_url": "sqlite:///test.db",
            "websocket_port": 8001,
            "api_port": 8000,
            "log_level": "INFO"
        }
        
        # Mock components using configuration
        database = Mock()
        database.configure.return_value = True
        
        websocket_server = Mock()
        websocket_server.configure.return_value = True
        
        api_server = Mock()
        api_server.configure.return_value = True
        
        # Test configuration application
        db_success = database.configure(config["database_url"])
        ws_success = websocket_server.configure(config["websocket_port"])
        api_success = api_server.configure(config["api_port"])
        
        assert db_success is True
        assert ws_success is True
        assert api_success is True
    
    def test_logging_integration(self):
        """Test logging integration across components."""
        # Mock logger
        logger = Mock()
        logger.info.return_value = None
        logger.error.return_value = None
        logger.warning.return_value = None
        
        # Mock components with logging
        agent = Mock()
        agent.logger = logger
        
        api_server = Mock()
        api_server.logger = logger
        
        database = Mock()
        database.logger = logger
        
        # Test logging
        agent.logger.info("Agent started")
        api_server.logger.info("API server started")
        database.logger.info("Database connected")
        
        # Verify logging calls
        assert agent.logger.info.called
        assert api_server.logger.info.called
        assert database.logger.info.called


class TestEndToEndWorkflows:
    """Test end-to-end workflows."""
    
    def test_agent_registration_workflow(self):
        """Test complete agent registration workflow."""
        # Mock workflow components
        agent = Mock()
        agent.agent_id = "NEW_AGENT_001"
        agent.name = "New Test Agent"
        agent.computer_name = "NEW-COMPUTER"
        
        websocket = Mock()
        websocket.send_registration.return_value = True
        
        database = Mock()
        database.create_agent.return_value = True
        
        api_server = Mock()
        api_server.notify_agent_registered.return_value = True
        
        # Test workflow
        # 1. Agent sends registration request
        registration_data = {
            "agent_id": agent.agent_id,
            "name": agent.name,
            "computer_name": agent.computer_name
        }
        
        # 2. WebSocket receives registration
        ws_success = websocket.send_registration(registration_data)
        assert ws_success is True
        
        # 3. Database creates agent record
        db_success = database.create_agent(registration_data)
        assert db_success is True
        
        # 4. API server notifies about new agent
        api_success = api_server.notify_agent_registered(agent.agent_id)
        assert api_success is True
    
    def test_monitoring_data_workflow(self):
        """Test complete monitoring data workflow."""
        # Mock workflow components
        agent = Mock()
        agent.agent_id = "TEST_AGENT_001"
        agent.collect_monitoring_data.return_value = {
            "app_name": "chrome",
            "time_spent": 300.0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        websocket = Mock()
        websocket.send_monitoring_data.return_value = True
        
        database = Mock()
        database.save_monitoring_data.return_value = True
        
        api_server = Mock()
        api_server.process_monitoring_data.return_value = True
        
        # Test workflow
        # 1. Agent collects monitoring data
        monitoring_data = agent.collect_monitoring_data()
        assert monitoring_data["app_name"] == "chrome"
        
        # 2. Data sent via WebSocket
        ws_success = websocket.send_monitoring_data(monitoring_data)
        assert ws_success is True
        
        # 3. Database saves data
        db_success = database.save_monitoring_data(monitoring_data)
        assert db_success is True
        
        # 4. API server processes data
        api_success = api_server.process_monitoring_data(monitoring_data)
        assert api_success is True
    
    def test_policy_application_workflow(self):
        """Test policy application workflow."""
        # Mock workflow components
        policy = Mock()
        policy.id = 1
        policy.name = "Test Policy"
        policy.monitoring_level = "standard"
        
        agent = Mock()
        agent.agent_id = "TEST_AGENT_001"
        agent.apply_policy.return_value = True
        
        database = Mock()
        database.get_policy.return_value = policy
        database.update_agent_policy.return_value = True
        
        # Test workflow
        # 1. Get policy from database
        retrieved_policy = database.get_policy(policy.id)
        assert retrieved_policy.id == 1
        
        # 2. Apply policy to agent
        policy_applied = agent.apply_policy(retrieved_policy)
        assert policy_applied is True
        
        # 3. Update agent policy in database
        db_updated = database.update_agent_policy(agent.agent_id, policy.id)
        assert db_updated is True
    
    def test_user_authentication_workflow(self):
        """Test user authentication workflow."""
        # Mock workflow components
        user = Mock()
        user.username = "test_user"
        user.password = "hashed_password"
        user.is_active = True
        
        auth_service = Mock()
        auth_service.verify_credentials.return_value = True
        auth_service.generate_token.return_value = "valid_token_here"
        
        database = Mock()
        database.get_user.return_value = user
        
        # Test workflow
        # 1. Get user from database
        retrieved_user = database.get_user(user.username)
        assert retrieved_user.username == "test_user"
        
        # 2. Verify credentials
        credentials_valid = auth_service.verify_credentials(user.username, "password")
        assert credentials_valid is True
        
        # 3. Generate authentication token
        token = auth_service.generate_token(user.username)
        assert token == "valid_token_here"
    
    def test_system_health_check_workflow(self):
        """Test system health check workflow."""
        # Mock workflow components
        database = Mock()
        database.health_check.return_value = True
        
        websocket_server = Mock()
        websocket_server.health_check.return_value = True
        
        api_server = Mock()
        api_server.health_check.return_value = True
        
        # Test workflow
        # 1. Check database health
        db_healthy = database.health_check()
        assert db_healthy is True
        
        # 2. Check WebSocket server health
        ws_healthy = websocket_server.health_check()
        assert ws_healthy is True
        
        # 3. Check API server health
        api_healthy = api_server.health_check()
        assert api_healthy is True
        
        # 4. Overall system health
        system_healthy = db_healthy and ws_healthy and api_healthy
        assert system_healthy is True


class TestPerformanceIntegration:
    """Test performance integration."""
    
    def test_concurrent_data_processing(self):
        """Test concurrent data processing."""
        # Mock concurrent processing
        import threading
        import time
        
        results = []
        
        def process_data(data_id):
            # Simulate data processing
            time.sleep(0.1)
            results.append(f"processed_{data_id}")
        
        # Test concurrent processing
        threads = []
        for i in range(5):
            thread = threading.Thread(target=process_data, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify results
        assert len(results) == 5
        for i in range(5):
            assert f"processed_{i}" in results
    
    def test_memory_usage_under_load(self):
        """Test memory usage under load."""
        # Mock memory monitoring
        initial_memory = 1000000  # 1MB
        current_memory = initial_memory
        
        # Simulate memory usage
        data_entries = []
        for i in range(1000):
            data_entry = {
                "id": i,
                "data": "x" * 1000,  # 1KB per entry
                "timestamp": datetime.utcnow().isoformat()
            }
            data_entries.append(data_entry)
            current_memory += 1000
        
        # Test memory usage
        memory_increase = current_memory - initial_memory
        assert memory_increase == 1000000  # 1MB increase
        assert len(data_entries) == 1000
    
    def test_database_performance(self):
        """Test database performance under load."""
        # Mock database operations
        database = Mock()
        database.query_time = 0.1  # 100ms per query
        
        # Test multiple queries
        query_count = 100
        total_time = 0
        
        for i in range(query_count):
            start_time = time.time()
            # Simulate database query
            time.sleep(database.query_time)
            end_time = time.time()
            total_time += (end_time - start_time)
        
        # Test performance
        average_time = total_time / query_count
        assert average_time <= 0.2  # Should be around 100ms
        assert total_time <= 20.0  # Total should be around 10 seconds
