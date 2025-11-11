"""
Database initialization script.
Creates all tables with spatial support.

Usage:
    python -m SeimicDataQCQA.database.init_db
    python -m SeimicDataQCQA.database.init_db --verify
    python -m SeimicDataQCQA.database.init_db --drop

Author: Mohamed Khairy
Date: November 11, 2025
"""

import sys
from pathlib import Path
from sqlalchemy import create_engine, event, text, inspect
from .models import Base


def init_spatialite(dbapi_conn, connection_record):
    """Load SpatiaLite extension"""
    dbapi_conn.enable_load_extension(True)
    # Try common spatialite library names
    for lib in ['mod_spatialite', 'libspatialite']:
        try:
            dbapi_conn.load_extension(lib)
            print(f"✓ Loaded {lib}")
            break
        except Exception as e:
            continue
    dbapi_conn.enable_load_extension(False)


def init_database(db_path: str = "data/seismic_qc.db"):
    """Initialize database with all tables"""
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"Initializing database: {db_path}")
    print(f"{'='*60}\n")
    
    # Create engine with spatialite
    engine = create_engine(f'sqlite:///{db_path}')
    
    # Load spatialite extension
    event.listen(engine, "connect", init_spatialite)
    
    # Initialize spatial metadata (required for GeoAlchemy2)
    with engine.connect() as conn:
        try:
            conn.execute(text("SELECT InitSpatialMetaData(1);"))
            conn.commit()
            print("✓ Spatial metadata initialized")
        except Exception as e:
            print(f"Note: Spatial metadata already exists or not needed: {e}")
    
    # Create all tables
    Base.metadata.create_all(engine)
    print("✓ All tables created\n")
    
    return engine


def drop_all_tables(db_path: str = "data/seismic_qc.db", confirm: bool = True):
    """Drop all tables (DESTRUCTIVE)"""
    if confirm:
        response = input("⚠️  This will DELETE ALL DATA. Type 'YES' to confirm: ")
        if response != "YES":
            print("Cancelled.")
            return
    
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.drop_all(engine)
    print("✓ All tables dropped")


def verify_tables(db_path: str = "data/seismic_qc.db"):
    """Verify all tables exist"""
    engine = create_engine(f'sqlite:///{db_path}')
    inspector = inspect(engine)
    
    tables = inspector.get_table_names()
    expected = [
        'vp_files', 'vp_records',
        'vaps_files', 'vaps_records',
        'rcvr_points',
        'node_quantum_files', 'node_quantum_attributes',
        'sps_files', 'sps_records'
    ]
    
    print("\n" + "="*60)
    print("Table Verification")
    print("="*60)
    for table in expected:
        exists = "✓" if table in tables else "✗"
        status = "EXISTS" if table in tables else "MISSING"
        print(f"{exists} {table:30s} {status}")
    
    print("\n" + "="*60)
    print("Spatial Columns")
    print("="*60)
    with engine.connect() as conn:
        try:
            result = conn.execute(text("SELECT * FROM geometry_columns;"))
            rows = result.fetchall()
            if rows:
                for row in rows:
                    print(f"✓ Table: {row[0]}, Column: {row[1]}, SRID: {row[3]}")
            else:
                print("  No spatial columns found (this is OK if not using spatial data yet)")
        except Exception as e:
            print(f"  Note: {e}")
    
    print("="*60 + "\n")


def show_table_info(db_path: str = "data/seismic_qc.db"):
    """Display schema information for all tables"""
    engine = create_engine(f'sqlite:///{db_path}')
    inspector = inspect(engine)
    
    print("\n" + "="*60)
    print("Database Schema Information")
    print("="*60 + "\n")
    
    for table_name in inspector.get_table_names():
        print(f"Table: {table_name}")
        print("-" * 60)
        columns = inspector.get_columns(table_name)
        for col in columns:
            nullable = "NULL" if col['nullable'] else "NOT NULL"
            print(f"  {col['name']:20s} {str(col['type']):20s} {nullable}")
        print()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database initialization")
    parser.add_argument("--drop", action="store_true", help="Drop all tables")
    parser.add_argument("--verify", action="store_true", help="Verify tables")
    parser.add_argument("--info", action="store_true", help="Show table information")
    parser.add_argument("--db", default="data/seismic_qc.db", help="Database path")
    
    args = parser.parse_args()
    
    if args.drop:
        drop_all_tables(args.db)
    elif args.verify:
        verify_tables(args.db)
    elif args.info:
        show_table_info(args.db)
    else:
        init_database(args.db)
        verify_tables(args.db)
