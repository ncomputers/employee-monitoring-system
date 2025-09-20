#!/usr/bin/env python3
"""
Database initialization script for Employee Monitoring System.

This script initializes the database with the schema and seed data.
"""

import os
import sys
import sqlite3
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, Base
from app.core.config import settings

def init_database():
    """Initialize the database with schema and seed data."""
    print("Employee Monitoring System - Database Initialization")
    print("=" * 60)
    
    # Get database path
    db_path = settings.database_url.replace("sqlite:///", "")
    print(f"Database path: {db_path}")
    
    # Check if database exists
    if os.path.exists(db_path):
        print(f"Database already exists at {db_path}")
        response = input("Do you want to recreate it? (y/N): ").strip().lower()
        if response != 'y':
            print("Database initialization cancelled.")
            return True
        else:
            print("Removing existing database...")
            os.remove(db_path)
    
    try:
        # Create all tables
        print("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully")
        
        # Load seed data
        print("Loading seed data...")
        load_seed_data(db_path)
        print("✅ Seed data loaded successfully")
        
        # Verify database
        print("Verifying database...")
        verify_database(db_path)
        print("✅ Database verification completed")
        
        print("\n" + "="*60)
        print("🎉 DATABASE INITIALIZATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"Database location: {os.path.abspath(db_path)}")
        print("You can now run the application or tests.")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Database initialization failed: {str(e)}")
        return False

def load_seed_data(db_path):
    """Load seed data from SQL files."""
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    
    # Paths to SQL files
    init_sql = project_root / "database" / "init.sql"
    seed_sql = project_root / "database" / "seeds" / "default_data.sql"
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Execute init.sql if it exists
        if init_sql.exists():
            print(f"  - Loading schema from {init_sql}")
            with open(init_sql, 'r', encoding='utf-8') as f:
                sql_script = f.read()
            cursor.executescript(sql_script)
        
        # Execute seed data
        if seed_sql.exists():
            print(f"  - Loading seed data from {seed_sql}")
            with open(seed_sql, 'r', encoding='utf-8') as f:
                sql_script = f.read()
            cursor.executescript(sql_script)
        
        conn.commit()
        
    finally:
        conn.close()

def verify_database(db_path):
    """Verify that the database was created correctly."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        expected_tables = ['users', 'policies', 'agent_groups', 'agents', 'monitoring_data']
        missing_tables = [table for table in expected_tables if table not in tables]
        
        if missing_tables:
            raise Exception(f"Missing tables: {missing_tables}")
        
        print(f"  - Found {len(tables)} tables: {', '.join(tables)}")
        
        # Check data counts
        for table in expected_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  - {table}: {count} records")
        
        # Check foreign key constraints are enabled
        cursor.execute("PRAGMA foreign_keys")
        fk_enabled = cursor.fetchone()[0]
        if not fk_enabled:
            print("  ⚠️  Warning: Foreign key constraints are not enabled")
        else:
            print("  - Foreign key constraints: enabled")
        
    finally:
        conn.close()

def main():
    """Main function."""
    success = init_database()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
