"""
Data validation utilities for QC thresholds and format validation.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
from datetime import date


class DataValidator:
    """Validator for seismic data QC"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.default_thresholds = self._get_default_thresholds()
    
    def _get_default_thresholds(self) -> Dict[str, Dict]:
        """Get default QC thresholds"""
        return {
            'vp': {
                'peak_force_min': 75.0,
                'peak_force_max': 100.0,
                'avg_phase_min': 0.0,
                'avg_phase_max': 6.0,
                'peak_phase_max': 10.0,
                'elevation_range': (-1000, 5000),
            },
            'node': {
                'tilt_max': 10.0,
                'resistance_range': (50, 500),
                'leakage_max': 10.0,
                'thd_max': 5.0,
                'frequency_range': (9.5, 10.5),
                'noise_level_max': -60.0,
            }
        }
    
    def validate_vp_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate VP data against QC thresholds.
        
        Returns:
            Validation report with pass/fail counts and issues
        """
        thresholds = self.config.get('vp_thresholds', self.default_thresholds['vp'])
        
        report = {
            'total_records': len(df),
            'pass_count': 0,
            'fail_count': 0,
            'unknown_count': 0,
            'issues': [],
            'failed_records': [],
        }
        
        for idx, row in df.iterrows():
            status, issues = self._check_vp_record(row, thresholds)
            
            if status == 'PASS':
                report['pass_count'] += 1
            elif status == 'FAIL':
                report['fail_count'] += 1
                if issues:
                    report['failed_records'].append({
                        'vp_number': row.get('vp_number'),
                        'issues': issues
                    })
            else:
                report['unknown_count'] += 1
        
        # Summary issues
        if report['fail_count'] > 0:
            report['issues'].append(f"{report['fail_count']} records failed QC")
        
        report['pass_rate'] = (report['pass_count'] / report['total_records'] * 100) if report['total_records'] > 0 else 0
        
        return report
    
    def validate_node_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate Node data against QC thresholds.
        
        Returns:
            Validation report
        """
        thresholds = self.config.get('node_thresholds', self.default_thresholds['node'])
        
        report = {
            'total_records': len(df),
            'pass_count': 0,
            'fail_count': 0,
            'unknown_count': 0,
            'issues': [],
            'failed_records': [],
        }
        
        for idx, row in df.iterrows():
            status, issues = self._check_node_record(row, thresholds)
            
            if status == 'PASS':
                report['pass_count'] += 1
            elif status == 'FAIL':
                report['fail_count'] += 1
                if issues:
                    report['failed_records'].append({
                        'node_id': row.get('node_id'),
                        'issues': issues
                    })
            else:
                report['unknown_count'] += 1
        
        if report['fail_count'] > 0:
            report['issues'].append(f"{report['fail_count']} nodes failed QC")
        
        report['pass_rate'] = (report['pass_count'] / report['total_records'] * 100) if report['total_records'] > 0 else 0
        
        return report
    
    def _check_vp_record(self, row: pd.Series, thresholds: Dict) -> tuple:
        """Check single VP record against thresholds"""
        issues = []
        
        # Check peak force
        if pd.notna(row.get('peak_force')):
            if row['peak_force'] < thresholds['peak_force_min']:
                issues.append(f"Peak force {row['peak_force']:.1f} < {thresholds['peak_force_min']}")
            elif row['peak_force'] > thresholds.get('peak_force_max', float('inf')):
                issues.append(f"Peak force {row['peak_force']:.1f} > {thresholds['peak_force_max']}")
        
        # Check avg phase
        if pd.notna(row.get('avg_phase')):
            if row['avg_phase'] > thresholds['avg_phase_max']:
                issues.append(f"Avg phase {row['avg_phase']:.1f} > {thresholds['avg_phase_max']}")
        
        # Check peak phase
        if pd.notna(row.get('peak_phase')):
            if row['peak_phase'] > thresholds.get('peak_phase_max', float('inf')):
                issues.append(f"Peak phase {row['peak_phase']:.1f} > {thresholds['peak_phase_max']}")
        
        # Determine status
        if issues:
            return 'FAIL', issues
        elif pd.notna(row.get('peak_force')) and pd.notna(row.get('avg_phase')):
            return 'PASS', []
        else:
            return 'UNKNOWN', []
    
    def _check_node_record(self, row: pd.Series, thresholds: Dict) -> tuple:
        """Check single Node record against thresholds"""
        issues = []
        
        # Check tilt
        if pd.notna(row.get('tilt')):
            if row['tilt'] > thresholds['tilt_max']:
                issues.append(f"Tilt {row['tilt']:.1f} > {thresholds['tilt_max']}")
        
        # Check resistance
        if pd.notna(row.get('resistance')):
            res_min, res_max = thresholds['resistance_range']
            if row['resistance'] < res_min or row['resistance'] > res_max:
                issues.append(f"Resistance {row['resistance']:.1f} outside range [{res_min}, {res_max}]")
        
        # Check frequency
        if pd.notna(row.get('frequency')):
            freq_min, freq_max = thresholds['frequency_range']
            if row['frequency'] < freq_min or row['frequency'] > freq_max:
                issues.append(f"Frequency {row['frequency']:.2f} outside range [{freq_min}, {freq_max}]")
        
        # Check leakage
        if pd.notna(row.get('leakage')):
            if row['leakage'] > thresholds.get('leakage_max', float('inf')):
                issues.append(f"Leakage {row['leakage']:.1f} > {thresholds['leakage_max']}")
        
        # Check THD
        if pd.notna(row.get('thd')):
            if row['thd'] > thresholds.get('thd_max', float('inf')):
                issues.append(f"THD {row['thd']:.1f} > {thresholds['thd_max']}")
        
        # Determine status
        if issues:
            return 'FAIL', issues
        elif pd.notna(row.get('frequency')) and pd.notna(row.get('resistance')):
            return 'PASS', []
        else:
            return 'UNKNOWN', []
    
    def validate_coordinates(self, df: pd.DataFrame, coord_system: str = 'utm') -> Dict[str, Any]:
        """
        Validate coordinate data.
        
        Args:
            df: DataFrame with easting/northing columns
            coord_system: Coordinate system type
            
        Returns:
            Validation report
        """
        report = {
            'total_records': len(df),
            'valid_coordinates': 0,
            'issues': [],
        }
        
        if 'easting' not in df.columns or 'northing' not in df.columns:
            report['issues'].append("Missing coordinate columns")
            return report
        
        # Check for missing coordinates
        missing = df[df['easting'].isna() | df['northing'].isna()]
        if len(missing) > 0:
            report['issues'].append(f"{len(missing)} records with missing coordinates")
        
        # Check for zero coordinates
        zeros = df[(df['easting'] == 0) | (df['northing'] == 0)]
        if len(zeros) > 0:
            report['issues'].append(f"{len(zeros)} records with zero coordinates")
        
        # Check for reasonable ranges (UTM)
        if coord_system == 'utm':
            out_of_range = df[
                (df['easting'] < 100000) | (df['easting'] > 900000) |
                (df['northing'] < 0) | (df['northing'] > 10000000)
            ]
            if len(out_of_range) > 0:
                report['issues'].append(f"{len(out_of_range)} records with coordinates outside valid UTM range")
        
        report['valid_coordinates'] = len(df) - len(missing) - len(zeros)
        report['validity_rate'] = (report['valid_coordinates'] / report['total_records'] * 100) if report['total_records'] > 0 else 0
        
        return report
    
    def validate_date_format(self, date_value: Any) -> Optional[date]:
        """Validate and parse date value"""
        if isinstance(date_value, date):
            return date_value
        
        if isinstance(date_value, str):
            from datetime import datetime
            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%Y%m%d']:
                try:
                    return datetime.strptime(date_value, fmt).date()
                except ValueError:
                    continue
        
        return None
