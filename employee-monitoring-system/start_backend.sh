#!/bin/bash
echo "Starting Employee Monitoring System Backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
