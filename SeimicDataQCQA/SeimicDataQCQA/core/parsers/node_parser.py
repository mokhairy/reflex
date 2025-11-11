"""
Node Quantum CSV file parser.

Parses Node sensor data exported from Quantum systems.
Includes geophone attributes, tilt, resistance, leakage, etc.
"""

import pandas as pd
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Dict, List, Any
import re


class NodeParser:
    """Parser for Node Quantum CSV files"""
    
    # Field mappings for Node Quantum data
    FIELD_MAPPINGS = {
        'node_id': ['node_id', 'node', 'station', 'receiver'],
        'easting': ['easting', 'x', 'east', 'x_coord'],
        'northing': ['northing', 'y', 'north', 'y_coord'],
        'elevation': ['elevation', 'z', 'elev', 'height'],
        'tilt': ['tilt', 'tilt_angle', 'angle'],
        'resistance': ['resistance', 'res', 'ground_resistance'],
        'leakage': ['leakage', 'leak', 'ground_leakage'],
        'thd': ['thd', 'total_harmonic_distortion', 'distortion'],
        'frequency': ['frequency', 'freq', 'hz'],
        'noise_level': ['noise_level', 'noise', 'noise_db'],
    }
    
    def __init__(self):
        self.encoding = 'utf-8'
    
    def parse_file(self,
                   file_path: str,
                   production_date: Optional[date] = None,
                   project_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse Node Quantum file and return structured data.
        
        Args:
            file_path: Path to Node CSV file
            production_date: Production date
            project_name: Project identifier
            
        Returns:
            Dictionary with 'file_info' and 'records' (DataFrame)
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Node file not found: {file_path}")
        
        # Parse CSV file
        try:
            df = pd.read_csv(file_path, encoding=self.encoding)
        except UnicodeDecodeError:
            self.encoding = 'latin-1'
            df = pd.read_csv(file_path, encoding=self.encoding)
        
        # Normalize column names
        df.columns = df.columns.str.strip().str.lower()
        
        # Map columns
        df = self._map_columns(df)
        
        # Clean data
        df = self._clean_data(df)
        
        # Extract production date from filename if not provided
        if production_date is None:
            production_date = self._extract_date_from_filename(file_path_obj.name)
        
        # Add metadata
        df['production_date'] = production_date
        df['line_number'] = range(1, len(df) + 1)
        
        # File info
        file_info = {
            'file_name': file_path_obj.name,
            'file_path': str(file_path_obj.absolute()),
            'production_date': production_date,
            'import_date': datetime.now(),
            'record_count': len(df),
            'project_name': project_name,
        }
        
        return {
            'file_info': file_info,
            'records': df
        }
    
    def _map_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map column names to standard format"""
        column_map = {}
        
        for std_name, variants in self.FIELD_MAPPINGS.items():
            for col in df.columns:
                if col in variants:
                    column_map[col] = std_name
                    break
        
        if column_map:
            df = df.rename(columns=column_map)
        
        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate Node data"""
        numeric_cols = [
            'node_id', 'easting', 'northing', 'elevation',
            'tilt', 'resistance', 'leakage', 'thd',
            'frequency', 'noise_level'
        ]
        
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove rows with missing node_id
        if 'node_id' in df.columns:
            df = df.dropna(subset=['node_id'])
        
        return df
    
    def _extract_date_from_filename(self, filename: str) -> Optional[date]:
        """Extract production date from filename"""
        patterns = [
            r'(\d{4}-\d{2}-\d{2})',
            r'(\d{4}\d{2}\d{2})',
            r'(\d{2}-\d{2}-\d{4})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                date_str = match.group(1)
                for fmt in ['%Y-%m-%d', '%Y%m%d', '%d-%m-%Y']:
                    try:
                        return datetime.strptime(date_str, fmt).date()
                    except ValueError:
                        continue
        
        return None
    
    def validate_data(self, df: pd.DataFrame, thresholds: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Validate Node data against QC thresholds.
        
        Returns:
            Validation report
        """
        report = {
            'total_records': len(df),
            'valid_records': 0,
            'issues': [],
            'statistics': {}
        }
        
        if thresholds is None:
            thresholds = {
                'tilt_max': 10.0,
                'resistance_range': (50, 500),
                'frequency_range': (9.5, 10.5),
                'noise_level_max': -60.0,
            }
        
        issues = []
        
        if 'tilt' in df.columns:
            high_tilt = df[df['tilt'] > thresholds['tilt_max']]
            if len(high_tilt) > 0:
                issues.append(f"{len(high_tilt)} nodes with high tilt")
        
        if 'frequency' in df.columns:
            freq_min, freq_max = thresholds['frequency_range']
            bad_freq = df[(df['frequency'] < freq_min) | (df['frequency'] > freq_max)]
            if len(bad_freq) > 0:
                issues.append(f"{len(bad_freq)} nodes with out-of-range frequency")
        
        if 'resistance' in df.columns:
            res_min, res_max = thresholds['resistance_range']
            bad_res = df[(df['resistance'] < res_min) | (df['resistance'] > res_max)]
            if len(bad_res) > 0:
                issues.append(f"{len(bad_res)} nodes with out-of-range resistance")
        
        report['issues'] = issues
        report['valid_records'] = len(df) - len(df[df.isna().any(axis=1)])
        
        # Statistics
        for col in ['tilt', 'resistance', 'frequency', 'noise_level']:
            if col in df.columns:
                report['statistics'][col] = {
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean()),
                    'std': float(df[col].std()),
                }
        
        return report
