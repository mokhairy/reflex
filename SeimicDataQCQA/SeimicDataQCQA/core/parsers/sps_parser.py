"""
SPS (Seismic Positioning System) file parser.

Parses SPS format files containing survey geometry data.
Supports R (Receiver), S (Source), and X (Relationship) records.
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any, Tuple


class SpsParser:
    """Parser for SPS (Seismic Positioning System) format files"""
    
    def __init__(self):
        self.encoding = 'ascii'
    
    def parse_file(self,
                   file_path: str,
                   project_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse SPS file and return structured data.
        
        SPS files contain survey geometry in fixed-width format:
        - H records: Header information
        - R records: Receiver point locations
        - S records: Source point locations  
        - X records: Source-receiver relationships
        
        Args:
            file_path: Path to SPS file
            project_name: Project identifier
            
        Returns:
            Dictionary with 'file_info' and 'records' (DataFrame)
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            raise FileNotFoundError(f"SPS file not found: {file_path}")
        
        # Detect SPS file type from filename or first record
        file_type = self._detect_file_type(file_path)
        
        # Parse based on type
        if file_type == 'R':
            records = self._parse_r_records(file_path)
        elif file_type == 'S':
            records = self._parse_s_records(file_path)
        elif file_type == 'X':
            records = self._parse_x_records(file_path)
        else:
            # Try to parse all record types
            records = self._parse_mixed_file(file_path)
        
        # File info
        file_info = {
            'file_name': file_path_obj.name,
            'file_path': str(file_path_obj.absolute()),
            'file_type': file_type,
            'import_date': datetime.now(),
            'record_count': len(records),
            'project_name': project_name,
        }
        
        return {
            'file_info': file_info,
            'records': records
        }
    
    def _detect_file_type(self, file_path: str) -> str:
        """Detect SPS file type from filename or content"""
        filename = Path(file_path).name.upper()
        
        # Check filename
        if '.R' in filename or '_R.' in filename:
            return 'R'
        elif '.S' in filename or '_S.' in filename:
            return 'S'
        elif '.X' in filename or '_X.' in filename:
            return 'X'
        
        # Check first non-header record
        try:
            with open(file_path, 'r', encoding=self.encoding) as f:
                for line in f:
                    line = line.strip()
                    if line and line[0] in ['R', 'S', 'X']:
                        return line[0]
        except:
            pass
        
        return 'UNKNOWN'
    
    def _parse_r_records(self, file_path: str) -> pd.DataFrame:
        """
        Parse R (Receiver) records.
        
        Format (SEG Rev 2.1):
        Columns 1-1:   Record type ('R')
        Columns 2-17:  Line name
        Columns 18-25: Point number
        Columns 26-26: Point index
        Columns 27-36: Easting (X)
        Columns 37-46: Northing (Y)
        Columns 47-52: Elevation (Z)
        Columns 53-56: Day of year
        """
        records = []
        
        with open(file_path, 'r', encoding=self.encoding) as f:
            for line_num, line in enumerate(f, 1):
                if not line.strip() or line[0] == 'H':
                    continue
                
                if line[0] != 'R':
                    continue
                
                try:
                    record = {
                        'record_type': 'R',
                        'line_number': line_num,
                        'line_name': line[1:17].strip(),
                        'point_number': int(line[17:25].strip()) if line[17:25].strip() else None,
                        'easting': float(line[26:36].strip()) if line[26:36].strip() else None,
                        'northing': float(line[36:46].strip()) if line[36:46].strip() else None,
                        'elevation': float(line[46:52].strip()) if line[46:52].strip() else None,
                        'raw_data': line.strip(),
                    }
                    records.append(record)
                except (ValueError, IndexError) as e:
                    print(f"Warning: Error parsing R record at line {line_num}: {e}")
                    continue
        
        return pd.DataFrame(records)
    
    def _parse_s_records(self, file_path: str) -> pd.DataFrame:
        """
        Parse S (Source) records.
        
        Similar format to R records but for source points.
        """
        records = []
        
        with open(file_path, 'r', encoding=self.encoding) as f:
            for line_num, line in enumerate(f, 1):
                if not line.strip() or line[0] == 'H':
                    continue
                
                if line[0] != 'S':
                    continue
                
                try:
                    record = {
                        'record_type': 'S',
                        'line_number': line_num,
                        'line_name': line[1:17].strip(),
                        'point_number': int(line[17:25].strip()) if line[17:25].strip() else None,
                        'easting': float(line[26:36].strip()) if line[26:36].strip() else None,
                        'northing': float(line[36:46].strip()) if line[36:46].strip() else None,
                        'elevation': float(line[46:52].strip()) if line[46:52].strip() else None,
                        'raw_data': line.strip(),
                    }
                    records.append(record)
                except (ValueError, IndexError) as e:
                    print(f"Warning: Error parsing S record at line {line_num}: {e}")
                    continue
        
        return pd.DataFrame(records)
    
    def _parse_x_records(self, file_path: str) -> pd.DataFrame:
        """
        Parse X (Relationship) records.
        
        Defines source-receiver relationships for acquisition geometry.
        """
        records = []
        
        with open(file_path, 'r', encoding=self.encoding) as f:
            for line_num, line in enumerate(f, 1):
                if not line.strip() or line[0] == 'H':
                    continue
                
                if line[0] != 'X':
                    continue
                
                try:
                    record = {
                        'record_type': 'X',
                        'line_number': line_num,
                        'raw_data': line.strip(),
                    }
                    records.append(record)
                except Exception as e:
                    print(f"Warning: Error parsing X record at line {line_num}: {e}")
                    continue
        
        return pd.DataFrame(records)
    
    def _parse_mixed_file(self, file_path: str) -> pd.DataFrame:
        """Parse SPS file with mixed record types"""
        r_records = self._parse_r_records(file_path)
        s_records = self._parse_s_records(file_path)
        x_records = self._parse_x_records(file_path)
        
        # Combine all records
        all_records = pd.concat([r_records, s_records, x_records], ignore_index=True)
        
        return all_records
    
    def validate_coordinates(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate SPS coordinates.
        
        Returns:
            Validation report with statistics
        """
        report = {
            'total_records': len(df),
            'valid_coordinates': 0,
            'issues': [],
            'statistics': {}
        }
        
        if 'easting' not in df.columns or 'northing' not in df.columns:
            report['issues'].append("Missing coordinate columns")
            return report
        
        # Check for missing coordinates
        missing = df[df['easting'].isna() | df['northing'].isna()]
        if len(missing) > 0:
            report['issues'].append(f"{len(missing)} records with missing coordinates")
        
        # Check for duplicate points
        if 'point_number' in df.columns:
            duplicates = df[df.duplicated(subset=['point_number'], keep=False)]
            if len(duplicates) > 0:
                report['issues'].append(f"{len(duplicates)} duplicate point numbers")
        
        valid_df = df.dropna(subset=['easting', 'northing'])
        report['valid_coordinates'] = len(valid_df)
        
        # Calculate statistics
        if len(valid_df) > 0:
            report['statistics'] = {
                'easting': {
                    'min': float(valid_df['easting'].min()),
                    'max': float(valid_df['easting'].max()),
                    'mean': float(valid_df['easting'].mean()),
                },
                'northing': {
                    'min': float(valid_df['northing'].min()),
                    'max': float(valid_df['northing'].max()),
                    'mean': float(valid_df['northing'].mean()),
                },
            }
            
            if 'elevation' in valid_df.columns:
                report['statistics']['elevation'] = {
                    'min': float(valid_df['elevation'].min()),
                    'max': float(valid_df['elevation'].max()),
                    'mean': float(valid_df['elevation'].mean()),
                }
        
        return report
