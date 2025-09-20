#!/usr/bin/env python3
"""
Start the backend server and run the complete system test.
"""

import subprocess
import sys
import time
import requests
import os

def start_server():
    """Start the backend server."""
    print("🚀 Starting Employee Monitoring System API Server...")
    
    # Change to backend directory
    os.chdir('backend')
    
    # Start server in background
    process = subprocess.Popen([
        sys.executable, '-c', '''
import sys
sys.path.insert(0, ".")
from main import app
import uvicorn
print("🚀 Starting Employee Monitoring System API Server...")
print("📍 Server will be available at: http://localhost:8000")
print("📚 API Documentation: http://localhost:8000/docs")
uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
'''
    ])
    
    return process

def wait_for_server(max_wait=30):
    """Wait for the server to start."""
    print("⏳ Waiting for server to start...")
    
    for i in range(max_wait):
        try:
            response = requests.get('http://localhost:8000/')
            if response.status_code == 200:
                print("✅ Server is running!")
                return True
        except:
            pass
        
        time.sleep(1)
        print(f"   Waiting... ({i+1}/{max_wait})")
    
    print("❌ Server failed to start within timeout")
    return False

def run_system_test():
    """Run the complete system test."""
    print("\n🧪 Running Complete System Test...")
    
    # Change back to root directory
    os.chdir('..')
    
    # Run the test
    result = subprocess.run([sys.executable, 'COMPLETE_SYSTEM_TEST.py'])
    return result.returncode == 0

def main():
    """Main function."""
    print("🚀 Employee Monitoring System - Complete Test Suite")
    print("=" * 60)
    
    # Start server
    server_process = start_server()
    
    try:
        # Wait for server to start
        if not wait_for_server():
            print("❌ Failed to start server")
            return False
        
        # Run system test
        success = run_system_test()
        
        if success:
            print("\n🎉 Complete system test PASSED!")
        else:
            print("\n⚠️  Complete system test had issues")
        
        return success
        
    finally:
        # Clean up server process
        try:
            server_process.terminate()
            print("\n🛑 Server stopped")
        except:
            pass

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
