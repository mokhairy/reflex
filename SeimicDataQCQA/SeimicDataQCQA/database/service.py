"""
Database service layer for CRUD operations.

Author: Mohamed Khairy
Date: November 11, 2025
"""

from typing import Optional, List
from datetime import date, datetime
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from .models import (
    VpFile, VpRecord,
    VapsFile, VapsRecord,
    NodeQuantumFile, NodeQuantumAttribute,
    RcvrPoint,
    SpsFile, SpsRecord
)


class DatabaseService:
    """Service layer for database operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    # ==================== VP OPERATIONS ====================
    
    def get_vp_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get VP records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(VpRecord).filter(
            and_(
                VpRecord.time_break >= start_time,
                VpRecord.time_break <= end_time
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading VP data: {e}")
            return pd.DataFrame()
    
    def create_vp_record(self, data: dict) -> VpRecord:
        """Create new VP record"""
        record = VpRecord(**data)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record
    
    def update_vp_record(self, record_id: int, data: dict) -> Optional[VpRecord]:
        """Update existing VP record"""
        record = self.session.query(VpRecord).filter_by(id=record_id).first()
        if record:
            for key, value in data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            self.session.commit()
            self.session.refresh(record)
        return record
    
    def delete_vp_record(self, record_id: int) -> bool:
        """Delete VP record"""
        record = self.session.query(VpRecord).filter_by(id=record_id).first()
        if record:
            self.session.delete(record)
            self.session.commit()
            return True
        return False
    
    def get_all_vp_records(self, limit: int = 1000, offset: int = 0) -> pd.DataFrame:
        """Get all VP records with pagination"""
        query = self.session.query(VpRecord).limit(limit).offset(offset)
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading VP records: {e}")
            return pd.DataFrame()
    
    # ==================== NODE OPERATIONS ====================
    
    def get_node_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get Node records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(NodeQuantumAttribute).filter(
            and_(
                NodeQuantumAttribute.test_time >= start_time,
                NodeQuantumAttribute.test_time <= end_time
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading Node data: {e}")
            return pd.DataFrame()
    
    def create_node_record(self, data: dict) -> NodeQuantumAttribute:
        """Create new Node record"""
        record = NodeQuantumAttribute(**data)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record
    
    def update_node_record(self, record_id: int, data: dict) -> Optional[NodeQuantumAttribute]:
        """Update existing Node record"""
        record = self.session.query(NodeQuantumAttribute).filter_by(id=record_id).first()
        if record:
            for key, value in data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            self.session.commit()
            self.session.refresh(record)
        return record
    
    def delete_node_record(self, record_id: int) -> bool:
        """Delete Node record"""
        record = self.session.query(NodeQuantumAttribute).filter_by(id=record_id).first()
        if record:
            self.session.delete(record)
            self.session.commit()
            return True
        return False
    
    # ==================== VAPS OPERATIONS ====================
    
    def get_vaps_data_by_date(self, production_date: date) -> pd.DataFrame:
        """Get VAPS records for a specific date"""
        start_time = datetime.combine(production_date, datetime.min.time())
        end_time = datetime.combine(production_date, datetime.max.time())
        
        query = self.session.query(VapsRecord).filter(
            and_(
                VapsRecord.time_break >= start_time,
                VapsRecord.time_break <= end_time
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading VAPS data: {e}")
            return pd.DataFrame()
    
    # ==================== RECEIVER POINT OPERATIONS ====================
    
    def get_receiver_points(self, line: Optional[str] = None) -> pd.DataFrame:
        """Get receiver points, optionally filtered by line"""
        query = self.session.query(RcvrPoint)
        if line:
            query = query.filter(RcvrPoint.line == line)
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading receiver points: {e}")
            return pd.DataFrame()
    
    # ==================== UTILITY METHODS ====================
    
    def get_available_dates(self, data_type: str = "vp") -> List[date]:
        """Get list of dates with available data"""
        if data_type.lower() == "vp":
            query = self.session.query(
                func.date(VpRecord.time_break).label('date')
            ).distinct()
        elif data_type.lower() == "node":
            query = self.session.query(
                func.date(NodeQuantumAttribute.test_time).label('date')
            ).distinct()
        elif data_type.lower() == "vaps":
            query = self.session.query(
                func.date(VapsRecord.time_break).label('date')
            ).distinct()
        else:
            return []
        
        try:
            results = query.all()
            dates = [datetime.strptime(row[0], "%Y-%m-%d").date() for row in results if row[0]]
            return sorted(set(dates))
        except Exception as e:
            print(f"Error getting available dates: {e}")
            return []
    
    def get_table_count(self, table_name: str) -> int:
        """Get record count for a table"""
        model_map = {
            'vp_records': VpRecord,
            'vaps_records': VapsRecord,
            'node_quantum_attributes': NodeQuantumAttribute,
            'rcvr_points': RcvrPoint,
            'vp_files': VpFile,
            'vaps_files': VapsFile,
            'node_quantum_files': NodeQuantumFile,
            'sps_files': SpsFile,
            'sps_records': SpsRecord,
        }
        
        model = model_map.get(table_name)
        if model:
            try:
                return self.session.query(model).count()
            except Exception as e:
                print(f"Error counting {table_name}: {e}")
                return 0
        return 0
    
    def get_database_stats(self) -> dict:
        """Get summary statistics for the database"""
        stats = {
            'vp_records': self.get_table_count('vp_records'),
            'vaps_records': self.get_table_count('vaps_records'),
            'node_records': self.get_table_count('node_quantum_attributes'),
            'receiver_points': self.get_table_count('rcvr_points'),
            'sps_records': self.get_table_count('sps_records'),
        }
        return stats
    
    def bulk_insert_vp_records(self, records: List[dict]) -> int:
        """Bulk insert VP records for better performance"""
        try:
            self.session.bulk_insert_mappings(VpRecord, records)
            self.session.commit()
            return len(records)
        except Exception as e:
            self.session.rollback()
            print(f"Error in bulk insert: {e}")
            return 0
    
    def bulk_insert_node_records(self, records: List[dict]) -> int:
        """Bulk insert Node records for better performance"""
        try:
            self.session.bulk_insert_mappings(NodeQuantumAttribute, records)
            self.session.commit()
            return len(records)
        except Exception as e:
            self.session.rollback()
            print(f"Error in bulk insert: {e}")
            return 0
    
    # ==================== ENHANCED QUERY FUNCTIONS ====================
    
    def get_vp_data_by_date_range(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Get VP records for a date range"""
        query = self.session.query(VpRecord).filter(
            and_(
                VpRecord.production_date >= start_date,
                VpRecord.production_date <= end_date
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading VP data: {e}")
            return pd.DataFrame()
    
    def get_node_data_by_date_range(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Get Node records for a date range"""
        query = self.session.query(NodeQuantumAttribute).filter(
            and_(
                NodeQuantumAttribute.production_date >= start_date,
                NodeQuantumAttribute.production_date <= end_date
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading Node data: {e}")
            return pd.DataFrame()
    
    def get_vp_by_qc_status(self, production_date: date, qc_status: str) -> pd.DataFrame:
        """Get VP records filtered by QC status"""
        query = self.session.query(VpRecord).filter(
            and_(
                VpRecord.production_date == production_date,
                VpRecord.qc_status == qc_status
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading VP data: {e}")
            return pd.DataFrame()
    
    def get_node_by_qc_status(self, production_date: date, qc_status: str) -> pd.DataFrame:
        """Get Node records filtered by QC status"""
        query = self.session.query(NodeQuantumAttribute).filter(
            and_(
                NodeQuantumAttribute.production_date == production_date,
                NodeQuantumAttribute.qc_status == qc_status
            )
        )
        
        try:
            df = pd.read_sql(query.statement, self.session.bind)
            return df
        except Exception as e:
            print(f"Error loading Node data: {e}")
            return pd.DataFrame()
    
    def get_vp_statistics_by_date(self, production_date: date) -> dict:
        """Get VP statistics for a specific date"""
        query = self.session.query(
            func.count(VpRecord.record_id).label('total'),
            func.avg(VpRecord.peak_force).label('avg_force'),
            func.min(VpRecord.peak_force).label('min_force'),
            func.max(VpRecord.peak_force).label('max_force'),
            func.avg(VpRecord.avg_phase).label('avg_phase'),
            func.avg(VpRecord.peak_phase).label('avg_peak_phase'),
        ).filter(VpRecord.production_date == production_date)
        
        result = query.first()
        
        return {
            'total': result.total or 0,
            'avg_force': float(result.avg_force) if result.avg_force else 0.0,
            'min_force': float(result.min_force) if result.min_force else 0.0,
            'max_force': float(result.max_force) if result.max_force else 0.0,
            'avg_phase': float(result.avg_phase) if result.avg_phase else 0.0,
            'avg_peak_phase': float(result.avg_peak_phase) if result.avg_peak_phase else 0.0,
        }
    
    def get_node_statistics_by_date(self, production_date: date) -> dict:
        """Get Node statistics for a specific date"""
        query = self.session.query(
            func.count(NodeQuantumAttribute.attr_id).label('total'),
            func.avg(NodeQuantumAttribute.tilt).label('avg_tilt'),
            func.avg(NodeQuantumAttribute.resistance).label('avg_resistance'),
            func.avg(NodeQuantumAttribute.frequency).label('avg_frequency'),
            func.avg(NodeQuantumAttribute.noise_level).label('avg_noise'),
        ).filter(NodeQuantumAttribute.production_date == production_date)
        
        result = query.first()
        
        return {
            'total': result.total or 0,
            'avg_tilt': float(result.avg_tilt) if result.avg_tilt else 0.0,
            'avg_resistance': float(result.avg_resistance) if result.avg_resistance else 0.0,
            'avg_frequency': float(result.avg_frequency) if result.avg_frequency else 0.0,
            'avg_noise': float(result.avg_noise) if result.avg_noise else 0.0,
        }
    
    def get_qc_summary(self, production_date: date, data_type: str = 'vp') -> dict:
        """Get QC pass/fail summary for a date"""
        if data_type == 'vp':
            model = VpRecord
        elif data_type == 'node':
            model = NodeQuantumAttribute
        else:
            return {}
        
        query = self.session.query(
            model.qc_status,
            func.count(model.qc_status).label('count')
        ).filter(
            model.production_date == production_date
        ).group_by(model.qc_status)
        
        results = query.all()
        
        summary = {status: count for status, count in results}
        total = sum(summary.values())
        
        return {
            'pass': summary.get('PASS', 0),
            'fail': summary.get('FAIL', 0),
            'unknown': summary.get('UNKNOWN', 0),
            'total': total,
            'pass_rate': (summary.get('PASS', 0) / total * 100) if total > 0 else 0.0,
        }
    
    def get_available_files(self, file_type: str = 'vp') -> List[dict]:
        """Get list of imported files"""
        model_map = {
            'vp': VpFile,
            'vaps': VapsFile,
            'node': NodeQuantumFile,
            'sps': SpsFile,
        }
        
        model = model_map.get(file_type)
        if not model:
            return []
        
        query = self.session.query(model).order_by(model.import_date.desc())
        files = query.all()
        
        return [
            {
                'file_id': f.file_id,
                'file_name': f.file_name,
                'production_date': f.production_date if hasattr(f, 'production_date') else None,
                'import_date': f.import_date,
                'record_count': f.record_count,
                'project_name': f.project_name,
            }
            for f in files
        ]
    
    def delete_file_and_records(self, file_id: int, file_type: str = 'vp') -> bool:
        """Delete file and all associated records (cascading delete)"""
        model_map = {
            'vp': VpFile,
            'vaps': VapsFile,
            'node': NodeQuantumFile,
            'sps': SpsFile,
        }
        
        model = model_map.get(file_type)
        if not model:
            return False
        
        try:
            file_obj = self.session.query(model).filter_by(file_id=file_id).first()
            if file_obj:
                self.session.delete(file_obj)
                self.session.commit()
                return True
            return False
        except Exception as e:
            self.session.rollback()
            print(f"Error deleting file: {e}")
            return False
