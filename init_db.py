"""
Database initialization script.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Load environment variables
load_dotenv()

def init_database():
    """Initialize the database with schema."""
    database_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/legislation_db')
    
    # Parse database URL
    # Format: postgresql://user:password@host:port/dbname
    parts = database_url.replace('postgresql://', '').split('@')
    user_pass = parts[0].split(':')
    host_port_db = parts[1].split('/')
    host_port = host_port_db[0].split(':')
    
    user = user_pass[0]
    password = user_pass[1] if len(user_pass) > 1 else ''
    host = host_port[0]
    port = host_port[1] if len(host_port) > 1 else '5432'
    dbname = host_port_db[1] if len(host_port_db) > 1 else 'legislation_db'
    
    print(f"🔧 Connecting to PostgreSQL at {host}:{port}...")
    
    try:
        # Connect to PostgreSQL server (not to specific database)
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{dbname}'")
        exists = cursor.fetchone()
        
        if not exists:
            print(f"📦 Creating database '{dbname}'...")
            cursor.execute(f'CREATE DATABASE {dbname}')
            print(f"✅ Database '{dbname}' created successfully!")
        else:
            print(f"✅ Database '{dbname}' already exists.")
        
        cursor.close()
        conn.close()
        
        # Connect to the specific database
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname
        )
        cursor = conn.cursor()
        
        # Read and execute schema.sql
        schema_file = Path(__file__).parent / 'schema.sql'
        if not schema_file.exists():
            print(f"❌ Error: schema.sql not found at {schema_file}")
            sys.exit(1)
        
        print(f"📜 Executing schema from {schema_file}...")
        with open(schema_file, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        cursor.execute(schema_sql)
        conn.commit()
        
        print("✅ Database schema created successfully!")
        
        # Verify tables were created
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        
        print(f"\n📊 Created tables:")
        for table in tables:
            print(f"  - {table[0]}")
        
        cursor.close()
        conn.close()
        
        print("\n🎉 Database initialization complete!")
        print(f"🔗 Connection string: {database_url}")
        
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    print("🏛️  Legislation & Policy Ingestion Pipeline")
    print("=" * 50)
    print("Initializing database...\n")
    init_database()