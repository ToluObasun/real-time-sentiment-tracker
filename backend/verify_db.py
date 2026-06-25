# backend/verify_db.py
# A diagnostic script to verify database connection and table creation.

import sys
import os

# Add the current directory to the Python path so it can import the 'app' module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import inspect
from app.core.database import engine, Base
# Import all models to register them on Base.metadata
from app.models import *

def main():
    print("=== Database Connection & Schema Verification ===")
    print("Attempting to connect to PostgreSQL on localhost:5433...")
    
    try:
        # Step 1: Create all tables defined by SQLAlchemy models
        print("Running table creation (Base.metadata.create_all)...")
        Base.metadata.create_all(bind=engine)
        print("Table creation command finished successfully.")
        
        # Step 2: Query database metadata to see what tables exist
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print("\nTables found in database:")
        for table in sorted(tables):
            print(f"  - {table}")
            
        # Step 3: Assert if all 7 expected tables are present
        expected_tables = {
            "agents", "conversations", "messages", 
            "sentiment_records", "aspect_analyses", 
            "social_mentions", "alerts"
        }
        
        found_tables = set(tables)
        missing_tables = expected_tables - found_tables
        
        if not missing_tables:
            print("\n[SUCCESS] Verification passed! All 7 database tables are successfully created.")
        else:
            print(f"\n[FAILURE] Verification failed! Missing tables: {missing_tables}")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n[ERROR] Database connection failed!")
        print(f"Error details: {e}")
        print("\nSuggestions:")
        print("  1. Make sure Docker Desktop is open and running.")
        print("  2. Verify that 'docker compose up -d' completed successfully.")
        print("  3. Run 'docker ps' to verify if 'sentiment_postgres' container is active.")
        sys.exit(1)

if __name__ == "__main__":
    main()
