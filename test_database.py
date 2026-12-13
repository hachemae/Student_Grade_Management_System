"""Test database initialization after fix"""
import sys
from pathlib import Path

# Clean up any existing database
db_file = Path("data/student_grades.db")
if db_file.exists():
    db_file.unlink()
    print(f"✓ Removed existing database: {db_file}")

# Initialize database
from src.infrastructure.database.connection import initialize_database

try:
    print("\nInitializing database...")
    db_manager = initialize_database()
    print("✓ Database initialized successfully!")
    
    # Verify tables were created
    from sqlalchemy import inspect
    inspector = inspect(db_manager.engine)
    tables = inspector.get_table_names()
    
    print(f"\n✓ Created {len(tables)} tables:")
    for table in sorted(tables):
        print(f"  - {table}")
    
    # Verify indexes
    print("\n✓ Verifying partial indexes...")
    for table_name in ['academic_terms', 'grading_configurations']:
        indexes = inspector.get_indexes(table_name)
        for idx in indexes:
            print(f"  - {table_name}.{idx['name']}: unique={idx['unique']}")
    
    print("\n✅ DATABASE INITIALIZATION SUCCESSFUL!")
    sys.exit(0)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
