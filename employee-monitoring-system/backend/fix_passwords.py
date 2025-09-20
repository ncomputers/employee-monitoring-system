#!/usr/bin/env python3
"""
Fix password hashes in the database
"""

import sqlite3
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def fix_passwords():
    """Fix password hashes in the database"""
    print("Fixing password hashes in the database...")
    
    # Connect to database
    conn = sqlite3.connect('monitoring.db')
    cursor = conn.cursor()
    
    try:
        # Generate correct password hash for admin123
        correct_hash = pwd_context.hash("admin123")
        print(f"Generated hash: {correct_hash}")
        
        # Update all users with the correct hash
        cursor.execute("""
            UPDATE users 
            SET hashed_password = ? 
            WHERE username IN ('admin', 'manager', 'supervisor')
        """, (correct_hash,))
        
        # Commit changes
        conn.commit()
        
        # Verify the update
        cursor.execute("SELECT username, hashed_password FROM users")
        users = cursor.fetchall()
        
        print("\nUpdated users:")
        for username, hashed_password in users:
            print(f"  {username}: {hashed_password[:50]}...")
            
        print("\nPassword hashes fixed successfully!")
        
    except Exception as e:
        print(f"Error fixing passwords: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_passwords()
