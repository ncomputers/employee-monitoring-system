#!/usr/bin/env python3
"""
Test WebSocket endpoint functionality.
"""

import asyncio
import websockets
import json

async def test_websocket():
    """Test WebSocket connection to the backend."""
    uri = "ws://localhost:8000/ws"
    
    try:
        print(f"🔌 Connecting to WebSocket: {uri}")
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected successfully!")
            
            # Send a test message
            test_message = {
                "type": "test",
                "message": "Hello from test client",
                "timestamp": "2025-09-19T07:00:00Z"
            }
            
            await websocket.send(json.dumps(test_message))
            print("📤 Sent test message")
            
            # Wait for response
            response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            print(f"📨 Received response: {response}")
            
            print("✅ WebSocket test completed successfully!")
            return True
            
    except asyncio.TimeoutError:
        print("❌ WebSocket test timed out")
        return False
    except Exception as e:
        print(f"❌ WebSocket test failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_websocket())
    exit(0 if success else 1)
