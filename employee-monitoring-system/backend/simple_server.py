#!/usr/bin/env python3
"""
Simple test server to verify the setup
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
import sys

# Import the main app
from main import app

# Authentication removed for development

# Serve static files from frontend directory
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")

@app.get("/api/test")
async def test_api():
    return {"message": "API is working", "frontend_path": frontend_path}

if __name__ == "__main__":
    print("Starting simple test server...")
    print(f"Frontend path: {frontend_path}")
    print(f"Frontend exists: {os.path.exists(frontend_path)}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
