#!/usr/bin/env python3
"""
Database Initialization Script for Employee Monitoring System
Creates SQLite database with all required tables and sample data
"""

import sqlite3
import os
from pathlib import Path
from datetime import datetime, timedelta
import json

def create_database():
    """Create SQLite database with all tables and sample data"""
    
    # Ensure database directory exists
    db_dir = Path("employee-monitoring-system/database")
    db_dir.mkdir(parents=True, exist_ok=True)
    
    db_path = db_dir / "employee_monitoring.db"
    
    # Remove existing database if it exists
    if db_path.exists():
        os.remove(db_path)
        print(f"Removed existing database: {db_path}")
    
    # Create new database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"Creating database: {db_path}")
    
    # Create tables
    create_tables(cursor)
    
    # Insert sample data
    insert_sample_data(cursor)
    
    # Create indexes
    create_indexes(cursor)
    
    conn.commit()
    conn.close()
    
    print("Database created successfully!")
    print(f"Database location: {db_path.absolute()}")

def create_tables(cursor):
    """Create all database tables"""
    
    tables = {
        'employees': """
            CREATE TABLE employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                department VARCHAR(50),
                status VARCHAR(20) DEFAULT 'active',
                password_hash VARCHAR(255),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """,
        
        'agents': """
            CREATE TABLE agents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id VARCHAR(50) UNIQUE NOT NULL,
                computer_name VARCHAR(100) NOT NULL,
                ip_address VARCHAR(45),
                status VARCHAR(20) DEFAULT 'offline',
                last_seen DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """,
        
        'activities': """
            CREATE TABLE activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id VARCHAR(50) NOT NULL,
                activity_type VARCHAR(50) NOT NULL,
                description TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
            )
        """,
        
        'policies': """
            CREATE TABLE policies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                rules JSON,
                is_active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """,
        
        'groups': """
            CREATE TABLE groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """,
        
        'employee_groups': """
            CREATE TABLE employee_groups (
                employee_id INTEGER,
                group_id INTEGER,
                PRIMARY KEY (employee_id, group_id),
                FOREIGN KEY (employee_id) REFERENCES employees(id),
                FOREIGN KEY (group_id) REFERENCES groups(id)
            )
        """,
        
        'sessions': """
            CREATE TABLE sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token VARCHAR(500) UNIQUE NOT NULL,
                expires_at DATETIME NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES employees(id)
            )
        """
    }
    
    for table_name, create_sql in tables.items():
        cursor.execute(create_sql)
        print(f"Created table: {table_name}")

