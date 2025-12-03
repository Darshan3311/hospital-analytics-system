#!/usr/bin/env python3
"""
Database Setup Script for NeuralBits Hospital Analytics System
This script creates the database schema in MySQL
"""
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv('MYSQL_HOST', '127.0.0.1')
DB_PORT = int(os.getenv('MYSQL_PORT', 3306))
DB_USER = os.getenv('MYSQL_USER', 'root')
DB_PASSWORD = os.getenv('MYSQL_PASSWORD', 'system')
DB_NAME = os.getenv('MYSQL_DB', 'hospital_analytics')

def setup_database():
    """Create database and tables"""
    print("=" * 60)
    print("NeuralBits Hospital Analytics - Database Setup")
    print("=" * 60)
    
    # Connect without database first
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Create database
        print(f"\n✓ Connected to MySQL at {DB_HOST}:{DB_PORT}")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✓ Database '{DB_NAME}' ready")
        
        cursor.close()
        conn.close()
        
        # Now connect to the database and create tables
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Read and execute schema
        schema_file = os.path.join(os.path.dirname(__file__), 'sql', 'schema_mysql.sql')
        print(f"\n✓ Reading schema from: {schema_file}")
        
        with open(schema_file, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # Execute each statement
        statements = [s.strip() for s in schema_sql.split(';') if s.strip() and not s.strip().startswith('--')]
        
        for stmt in statements:
            if stmt.upper().startswith('USE '):
                continue  # Skip USE statements
            if stmt.upper().startswith('CREATE DATABASE'):
                continue  # Already created
            if stmt.upper().startswith('SET '):
                cursor.execute(stmt)
            elif stmt.upper().startswith(('CREATE TABLE', 'DROP TABLE', 'CREATE INDEX')):
                try:
                    cursor.execute(stmt)
                except mysql.connector.Error as e:
                    if 'already exists' not in str(e):
                        print(f"Warning: {e}")
        
        conn.commit()
        print("✓ Tables created successfully")
        
        # Show tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("\n✓ Available tables:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"  - {table[0]}: {count} rows")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("✓ Database setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Generate data: python dataset-generator/generator.py")
        print("2. Start API: cd backend && uvicorn app.main:app --reload")
        print("=" * 60)
        
    except mysql.connector.Error as e:
        print(f"\n✗ MySQL Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL is running")
        print("2. Check credentials in .env file")
        print("3. Ensure user has CREATE DATABASE privileges")
        return False
    
    return True

if __name__ == '__main__':
    setup_database()
