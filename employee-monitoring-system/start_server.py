#!/usr/bin/env python3
"""
Simple server startup script for testing
"""

import subprocess
import time
import requests
import sys
import os

def start_server():
    """Start the backend server"""
    print("🚀 Starting Employee Monitoring System Server...")
    
    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), "backend")
    if not os.path.exists(backend_dir):
        print(f"❌ Backend directory not found: {backend_dir}")
        return False
    
    try:
        # Start server
        process = subprocess.Popen(
            [sys.executable, "main.py"],
            cwd=backend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("⏳ Waiting for server to start...")
        
        # Wait for server to be ready
        for i in range(30):
            try:
                response = requests.get("http://localhost:8000/health", timeout=2)
                if response.status_code == 200:
                    print("✅ Server started successfully!")
                    print("🌐 Server URL: http://localhost:8000")
                    print("📊 Dashboard URL: http://localhost:8000/comprehensive_dashboard.html")
                    print("📚 API Docs: http://localhost:8000/docs")
                    return process
            except:
                time.sleep(1)
        
        print("❌ Server failed to start within 30 seconds")
        process.terminate()
        return False
        
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return False

def test_apis():
    """Test basic API endpoints"""
    print("\n🧪 Testing API endpoints...")
    
    endpoints = [
        ("/health", "Health Check"),
        ("/", "Root Endpoint"),
        ("/api/agents/", "Get Agents"),
        ("/api/policies/", "Get Policies"),
        ("/api/agents/templates", "Agent Templates"),
        ("/api/policies/templates/", "Policy Templates"),
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", timeout=5)
            status = "✅" if response.status_code == 200 else "⚠️"
            print(f"{status} {name}: {response.status_code}")
        except Exception as e:
            print(f"❌ {name}: {e}")

if __name__ == "__main__":
    try:
        server_process = start_server()
        if server_process:
            test_apis()
            print("\n🎯 Server is running! Press Ctrl+C to stop.")
            
            # Keep server running
            try:
                server_process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping server...")
                server_process.terminate()
                server_process.wait()
                print("✅ Server stopped.")
        else:
            print("❌ Failed to start server")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️ Startup interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        sys.exit(1)