def insert_sample_data(cursor):
    """Insert sample data for testing"""
    
    # Sample employees (password hash for 'admin123')
    employees_data = [
        ('Admin User', 'admin@company.com', 'IT', 'active', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
        ('John Doe', 'john.doe@company.com', 'Sales', 'active', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
        ('Jane Smith', 'jane.smith@company.com', 'Marketing', 'active', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
        ('Mike Johnson', 'mike.johnson@company.com', 'IT', 'active', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
        ('Sarah Wilson', 'sarah.wilson@company.com', 'HR', 'active', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i')
    ]
    
    cursor.executemany(
        "INSERT INTO employees (name, email, department, status, password_hash) VALUES (?, ?, ?, ?, ?)",
        employees_data
    )
    print(f"Inserted {len(employees_data)} employees")
    
    # Sample groups
    groups_data = [
        ('IT Department', 'Information Technology team'),
        ('Sales Team', 'Sales and customer relations'),
        ('Marketing Team', 'Marketing and communications'),
        ('HR Team', 'Human resources and administration'),
        ('Management', 'Senior management team')
    ]
    
    cursor.executemany(
        "INSERT INTO groups (name, description) VALUES (?, ?)",
        groups_data
    )
    print(f"Inserted {len(groups_data)} groups")
    
    # Sample policies
    policies_data = [
        ('Screen Monitoring', 'Monitor screen activity during work hours', 
         json.dumps({"enabled": True, "interval": 30, "work_hours": "9:00-17:00"})),
        ('Application Tracking', 'Track application usage and block unauthorized apps', 
         json.dumps({"enabled": True, "blocked_apps": ["games", "social_media"], "allowed_apps": ["office", "browser"]})),
        ('Internet Monitoring', 'Monitor internet usage and block inappropriate sites', 
         json.dumps({"enabled": True, "blocked_sites": ["social_media", "entertainment"], "allowed_sites": ["work_related"]})),
        ('Idle Time Tracking', 'Track idle time and productivity', 
         json.dumps({"enabled": True, "idle_threshold": 300, "max_idle_time": 1800})),
        ('File Access Monitoring', 'Monitor file access and downloads', 
         json.dumps({"enabled": True, "monitor_downloads": True, "restricted_extensions": [".exe", ".bat"]}))
    ]
    
    cursor.executemany(
        "INSERT INTO policies (name, description, rules) VALUES (?, ?, ?)",
        policies_data
    )
    print(f"Inserted {len(policies_data)} policies")
    
    # Sample agents
    agents_data = [
        ('AGENT001', 'DESKTOP-ABC123', '192.168.1.100', 'online', datetime.now()),
        ('AGENT002', 'LAPTOP-XYZ789', '192.168.1.101', 'online', datetime.now() - timedelta(minutes=5)),
        ('AGENT003', 'WORKSTATION-DEF456', '192.168.1.102', 'offline', datetime.now() - timedelta(hours=2)),
        ('AGENT004', 'DESKTOP-GHI789', '192.168.1.103', 'online', datetime.now() - timedelta(minutes=1))
    ]
    
    cursor.executemany(
        "INSERT INTO agents (agent_id, computer_name, ip_address, status, last_seen) VALUES (?, ?, ?, ?, ?)",
        agents_data
    )
    print(f"Inserted {len(agents_data)} agents")
    
    # Sample activities
    activities_data = []
    activity_types = ['login', 'logout', 'application_opened', 'website_visited', 'file_accessed', 'idle_start', 'idle_end']
    descriptions = [
        'User logged into system',
        'User logged out of system',
        'Opened Microsoft Word',
        'Visited company website',
        'Accessed project files',
        'User became idle',
        'User returned from idle'
    ]
    
    # Generate activities for the last 24 hours
    for i in range(50):
        agent_id = f'AGENT{(i % 4) + 1:03d}'
        activity_type = activity_types[i % len(activity_types)]
        description = descriptions[i % len(descriptions)]
        timestamp = datetime.now() - timedelta(hours=i//2, minutes=i*2)
        
        activities_data.append((agent_id, activity_type, description, timestamp))
    
    cursor.executemany(
        "INSERT INTO activities (agent_id, activity_type, description, timestamp) VALUES (?, ?, ?, ?)",
        activities_data
    )
    print(f"Inserted {len(activities_data)} activities")
    
    # Sample employee-group relationships
    employee_groups_data = [
        (1, 1),  # Admin User -> IT Department
        (2, 2),  # John Doe -> Sales Team
        (3, 3),  # Jane Smith -> Marketing Team
        (4, 1),  # Mike Johnson -> IT Department
        (5, 4),  # Sarah Wilson -> HR Team
        (1, 5),  # Admin User -> Management
    ]
    
    cursor.executemany(
        "INSERT INTO employee_groups (employee_id, group_id) VALUES (?, ?)",
        employee_groups_data
    )
    print(f"Inserted {len(employee_groups_data)} employee-group relationships")

def create_indexes(cursor):
    """Create database indexes for better performance"""
    
    indexes = [
        "CREATE INDEX idx_agents_status ON agents(status)",
        "CREATE INDEX idx_agents_last_seen ON agents(last_seen)",
        "CREATE INDEX idx_activities_timestamp ON activities(timestamp)",
        "CREATE INDEX idx_activities_agent_id ON activities(agent_id)",
        "CREATE INDEX idx_activities_type ON activities(activity_type)",
        "CREATE INDEX idx_sessions_token ON sessions(token)",
        "CREATE INDEX idx_sessions_expires ON sessions(expires_at)",
        "CREATE INDEX idx_employees_email ON employees(email)",
        "CREATE INDEX idx_employees_status ON employees(status)",
        "CREATE INDEX idx_policies_active ON policies(is_active)"
    ]
    
    for index_sql in indexes:
        cursor.execute(index_sql)
    
    print(f"Created {len(indexes)} indexes")

def verify_database():
    """Verify database was created correctly"""
    
    db_path = Path("employee-monitoring-system/database/employee_monitoring.db")
    
    if not db_path.exists():
        print("ERROR: Database file not found!")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check table counts
    tables = ['employees', 'agents', 'activities', 'policies', 'groups', 'employee_groups', 'sessions']
    
    print("\nDatabase verification:")
    print("-" * 40)
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table:20}: {count:4} records")
    
    conn.close()
    
    print("-" * 40)
    print("Database verification completed!")
    return True

def main():
    """Main function"""
    print("Employee Monitoring System - Database Initialization")
    print("=" * 60)
    
    try:
        create_database()
        verify_database()
        
        print("\n" + "=" * 60)
        print("Database initialization completed successfully!")
        print("\nDefault login credentials:")
        print("Email: admin@company.com")
        print("Password: admin123")
        print("\nNext steps:")
        print("1. Start the backend server: cd backend && python app/main.py")
        print("2. Open frontend/index.html in a web browser")
        print("3. Login with the credentials above")
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
