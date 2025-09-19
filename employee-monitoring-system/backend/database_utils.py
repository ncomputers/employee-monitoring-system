#!/usr/bin/env python3
"""
Database utility script for Employee Monitoring System
Provides functions to initialize, seed, and manage the database
"""

import sqlite3
import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent / "app"))

from app.core.database import engine, Base
from app.models import User, Agent, Policy, MonitoringData, AgentGroup
from sqlalchemy.orm import sessionmaker

def init_database():
    """Initialize the database with all tables"""
    print("Initializing database...")
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")

def seed_database():
    """Seed the database with sample data"""
    print("Seeding database with sample data...")
    
    # Get the database file path
    db_path = "monitoring.db"
    
    # Read and execute the seed data SQL file
    seed_file = Path(__file__).parent.parent / "database" / "seeds" / "default_data.sql"
    
    if not seed_file.exists():
        print(f"Seed file not found: {seed_file}")
        return
    
    with open(seed_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # Execute the SQL content
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Split SQL content by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        for statement in statements:
            if statement:
                cursor.execute(statement)
        
        conn.commit()
        print("Database seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        conn.rollback()
    finally:
        conn.close()

def cleanup_old_data():
    """Clean up old monitoring data based on retention policies"""
    print("Cleaning up old data...")
    
    db_path = "monitoring.db"
    cleanup_file = Path(__file__).parent.parent / "database" / "cleanup_old_data.sql"
    
    if not cleanup_file.exists():
        print(f"Cleanup file not found: {cleanup_file}")
        return
    
    with open(cleanup_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        for statement in statements:
            if statement:
                cursor.execute(statement)
        
        conn.commit()
        print("Old data cleanup completed!")
        
    except Exception as e:
        print(f"Error during cleanup: {e}")
        conn.rollback()
    finally:
        conn.close()

def show_database_stats():
    """Show database statistics"""
    print("Database Statistics:")
    print("=" * 50)
    
    db_path = "monitoring.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get table counts
        tables = ['users', 'policies', 'agent_groups', 'agents', 'monitoring_data']
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table:20}: {count:>6} records")
        
        # Get monitoring data by date
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as count 
            FROM monitoring_data 
            GROUP BY DATE(timestamp) 
            ORDER BY date DESC 
            LIMIT 7
        """)
        
        print("\nMonitoring data by date (last 7 days):")
        print("-" * 30)
        for row in cursor.fetchall():
            print(f"{row[0]:12}: {row[1]:>6} records")
        
        # Get active agents
        cursor.execute("SELECT COUNT(*) FROM agents WHERE is_active = 1")
        active_agents = cursor.fetchone()[0]
        print(f"\nActive agents: {active_agents}")
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
    finally:
        conn.close()

def reset_database():
    """Reset the database (drop all tables and recreate)"""
    print("Resetting database...")
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    print("All tables dropped.")
    
    # Recreate tables
    init_database()
    
    # Seed with sample data
    seed_database()
    
    print("Database reset completed!")

def main():
    """Main function to handle command line arguments"""
    if len(sys.argv) < 2:
        print("Usage: python database_utils.py <command>")
        print("Commands:")
        print("  init     - Initialize database with tables")
        print("  seed     - Seed database with sample data")
        print("  cleanup  - Clean up old data")
        print("  stats    - Show database statistics")
        print("  reset    - Reset database (drop and recreate)")
        return
    
    command = sys.argv[1].lower()
    
    if command == "init":
        init_database()
    elif command == "seed":
        seed_database()
    elif command == "cleanup":
        cleanup_old_data()
    elif command == "stats":
        show_database_stats()
    elif command == "reset":
        reset_database()
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
