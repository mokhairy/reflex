"""
VAPS (Vibroseis Analysis and Processing System) file parser.

Parses VAPS output files containing processed VP data.
"""

import pandas as pd
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Dict, List, Any
import re


class VapsParser:
    """Parser for VAPS (Vibroseis Analysis and Processing System) files"""
    
    def __init__(self):
        self.encoding = 'utf-8'
    
    def parse_file(self,
                   file_path: str,
                   production_date: Optional[date] = None,
                   project_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse VAPS file and return structured data.
        
        Args:
            file_path: Path to VAPS file
            production_date: Production date
            project_name: Project identifier
            
        Returns:
            Dictionary with 'file_info' and 'records' (DataFrame)
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            raise FileNotFoundError(f"VAPS file not found: {file_path}")
        
        # Parse VAPS file (typically CSV or tab-delimited)
        try:
            df = pd.read_csv(file_path, encoding=self.encoding)
        except:
            df = pd.read_csv(file_path, delimiter='\t', encoding=self.encoding)
        
        # Normalize column names
        df.columns = df.columns.str.strip().str.lower()
        
        # Map to standard columns
        column_map = {
            'vp': 'vp_number',
            'vp_number': 'vp_number',
            'tb_vp': 'tb_vp',
            'x': 'easting',
            'easting': 'easting',
            'y': 'northing',
            'northing': 'northing',
        }
        
        df = df.rename(columns={k: v for k, v in column_map.items() if k in df.columns})
        
        # Clean data
        numeric_cols = ['vp_number', 'tb_vp', 'easting', 'northing']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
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
