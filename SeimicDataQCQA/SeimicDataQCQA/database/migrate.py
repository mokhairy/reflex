"""
Database migration script to transfer data from SeismicQcTools_Pro to SeismicDataQCQA.

This script migrates all data from the old PyQt6 desktop application database
to the new Reflex web application database.

Usage:
    python -m SeimicDataQCQA.database.migrate --source /path/to/old.db --target data/seismic_qc.db
    
    Or with default paths:
    python -m SeimicDataQCQA.database.migrate --source /path/to/old.db
"""

import argparse
import sqlite3
from pathlib import Path
from typing import Optional
from datetime import datetime
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from .models import (
    VpFile, VpRecord, VapsFile, VapsRecord, RcvrPoint,
    NodeQuantumFile, NodeQuantumAttribute, SpsFile, SpsRecord
)
from .session import get_engine, get_session


class DatabaseMigrator:
    """Handles migration from old database to new database"""
    
    def __init__(self, source_path: str, target_path: str):
        self.source_path = source_path
        self.target_path = target_path
        self.stats = {
            'vp_files': 0,
            'vp_records': 0,
            'vaps_files': 0,
            'vaps_records': 0,
            'rcvr_points': 0,
            'node_quantum_files': 0,
            'node_quantum_attributes': 0,
            'sps_files': 0,
            'sps_records': 0,
        }
    
    def validate_source(self) -> bool:
        """Check if source database exists and has correct schema"""
        if not Path(self.source_path).exists():
            print(f"❌ Source database not found: {self.source_path}")
            return False
        
        try:
            conn = sqlite3.connect(self.source_path)
            cursor = conn.cursor()
            
            # Check for required tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}
            
            required_tables = {
                'vp_files', 'vp_records', 'vaps_files', 'vaps_records',
                'rcvr_points', 'node_quantum_files', 'node_quantum_attributes',
                'sps_files', 'sps_records'
            }
            
            missing = required_tables - tables
            if missing:
                print(f"❌ Source database missing tables: {missing}")
                return False
            
            conn.close()
            print(f"✓ Source database validated: {self.source_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error validating source: {e}")
            return False
    
    def migrate_vp_files(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate VP files"""
        print("\nMigrating VP files...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM vp_files")
        
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            vp_file = VpFile(
                file_id=data['file_id'],
                file_name=data['file_name'],
                file_path=data.get('file_path'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
                import_date=datetime.fromisoformat(data['import_date']) if data.get('import_date') else datetime.now(),
                record_count=data.get('record_count', 0),
                project_name=data.get('project_name'),
            )
            target_session.add(vp_file)
            self.stats['vp_files'] += 1
        
        target_session.commit()
        print(f"✓ Migrated {self.stats['vp_files']} VP files")
    
    def migrate_vp_records(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate VP records"""
        print("Migrating VP records...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM vp_records")
        
        columns = [desc[0] for desc in cursor.description]
        batch = []
        batch_size = 1000
        
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            vp_record = VpRecord(
                record_id=data['record_id'],
                file_id=data['file_id'],
                line_number=data.get('line_number'),
                vp_number=data.get('vp_number'),
                easting=data.get('easting'),
                northing=data.get('northing'),
                elevation=data.get('elevation'),
                peak_force=data.get('peak_force'),
                avg_phase=data.get('avg_phase'),
                peak_phase=data.get('peak_phase'),
                avg_dist=data.get('avg_dist'),
                peak_dist=data.get('peak_dist'),
                drive_hold=data.get('drive_hold'),
                drive_time=data.get('drive_time'),
                qc_status=data.get('qc_status'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
            )
            batch.append(vp_record)
            self.stats['vp_records'] += 1
            
            if len(batch) >= batch_size:
                target_session.bulk_save_objects(batch)
                target_session.commit()
                print(f"  Processed {self.stats['vp_records']} records...", end='\r')
                batch = []
        
        if batch:
            target_session.bulk_save_objects(batch)
            target_session.commit()
        
        print(f"\n✓ Migrated {self.stats['vp_records']} VP records")
    
    def migrate_vaps_files(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate VAPS files"""
        print("Migrating VAPS files...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM vaps_files")
        
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            vaps_file = VapsFile(
                file_id=data['file_id'],
                file_name=data['file_name'],
                file_path=data.get('file_path'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
                import_date=datetime.fromisoformat(data['import_date']) if data.get('import_date') else datetime.now(),
                record_count=data.get('record_count', 0),
                project_name=data.get('project_name'),
            )
            target_session.add(vaps_file)
            self.stats['vaps_files'] += 1
        
        target_session.commit()
        print(f"✓ Migrated {self.stats['vaps_files']} VAPS files")
    
    def migrate_vaps_records(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate VAPS records"""
        print("Migrating VAPS records...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM vaps_records")
        
        columns = [desc[0] for desc in cursor.description]
        batch = []
        batch_size = 1000
        
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            vaps_record = VapsRecord(
                record_id=data['record_id'],
                file_id=data['file_id'],
                line_number=data.get('line_number'),
                vp_number=data.get('vp_number'),
                tb_vp=data.get('tb_vp'),
                easting=data.get('easting'),
                northing=data.get('northing'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
            )
            batch.append(vaps_record)
            self.stats['vaps_records'] += 1
            
            if len(batch) >= batch_size:
                target_session.bulk_save_objects(batch)
                target_session.commit()
                print(f"  Processed {self.stats['vaps_records']} records...", end='\r')
                batch = []
        
        if batch:
            target_session.bulk_save_objects(batch)
            target_session.commit()
        
        print(f"\n✓ Migrated {self.stats['vaps_records']} VAPS records")
    
    def migrate_rcvr_points(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate receiver points with spatial data"""
        print("Migrating receiver points...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM rcvr_points")
        
        columns = [desc[0] for desc in cursor.description]
        batch = []
        batch_size = 1000
        
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            # Create WKT POINT from easting/northing
            from geoalchemy2.shape import from_shape
            from shapely.geometry import Point
            
            point = None
            if data.get('easting') and data.get('northing'):
                point = f"POINT({data['easting']} {data['northing']})"
            
            rcvr_point = RcvrPoint(
                point_id=data['point_id'],
                line_number=data.get('line_number'),
                station_number=data.get('station_number'),
                easting=data.get('easting'),
                northing=data.get('northing'),
                elevation=data.get('elevation'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
                geometry=point,
            )
            batch.append(rcvr_point)
            self.stats['rcvr_points'] += 1
            
            if len(batch) >= batch_size:
                target_session.bulk_save_objects(batch)
                target_session.commit()
                print(f"  Processed {self.stats['rcvr_points']} points...", end='\r')
                batch = []
        
        if batch:
            target_session.bulk_save_objects(batch)
            target_session.commit()
        
        print(f"\n✓ Migrated {self.stats['rcvr_points']} receiver points")
    
    def migrate_node_quantum_files(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate Node Quantum files"""
        print("Migrating Node Quantum files...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM node_quantum_files")
        
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            nq_file = NodeQuantumFile(
                file_id=data['file_id'],
                file_name=data['file_name'],
                file_path=data.get('file_path'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
                import_date=datetime.fromisoformat(data['import_date']) if data.get('import_date') else datetime.now(),
                record_count=data.get('record_count', 0),
                project_name=data.get('project_name'),
            )
            target_session.add(nq_file)
            self.stats['node_quantum_files'] += 1
        
        target_session.commit()
        print(f"✓ Migrated {self.stats['node_quantum_files']} Node Quantum files")
    
    def migrate_node_quantum_attributes(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate Node Quantum attributes"""
        print("Migrating Node Quantum attributes...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM node_quantum_attributes")
        
        columns = [desc[0] for desc in cursor.description]
        batch = []
        batch_size = 1000
        
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            nq_attr = NodeQuantumAttribute(
                attr_id=data['attr_id'],
                file_id=data['file_id'],
                line_number=data.get('line_number'),
                node_id=data.get('node_id'),
                easting=data.get('easting'),
                northing=data.get('northing'),
                elevation=data.get('elevation'),
                tilt=data.get('tilt'),
                resistance=data.get('resistance'),
                leakage=data.get('leakage'),
                thd=data.get('thd'),
                frequency=data.get('frequency'),
                noise_level=data.get('noise_level'),
                qc_status=data.get('qc_status'),
                production_date=datetime.strptime(data['production_date'], '%Y-%m-%d').date() if data.get('production_date') else None,
            )
            batch.append(nq_attr)
            self.stats['node_quantum_attributes'] += 1
            
            if len(batch) >= batch_size:
                target_session.bulk_save_objects(batch)
                target_session.commit()
                print(f"  Processed {self.stats['node_quantum_attributes']} attributes...", end='\r')
                batch = []
        
        if batch:
            target_session.bulk_save_objects(batch)
            target_session.commit()
        
        print(f"\n✓ Migrated {self.stats['node_quantum_attributes']} Node Quantum attributes")
    
    def migrate_sps_files(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate SPS files"""
        print("Migrating SPS files...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM sps_files")
        
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            sps_file = SpsFile(
                file_id=data['file_id'],
                file_name=data['file_name'],
                file_path=data.get('file_path'),
                file_type=data.get('file_type'),
                import_date=datetime.fromisoformat(data['import_date']) if data.get('import_date') else datetime.now(),
                record_count=data.get('record_count', 0),
                project_name=data.get('project_name'),
            )
            target_session.add(sps_file)
            self.stats['sps_files'] += 1
        
        target_session.commit()
        print(f"✓ Migrated {self.stats['sps_files']} SPS files")
    
    def migrate_sps_records(self, source_conn: sqlite3.Connection, target_session: Session):
        """Migrate SPS records"""
        print("Migrating SPS records...")
        cursor = source_conn.cursor()
        cursor.execute("SELECT * FROM sps_records")
        
        columns = [desc[0] for desc in cursor.description]
        batch = []
        batch_size = 1000
        
        for row in cursor.fetchall():
            data = dict(zip(columns, row))
            
            sps_record = SpsRecord(
                record_id=data['record_id'],
                file_id=data['file_id'],
                line_number=data.get('line_number'),
                record_type=data.get('record_type'),
                point_number=data.get('point_number'),
                easting=data.get('easting'),
                northing=data.get('northing'),
                elevation=data.get('elevation'),
                raw_data=data.get('raw_data'),
            )
            batch.append(sps_record)
            self.stats['sps_records'] += 1
            
            if len(batch) >= batch_size:
                target_session.bulk_save_objects(batch)
                target_session.commit()
                print(f"  Processed {self.stats['sps_records']} records...", end='\r')
                batch = []
        
        if batch:
            target_session.bulk_save_objects(batch)
            target_session.commit()
        
        print(f"\n✓ Migrated {self.stats['sps_records']} SPS records")
    
    def migrate_all(self):
        """Execute full migration"""
        print("=" * 60)
        print("Database Migration: SeismicQcTools_Pro → SeismicDataQCQA")
        print("=" * 60)
        
        if not self.validate_source():
            return False
        
        # Check target database
        if not Path(self.target_path).exists():
            print(f"❌ Target database not found: {self.target_path}")
            print("Please run: python -m SeimicDataQCQA.database.init_db")
            return False
        
        print(f"✓ Target database found: {self.target_path}")
        
        # Connect to both databases
        source_conn = sqlite3.connect(self.source_path)
        target_session = get_session(self.target_path)
        
        try:
            # Migrate in order (files before records due to foreign keys)
            self.migrate_vp_files(source_conn, target_session)
            self.migrate_vp_records(source_conn, target_session)
            
            self.migrate_vaps_files(source_conn, target_session)
            self.migrate_vaps_records(source_conn, target_session)
            
            self.migrate_rcvr_points(source_conn, target_session)
            
            self.migrate_node_quantum_files(source_conn, target_session)
            self.migrate_node_quantum_attributes(source_conn, target_session)
            
            self.migrate_sps_files(source_conn, target_session)
            self.migrate_sps_records(source_conn, target_session)
            
            print("\n" + "=" * 60)
            print("Migration Summary")
            print("=" * 60)
            for table, count in self.stats.items():
                print(f"{table:30s}: {count:8d} records")
            print("=" * 60)
            print("✓ Migration completed successfully!")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            import traceback
            traceback.print_exc()
            target_session.rollback()
            return False
            
        finally:
            source_conn.close()
            target_session.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Migrate data from SeismicQcTools_Pro to SeismicDataQCQA'
    )
    parser.add_argument(
        '--source',
        required=True,
        help='Path to source database (SeismicQcTools_Pro .db file)'
    )
    parser.add_argument(
        '--target',
        default='data/seismic_qc.db',
        help='Path to target database (default: data/seismic_qc.db)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Validate source database without migrating'
    )
    
    args = parser.parse_args()
    
    migrator = DatabaseMigrator(args.source, args.target)
    
    if args.dry_run:
        if migrator.validate_source():
            print("✓ Dry run successful - source database is valid")
            sys.exit(0)
        else:
            print("❌ Dry run failed - source database has issues")
            sys.exit(1)
    else:
        success = migrator.migrate_all()
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
