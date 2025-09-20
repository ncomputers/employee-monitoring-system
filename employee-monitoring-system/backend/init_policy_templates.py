#!/usr/bin/env python3
"""
Initialize Policy Templates
Creates default policy templates for the Employee Monitoring System
"""

import json
import sys
import os
from datetime import datetime, timezone

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.policy_template import PolicyTemplate

def create_policy_templates():
    """Create default policy templates"""
    
    templates = [
        {
            "name": "Default Policy",
            "description": "Standard monitoring policy with basic application and website tracking",
            "template_type": "default",
            "is_system_template": True,
            "settings": {
                "monitoring_level": "standard",
                "screenshot_interval": 300,
                "data_retention_days": 30,
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False,
                "allowed_applications": [],
                "blocked_applications": [],
                "allowed_websites": [],
                "blocked_websites": [],
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5]  # Monday to Friday
            }
        },
        {
            "name": "Strict Policy",
            "description": "Comprehensive monitoring policy with full tracking capabilities",
            "template_type": "strict",
            "is_system_template": True,
            "settings": {
                "monitoring_level": "strict",
                "screenshot_interval": 60,
                "data_retention_days": 90,
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": True,
                "track_screenshots": True,
                "track_file_access": True,
                "allowed_applications": [],
                "blocked_applications": [
                    "games", "social media", "entertainment", "streaming"
                ],
                "allowed_websites": [],
                "blocked_websites": [
                    "facebook.com", "twitter.com", "instagram.com", "youtube.com",
                    "netflix.com", "spotify.com", "gaming sites"
                ],
                "work_hours_start": "08:00",
                "work_hours_end": "18:00",
                "work_days": [1, 2, 3, 4, 5]  # Monday to Friday
            }
        },
        {
            "name": "Relaxed Policy",
            "description": "Minimal monitoring policy with basic tracking only",
            "template_type": "relaxed",
            "is_system_template": True,
            "settings": {
                "monitoring_level": "basic",
                "screenshot_interval": 600,
                "data_retention_days": 14,
                "track_applications": False,
                "track_websites": False,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False,
                "allowed_applications": [],
                "blocked_applications": [],
                "allowed_websites": [],
                "blocked_websites": [],
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5]  # Monday to Friday
            }
        },
        {
            "name": "Custom Policy Template",
            "description": "Template for creating custom policies with user-defined settings",
            "template_type": "custom",
            "is_system_template": True,
            "settings": {
                "monitoring_level": "custom",
                "screenshot_interval": 300,
                "data_retention_days": 30,
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False,
                "allowed_applications": [],
                "blocked_applications": [],
                "allowed_websites": [],
                "blocked_websites": [],
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5]  # Monday to Friday
            }
        }
    ]
    
    db = SessionLocal()
    try:
        # Clear existing templates (optional - comment out to keep existing)
        # db.query(PolicyTemplate).delete()
        
        for template_data in templates:
            # Check if template already exists
            existing = db.query(PolicyTemplate).filter(
                PolicyTemplate.name == template_data["name"]
            ).first()
            
            if existing:
                print(f"Template '{template_data['name']}' already exists, skipping...")
                continue
            
            # Create new template
            template = PolicyTemplate(
                name=template_data["name"],
                description=template_data["description"],
                template_type=template_data["template_type"],
                settings=json.dumps(template_data["settings"]),
                is_system_template=template_data["is_system_template"]
            )
            
            db.add(template)
            print(f"Created template: {template_data['name']}")
        
        db.commit()
        print("Policy templates initialized successfully!")
        
    except Exception as e:
        print(f"Error initializing policy templates: {e}")
        db.rollback()
    finally:
        db.close()

def list_templates():
    """List all existing policy templates"""
    db = SessionLocal()
    try:
        templates = db.query(PolicyTemplate).all()
        print("\nExisting Policy Templates:")
        print("-" * 50)
        for template in templates:
            print(f"ID: {template.id}")
            print(f"Name: {template.name}")
            print(f"Type: {template.template_type}")
            print(f"System Template: {template.is_system_template}")
            print(f"Description: {template.description}")
            print("-" * 50)
    except Exception as e:
        print(f"Error listing templates: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Employee Monitoring System - Policy Templates Initialization")
    print("=" * 60)
    
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        list_templates()
    else:
        create_policy_templates()
        list_templates()
