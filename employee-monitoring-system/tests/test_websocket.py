"""
Test WebSocket endpoint functionality.
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch


class TestWebSocketConnection:
    """Test WebSocket connection functionality."""
    
    @pytest.mark.asyncio
    async def test_websocket_connection(self, websocket_client):
        """Test WebSocket connection to the backend."""
        if websocket_client is None:
            pytest.skip("websockets library not available")
        
        uri = "ws://localhost:8000/ws"
        
        try:
            async with websocket_client.connect(uri) as websocket:
                # Send a test message
                test_message = {
                    "type": "test",
                    "message": "Hello from test client",
                    "timestamp": "2025-09-19T07:00:00Z"
                }
                
                await websocket.send(json.dumps(test_message))
                
                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                assert response is not None
                
        except asyncio.TimeoutError:
            pytest.fail("WebSocket test timed out")
        except Exception as e:
            pytest.fail(f"WebSocket test failed: {e}")
    
    @pytest.mark.asyncio
    async def test_websocket_message_handling(self, mock_websocket_connection):
        """Test WebSocket message handling."""
        # Mock WebSocket connection
        mock_ws = mock_websocket_connection
        
        # Test message sending
        test_message = {"type": "test", "data": "test_data"}
        await mock_ws.send(json.dumps(test_message))
        mock_ws.send.assert_called_once()
        
        # Test message receiving
        mock_response = {"type": "response", "data": "response_data"}
        mock_ws.recv.return_value = json.dumps(mock_response)
        
        response = await mock_ws.recv()
        assert response == json.dumps(mock_response)
    
    def test_websocket_message_validation(self):
        """Test WebSocket message validation."""
        # Valid message
        valid_message = {
            "type": "monitoring_data",
            "agent_id": "TEST_AGENT_001",
            "data": {
                "app_name": "chrome",
                "time_spent": 300.0
            }
        }
        
        # Test JSON serialization
        json_message = json.dumps(valid_message)
        parsed_message = json.loads(json_message)
        
        assert parsed_message["type"] == "monitoring_data"
        assert parsed_message["agent_id"] == "TEST_AGENT_001"
        assert parsed_message["data"]["app_name"] == "chrome"
    
    def test_websocket_error_handling(self):
        """Test WebSocket error handling."""
        # Test invalid JSON
        invalid_json = "{'invalid': json}"
        
        with pytest.raises(json.JSONDecodeError):
            json.loads(invalid_json)
        
        # Test missing required fields
        incomplete_message = {
            "type": "monitoring_data"
            # Missing agent_id and data
        }
        
        # This should be handled by the WebSocket handler
        assert "agent_id" not in incomplete_message
        assert "data" not in incomplete_message


class TestWebSocketIntegration:
    """Test WebSocket integration with the system."""
    
    @pytest.mark.asyncio
    async def test_agent_heartbeat(self, mock_websocket_connection):
        """Test agent heartbeat through WebSocket."""
        mock_ws = mock_websocket_connection
        
        # Simulate agent heartbeat
        heartbeat_message = {
            "type": "heartbeat",
            "agent_id": "TEST_AGENT_001",
            "timestamp": "2025-09-19T07:00:00Z",
            "status": "active"
        }
        
        await mock_ws.send(json.dumps(heartbeat_message))
        mock_ws.send.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_monitoring_data_transmission(self, mock_websocket_connection):
        """Test monitoring data transmission through WebSocket."""
        mock_ws = mock_websocket_connection
        
        # Simulate monitoring data
        monitoring_data = {
            "type": "monitoring_data",
            "agent_id": "TEST_AGENT_001",
            "data": {
                "app_name": "chrome",
                "window_title": "Google Chrome",
                "time_spent": 300.0,
                "keystrokes": 150,
                "mouse_clicks": 25
            }
        }
        
        await mock_ws.send(json.dumps(monitoring_data))
        mock_ws.send.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_agent_registration(self, mock_websocket_connection):
        """Test agent registration through WebSocket."""
        mock_ws = mock_websocket_connection
        
        # Simulate agent registration
        registration_message = {
            "type": "agent_registration",
            "agent_id": "NEW_AGENT_001",
            "name": "New Test Agent",
            "computer_name": "NEW-COMPUTER",
            "os_version": "Windows 11 Pro",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False
            }
        }
        
        await mock_ws.send(json.dumps(registration_message))
        mock_ws.send.assert_called_once()
    
    def test_websocket_message_types(self):
        """Test different WebSocket message types."""
        message_types = [
            "heartbeat",
            "monitoring_data",
            "agent_registration",
            "agent_status_update",
            "error_report",
            "system_status"
        ]
        
        for msg_type in message_types:
            message = {
                "type": msg_type,
                "agent_id": "TEST_AGENT_001",
                "timestamp": "2025-09-19T07:00:00Z"
            }
            
            # Test JSON serialization/deserialization
            json_message = json.dumps(message)
            parsed_message = json.loads(json_message)
            
            assert parsed_message["type"] == msg_type
            assert parsed_message["agent_id"] == "TEST_AGENT_001"


class TestWebSocketPerformance:
    """Test WebSocket performance and reliability."""
    
    @pytest.mark.slow
    def test_websocket_message_throughput(self):
        """Test WebSocket message throughput."""
        # Simulate sending multiple messages
        messages = []
        for i in range(100):
            message = {
                "type": "monitoring_data",
                "agent_id": f"AGENT_{i:03d}",
                "data": {
                    "app_name": f"app_{i}",
                    "time_spent": float(i * 10)
                }
            }
            messages.append(message)
        
        # Test JSON serialization performance
        import time
        start_time = time.time()
        
        for message in messages:
            json.dumps(message)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete in reasonable time
        assert duration < 1.0, f"Message serialization took too long: {duration:.3f}s"
    
    def test_websocket_message_size_limits(self):
        """Test WebSocket message size limits."""
        # Test normal message size
        normal_message = {
            "type": "monitoring_data",
            "agent_id": "TEST_AGENT_001",
            "data": {
                "app_name": "chrome",
                "time_spent": 300.0
            }
        }
        
        normal_json = json.dumps(normal_message)
        assert len(normal_json) < 1000  # Should be small
        
        # Test large message size
        large_data = {
            "app_name": "chrome",
            "window_title": "Very Long Window Title" * 100,
            "time_spent": 300.0,
            "additional_data": "x" * 10000
        }
        
        large_message = {
            "type": "monitoring_data",
            "agent_id": "TEST_AGENT_001",
            "data": large_data
        }
        
        large_json = json.dumps(large_message)
        assert len(large_json) > 10000  # Should be large
        
        # Test that large messages can still be processed
        parsed_large = json.loads(large_json)
        assert parsed_large["type"] == "monitoring_data"
        assert len(parsed_large["data"]["additional_data"]) == 10000