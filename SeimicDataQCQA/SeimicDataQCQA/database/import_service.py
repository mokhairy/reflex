"""
Data import service for loading seismic data files into the database.

Handles file upload, parsing, validation, and bulk insertion.
"""

from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import date
import pandas as pd
from sqlalchemy.orm import Session

from ..core.parsers import VpParser, VapsParser, NodeParser, SpsParser
from ..core.config import load_config
from .models import (
    VpFile, VpRecord, VapsFile, VapsRecord,
    NodeQuantumFile, NodeQuantumAttribute,
    SpsFile, SpsRecord, RcvrPoint
)


class ImportService:
    """Service for importing seismic data files"""
    
    def __init__(self, session: Session, config_path: Optional[str] = None):
        self.session = session
        self.config = load_config(config_path) if config_path else None
        
        # Initialize parsers
        self.vp_parser = VpParser()
        self.vaps_parser = VapsParser()
        self.node_parser = NodeParser()
        self.sps_parser = SpsParser()
    
    def import_vp_file(self,
                       file_path: str,
                       production_date: Optional[date] = None,
                       project_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Import VP file into database.
        
        Args:
            file_path: Path to VP file
            production_date: Production date (auto-detected if not provided)
            project_name: Project identifier
            
        Returns:
            Import result with statistics
        """
        try:
            # Parse file
            parsed = self.vp_parser.parse_file(file_path, production_date, project_name)
            file_info = parsed['file_info']
            records_df = parsed['records']
            
            # Validate if config available
            validation_report = None
            if self.config and 'vp_thresholds' in self.config:
                validation_report = self.vp_parser.validate_data(
                    records_df,
                    self.config['vp_thresholds']
                )
            
            # Create file record
            vp_file = VpFile(
                file_name=file_info['file_name'],
                file_path=file_info['file_path'],
                production_date=file_info['production_date'],
                import_date=file_info['import_date'],
                record_count=file_info['record_count'],
                project_name=file_info['project_name'],
            )
            self.session.add(vp_file)
            self.session.flush()  # Get file_id
            
            # Calculate QC status for each record
            if self.config and 'vp_thresholds' in self.config:
                records_df['qc_status'] = records_df.apply(
                    lambda row: self._calculate_vp_qc_status(row, self.config['vp_thresholds']),
                    axis=1
                )
            else:
                records_df['qc_status'] = 'UNKNOWN'
            
            # Create record objects
            vp_records = []
            for _, row in records_df.iterrows():
                record = VpRecord(
                    file_id=vp_file.file_id,
                    line_number=row.get('line_number'),
                    vp_number=row.get('vp_number'),
                    easting=row.get('easting'),
                    northing=row.get('northing'),
                    elevation=row.get('elevation'),
                    peak_force=row.get('peak_force'),
                    avg_phase=row.get('avg_phase'),
                    peak_phase=row.get('peak_phase'),
                    avg_dist=row.get('avg_dist'),
                    peak_dist=row.get('peak_dist'),
                    drive_hold=row.get('drive_hold'),
                    drive_time=row.get('drive_time'),
                    qc_status=row.get('qc_status'),
                    production_date=row.get('production_date'),
                )
                vp_records.append(record)
            
            # Bulk insert records
            self.session.bulk_save_objects(vp_records)
            self.session.commit()
            
            return {
                'success': True,
                'file_id': vp_file.file_id,
                'file_name': file_info['file_name'],
                'records_imported': len(vp_records),
                'validation': validation_report,
            }
            
        except Exception as e:
            self.session.rollback()
            return {
                'success': False,
                'error': str(e),
            }
    
    def import_vaps_file(self,
                         file_path: str,
                         production_date: Optional[date] = None,
                         project_name: Optional[str] = None) -> Dict[str, Any]:
        """Import VAPS file into database"""
        try:
            parsed = self.vaps_parser.parse_file(file_path, production_date, project_name)
            file_info = parsed['file_info']
            records_df = parsed['records']
            
            # Create file record
            vaps_file = VapsFile(
                file_name=file_info['file_name'],
                file_path=file_info['file_path'],
                production_date=file_info['production_date'],
                import_date=file_info['import_date'],
                record_count=file_info['record_count'],
                project_name=file_info['project_name'],
            )
            self.session.add(vaps_file)
            self.session.flush()
            
            # Create records
            vaps_records = []
            for _, row in records_df.iterrows():
                record = VapsRecord(
                    file_id=vaps_file.file_id,
                    line_number=row.get('line_number'),
                    vp_number=row.get('vp_number'),
                    tb_vp=row.get('tb_vp'),
                    easting=row.get('easting'),
                    northing=row.get('northing'),
                    production_date=row.get('production_date'),
                )
                vaps_records.append(record)
            
            self.session.bulk_save_objects(vaps_records)
            self.session.commit()
            
            return {
                'success': True,
                'file_id': vaps_file.file_id,
                'file_name': file_info['file_name'],
                'records_imported': len(vaps_records),
            }
            
        except Exception as e:
            self.session.rollback()
            return {
                'success': False,
                'error': str(e),
            }
    
    def import_node_file(self,
                         file_path: str,
                         production_date: Optional[date] = None,
                         project_name: Optional[str] = None) -> Dict[str, Any]:
        """Import Node Quantum file into database"""
        try:
            parsed = self.node_parser.parse_file(file_path, production_date, project_name)
            file_info = parsed['file_info']
            records_df = parsed['records']
            
            # Validate if config available
            validation_report = None
            if self.config and 'node_thresholds' in self.config:
                validation_report = self.node_parser.validate_data(
                    records_df,
                    self.config['node_thresholds']
                )
            
            # Create file record
            node_file = NodeQuantumFile(
                file_name=file_info['file_name'],
                file_path=file_info['file_path'],
                production_date=file_info['production_date'],
                import_date=file_info['import_date'],
                record_count=file_info['record_count'],
                project_name=file_info['project_name'],
            )
            self.session.add(node_file)
            self.session.flush()
            
            # Calculate QC status
            if self.config and 'node_thresholds' in self.config:
                records_df['qc_status'] = records_df.apply(
                    lambda row: self._calculate_node_qc_status(row, self.config['node_thresholds']),
                    axis=1
                )
            else:
                records_df['qc_status'] = 'UNKNOWN'
            
            # Create records
            node_attributes = []
            for _, row in records_df.iterrows():
                attr = NodeQuantumAttribute(
                    file_id=node_file.file_id,
                    line_number=row.get('line_number'),
                    node_id=row.get('node_id'),
                    easting=row.get('easting'),
                    northing=row.get('northing'),
                    elevation=row.get('elevation'),
                    tilt=row.get('tilt'),
                    resistance=row.get('resistance'),
                    leakage=row.get('leakage'),
                    thd=row.get('thd'),
                    frequency=row.get('frequency'),
                    noise_level=row.get('noise_level'),
                    qc_status=row.get('qc_status'),
                    production_date=row.get('production_date'),
                )
                node_attributes.append(attr)
            
            self.session.bulk_save_objects(node_attributes)
            self.session.commit()
            
            return {
                'success': True,
                'file_id': node_file.file_id,
                'file_name': file_info['file_name'],
                'records_imported': len(node_attributes),
                'validation': validation_report,
            }
            
        except Exception as e:
            self.session.rollback()
            return {
                'success': False,
                'error': str(e),
            }
    
    def import_sps_file(self,
                        file_path: str,
                        project_name: Optional[str] = None) -> Dict[str, Any]:
        """Import SPS file into database"""
        try:
            parsed = self.sps_parser.parse_file(file_path, project_name)
            file_info = parsed['file_info']
            records_df = parsed['records']
            
            # Validate coordinates
            validation_report = self.sps_parser.validate_coordinates(records_df)
            
            # Create file record
            sps_file = SpsFile(
                file_name=file_info['file_name'],
                file_path=file_info['file_path'],
                file_type=file_info['file_type'],
                import_date=file_info['import_date'],
                record_count=file_info['record_count'],
                project_name=file_info['project_name'],
            )
            self.session.add(sps_file)
            self.session.flush()
            
            # Create records
            sps_records = []
            for _, row in records_df.iterrows():
                record = SpsRecord(
                    file_id=sps_file.file_id,
                    line_number=row.get('line_number'),
                    record_type=row.get('record_type'),
                    point_number=row.get('point_number'),
                    easting=row.get('easting'),
                    northing=row.get('northing'),
                    elevation=row.get('elevation'),
                    raw_data=row.get('raw_data'),
                )
                sps_records.append(record)
            
            self.session.bulk_save_objects(sps_records)
            self.session.commit()
            
            return {
                'success': True,
                'file_id': sps_file.file_id,
                'file_name': file_info['file_name'],
                'records_imported': len(sps_records),
                'validation': validation_report,
            }
            
        except Exception as e:
            self.session.rollback()
            return {
                'success': False,
                'error': str(e),
            }
    
    def _calculate_vp_qc_status(self, row: pd.Series, thresholds: Dict) -> str:
        """Calculate QC status for VP record"""
        issues = []
        
        if pd.notna(row.get('peak_force')):
            if row['peak_force'] < thresholds.get('peak_force_min', 75.0):
                issues.append('LOW_FORCE')
        
        if pd.notna(row.get('avg_phase')):
            if row['avg_phase'] > thresholds.get('avg_phase_max', 6.0):
                issues.append('HIGH_PHASE')
        
        if issues:
            return 'FAIL'
        elif pd.notna(row.get('peak_force')) and pd.notna(row.get('avg_phase')):
            return 'PASS'
        else:
            return 'UNKNOWN'
    
    def _calculate_node_qc_status(self, row: pd.Series, thresholds: Dict) -> str:
        """Calculate QC status for Node record"""
        issues = []
        
        if pd.notna(row.get('tilt')):
            if row['tilt'] > thresholds.get('tilt_max', 10.0):
                issues.append('HIGH_TILT')
        
        if pd.notna(row.get('frequency')):
            freq_min, freq_max = thresholds.get('frequency_range', (9.5, 10.5))
            if row['frequency'] < freq_min or row['frequency'] > freq_max:
                issues.append('BAD_FREQUENCY')
        
        if pd.notna(row.get('resistance')):
            res_min, res_max = thresholds.get('resistance_range', (50, 500))
            if row['resistance'] < res_min or row['resistance'] > res_max:
                issues.append('BAD_RESISTANCE')
        
        if issues:
            return 'FAIL'
        elif pd.notna(row.get('frequency')) and pd.notna(row.get('resistance')):
            return 'PASS'
        else:
            return 'UNKNOWN'
