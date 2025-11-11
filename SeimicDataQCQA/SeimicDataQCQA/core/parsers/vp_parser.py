"""
VP (Vibroseis Point) file parser.

Supports multiple VP file formats from different acquisition systems.
Parses VP attributes including position, force, phase, and QC metrics.
"""

import pandas as pd
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Dict, List, Any
import re


class VpParser:
    """Parser for VP (Vibroseis Point) data files"""
    
    # Common VP field mappings for different formats
    FIELD_MAPPINGS = {
        'vp_number': ['vp', 'vp_number', 'point', 'vp_id'],
        'easting': ['easting', 'x', 'east', 'x_coord'],
        'northing': ['northing', 'y', 'north', 'y_coord'],
        'elevation': ['elevation', 'z', 'elev', 'height'],
        'peak_force': ['peak_force', 'peakforce', 'force', 'max_force'],
        'avg_phase': ['avg_phase', 'avgphase', 'phase_avg', 'average_phase'],
        'peak_phase': ['peak_phase', 'peakphase', 'phase_peak', 'max_phase'],
        'avg_dist': ['avg_dist', 'avgdist', 'dist_avg', 'average_dist'],
        'peak_dist': ['peak_dist', 'peakdist', 'dist_peak', 'max_dist'],
        'drive_hold': ['drive_hold', 'drivehold', 'hold_time'],
        'drive_time': ['drive_time', 'drivetime', 'time'],
    }
    
    def __init__(self):
        self.detected_format = None
        self.encoding = 'utf-8'
        
    def detect_format(self, file_path: str) -> str:
        """
        Detect VP file format by examining headers and structure.
        
        Returns:
            Format identifier: 'sercel', 'inova', 'csv', 'custom', etc.
        """
        try:
            # Try reading first few lines
            with open(file_path, 'r', encoding=self.encoding) as f:
                lines = [f.readline().strip() for _ in range(5)]
            
            # Check for CSV format
            if ',' in lines[0] or '\t' in lines[0]:
                return 'csv'
            
            # Check for fixed-width format
            if all(len(line) > 80 for line in lines if line):
                return 'fixed_width'
            
            # Default to custom
            return 'custom'
            
        except UnicodeDecodeError:
            # Try different encoding
            self.encoding = 'latin-1'
            return self.detect_format(file_path)
        except Exception as e:
            raise ValueError(f"Unable to detect VP file format: {e}")
    
    def parse_csv_format(self, file_path: str, delimiter: str = ',') -> pd.DataFrame:
        """Parse CSV format VP files"""
        try:
            # Try reading with pandas
            df = pd.read_csv(file_path, delimiter=delimiter, encoding=self.encoding)
            
            # Normalize column names
            df.columns = df.columns.str.strip().str.lower()
            
            # Map columns to standard names
            df = self._map_columns(df)
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error parsing CSV VP file: {e}")
    
    def parse_fixed_width_format(self, file_path: str, column_specs: Optional[List[tuple]] = None) -> pd.DataFrame:
        """Parse fixed-width format VP files"""
        try:
            if column_specs is None:
                # Default column specifications (example for common format)
                column_specs = [
                    (0, 8),    # VP Number
                    (8, 18),   # Easting
                    (18, 28),  # Northing
                    (28, 36),  # Elevation
                    (36, 44),  # Peak Force
                    (44, 52),  # Avg Phase
                    (52, 60),  # Peak Phase
                    (60, 68),  # Avg Dist
                    (68, 76),  # Peak Dist
                    (76, 84),  # Drive Hold
                    (84, 92),  # Drive Time
                ]
            
            # Read fixed width file
            df = pd.read_fwf(
                file_path,
                colspecs=column_specs,
                encoding=self.encoding,
                header=None
            )
            
            # Assign standard column names
            column_names = [
                'vp_number', 'easting', 'northing', 'elevation',
                'peak_force', 'avg_phase', 'peak_phase',
                'avg_dist', 'peak_dist', 'drive_hold', 'drive_time'
            ]
            df.columns = column_names[:len(df.columns)]
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error parsing fixed-width VP file: {e}")
    
    def parse_file(self, 
                   file_path: str,
                   production_date: Optional[date] = None,
                   project_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse VP file and return structured data.
        
        Args:
            file_path: Path to VP file
            production_date: Production date (extracted from filename if not provided)
            project_name: Project identifier
            
        Returns:
            Dictionary with 'file_info' and 'records' (DataFrame)
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            raise FileNotFoundError(f"VP file not found: {file_path}")
        
        # Detect format
        self.detected_format = self.detect_format(file_path)
        
        # Parse based on format
        if self.detected_format == 'csv':
            # Try comma, then tab
            try:
                df = self.parse_csv_format(file_path, delimiter=',')
            except:
                df = self.parse_csv_format(file_path, delimiter='\t')
        elif self.detected_format == 'fixed_width':
            df = self.parse_fixed_width_format(file_path)
        else:
            # Try CSV first, then fixed-width
            try:
                df = self.parse_csv_format(file_path)
            except:
                df = self.parse_fixed_width_format(file_path)
        
        # Extract production date from filename if not provided
        if production_date is None:
            production_date = self._extract_date_from_filename(file_path_obj.name)
        
        # Clean and validate data
        df = self._clean_data(df)
        
        # Add metadata columns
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
            'detected_format': self.detected_format,
        }
        
        return {
            'file_info': file_info,
            'records': df
        }
    
    def _map_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map various column names to standard names"""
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
        """Clean and validate VP data"""
        # Convert numeric columns
        numeric_cols = [
            'vp_number', 'easting', 'northing', 'elevation',
            'peak_force', 'avg_phase', 'peak_phase',
            'avg_dist', 'peak_dist', 'drive_hold', 'drive_time'
        ]
        
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove rows with missing critical data
        if 'vp_number' in df.columns:
            df = df.dropna(subset=['vp_number'])
        
        return df
    
    def _extract_date_from_filename(self, filename: str) -> Optional[date]:
        """Extract production date from filename patterns"""
        # Common patterns: VP_2024-11-11.csv, VP_20241111.txt, etc.
        patterns = [
            r'(\d{4}-\d{2}-\d{2})',  # 2024-11-11
            r'(\d{4}\d{2}\d{2})',     # 20241111
            r'(\d{2}-\d{2}-\d{4})',   # 11-11-2024
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                date_str = match.group(1)
                try:
                    # Try different formats
                    for fmt in ['%Y-%m-%d', '%Y%m%d', '%d-%m-%Y']:
                        try:
                            return datetime.strptime(date_str, fmt).date()
                        except ValueError:
                            continue
                except:
                    pass
        
        return None
    
    def validate_data(self, df: pd.DataFrame, thresholds: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Validate VP data against QC thresholds.
        
        Returns:
            Validation report with statistics and issues
        """
        report = {
            'total_records': len(df),
            'valid_records': 0,
            'issues': [],
            'statistics': {}
        }
        
        if thresholds is None:
            thresholds = {
                'peak_force_min': 75.0,
                'avg_phase_max': 6.0,
                'elevation_range': (-1000, 5000),
            }
        
        # Check for required columns
        required = ['vp_number', 'easting', 'northing']
        missing = [col for col in required if col not in df.columns]
        if missing:
            report['issues'].append(f"Missing required columns: {missing}")
            return report
        
        # Validate thresholds
        issues = []
        
        if 'peak_force' in df.columns:
            low_force = df[df['peak_force'] < thresholds['peak_force_min']]
            if len(low_force) > 0:
                issues.append(f"{len(low_force)} records with low peak force")
        
        if 'avg_phase' in df.columns:
            high_phase = df[df['avg_phase'] > thresholds['avg_phase_max']]
            if len(high_phase) > 0:
                issues.append(f"{len(high_phase)} records with high average phase")
        
        report['issues'] = issues
        report['valid_records'] = len(df) - len(issues)
        
        # Calculate statistics
        for col in ['peak_force', 'avg_phase', 'elevation']:
            if col in df.columns:
                report['statistics'][col] = {
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean()),
                    'std': float(df[col].std()),
                }
        
        return report
